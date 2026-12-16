import argparse, datetime, hashlib, json, os, pathlib, sys, time
import urllib.request, urllib.parse

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.path.join(BASE_DIR, "token.json")
CLIENT_SECRETS_FILE = os.path.join(BASE_DIR, "client_secret.json")


def _read_env_var(name: str, default: str = "") -> str:
    val = os.environ.get(name, "").strip()
    if val:
        return val
    env_p = os.path.join(BASE_DIR, ".env")
    if os.path.exists(env_p):
        with open(env_p, "r", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if s and not s.startswith("#") and s.startswith(f"{name}="):
                    return s.split("=", 1)[1].strip()
    return default


def send_telegram_alert(text):
    bot_token = _read_env_var("TELEGRAM_BOT_TOKEN")
    chat_id = _read_env_var("TELEGRAM_CHAT_ID", "6236827164")
    if not bot_token or not chat_id:
        print("Telegram alert skipped: TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not configured.")
        return False
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode("utf-8")
    for attempt in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=25):
                print("Telegram alert sent successfully.")
                return True
        except Exception as error:
            if attempt == 0:
                time.sleep(1.0)
            else:
                print(f"Telegram delivery failed ({type(error).__name__}). Check bot credentials and chat access.")
    return False

def get_authenticated_service():
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    creds = None
    if os.path.exists(TOKEN_FILE):
        # Load scopes embedded in token.json so adding broader scopes doesn't break existing refresh tokens
        creds = Credentials.from_authorized_user_file(TOKEN_FILE)
    if creds and creds.expired and creds.refresh_token:
        from google.auth.transport.requests import Request
        creds.refresh(Request())
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
    elif not creds or not creds.valid:
        if os.path.exists(CLIENT_SECRETS_FILE):
            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE,
                SCOPES,
            )
            creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
            with open(TOKEN_FILE, "w") as token:
                token.write(creds.to_json())
        else:
            raise RuntimeError("No valid credentials or client_secret.json found!")
    return build("youtube", "v3", credentials=creds)

def _call_with_backoff(fn, retries=3, base_delay=1.5):
    """Exponential backoff ONLY for idempotent reads or post-upload metadata calls (never media inserts)."""
    for attempt in range(retries):
        try:
            return fn()
        except Exception as exc:
            msg = str(exc)
            retryable = any(code in msg for code in ("429", "500", "502", "503", "504", "timed out", "Temporary"))
            if not retryable or attempt == retries - 1:
                raise
            time.sleep(base_delay * (2 ** attempt))


def _file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_video_history():
    p = pathlib.Path(BASE_DIR) / "memory" / "VIDEO_HISTORY.json"
    if p.exists():
        try:
            return p, json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise RuntimeError("Unreadable upload ledger. Restore history before publishing.") from exc
    return p, {"channel": "@StickNationDaily", "channel_id": "UCEg6_uGfdPwTKVCsmWF23Sw"}


def _check_quota_budget(units_needed=1700):
    limit = int(_read_env_var("YT_DAILY_QUOTA_LIMIT", "9000") or "9000")
    p, vh = _load_video_history()
    today = datetime.date.today().isoformat()
    q = vh.get("daily_quota") or {}
    used = int(q.get("used", 0)) if q.get("date") == today else 0
    if used + units_needed > limit:
        raise RuntimeError(f"YouTube API daily quota guard triggered: {used}+{units_needed} > {limit}")


def _record_quota_usage(units_used):
    p, vh = _load_video_history()
    today = datetime.date.today().isoformat()
    q = vh.get("daily_quota") or {}
    cur = int(q.get("used", 0)) if q.get("date") == today else 0
    vh["daily_quota"] = {"date": today, "used": cur + units_used}
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(vh, indent=2), encoding="utf-8")


def _update_upload_ledger(queue_id, state, file_sha, title, video_id=None, slot=1, publish_at=None, comment_posted=None, pending_comment=None):
    p, vh = _load_video_history()
    ledger = vh.setdefault("uploads_ledger", {})
    entry = {
        "state": state,
        "file_sha256": file_sha,
        "title": title,
        "video_id": video_id,
        "slot": slot,
        **({"publish_at": publish_at} if publish_at else {}),
        "updated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    if comment_posted is not None:
        entry["comment_posted"] = bool(comment_posted)
    if pending_comment:
        entry["pending_comment"] = pending_comment
    ledger[queue_id] = entry
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(vh, indent=2), encoding="utf-8")


def _verify_live_video_ids_before_retry(youtube, ledger, queue_id, title, file_sha):
    """Verify recorded video_id and live channel uploads playlist before retrying any upload ($0)."""
    prev = ledger.get(queue_id) or {} if queue_id else {}
    if prev.get("video_id"):
        v_live = _call_with_backoff(lambda: youtube.videos().list(id=prev["video_id"], part="id,snippet").execute())
        if v_live.get("items"):
            live_id = v_live["items"][0]["id"]
            if queue_id:
                _update_upload_ledger(queue_id, "published", file_sha, title, live_id)
            raise RuntimeError(f"Duplicate Block: live video ID {live_id} verified on channel.")

    ch_pl = _call_with_backoff(lambda: youtube.channels().list(mine=True, part="contentDetails").execute())
    up_pl = (ch_pl.get("items") or [{}])[0].get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
    if not up_pl:
        raise RuntimeError("Channel uploads playlist unavailable. Verify history before retrying.")
    pl_items = _call_with_backoff(lambda: youtube.playlistItems().list(playlistId=up_pl, part="snippet", maxResults=25).execute())
    live_ids = [pi.get("snippet", {}).get("resourceId", {}).get("videoId") for pi in pl_items.get("items", []) if pi.get("snippet", {}).get("resourceId", {}).get("videoId")]
    if not live_ids:
        return
    details = _call_with_backoff(lambda: youtube.videos().list(id=",".join(live_ids[:25]), part="id,snippet").execute())
    norm_title = title.strip().lower()
    for v in details.get("items", []):
        v_title = (v.get("snippet", {}).get("title") or "").strip().lower()
        if v_title == norm_title:
            found_id = v["id"]
            if queue_id:
                _update_upload_ledger(queue_id, "published", file_sha, title, found_id)
            raise RuntimeError(f"Duplicate Block: '{title}' already live on YouTube as verified ID {found_id}")


