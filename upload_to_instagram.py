"""Standalone Graph API v21.0 Instagram Reels uploader for @stick_man_nation."""

from __future__ import annotations

from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from upload_to_youtube import _draft_comment_reply, _verify_queue_item_ready, load_viral_queue, send_telegram_alert

ROOT = pathlib.Path(__file__).resolve().parent
IG_HISTORY_FILE = ROOT / "ig_uploaded_history.json"
RAW_BASE = "https://raw.githubusercontent.com/Charansingaraju1/stickman-automation/main/videos"


def _load_env_fallback() -> tuple[str, str]:
    tok = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    ig_id = os.environ.get("IG_ACCOUNT_ID", "17841451949000745").strip() or "17841451949000745"
    env_p = ROOT / ".env"
    if not tok and env_p.exists():
        for line in env_p.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s.startswith("IG_ACCESS_TOKEN="):
                tok = s.split("=", 1)[1].strip()
            elif s.startswith("IG_ACCOUNT_ID="):
                ig_id = s.split("=", 1)[1].strip() or ig_id
    return tok, ig_id


def _graph_req(path: str, token: str, params: dict | None = None, post: bool = False) -> dict:
    q = dict(params or {})
    q["access_token"] = token
    encoded = urllib.parse.urlencode(q)
    url = f"https://graph.facebook.com/v21.0/{path}" + ("" if post else f"?{encoded}")
    req = urllib.request.Request(url, data=(encoded.encode("utf-8") if post else None))
    for attempt in range(1 if post else 3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if post or exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            time.sleep(1.5 * (2 ** attempt))
        except Exception:
            if post or attempt == 2:
                raise
            time.sleep(1.5 * (2 ** attempt))
    return {}


def build_ig_caption(item: dict) -> str:
    clean_title = re.sub(r"\s*#shorts\b", "", str(item.get("title", "")), flags=re.IGNORECASE).strip()
    clean_desc = re.sub(r"\s*(?:#shorts\b|Source:\s*https?://\S+|https?://\S+)", "", str(item.get("description", "")), flags=re.IGNORECASE).strip()
    clean_desc = re.sub(r"\s{2,}", " ", clean_desc).strip()
    cta = "Follow @stick_man_nation for daily 18s science breakdowns."
    return f"{clean_title}\n\n{clean_desc}\n\n{cta}\n\n#reels #stickman #sciencefacts #weirdscience #physics"[:2150]


EXPECTED_IG_USERNAME = "stick_man_nation"
VIDEO_HISTORY_FILE = ROOT / "memory" / "VIDEO_HISTORY.json"


def _file_sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_ig_history() -> tuple[dict, dict]:
    if VIDEO_HISTORY_FILE.exists():
        try:
            vh = json.loads(VIDEO_HISTORY_FILE.read_text(encoding="utf-8"))
            return vh, vh.setdefault("ig_uploads_ledger", {})
        except (ValueError, OSError, AttributeError) as error:
            raise RuntimeError("Instagram history unreadable. Reconcile before retrying.") from error
    vh = {"channel": "@StickNationDaily", "channel_id": "UCEg6_uGfdPwTKVCsmWF23Sw"}
    return vh, vh.setdefault("ig_uploads_ledger", {})


def _update_ig_ledger(queue_id: str, state: str, file_sha: str, title: str, media_id: str | None = None, permalink: str | None = None) -> None:
    vh, ledger = _load_ig_history()
    ledger[queue_id] = {
        "state": state,
        "file_sha256": file_sha,
        "title": title,
        "media_id": media_id,
        "permalink": permalink,
        "updated_utc": datetime.now(timezone.utc).isoformat(),
    }
    VIDEO_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    VIDEO_HISTORY_FILE.write_text(json.dumps(vh, indent=2), encoding="utf-8")


def _find_live_ig_match(ig_id: str, token: str, clean_title: str) -> dict | None:
    resp = _graph_req(f"{ig_id}/media", token, {"fields": "id,caption,permalink", "limit": 25})
    target = clean_title.strip().lower()
    for row in resp.get("data") or []:
        first_line = ((row.get("caption") or "").splitlines() or [""])[0].strip().lower()
        if first_line == target and row.get("id"):
            return row
    return None


def upload_next_reel(dry_run: bool = False) -> dict | None:
    token, ig_id = _load_env_fallback()
    if not token:
        print("IG_SKIP: IG_ACCESS_TOKEN not configured; skipping Instagram Reels publish cleanly.")
        return None

    acct = _graph_req(ig_id, token, {"fields": "id,username"})
    acct_id = str(acct.get("id") or "")
    acct_user = str(acct.get("username") or "").lower()
    if acct_id != str(ig_id) or acct_user != EXPECTED_IG_USERNAME:
        raise RuntimeError(f"Instagram destination mismatch: got @{acct_user} ({acct_id}), expected @{EXPECTED_IG_USERNAME} ({ig_id})")

    posted = json.loads(IG_HISTORY_FILE.read_text(encoding="utf-8")) if IG_HISTORY_FILE.exists() else []
    posted_set = set(posted)
    _, ledger = _load_ig_history()
    published_hashes = {e.get("file_sha256"): e.get("media_id") for e in ledger.values() if e.get("state") == "published" and e.get("media_id") and e.get("file_sha256")}

    for item in load_viral_queue():
        if item["id"] in posted_set:
            continue
        prev = ledger.get(item["id"]) or {}
        if prev.get("state") == "published" and prev.get("media_id"):
            posted.append(item["id"])
            if not dry_run:
                IG_HISTORY_FILE.write_text(json.dumps(posted, indent=2), encoding="utf-8")
            print(f"[IG_SKIP_DUP] {item['id']} already published in ledger as {prev['media_id']}.")
            continue
        fname = (item.get("filenames") or [None])[0]
        local_mp4 = ROOT / "videos" / fname if fname else None
        if not fname or not local_mp4 or not local_mp4.exists():
            print(f"[IG_SKIP_ELIGIBLE] Missing video file for '{item['id']}', checking next eligible.")
            continue

        file_sha = _file_sha256(local_mp4)
        if file_sha in published_hashes:
            print(f"[IG_SKIP_HASH_DUP] Skipping '{item['id']}': file hash {file_sha[:12]} already published as {published_hashes[file_sha]}.")
            continue

        try:
            _, _, skip_reason = _verify_queue_item_ready(item, posted)
            if skip_reason:
                raise RuntimeError(skip_reason)
        except Exception as exc:
            print(f"[IG_SKIP_REVIEW] Skipping '{item['id']}' (fallback to next eligible): {exc}")
            continue

        revision = os.getenv("GITHUB_SHA", "")
        raw_base = RAW_BASE.replace("/main/", f"/{revision}/") if re.fullmatch("[a-f0-9]{40}", revision) else RAW_BASE
        video_url = f"{raw_base}/{urllib.parse.quote(fname)}"
        caption = build_ig_caption(item)
        head_req = urllib.request.Request(video_url, method="HEAD", headers={"User-Agent": "StickNation-IG/1.0"})
        try:
            with urllib.request.urlopen(head_req, timeout=15) as r:
                if r.status != 200:
                    raise RuntimeError(f"Public GitHub MP4 not ready ({r.status}): {video_url}")
        except Exception as exc:
            print(f"[IG_SKIP_CDN] Skipping '{item['id']}' (not live on public CDN yet): {exc}")
            continue

        if dry_run:
            print(f"[IG DRY RUN] Account @{acct.get('username')} ready -> {item['id']} ({video_url})")
            return {"dry_run": True, "id": item["id"], "username": acct.get("username")}

        clean_title = re.sub(r"\s*#shorts\b", "", str(item.get("title", "")), flags=re.IGNORECASE).strip()
        live_hit = _find_live_ig_match(ig_id, token, clean_title)
        if live_hit:
            mid = str(live_hit["id"])
            _update_ig_ledger(item["id"], "published", file_sha, item["title"], mid, live_hit.get("permalink"))
            posted.append(item["id"])
            IG_HISTORY_FILE.write_text(json.dumps(posted, indent=2), encoding="utf-8")
            print(f"IG_ALREADY_LIVE: Confirmed '{item['id']}' already on @{EXPECTED_IG_USERNAME} as {mid}; preventing duplicate.")
            return {"id": mid, "permalink": live_hit.get("permalink"), "already_published": True}
        if prev.get("state") == "ambiguous" or any(
            e.get("state") == "ambiguous" and e.get("file_sha256") == file_sha for e in ledger.values()
        ):
            raise RuntimeError(f"Ambiguous prior IG publish state for '{item['id']}'; verify @{EXPECTED_IG_USERNAME} before retrying.")

        _update_ig_ledger(item["id"], "ambiguous", file_sha, item["title"])
        container = _graph_req(
            f"{ig_id}/media",
            token,
            {"media_type": "REELS", "video_url": video_url, "caption": caption, "share_to_feed": "true"},
            post=True,
        )
        cid = container["id"]
        for _ in range(24):
            st = _graph_req(cid, token, {"fields": "status_code"})
            code = st.get("status_code")
            if code == "FINISHED":
                break
            if code == "ERROR":
                raise RuntimeError(f"IG media processing failed: {st}")
            time.sleep(5)
        else:
            raise TimeoutError(f"IG media container timed out: {cid}")

        pub = _graph_req(f"{ig_id}/media_publish", token, {"creation_id": cid}, post=True)
        if not pub.get("id"):
            raise RuntimeError("Instagram returned no media ID. Reconcile before retrying.")
        _update_ig_ledger(item["id"], "published", file_sha, item["title"], pub["id"])
        if item.get("pinned_comment") and pub.get("id"):
            try:
                _graph_req(f"{pub['id']}/comments", token, {"message": item["pinned_comment"]}, post=True)
            except Exception as cmt_err:
                print(f"IG_COMMENT_WARN: {type(cmt_err).__name__}")
        posted.append(item["id"])
        IG_HISTORY_FILE.write_text(json.dumps(posted, indent=2), encoding="utf-8")
        permalink = None
        try:
            media = _graph_req(pub["id"], token, {"fields": "permalink"})
            permalink = media.get("permalink")
            if permalink:
                _update_ig_ledger(item["id"], "published", file_sha, item["title"], pub["id"], permalink)
        except Exception as err:
            print(f"IG_PERMALINK_WARN: {type(err).__name__}")
        send_telegram_alert(
            f"Instagram Reels | Published\n{item['title']}\n"
            + (permalink or f"Permalink unavailable. Media ID: {pub.get('id')}")
        )
        print(f"IG_PUBLISHED: {item['id']} -> {pub.get('id')}")
        return pub

    print("IG_QUEUE_EMPTY: All stocked videos already published to Instagram.")
    return None


def sync_instagram_insights(write_file: bool = True) -> dict:
    """Fetch @stick_man_nation profile & Reel engagement stats into memory/IG_ANALYTICS.json ($0)."""
    token, ig_id = _load_env_fallback()
    if not token:
        return {"ok": False, "error": "MISSING_IG_ACCESS_TOKEN"}

    acct = _graph_req(ig_id, token, {"fields": "id,username,followers_count,media_count"})
    media_resp = _graph_req(
        f"{ig_id}/media",
        token,
        {"fields": "id,caption,media_product_type,like_count,comments_count,timestamp,permalink", "limit": 25},
    )
    reels = []
    for m in media_resp.get("data") or []:
        mid = m.get("id")
        metrics: dict[str, int] = {}
        if mid:
            try:
                ins = _graph_req(f"{mid}/insights", token, {"metric": "views,reach,saved,shares"})
                for row in ins.get("data") or []:
                    vals = row.get("values") or []
                    if vals and row.get("name"):
                        metrics[row["name"]] = int(vals[0].get("value") or 0)
            except Exception:
                pass
        reels.append({
            "id": mid,
            "media_product_type": m.get("media_product_type"),
            "timestamp": m.get("timestamp"),
            "permalink": m.get("permalink"),
            "likes": int(m.get("like_count") or 0),
            "comments": int(m.get("comments_count") or 0),
            "title_line": (m.get("caption") or "").splitlines()[0][:70],
            **metrics,
        })

    out = {
        "ok": True,
        "username": acct.get("username", "stick_man_nation"),
        "followers": int(acct.get("followers_count") or 0),
        "media_count": int(acct.get("media_count") or len(reels)),
        "total_likes": sum(r["likes"] for r in reels),
        "total_comments": sum(r["comments"] for r in reels),
        "reels": reels,
    }
    if write_file:
        mem_p = ROOT / "memory" / "IG_ANALYTICS.json"
        mem_p.parent.mkdir(parents=True, exist_ok=True)
        mem_p.write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def reply_to_ig_comments(max_replies: int = 3, dry_run: bool = False) -> list[dict]:
    """Reply once to unanswered non-spam viewer comments across recent @stick_man_nation Reels ($0)."""
    token, ig_id = _load_env_fallback()
    if not token:
        return []
    vh, _ = _load_ig_history()
    seen_ids = set(vh.get("replied_ig_comment_ids") or [])
    media_resp = _graph_req(f"{ig_id}/media", token, {"fields": "id,caption,comments_count", "limit": 10})
    posted = []
    for m in media_resp.get("data") or []:
        if len(posted) >= max_replies or int(m.get("comments_count") or 0) <= 0:
            continue
        title_line = ((m.get("caption") or "").splitlines() or [""])[0][:40]
        cmts = _graph_req(f"{m['id']}/comments", token, {"fields": "id,text,username,replies{username}"})
        for c in cmts.get("data") or []:
            if len(posted) >= max_replies:
                break
            cid = str(c.get("id") or "")
            user = str(c.get("username") or "").lower()
            text = str(c.get("text") or "").strip()
            if not cid or cid in seen_ids or user == EXPECTED_IG_USERNAME:
                continue
            low = text.lower()
            if len(text.split()) < 2 or any(bad in low for bad in ("http://", "https://", "t.me/", ".com/")):
                continue
            existing_replies = ((c.get("replies") or {}).get("data") or [])
            if any(str(r.get("username") or "").lower() == EXPECTED_IG_USERNAME for r in existing_replies):
                seen_ids.add(cid)
                continue
            reply_txt = _draft_comment_reply(text, title_line)
            if not dry_run:
                _graph_req(f"{cid}/replies", token, {"message": reply_txt}, post=True)
            seen_ids.add(cid)
            posted.append({"comment_id": cid, "username": user, "viewer_text": text[:80], "reply": reply_txt, "dry_run": dry_run})
    if not dry_run and seen_ids:
        vh["replied_ig_comment_ids"] = sorted(seen_ids)[-250:]
        VIDEO_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        VIDEO_HISTORY_FILE.write_text(json.dumps(vh, indent=2), encoding="utf-8")
    return posted


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stick Nation Instagram Reels publisher.", allow_abbrev=False)
    parser.add_argument("--status", action="store_true", help="List IG queue readiness")
    parser.add_argument("--sync-insights", action="store_true", help="Fetch profile and Reel metrics")
    parser.add_argument("--reply-comments", action="store_true", help="Reply once to unanswered IG viewer comments")
    parser.add_argument("--dry-run", action="store_true", help="Preview without publishing or writing history")
    args = parser.parse_args()
    if args.status:
        posted = set(json.loads(IG_HISTORY_FILE.read_text(encoding="utf-8"))) if IG_HISTORY_FILE.exists() else set()
        for q in load_viral_queue():
            f = (q.get("filenames") or [""])[0]
            if (ROOT / "videos" / f).exists():
                print(("IG_POSTED " if q["id"] in posted else "IG_READY  "), q["id"], "|", q["title"])
    elif args.sync_insights:
        print(json.dumps(sync_instagram_insights(write_file=not args.dry_run), indent=2))
    elif args.reply_comments:
        print(json.dumps(reply_to_ig_comments(dry_run=args.dry_run), indent=2))
    else:
        upload_next_reel(dry_run=args.dry_run)