def upload_video(file_path, title, description, tags=None, privacy="public", thumbnail_path=None, comment_text=None, contains_synthetic_media=False, publish_at=None, expected_channel_id="UCEg6_uGfdPwTKVCsmWF23Sw", queue_id=None, slot=1):
    if not os.path.exists(file_path) or os.path.getsize(file_path) < 10_000:
        raise ValueError(f"Video file missing or corrupt (<10KB): {file_path}")
    file_sha = _file_sha256(file_path)
    _check_quota_budget(1700)

    if queue_id or file_sha:
        _, vh = _load_video_history()
        ledger = vh.get("uploads_ledger") or {}
        if queue_id:
            prev = ledger.get(queue_id) or {}
            if prev.get("state") == "published" and prev.get("video_id"):
                raise RuntimeError(f"Idempotency Block: '{queue_id}' already published as {prev['video_id']}")
        for lid, entry in ledger.items():
            if entry.get("state") == "published" and entry.get("video_id") and entry.get("file_sha256") == file_sha:
                raise RuntimeError(f"Duplicate Block: file hash already published as {entry['video_id']} (id={lid})")

    from googleapiclient.http import MediaFileUpload

    youtube = get_authenticated_service()
    if expected_channel_id:
        ch = _call_with_backoff(lambda: youtube.channels().list(mine=True, part="id").execute())
        ids = [c.get("id") for c in ch.get("items", []) if c.get("id")]
        if not ids or expected_channel_id not in ids:
            raise RuntimeError(f"Channel mismatch or unconfirmed destination account: authorized {ids}, expected {expected_channel_id}")

    _, vh = _load_video_history()
    ledger = vh.get("uploads_ledger") or {}
    prev = ledger.get(queue_id) or {} if queue_id else {}
    if queue_id or prev.get("state") == "ambiguous":
        try:
            _verify_live_video_ids_before_retry(youtube, ledger, queue_id, title, file_sha)
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError("Unable to verify upload history. Reconcile in Studio before retrying.") from exc
        if prev.get("state") == "ambiguous" or any(
            row.get("state") == "ambiguous" and row.get("file_sha256") == file_sha for row in ledger.values()
        ):
            raise RuntimeError("Ambiguous prior upload. Reconcile in Studio before retrying.")

    status_block = {
        "privacyStatus": "private" if publish_at else privacy,
        "selfDeclaredMadeForKids": False,
        # YPP disclosure for photorealistic altered/synthetic scenes when applicable
        "containsSyntheticMedia": bool(contains_synthetic_media),
    }
    if publish_at:
        status_block["publishAt"] = publish_at

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags or [],
            "categoryId": "28",  # Science & Technology
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en-US",
        },
        "status": status_block
    }
    media = MediaFileUpload(file_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part=",".join(body.keys()), body=body, media_body=media)
    response = None
    try:
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"Uploaded {int(status.progress() * 100)}%")
    except Exception:
        if queue_id:
            _update_upload_ledger(queue_id, "ambiguous", file_sha, title, None, slot=slot, publish_at=publish_at)
        raise

    if not response.get("id"):
        if queue_id:
            _update_upload_ledger(queue_id, "ambiguous", file_sha, title, slot=slot, publish_at=publish_at)
        raise RuntimeError("YouTube returned no video ID. Reconcile in Studio before retrying.")
    if queue_id:
        _update_upload_ledger(queue_id, "published", file_sha, title, response.get("id"), slot=slot, publish_at=publish_at)
    _record_quota_usage(1600)
    print(f"Video uploaded successfully! Video ID: {response['id']}")

    try:
        v_check = _call_with_backoff(lambda: youtube.videos().list(id=response["id"], part="status").execute())
        st_ret = ((v_check.get("items") or [{}])[0]).get("status", {})
        response["_visibility"] = st_ret.get("privacyStatus")
        if bool(contains_synthetic_media) and st_ret.get("containsSyntheticMedia") is not True:
            print(f"Warning: YouTube status check returned containsSyntheticMedia={st_ret.get('containsSyntheticMedia')} for {response['id']}")
    except Exception:
        pass

    if thumbnail_path and os.path.exists(thumbnail_path):
        try:
            _call_with_backoff(lambda: youtube.thumbnails().set(
                videoId=response['id'],
                media_body=MediaFileUpload(thumbnail_path, mimetype='image/jpeg')
            ).execute())
            _record_quota_usage(50)
            print(f"Thumbnail uploaded successfully for video {response['id']}!")
        except Exception as e:
            print(f"Warning: Failed to set custom thumbnail: {e}")

    comment_posted = False
    comment_note = ""
    if comment_text and publish_at and response.get("_visibility") != "public":
        comment_note = f"Auto-comment deferred (scheduled private until {publish_at})."
        print(comment_note)
    elif comment_text:
        try:
            c_res = _call_with_backoff(lambda: youtube.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": response['id'],
                        "topLevelComment": {
                            "snippet": {
                                "textOriginal": comment_text
                            }
                        }
                    }
                }
            ).execute())
            _record_quota_usage(50)
            comment_posted = True
            print(f"Automated top-level comment posted! ID: {c_res['id']}")
        except Exception as e:
            comment_note = f"Auto-comment skipped (needs youtube.force-ssl OAuth scope): {e}"
            print(comment_note)

    if queue_id:
        _update_upload_ledger(
            queue_id,
            "published",
            file_sha,
            title,
            response.get("id"),
            slot=slot,
            publish_at=publish_at,
            comment_posted=comment_posted,
            pending_comment=(None if comment_posted else comment_text),
        )
    response["_comment_posted"] = comment_posted
    response["_comment_note"] = comment_note
    return response

VIRAL_QUEUE = [
    {
        "id": "hangnail",
        "filenames": ["stickman_hangnail_paronychia.mp4"],
        "title": "Why You Should NEVER Pull a Hangnail 😱🩸 #shorts",
        "description": "What actually happens when you rip a hangnail? Pulling it downwards can trigger severe paronychia bacterial infection! Never pull it with your teeth or fingers! #shorts #animation #science #medicalfacts #facts #stickman",
        "tags": ["shorts", "animation", "science", "medical facts", "stickman", "paronychia", "zack d films", "health", "satisfying"]
    },
    {
        "id": "holding_pee",
        "filenames": ["stickman_holding_pee_viral.mp4"],
        "title": "What Happens If You Hold Your Pee?! 🚽💀 #shorts",
        "description": "Can holding your pee actually explode your bladder? Here is the scientific truth of what happens inside your urinary tract! #shorts #animation #facts #stickman #science #health",
        "tags": ["shorts", "animation", "science", "medical facts", "stickman", "health", "zack d films", "curiosity"]
    },
    {
        "id": "swallowing_gum",
        "filenames": ["stickman_swallowing_gum_viral.mp4"],
        "title": "Does Swallowed Gum REALLY Stay For 7 Years?! 🍬😱 #shorts",
        "description": "What actually happens if you swallow chewing gum? Let's bust the 7-year stomach myth with stickman science! #shorts #animation #mythbusters #facts #science #health",
        "tags": ["shorts", "animation", "science", "mythbusters", "stickman", "health", "facts", "zack d films"]
    },
    {
        "id": "holding_sneeze",
        "filenames": ["stickman_holding_sneeze_viral.mp4", "stickman_holding_sneeze_perfect.mp4"],
        "title": "What Actually Happens If You Hold in a Sneeze?! 🤧💀 #shorts",
        "description": "Can holding in a sneeze actually tear your throat or burst an eardrum? Here is what happens when 100 MPH air gets trapped! #shorts #animation #facts #stickman #science #health",
        "tags": ["shorts", "animation", "science", "medical facts", "stickman", "sneeze", "health", "zack d films", "curiosity"]
    },
    {
        "id": "pimple_danger_triangle",
        "contains_synthetic_media": True,
        "filenames": ["stickman_pimple_danger_viral.mp4"],
        "thumbnail": "stickman_pimple_danger_thumbnail.jpg",
        "pinned_comment": "Be honest: have you EVER popped a pimple in the Danger Triangle before watching this? 😳👇 (I used to do it all the time...)",
        "title": "Why You Should NEVER Pop It 🩸💀 #shorts",
        "description": "Popping a pimple inside the danger triangle of your face can force bacteria backward through valveless veins directly toward your brain. Here is how squeezing a simple whitehead can trigger cavernous sinus thrombosis and why doctors warn against touching this zone. #shorts #medical #anatomy",
        "tags": [
            "danger triangle of face popping pimple",
            "what happens if you pop a pimple on your nose",
            "can popping a pimple cause a brain infection",
            "danger triangle face infection symptoms",
            "cavernous sinus thrombosis pimple",
            "shorts",
            "medical",
            "anatomy",
            "science"
        ]
    },
    {
        "id": "ear_bug_tweezer_danger",
        "contains_synthetic_media": True,
        "filenames": ["stickman_ear_bug_viral.mp4"],
        "thumbnail": "stickman_ear_bug_thumbnail.jpg",
        "pinned_comment": "Be honest: what would be your IMMEDIATE reaction if an insect crawled in your ear? 🪲😱👇 (Tweezers, Q-tip, or ER?)",
        "title": "Why You Should NEVER Dig Out an Ear Bug 🪲😱 #shorts",
        "description": "What actually happens if an insect crawls into your ear canal? Poking inside with tweezers or a cotton swab can shove it deeper and rupture your delicate eardrum! Here is why doctors use warm mineral oil instead. #shorts #medical #anatomy",
        "tags": [
            "why you should never dig out an ear bug",
            "bug in ear canal",
            "insect trapped in ear",
            "eardrum rupture tweezers",
            "mineral oil ear bug removal",
            "ear canal anatomy",
            "shorts",
            "medical",
            "anatomy",
            "science"
        ]
    },
    {
        "id": "qtip_eardrum_danger",
        "contains_synthetic_media": True,
        "filenames": ["stickman_qtip_viral.mp4"],
        "thumbnail": "stickman_qtip_thumbnail.jpg",
        "pinned_comment": "Be honest: do you STILL clean your ears with Q-tips after seeing this? 🚫👂👇 (Did it ever hurt your eardrum?)",
        "title": "Why You Should NEVER Clean Ears With Q-Tips 👂😱 #shorts",
        "description": "Pushing cotton swabs inside your ear canal packs wax backward like a piston against your delicate eardrum membrane. Here is how Q-tips cause compacted earwax rupture and permanent hearing damage. #shorts #medical #anatomy",
        "tags": [
            "why you should never clean ears with q tips",
            "cotton swabs push earwax eardrum",
            "q tip eardrum rupture",
            "cotton swab earwax impaction",
            "how to safely clean earwax",
            "ear canal anatomy 3d",
            "saline ear drops wax removal",
            "shorts",
            "medical",
            "anatomy",
            "science"
        ]
    },
    {
        "id": "fish_bone_bread_danger",
        "contains_synthetic_media": True,
        "filenames": ["stickman_fish_bone_viral.mp4"],
        "thumbnail": "stickman_fish_bone_thumbnail.jpg",
        "pinned_comment": "Be honest: when a fish bone got stuck in your throat, did you try the bread trick or rush to the doctor? 🍞👇 (What actually happened?)",
        "title": "Why You Should NEVER Eat Bread for a Fish Bone 🦴😱 #shorts",
        "description": "Swallowing dense balls of bread or white rice when a fish bone is stuck acts like a hammer against your throat lining. Here is how home remedies cause esophageal perforation and how an ENT removes it safely. #shorts #medical #anatomy",
        "tags": [
            "fish bone stuck in throat",
            "swallow bread for fish bone",
            "fish bone rice trick danger",
            "esophageal perforation fish bone",
            "ent fish bone removal",
            "swallowing fish bone myth",
            "shorts",
            "medical",
            "anatomy",
            "science"
        ]
    }
]

def find_video_file(candidate_names):
    search_dirs = [
        os.path.join(BASE_DIR, "videos"),
        os.path.join(BASE_DIR, "out"),
        BASE_DIR,
        r"C:\Users\chara\.gemini\antigravity\scratch\stickman-daily\out"
    ]
    for d in search_dirs:
        if not os.path.exists(d):
            continue
        for name in candidate_names:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return p
    return None

CLOUD_QUEUE_FILE = os.path.join(BASE_DIR, "cloud_queue.json")


def load_viral_queue():
    """Return built-in queue items plus dynamically stocked cloud_queue.json items without duplicates."""
    items = list(VIRAL_QUEUE)
    seen = {q["id"] for q in items}
    if os.path.exists(CLOUD_QUEUE_FILE):
        try:
            with open(CLOUD_QUEUE_FILE, "r", encoding="utf-8") as f:
                extra = json.load(f)
            for q in extra:
                if isinstance(q, dict) and q.get("id") and q["id"] not in seen:
                    items.append(q)
                    seen.add(q["id"])
        except Exception as e:
            print(f"Warning loading cloud_queue.json: {e}")
    return items


def print_queue_status():
    queue_file = os.path.join(BASE_DIR, "uploaded_history.json")
    uploaded = []
    if os.path.exists(queue_file):
        try:
            with open(queue_file, "r") as f:
                uploaded = json.load(f)
        except:
            uploaded = []

    queue_items = load_viral_queue()
    print("\n" + "=" * 70)
    print(" 🚀 STICK NATION DAILY — AUTOMATED VIRAL QUEUE")
    print("=" * 70)
    for idx, item in enumerate(queue_items, 1):
        is_uploaded = item["id"] in uploaded
        target_file = find_video_file(item["filenames"])
        thumb_file = find_video_file([item["thumbnail"]]) if item.get("thumbnail") else None
        
        if is_uploaded:
            badge = "✅ PUBLISHED"
        elif target_file:
            badge = "🟡 READY TO UPLOAD"
        else:
            badge = "⏳ ASSET PENDING"
            
        print(f"[{idx}] {badge} | ID: {item['id']}")
        print(f"    🎬 Title: {item['title']}")
        print(f"    📹 Video: {os.path.basename(target_file) if target_file else '❌ Pending Render'}")
        if item.get("thumbnail"):
            print(f"    🖼️  Thumb: {os.path.basename(thumb_file) if thumb_file else '❌ Missing'}")
        print()
    print("=" * 70 + "\n")

def validate_ypp_compliance(item, uploaded_ids):
    """Block duplicate uploads, repetitive title templates, missing #shorts tags, and thin descriptions."""
    title_norm = item["title"].strip().lower()
    if len(item["title"].strip()) > 75:
        raise ValueError(f"YPP/Packaging Block [{item['id']}]: title exceeds 75 chars.")
    if "#shorts" not in (title_norm + " " + item["description"].lower()):
        raise ValueError(f"Discovery Block [{item['id']}]: missing #shorts tag in title/description.")
    desc_words = [w for w in item["description"].split() if not w.startswith("#")]
    if len(item["description"].strip()) < 100 or len(set(desc_words)) < 15:
        raise ValueError(f"YPP Compliance Block [{item['id']}]: description too thin or templated.")

    prior_items = [q for q in load_viral_queue() if q["id"] in uploaded_ids]
    if any(q["title"].strip().lower() == title_norm for q in prior_items):
        raise ValueError(f"YPP Compliance Block [{item['id']}]: duplicate title already published.")
    if prior_items:
        prev_words = prior_items[-1]["title"].lower().split()
        cur_words = title_norm.split()
        prev_prefix = " ".join(prev_words[:4])
        cur_prefix = " ".join(cur_words[:4])
        if cur_prefix == prev_prefix and cur_prefix == "why you should never":
            raise ValueError(f"YPP Compliance Block [{item['id']}]: consecutive 'Why You Should NEVER...' title spam.")
        if cur_words and prev_words and cur_words[0] == prev_words[0] and cur_words[0] in ("never", "stop"):
            raise ValueError(f"Retention Block [{item['id']}]: consecutive '{cur_words[0]}...' negative command title.")


def compute_us_primetime_publish_at(now_utc: datetime.datetime | None = None, slot: int = 1) -> str | None:
    """Return target US upload ISO timestamp when triggered off-window (Slot 1=01:00Z/8PM EST, Slot 2=18:00Z/1PM EST)."""
    if now_utc is None:
        now = datetime.datetime.now(datetime.timezone.utc)
    elif now_utc.tzinfo is None:
        now = now_utc.replace(tzinfo=datetime.timezone.utc)
    else:
        now = now_utc.astimezone(datetime.timezone.utc)
    if slot == 2:
        if 17 <= now.hour <= 20:
            return None
        target = now.replace(hour=18, minute=0, second=0, microsecond=0)
        if target <= now + datetime.timedelta(minutes=15):
            target += datetime.timedelta(days=1)
        return target.strftime("%Y-%m-%dT%H:%M:%SZ")
    if now.hour >= 22 or now.hour < 4:
        return None
    target = now.replace(hour=1, minute=0, second=0, microsecond=0)
    if target <= now + datetime.timedelta(minutes=15):
        target += datetime.timedelta(days=1)
    return target.strftime("%Y-%m-%dT%H:%M:%SZ")


def _fetch_recent_slot1_runs(limit: int = 5) -> list[tuple[str, str]]:
    """Query public GitHub Actions workflow runs for Daily Automated YouTube Shorts ($0)."""
    headers = {"User-Agent": "StickNation-Slot2Gate/1.0"}
    gh_tok = (_read_env_var("GITHUB_TOKEN") or _read_env_var("GH_TOKEN") or "").strip()
    if gh_tok:
        headers["Authorization"] = f"Bearer {gh_tok}"
    req = urllib.request.Request(
        "https://api.github.com/repos/Charansingaraju1/stickman-automation/actions/runs?per_page=20",
        headers=headers,
    )
    with urllib.request.urlopen(req, timeout=12) as resp:
        runs = json.loads(resp.read().decode("utf-8")).get("workflow_runs") or []
    return [
        (str(w.get("conclusion") or w.get("status") or ""), str(w.get("created_at") or ""))
        for w in runs
        if w.get("name") == "Daily Automated YouTube Shorts" and w.get("status") == "completed"
    ][:limit]


def check_slot2_eligibility(
    now_utc: datetime.datetime | None = None,
    slot1_conclusions: list[str] | None = None,
    slot1_runs: list[tuple[str, str]] | None = None,
) -> tuple[bool, str]:
    """Gate Slot 2 (18:00 UTC) so it activates for max 7 days ONLY after Slot 1 proves reliable."""
    now = now_utc or datetime.datetime.now(datetime.timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=datetime.timezone.utc)
    else:
        now = now.astimezone(datetime.timezone.utc)

    _, vh = _load_video_history()
    test = vh.get("two_per_day_test") or {}
    if test.get("status") == "completed":
        return False, "7-day two-per-day test already completed."
    if test.get("started_utc"):
        try:
            start_dt = datetime.datetime.fromisoformat(str(test["started_utc"]).replace("Z", "+00:00"))
            if (now.date() - start_dt.date()).days >= 7 or len(test.get("slot2_ids") or []) >= 7:
                return False, "7-day two-per-day test window elapsed (<=7 days)."
        except (TypeError, ValueError):
            return False, "Invalid experiment date. Verify history."

    if slot1_runs is None:
        if slot1_conclusions is not None:
            slot1_runs = [(c, now.date().isoformat()) for c in slot1_conclusions]
        else:
            try:
                slot1_runs = _fetch_recent_slot1_runs()
            except Exception as exc:
                return False, f"Cannot verify Slot 1 reliability yet: {exc}"
    concs = [c for c, _ in slot1_runs]
    if len(concs) < 2 or any(c != "success" for c in concs[:2]):
        return False, f"Existing US evening slot not yet reliable (>=2 consecutive successes required; got {concs[:3]})."

    target_pub = compute_us_primetime_publish_at(now, slot=2)
    target_date_str = target_pub[:10] if target_pub else now.date().isoformat()
    if target_date_str in (test.get("slot2_dates") or []):
        return False, "Slot 2 already published today."
    ledger = vh.get("uploads_ledger") or {}
    # Allow 00:00-20:59 UTC so delayed crons before 17:00 UTC schedule publishAt=18:00Z instead of skipping the day
    if not 0 <= now.hour <= 20:
        return False, "Outside the afternoon test window. Skip this slot."
    if now.date() > datetime.date(2026, 12, 21):
        return False, "December experiment has ended."
    if any(
        e.get("state") == "published" and e.get("slot") == 2
        and (str(e.get("publish_at") or e.get("updated_utc") or "")).startswith(target_date_str)
        for e in ledger.values()
    ):
        return False, "Slot 2 already scheduled or published for today."
    recent = sorted(ledger.values(), key=lambda e: e.get("updated_utc", ""), reverse=True)
    slots = {
        e["video_id"]: e["slot"]
        for e in recent[:50]
        if e.get("state") == "published" and e.get("video_id") and e.get("slot") in (1, 2)
    }
    if list(slots.values()).count(1) < 2:
        return False, "Two distinct evening uploads have not been recorded."
    try:
        youtube = get_authenticated_service()
        response = _call_with_backoff(lambda: youtube.videos().list(id=",".join(slots), part="snippet,status").execute())
        evening_dates = set()
        for video in response.get("items", []):
            snippet = video["snippet"]
            if snippet["channelId"] != "UCEg6_uGfdPwTKVCsmWF23Sw":
                return False, "Unexpected destination channel in upload history."
            if video["status"]["privacyStatus"] != "public":
                continue
            published = datetime.datetime.fromisoformat(snippet["publishedAt"].replace("Z", "+00:00"))
            pub_date = published.astimezone(datetime.timezone.utc).date()
            if slots[video["id"]] == 1:
                evening_dates.add(pub_date)
            elif pub_date.isoformat() == target_date_str:
                return False, "An afternoon post is already public today."
    except Exception as exc:
        return False, f"Cannot verify public YouTube status ({type(exc).__name__})."
    if not {now.date(), now.date() - datetime.timedelta(days=1)} <= evening_dates:
        return False, "Waiting for confirmed public evening posts on two consecutive days."
    return True, "Eligible for 7-day two-per-day US afternoon test slot."


def _record_slot2_publish(queue_id: str, video_id: str | None, target_date_str: str | None = None) -> None:
    p, vh = _load_video_history()
    now_dt = datetime.datetime.now(datetime.timezone.utc)
    now_iso = now_dt.isoformat()
    test = vh.setdefault("two_per_day_test", {"started_utc": now_iso, "status": "active", "slot2_ids": [], "slot2_dates": []})
    test.setdefault("started_utc", now_iso)
    test.setdefault("status", "active")
    ids = test.setdefault("slot2_ids", [])
    dates = test.setdefault("slot2_dates", [])
    if queue_id not in ids:
        ids.append(queue_id)
    rec_date = target_date_str or now_dt.date().isoformat()
    if rec_date not in dates:
        dates.append(rec_date)
    if len(ids) >= 7:
        test["status"] = "completed"
        test["completed_utc"] = now_iso
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(vh, indent=2), encoding="utf-8")


def _verify_queue_item_ready(item, uploaded, check_qc_report=True):
    """Run compliance, science/rights/synthetic metadata check, and independent QC gate before upload."""
    from agents.studio_engine import inspect_video_qc

    target_file = find_video_file(item["filenames"])
    if not target_file or item.get("requires_rerender"):
        return None, None, "Missing or superseded master."
    if item.get("regular_slot_date"):
        today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        if item["regular_slot_date"] != today:
            return None, None, "Reserved for its dated regular slot."
    validate_ypp_compliance(item, uploaded)
    review = item.get("review") or {}
    reviewer = str(review.get("reviewer") or "").strip().casefold()
    producer = str(review.get("producer") or "").strip().casefold()
    score = review.get("qc_score")
    if (not producer or reviewer in {"", producer, "self", "producer", "same_model", "independent_critic"}
            or type(score) is not int or not 85 <= score <= 100
            or any(review.get(k) is not True for k in (
                "approved", "sources_verified", "captions_verified", "rights_verified", "disclosure_verified"))
            or not item.get("asset_rights") or not item.get("source")
            or type(item.get("contains_synthetic_media")) is not bool):
        return None, None, "Independent approval and source, rights, caption and disclosure checks required."
    if review.get("sha256") != _file_sha256(target_file):
        return None, None, "Master differs from the independently reviewed file."
    saved = pathlib.Path(BASE_DIR) / "reports" / "qc" / f"{pathlib.Path(target_file).stem}.json"
    if check_qc_report and saved.exists():
        if json.loads(saved.read_text(encoding="utf-8")).get("approved") is not True:
            return None, None, "Saved technical review rejected this master."
    qc = inspect_video_qc(pathlib.Path(target_file))
    if not qc["passed"]:
        return None, None, "Technical QC failed."
    return target_file, qc, None


def upload_next_in_queue(dry_run=False, notify=True, publish_now=False, slot=1):
    if slot == 2:
        ok_slot2, gate_reason = check_slot2_eligibility()
        if not ok_slot2:
            print(f"SLOT2_SKIP: {gate_reason}")
            return {"skipped": True, "slot": 2, "reason": gate_reason}

    queue_file = os.path.join(BASE_DIR, "uploaded_history.json")
    uploaded = []
    if os.path.exists(queue_file):
        try:
            with open(queue_file, "r") as f:
                uploaded = json.load(f)
        except (OSError, ValueError) as exc:
            raise RuntimeError("Cannot read upload history.") from exc

    _, vh = _load_video_history()
    ledger = vh.get("uploads_ledger") or {}
    published_hashes = {e.get("file_sha256"): e.get("video_id") for e in ledger.values() if e.get("state") == "published" and e.get("video_id") and e.get("file_sha256")}

    queue_items = load_viral_queue()
    for item in queue_items:
        if slot != 1 and item.get("regular_slot_date"):
            continue
        if item["id"] in uploaded:
            continue
        prev = ledger.get(item["id"]) or {}
        if prev.get("state") == "published" and prev.get("video_id"):
            uploaded.append(item["id"])
            if not dry_run:
                with open(queue_file, "w") as f:
                    json.dump(uploaded, f, indent=2)
            print(f"[SKIP_DUP] {item['id']} already recorded in uploads_ledger as {prev['video_id']}.")
            continue
        try:
            target_file, qc, skip_reason = _verify_queue_item_ready(item, uploaded)
        except Exception as exc:
            skip_reason = str(exc)
            target_file, qc = None, None
        if skip_reason or not target_file:
            print(f"[SKIP_ELIGIBLE] Skipping '{item['id']}' (fallback to next eligible): {skip_reason}")
            continue
        file_sha = _file_sha256(target_file)
        if file_sha in published_hashes:
            print(f"[SKIP_HASH_DUP] Skipping '{item['id']}': file hash {file_sha[:12]} already published as {published_hashes[file_sha]}.")
            continue

        thumb_file = find_video_file([item["thumbnail"]]) if item.get("thumbnail") else None
        print(f"{'[DRY RUN] Would upload' if dry_run else 'Uploading'} next in queue: {item['title']} from {target_file} ({qc.get('duration_sec')}s, QC=PASS)")
        if thumb_file:
            print(f"Applying custom thumbnail: {thumb_file}")

        publish_at = None if publish_now else compute_us_primetime_publish_at(slot=slot)
        if dry_run:
            sched_msg = publish_at or ("immediate (US afternoon Slot 2)" if slot == 2 else "immediate (US evening window 22:00-03:59 UTC)")
            print(f"[DRY RUN] Simulation complete (slot={slot}). Schedule={sched_msg}. No video was published.")
            return {"id": "dry_run_simulation", "title": item["title"], "qc": qc, "publish_at": publish_at, "slot": slot}

        res = upload_video(
            target_file,
            item["title"],
            item["description"],
            item["tags"],
            thumbnail_path=thumb_file,
            comment_text=item.get("pinned_comment"),
            publish_at=publish_at,
            contains_synthetic_media=item.get("contains_synthetic_media", False),
            queue_id=item["id"],
            slot=slot,
        )
        vid_id = res.get("id")
        if slot == 2:
            _record_slot2_publish(item["id"], vid_id, target_date_str=(publish_at[:10] if publish_at else None))
        uploaded.append(item["id"])
        with open(queue_file, "w") as f:
            json.dump(uploaded, f, indent=2)
        status_hdr = "YouTube Shorts | Public" if res.get("_visibility") == "public" else (
            f"YouTube Shorts | Scheduled ({publish_at})" if publish_at
            else "YouTube Shorts | Uploaded (verify visibility in Studio)"
        )
        alert = (
            f"{status_hdr}\n\n"
            f"🎬 Title: {item['title']}\n"
            f"🔗 Link: https://youtube.com/shorts/{vid_id}\n\n"
        )
        if item.get("pinned_comment"):
            status_tag = "✅ Auto-posted on video" if res.get("_comment_posted") else "⚠️ Needs manual post (refresh OAuth with youtube.force-ssl scope)"
            alert += f"📌 Pinned Comment ({status_tag}):\n\"{item['pinned_comment']}\"\n\n"
        alert += "Published via 100% Free Cloud Automation (0% Laptop Load)! 💪\n"

        remaining_ready = [
            q for q in queue_items
            if q["id"] not in uploaded and find_video_file(q["filenames"]) is not None
        ]
        count_left = len(remaining_ready)
        alert += f"\n📊 Queue Status: {count_left} Short{'s' if count_left != 1 else ''} remaining on deck."
        if count_left <= 1:
            alert += "\n\n⚠️ BOSS ALERT: Queue running low! When you return from college at 7:00 PM, open your laptop to batch-generate the next 3–4 Shorts! 💻"

        if notify:
            send_telegram_alert(alert)
        return res
    print("All queued videos have been uploaded!")
    return None

def _draft_comment_reply(comment_text, video_title=""):
    """Generate concise, grounded non-spam community reply (no links/templates) for viewer engagement."""
    low = (comment_text or "").lower()
    if any(w in low for w in ("nothing happened", "nothimg happened", "didn't work", "didnt work", "not working")):
        return "Try full screen brightness and stare at the center dot for the full 10 seconds without blinking — then glance at a bright wall!"
    if "?" in comment_text or any(w in low for w in ("why", "how", "what", "really", "actually")):
        return "Good question! The quick reaction happens in just a couple seconds — what caught you off guard most in this clip?"
    if any(w in low for w in ("fake", "cap", "no way", "lie")):
        return "Totally fair to be skeptical! It looks wild on screen, which is why testing the real physics in slow motion is so surprising."
    if any(w in low for w in ("bro", "lol", "haha", "💀", "😂", "fire", "love", "cool", "best")):
        return "Appreciate you watching! Which everyday science myth or trap should StickBro test next?"
    return f"Thanks for chiming in on {video_title[:36].strip() or 'this episode'}! Which part surprised you most?"


def reply_to_recent_comments(max_replies=3, dry_run=False, expected_channel_id="UCEg6_uGfdPwTKVCsmWF23Sw"):
    """Safely reply once to unanswered, non-spam viewer comments across recent channel videos."""
    vh_path, vh = _load_video_history()
    seen_ids = set(vh.get("replied_comment_ids") or [])
    yt = get_authenticated_service()
    threads = _call_with_backoff(
        lambda: yt.commentThreads().list(
            allThreadsRelatedToChannelId=expected_channel_id,
            part="snippet,replies",
            order="time",
            maxResults=25,
        ).execute()
    )
    posted = []
    for th in threads.get("items") or []:
        if len(posted) >= max_replies:
            break
        top = (th.get("snippet") or {}).get("topLevelComment") or {}
        top_id = top.get("id")
        sn = top.get("snippet") or {}
        author_cid = (sn.get("authorChannelId") or {}).get("value")
        text = str(sn.get("textOriginal") or sn.get("textDisplay") or "").strip()
        if not top_id or top_id in seen_ids or author_cid == expected_channel_id:
            continue
        low = text.lower()
        if len(text.split()) < 2 or any(bad in low for bad in ("http://", "https://", "t.me/", "whatsapp", ".com/")):
            continue
        existing_replies = (th.get("replies") or {}).get("comments") or []
        if any(((r.get("snippet") or {}).get("authorChannelId") or {}).get("value") == expected_channel_id for r in existing_replies):
            seen_ids.add(top_id)
            continue
        reply_text = _draft_comment_reply(text)
        if dry_run:
            posted.append({"comment_id": top_id, "viewer_text": text[:80], "reply": reply_text, "dry_run": True})
            continue
        _call_with_backoff(
            lambda: yt.comments().insert(
                part="snippet",
                body={"snippet": {"parentId": top_id, "textOriginal": reply_text}},
            ).execute()
        )
        _record_quota_usage(50)
        seen_ids.add(top_id)
        posted.append({"comment_id": top_id, "viewer_text": text[:80], "reply": reply_text, "dry_run": False})

    if not dry_run and seen_ids:
        vh["replied_comment_ids"] = sorted(seen_ids)[-250:]
        vh_path.parent.mkdir(parents=True, exist_ok=True)
        vh_path.write_text(json.dumps(vh, indent=2), encoding="utf-8")
    return posted


def post_deferred_comments(max_posts=8, dry_run=False, expected_channel_id="UCEg6_uGfdPwTKVCsmWF23Sw"):
    """Post deferred engagement prompt comments once publishAt-scheduled Shorts become public ($0)."""
    vh_path, vh = _load_video_history()
    ledger = vh.get("uploads_ledger") or {}
    q_map = {q.get("id"): q for q in load_viral_queue() if q.get("id")}
    candidates = []
    for qid, entry in ledger.items():
        vid = entry.get("video_id")
        if entry.get("state") != "published" or not vid or entry.get("comment_posted") is True:
            continue
        comment_txt = str(entry.get("pending_comment") or (q_map.get(qid) or {}).get("pinned_comment") or "").strip()
        if comment_txt:
            candidates.append((qid, vid, entry, comment_txt))
    if not candidates:
        return []

    yt = get_authenticated_service()
    vids_str = ",".join(c[1] for c in candidates[:50])
    v_resp = _call_with_backoff(lambda: yt.videos().list(id=vids_str, part="snippet,status,statistics").execute())
    by_vid = {v.get("id"): v for v in (v_resp.get("items") or []) if v.get("id")}
    results = []
    dirty = False
    for qid, vid, entry, comment_txt in candidates:
        if len(results) >= max_posts:
            break
        v = by_vid.get(vid)
        if not v:
            continue
        if expected_channel_id and (v.get("snippet") or {}).get("channelId") != expected_channel_id:
            continue
        if (v.get("status") or {}).get("privacyStatus") != "public":
            continue
        cmt_cnt = int((v.get("statistics") or {}).get("commentCount", 0))
        if cmt_cnt > 0:
            th_resp = _call_with_backoff(lambda i=vid: yt.commentThreads().list(videoId=i, part="snippet", maxResults=20).execute())
            already_self = any(
                (((th.get("snippet") or {}).get("topLevelComment") or {}).get("snippet") or {}).get("authorChannelId", {}).get("value") == expected_channel_id
                for th in (th_resp.get("items") or [])
            )
            if already_self:
                if not dry_run:
                    entry["comment_posted"] = True
                    entry.pop("pending_comment", None)
                    dirty = True
                continue
        if dry_run:
            results.append({"queue_id": qid, "video_id": vid, "comment": comment_txt, "dry_run": True})
            continue
        c_res = _call_with_backoff(
            lambda i=vid, txt=comment_txt: yt.commentThreads().insert(
                part="snippet",
                body={"snippet": {"videoId": i, "topLevelComment": {"snippet": {"textOriginal": txt}}}},
            ).execute()
        )
        _record_quota_usage(50)
        entry["comment_posted"] = True
        entry.pop("pending_comment", None)
        dirty = True
        results.append({"queue_id": qid, "video_id": vid, "comment_id": c_res.get("id"), "comment": comment_txt, "dry_run": False})

    if dirty and not dry_run:
        vh_path.parent.mkdir(parents=True, exist_ok=True)
        vh_path.write_text(json.dumps(vh, indent=2), encoding="utf-8")
    return results


def refresh_auth_token():
    """Run local browser OAuth flow with upload, comment, read, and analytics scopes."""
    from google_auth_oauthlib.flow import InstalledAppFlow

    if not os.path.exists(CLIENT_SECRETS_FILE):
        raise FileNotFoundError(
            f"Missing {CLIENT_SECRETS_FILE}. Download OAuth Desktop JSON from Google Cloud Console first."
        )
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    token_json = creds.to_json()
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        f.write(token_json)
    granted = set(creds.scopes or json.loads(token_json).get("scopes") or [])
    missing = [s for s in SCOPES if s not in granted]
    if missing:
        print(f"\nWARN: Saved token.json is MISSING required scopes: {missing}")
        print("Re-run `--auth` and check EVERY YouTube & Analytics permission box on the Google consent screen.")
        return False
    print("\nSUCCESS: Saved token.json locally with all 4 scopes (upload, force-ssl, readonly, yt-analytics.readonly).")
    print("Copy token.json contents manually into GitHub Repo Secret -> YOUTUBE_TOKEN_JSON (never print tokens to logs).")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stick Nation YouTube Shorts publisher & auth utility.", allow_abbrev=False)
    parser.add_argument("--status", action="store_true", help="Print queue and uploaded counts")
    parser.add_argument("--auth", "--setup-auth", action="store_true", dest="auth", help="Run local OAuth consent for all 4 scopes")
    parser.add_argument("--reply-comments", action="store_true", help="Reply once to recent unanswered viewer comments")
    parser.add_argument("--dry-run", action="store_true", help="Validate queue/QC without uploading")
    parser.add_argument("--publish-now", action="store_true", help="Publish immediately instead of next US peak schedule")
    parser.add_argument("--no-notify", action="store_true", help="Suppress Telegram upload notifications")
    parser.add_argument("--slot", type=int, choices=[1, 2], default=1, help="US schedule slot (1=01:00Z, 2=18:00Z)")
    args = parser.parse_args()
    if args.status:
        print_queue_status()
    elif args.auth:
        if not refresh_auth_token():
            sys.exit(2)
    elif args.reply_comments:
        deferred = post_deferred_comments(dry_run=args.dry_run)
        replies = reply_to_recent_comments(dry_run=args.dry_run)
        print(json.dumps({"deferred_comments": deferred, "replies": replies}, indent=2))
    elif args.dry_run:
        upload_next_in_queue(dry_run=True, notify=False, publish_now=args.publish_now, slot=args.slot)
    else:
        upload_next_in_queue(notify=not args.no_notify, publish_now=args.publish_now, slot=args.slot)
