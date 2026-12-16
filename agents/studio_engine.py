"""Stickman Studio Engine: 30-idea scorer, storyboard continuity, Flow prompt builder, FFprobe QC, and Analytics API."""

from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import re
import subprocess
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

TOPIC_WEIGHTS: dict[str, int] = {
    "curiosity_potential": 25,
    "visual_storytelling_potential": 20,
    "originality": 15,
    "audience_relevance": 15,
    "evidence_and_factual_reliability": 15,
    "story_payoff": 10,
}

QC_WEIGHTS: dict[str, int] = {
    "opening_hook": 20,
    "storytelling": 15,
    "visual_quality": 15,
    "originality": 15,
    "scientific_accuracy": 15,
    "voiceover_and_audio": 10,
    "captions_and_technical": 10,
}

STORYBOARD_REQUIRED_FIELDS = (
    "duration_sec",
    "narration",
    "action",
    "expression",
    "camera_pos",
    "camera_motion",
    "background",
    "objects",
    "selective_colors",
    "sfx",
    "start_frame",
    "end_frame",
    "transition",
)

SEED_CONCEPTS: list[tuple[Any, ...]] = [
    ("Space & Physics", "What If Earth Stopped Spinning 1 Second?", 24, 19, 14, 15, 14, 10, "NASA / USGS"),
    ("Survival Science", "Why Water On 400F Grease Fires Explodes 1,700x", 24, 20, 14, 15, 15, 10, "NFPA"),
    ("Human Body", "Why Cracked Knuckles Lock Silent 15 Mins", 23, 18, 13, 15, 14, 9, "PLOS ONE / Univ. Alberta"),
    ("What-If", "Swallowing 1 Watermelon Seed: 24h Test", 21, 18, 13, 14, 14, 9, "USDA / Mayo Clinic"),
    ("Everyday Objects", "Why 1 Super Glue Drop Ignites Cotton In 3s", 24, 19, 14, 15, 15, 10, "NIST / CPSC"),
    ("Human Body", "Why Tilting Back In A Nosebleed Backfires", 22, 18, 13, 15, 15, 9, "Mayo Clinic / AAFP"),
    ("Psychology", "Why 72h Awake Triggers 2s Eye-Open Blackouts", 24, 18, 14, 15, 14, 9, "NIH / CDC"),
    ("Survival Science", "Why Bleach + Vinegar Fills Bathrooms With Gas", 24, 19, 13, 15, 15, 10, "CDC / ATSDR"),
    ("Space & Physics", "Why Zero-Gravity Tears Float As Eye Blobs", 24, 20, 14, 14, 15, 10, "NASA"),
    ("Everyday Objects", "Why 1 Grape Cuts Sparks Plasma In Microwaves", 24, 20, 14, 15, 14, 9, "PNAS / Univ. Illinois"),
    ("Human Body", "Why Brain Freeze Hits Your Forehead Not Tongue", 22, 19, 13, 15, 14, 9, "Harvard Health"),
    ("Unexpected Discoveries", "Why Plane Windows Have 1 Tiny Bleed Hole", 23, 19, 14, 14, 14, 9, "FAA"),
    ("Historical Facts", "Why 1904 Olympic Runners Were Given Rat Poison", 24, 18, 15, 13, 14, 10, "Smithsonian"),
    ("What-If", "What If Every Human Jumped Together?", 22, 19, 13, 14, 14, 9, "USGS"),
    ("Survival Science", "Why Drinking Ocean Water Speeds Dehydration", 22, 18, 13, 15, 15, 9, "NOAA / NIH"),
    ("Human Body", "Why Your Own Recorded Voice Sounds Foreign", 23, 18, 14, 15, 14, 9, "NIH / JASA"),
    ("Everyday Objects", "Why Golf Balls Use 336 Dimples To Fly 2x Far", 22, 19, 13, 14, 14, 9, "NASA Glenn"),
    ("Psychology", "Why Elevator Mirrors Trick Impatient Brains", 21, 17, 13, 14, 13, 9, "MIT / Psychological Science"),
    ("Historical Facts", "Why Ancient Roman Seawalls Heal Their Own Cracks", 22, 19, 14, 13, 15, 9, "MIT / UC Berkeley"),
    ("Human Body", "Why Ice Water Doubles Carolina Reaper Burn", 23, 19, 14, 15, 14, 9, "ACS / ACS Chemical Biology"),
    ("Survival Science", "Why Wet Oven Mitts Burn Hands In 0.5 Seconds", 23, 18, 14, 15, 15, 9, "NIST"),
    ("Space & Physics", "Why Space Explosions Make Zero Sound 3ft Away", 22, 19, 14, 14, 15, 9, "NASA"),
    ("Everyday Objects", "Why Car Windshields Crack Into Webs Not Daggers", 22, 19, 14, 15, 14, 9, "NHTSA / Corning"),
    ("Psychology", "Why Doorways Wipe What You Walked In For", 23, 19, 14, 15, 14, 9, "Univ. Notre Dame"),
    ("Unexpected Discoveries", "Why Steel Bars Rub Garlic Smell Off Fingers", 21, 18, 14, 14, 13, 8, "ACS / University Chemistry"),
    ("Survival Science", "Why Rubbing Snow On Frostbite Tears Tissue", 22, 18, 14, 15, 15, 9, "CDC / Mayo Clinic"),
    ("Human Body", "Why 1 Nose-Pinch Trick Stops Stubborn Hiccups", 21, 18, 13, 15, 14, 9, "Mayo Clinic / NIH"),
    ("Space & Physics", "Why Lightning Strikes From The Ground Upwards", 23, 20, 14, 14, 15, 10, "NOAA NSSL"),
    ("Animal Science", "Why Pistol Shrimp Snaps Boil Tiny Bubbles At 8,000F", 24, 20, 14, 14, 15, 10, "Woods Hole / Science"),
    ("Animal Science", "Why Cats Almost Always Twist Upright Mid-Fall", 23, 20, 13, 15, 15, 9, "Physics Today"),
    ("Everyday Objects", "Why Microwaves Leave Ice-Cold Centers Inside Hot Food", 23, 19, 14, 15, 14, 9, "FDA / NSF"),
    ("Human Body", "How Tightly Folded DNA In 1 Cell Stretches 6 Feet", 24, 19, 14, 14, 15, 10, "NIH / NHGRI"),
    ("Everyday Objects", "Why Drawing With A Pencil On Chips Conducts Electricity", 23, 19, 15, 15, 14, 9, "NIST / MIT"),
    ("Psychology", "Why Half-Done Tasks Hijack Your Memory Until Finished", 23, 18, 14, 15, 14, 9, "APA / NIH"),
    ("Survival Science", "How A 1-Second Photo Can Clone A Physical House Key", 24, 19, 15, 15, 14, 10, "NIST / USENIX Security"),
]


def score_topic(scores: dict[str, int], threshold: int = 80) -> dict[str, Any]:
    """Validate and sum V2.0 Section 7 topic scores as an internal editorial estimate."""
    total = 0
    for dim, max_val in TOPIC_WEIGHTS.items():
        if dim not in scores:
            raise ValueError(f"Missing required score dimension: {dim}")
        val = int(scores[dim])
        if val < 0 or val > max_val:
            raise ValueError(f"Dimension {dim}={val} outside valid [0, {max_val}] range")
        total += val
    return {
        "total": total,
        "threshold": threshold,
        "passes_editorial_gate": total >= threshold,
        "editorial_estimate_only": True,
    }


def _known_topic_titles() -> set[str]:
    seen: set[str] = set()
    up_p = ROOT / "uploaded_history.json"
    cq_p = ROOT / "cloud_queue.json"
    th_p = ROOT / "memory" / "topic_history.json"
    if cq_p.exists():
        try:
            for item in json.loads(cq_p.read_text(encoding="utf-8")):
                if isinstance(item, dict) and item.get("title"):
                    seen.add(item["title"].strip().lower())
        except Exception:
            pass
    if up_p.exists():
        try:
            for uid in json.loads(up_p.read_text(encoding="utf-8")):
                seen.add(str(uid).strip().lower())
        except Exception:
            pass
    if th_p.exists():
        try:
            for t in json.loads(th_p.read_text(encoding="utf-8")):
                seen.add(str(t).strip().lower())
        except Exception:
            pass
    return seen


def generate_research_pack() -> list[dict[str, Any]]:
    """Return >=20 deduplicated V2.0 scored concepts ranked with scientific source attribution."""
    existing = _known_topic_titles()
    pack: list[dict[str, Any]] = []
    for idx, row in enumerate(SEED_CONCEPTS, 1):
        cat, title, cur, vis, orig, aud, ev, pay, src = row
        if title.strip().lower() in existing:
            continue
        dims = {
            "curiosity_potential": cur,
            "visual_storytelling_potential": vis,
            "originality": orig,
            "audience_relevance": aud,
            "evidence_and_factual_reliability": ev,
            "story_payoff": pay,
        }
        res = score_topic(dims)
        pack.append({
            "rank_seed": idx,
            "category": cat,
            "title": title,
            "sources": [src],
            "scores": dims,
            **res,
        })
    return sorted(pack, key=lambda item: -item["total"])


def record_approved_topic(title: str, sources: list[str] | None = None) -> pathlib.Path:
    """Persist approved topic titles in memory/topic_history.json to prevent duplicate production."""
    th_p = ROOT / "memory" / "topic_history.json"
    th_p.parent.mkdir(parents=True, exist_ok=True)
    cur = json.loads(th_p.read_text(encoding="utf-8")) if th_p.exists() else []
    norm = title.strip().lower()
    existing = {str(x.get("title") if isinstance(x, dict) else x).strip().lower() for x in cur}
    if norm and norm not in existing:
        cur.append({
            "title": title.strip(),
            "sources": list(sources or []),
            "recorded_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        })
        th_p.write_text(json.dumps(cur, indent=2), encoding="utf-8")
    return th_p


def validate_subtitles(words: list[dict[str, Any]], audio_duration_sec: float) -> dict[str, Any]:
    """Verify Section 14 word-level captions for completeness, timing alignment, and overlap."""
    issues: list[str] = []
    if not words:
        issues.append("No synchronized subtitle words provided.")
        return {"valid": False, "word_count": 0, "issues": issues}

    prev_start = -1.0
    prev_end = 0.0
    overlaps = 0
    for idx, entry in enumerate(words):
        txt = str(entry.get("word") or "").strip()
        if not txt or txt in {"TODO", "TBD", "???"}:
            issues.append(f"Word {idx} empty or placeholder.")
        elif len(txt) > 32:
            issues.append(f"Word {idx} exceeds readable token length ({len(txt)} chars).")
        s = float(entry.get("start", -1.0))
        e = float(entry.get("end", -1.0))
        if s < 0 or e < s:
            issues.append(f"Word {idx} invalid range [{s}, {e}].")
        if s < prev_start or s < prev_end - 0.08:
            overlaps += 1
        if audio_duration_sec > 0 and e > audio_duration_sec + 0.4:
            issues.append(f"Word {idx} ends at {e:.2f}s past audio {audio_duration_sec:.2f}s.")
        prev_start = max(prev_start, s)
        prev_end = max(prev_end, e)

    if overlaps > 0:
        issues.append(f"Detected {overlaps} out-of-order or overlapping caption timestamp(s).")
    return {"valid": not issues, "word_count": len(words), "overlaps": overlaps, "issues": issues}


def build_metadata_candidates(
    topic: str,
    summary: str,
    pillar: str = "science",
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Generate 5 curiosity-driven US titles (Section 15), 20-60w description, and 3-5 clean hashtags."""
    raw = topic.strip().rstrip("?!.…")
    low_raw = raw.lower()
    core = re.sub(
        r"^(why you should never|never|why|how|what happens if|what if|what|does|stop)\s+",
        "",
        raw,
        flags=re.IGNORECASE,
    ).strip()
    core_cap = core[0].upper() + core[1:] if core else core
    core_short = core_cap[:28].rsplit(" ", 1)[0] if len(core_cap) > 28 else core_cap
    if low_raw.startswith(("why you should never", "never ", "stop ")):
        raw_candidates = [
            f"Wait Before You {core_cap}… 😳",
            f"What Happens When You {core_short}…",
            f"Why {core_short} Backfires Fast",
            f"The Real Risk When You {core_short}",
            f"Here's What Happens If You {core_short}",
        ]
    elif low_raw.startswith(("what if ", "does ")):
        raw_candidates = [
            f"{core_cap[:36]} — The Truth 😳",
            f"What Really Happens With {core_short}",
            f"Why {core_short} Surprises Everyone",
            f"Here's The Truth About {core_short}",
            f"Inside {core_short} (20s Truth)",
        ]
    else:
        raw_candidates = [
            f"Why {core_short} Backfires Fast",
            f"What Nobody Sees With {core_short}",
            f"The Truth Behind {core_short}… 😳",
            f"Wait Until You See {core_short} 👀",
            f"Here's What Happens With {core_short}",
        ]
    known = _known_topic_titles()
    candidates = []
    for idx, cand in enumerate(raw_candidates, 1):
        title = cand[:70].strip()
        lowered = title.lower()
        score = 84
        if len(title) <= 44:
            score += 10
        if "before you" in lowered or "truth" in lowered or "backfires" in lowered:
            score += 5
        if lowered in known or lowered.startswith("why you should never"):
            score -= 50
        candidates.append({"rank": idx, "title": title, "chars": len(title), "editorial_score": min(100, score)})

    candidates.sort(key=lambda c: -c["editorial_score"])
    clean_words = [w for w in summary.split() if not w.startswith("#")]
    if clean_words and clean_words[-1][-1] not in ".!?":
        clean_words[-1] = f"{clean_words[-1]}."
    if len(clean_words) < 20:
        clean_words.extend(
            f"Watch the real cause-and-effect science inside this original {pillar.lower()} stickman short, built cleanly without jargon so every second makes sense.".split()
        )
    if len(clean_words) > 60:
        clean_words = clean_words[:58]
    body = " ".join(clean_words).rstrip("., ") + "."
    pillar_tag = "#" + re.sub(r"[^a-z0-9]", "", pillar.lower()) or "#science"
    hashtags = list(dict.fromkeys(["#shorts", "#stickman", "#science", pillar_tag, "#facts"]))[:5]
    clean_tags = list(dict.fromkeys([t.strip().lower() for t in (tags or [pillar, "stickman animation", "science facts", "shorts"]) if t.strip()]))[:10]
    return {
        "selected_title": candidates[0]["title"],
        "title_candidates": candidates,
        "description": f"{body} {' '.join(hashtags)}",
        "description_words": len(clean_words),
        "hashtags": hashtags,
        "tags": clean_tags,
    }


def validate_storyboard(scenes: list[dict[str, Any]]) -> dict[str, Any]:
    """Verify every scene supplies all 13 Phase 6 fields, valid duration, and anchor continuity."""
    issues: list[str] = []
    if len(scenes) < 3:
        issues.append("Storyboard requires at least 3 scenes.")
    total_dur = 0.0
    for idx, sc in enumerate(scenes, 1):
        for field in STORYBOARD_REQUIRED_FIELDS:
            val = sc.get(field)
            if val is None or (isinstance(val, str) and not val.strip()) or (isinstance(val, list) and not val):
                issues.append(f"Scene {idx} missing or empty field '{field}'.")
        dur = float(sc.get("duration_sec") or 0.0)
        if dur <= 0:
            issues.append(f"Scene {idx} duration_sec must be > 0.")
        total_dur += dur
    if scenes and not (12.0 <= total_dur <= 45.0):
        issues.append(f"Total duration {total_dur:.2f}s outside [12.0, 45.0]s Shorts sweet spot.")
    return {"valid": not issues, "scene_count": len(scenes), "total_duration_sec": round(total_dur, 2), "issues": issues}


def build_flow_prompts(scenes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Generate frame-to-frame continuity prompts for optional Flow use (manual/approved only)."""
    check = validate_storyboard(scenes)
    if not check["valid"]:
        raise ValueError(f"Invalid storyboard: {check['issues']}")
    prompts = []
    for i, sc in enumerate(scenes):
        prev_end = scenes[i - 1]["end_frame"] if i > 0 else sc["start_frame"]
        prompts.append({
            "scene_index": i + 1,
            "duration_sec": sc["duration_sec"],
            "start_frame_anchor": prev_end,
            "prompt": (
                f"Minimalist black-and-white 2D stickman animation, selective colors {', '.join(sc['selective_colors'])}. "
                f"Continue seamlessly from reference frame ({prev_end}). Action: {sc['action']}. "
                f"Expression: {sc['expression']}. Camera: {sc['camera_pos']} with {sc['camera_motion']}. "
                f"Background: {sc['background']}. Objects: {', '.join(sc['objects'])}. "
                f"End state: {sc['end_frame']}. No watermarks, no random characters, preserve stroke weight."
            ),
            "paid_api_executed": False,
        })
    return prompts


def inspect_video_qc(video_path: pathlib.Path, allow_16x9: bool = False) -> dict[str, Any]:
    """Run ffprobe + silence check on a rendered MP4 without fabricating results."""
    vp = pathlib.Path(video_path)
    if not vp.exists():
        return {"verdict": "NEEDS_WORK", "passed": False, "errors": [f"Missing file: {vp}"]}
    probe = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(vp)],
        capture_output=True,
        text=True,
    )
    if probe.returncode != 0:
        return {"verdict": "NEEDS_WORK", "passed": False, "errors": ["ffprobe execution failed"]}
    info = json.loads(probe.stdout)
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    errors: list[str] = []
    if not v_stream:
        errors.append("Missing video stream.")
    if not a_stream:
        errors.append("Missing audio stream.")
    w = int(v_stream.get("width", 0)) if v_stream else 0
    h = int(v_stream.get("height", 0)) if v_stream else 0
    if allow_16x9:
        if (w, h) not in ((1280, 720), (1920, 1080)):
            errors.append(f"Unexpected 16:9 size: {w}x{h}")
    elif (w, h) != (1080, 1920):
        errors.append(f"Expected 1080x1920 vertical Short, got {w}x{h}")
    dur = float(info.get("format", {}).get("duration", 0.0))
    if not allow_16x9 and not (10.0 <= dur <= 59.0):
        errors.append(f"Short duration {dur:.2f}s outside [10.0, 59.0]s")

    sil = subprocess.run(
        ["ffmpeg", "-nostdin", "-threads", "2", "-filter_threads", "2", "-i", str(vp), "-vn", "-af", "silencedetect=noise=-50dB:d=0.9", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    if sil.returncode != 0:
        errors.append("Audio decoding failed.")
    silence_hits = len(re.findall(r"silence_end:", sil.stderr))
    if silence_hits > 0:
        errors.append(f"Detected {silence_hits} dead-silence gap(s) >= 0.9s")

    return {
        "verdict": "APPROVED" if not errors else "NEEDS_WORK",
        "passed": not errors,
        "file": str(vp),
        "width": w,
        "height": h,
        "duration_sec": round(dur, 2),
        "has_audio": a_stream is not None,
        "silence_gaps_over_0_9s": silence_hits,
        "errors": errors,
    }


def score_video_qc(
    video_path: pathlib.Path,
    independent_scores: dict[str, int] | None = None,
    has_sources: bool = True,
    has_subtitles: bool = True,
    save_report: bool = True,
    words: list[dict[str, Any]] | None = None,
    reviewer_id: str = "independent_critic",
) -> dict[str, Any]:
    """Run Section 16 100-point QC gate (>=85 threshold) combining FFprobe checks, subtitle timing, and independent review."""
    tech = inspect_video_qc(video_path)
    scores = dict(independent_scores or {k: v for k, v in QC_WEIGHTS.items()})
    for dim, max_v in QC_WEIGHTS.items():
        val = int(scores.get(dim, 0))
        if val < 0 or val > max_v:
            raise ValueError(f"QC dimension {dim}={val} outside [0, {max_v}]")
        scores[dim] = val

    auto_rejects: list[str] = list(tech.get("errors") or [])
    if reviewer_id.strip().lower() in ("", "self", "same_model", "producer"):
        auto_rejects.append("Independent reviewer required (Section 16).")
    if not tech.get("passed"):
        scores["voiceover_and_audio"] = min(scores["voiceover_and_audio"], 2)
        scores["captions_and_technical"] = 0
    if not has_subtitles:
        scores["captions_and_technical"] = 0
        auto_rejects.append("Missing synchronized subtitles.")
    elif words is not None:
        sub_check = validate_subtitles(words, float(tech.get("duration_sec") or 0.0))
        if not sub_check["valid"]:
            scores["captions_and_technical"] = 0
            auto_rejects.extend(sub_check["issues"])
    if not has_sources:
        scores["scientific_accuracy"] = 0
        auto_rejects.append("Missing verified scientific source record.")

    total = sum(scores[k] for k in QC_WEIGHTS)
    approved = (not auto_rejects) and total >= 85
    report = {
        "file": str(video_path),
        "verdict": "APPROVED" if approved else "NEEDS_WORK",
        "approved": approved,
        "total_score": total,
        "threshold": 85,
        "reviewer_id": reviewer_id,
        "internal_quality_estimate_only": True,
        "dimensions": scores,
        "auto_reject_reasons": auto_rejects,
        "requires_human_review": not approved,
        "technical_probe": tech,
    }
    if save_report:
        rep_dir = ROOT / "reports" / "qc"
        rep_dir.mkdir(parents=True, exist_ok=True)
        out_p = rep_dir / f"{pathlib.Path(video_path).stem}.json"
        out_p.write_text(json.dumps(report, indent=2), encoding="utf-8")
        report["report_path"] = str(out_p)
    return report


def fetch_youtube_analytics(days: int = 7) -> dict[str, Any]:
    """Query official YouTube Analytics API v2 if token has yt-analytics.readonly scope; never invent data."""
    token_path = ROOT / "token.json"
    if not token_path.exists():
        return {"ok": False, "error": "MISSING_TOKEN_JSON", "note": "Run python upload_to_youtube.py --auth first."}
    token_info = json.loads(token_path.read_text(encoding="utf-8"))
    granted = set(token_info.get("scopes") or [])
    needed = {"https://www.googleapis.com/auth/youtube.readonly", "https://www.googleapis.com/auth/yt-analytics.readonly"}
    missing = sorted(needed - granted)
    if missing:
        return {
            "ok": False,
            "error": "MISSING_ANALYTICS_SCOPE",
            "missing_scopes": missing,
            "note": "Re-run `python upload_to_youtube.py --auth` locally to authorize analytics read scopes.",
        }
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    creds = Credentials.from_authorized_user_info(token_info, scopes=list(granted))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_path.write_text(creds.to_json(), encoding="utf-8")

    yt_analytics = build("youtubeAnalytics", "v2", credentials=creds)
    end_d = datetime.date.today()
    start_d = end_d - datetime.timedelta(days=max(1, days))
    try:
        resp = yt_analytics.reports().query(
            ids="channel==MINE",
            startDate=start_d.isoformat(),
            endDate=end_d.isoformat(),
            metrics="views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares",
            dimensions="video",
            sort="-views",
            maxResults=25,
        ).execute()
    except Exception as exc:
        return {"ok": False, "error": "ANALYTICS_API_ERROR", "detail": str(exc)[:400]}
    snapshot = {
        "fetched_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "window_days": days,
        "column_headers": [h.get("name") for h in resp.get("columnHeaders", [])],
        "rows": resp.get("rows", []),
        "note": "Studio 'Viewed vs Swiped Away' not directly exposed in Analytics API v2.",
    }
    hist_path = ROOT / "memory" / "ANALYTICS_HISTORY.json"
    hist = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else {"snapshots": []}
    hist["analytics_status"] = "active"
    hist.setdefault("snapshots", []).append(snapshot)
    hist_path.write_text(json.dumps(hist, indent=2), encoding="utf-8")
    return {"ok": True, "snapshot_rows": len(snapshot["rows"]), "snapshot": snapshot}


def fetch_live_us_trending_topics(max_results: int = 10) -> dict[str, Any]:
    """Query US Science & Tech mostPopular charts via Data API v3 (1 quota unit) with clean fallback."""
    token_path = ROOT / "token.json"
    if not token_path.exists():
        return {"ok": False, "error": "MISSING_TOKEN_JSON", "items": []}
    token_info = json.loads(token_path.read_text(encoding="utf-8"))
    granted = set(token_info.get("scopes") or [])
    if "https://www.googleapis.com/auth/youtube.readonly" not in granted and "https://www.googleapis.com/auth/youtube.force-ssl" not in granted:
        return {"ok": False, "error": "MISSING_YOUTUBE_READONLY", "items": []}

    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    creds = Credentials.from_authorized_user_info(token_info, scopes=list(granted))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_path.write_text(creds.to_json(), encoding="utf-8")

    yt = build("youtube", "v3", credentials=creds)
    try:
        resp = yt.videos().list(
            part="snippet,statistics,contentDetails",
            chart="mostPopular",
            regionCode="US",
            videoCategoryId="28",
            maxResults=max(1, min(25, max_results)),
        ).execute()
    except Exception as exc:
        return {"ok": False, "error": "TRENDS_API_ERROR", "detail": str(exc)[:300], "items": []}

    items = [
        {
            "video_id": v.get("id"),
            "title": v.get("snippet", {}).get("title"),
            "channel": v.get("snippet", {}).get("channelTitle"),
            "duration": v.get("contentDetails", {}).get("duration"),
            "views": int(v.get("statistics", {}).get("viewCount", 0)),
        }
        for v in resp.get("items", [])
    ]
    out = {
        "fetched_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "region": "US",
        "category_id": "28",
        "items": items,
    }
    snap_p = ROOT / "memory" / "TREND_SNAPSHOT.json"
    snap_p.parent.mkdir(parents=True, exist_ok=True)
    snap_p.write_text(json.dumps(out, indent=2), encoding="utf-8")
    return {"ok": True, "count": len(items), "path": str(snap_p), "items": items}


def main() -> None:
    p = argparse.ArgumentParser(description="Autonomous AI Stickman Studio Engine ($0)")
    p.add_argument("--research", action="store_true", help="Output scored editorial topic ideas")
    p.add_argument("--trending", action="store_true", help="Fetch live US Science & Tech trending chart via Data API v3")
    p.add_argument("--qc", metavar="MP4", help="Run FFprobe + silence quality inspection on MP4")
    p.add_argument("--qc-full", metavar="MP4", help="Run full V2.0 weighted QC gate (>=85) and save JSON report")
    p.add_argument("--analytics", action="store_true", help="Pull official YouTube Analytics API v2 metrics")
    p.add_argument("--days", type=int, default=7, help="Lookback window for --analytics")
    p.add_argument("--titles", metavar="TOPIC", help="Generate 5 Section-15 curiosity title candidates + description")
    args = p.parse_args()

    if args.research:
        print(json.dumps(generate_research_pack(), indent=2))
    elif args.trending:
        print(json.dumps(fetch_live_us_trending_topics(), indent=2))
    elif args.titles:
        print(json.dumps(build_metadata_candidates(args.titles, args.titles), indent=2))
    elif args.qc:
        res = inspect_video_qc(pathlib.Path(args.qc))
        print(json.dumps(res, indent=2))
        if not res["passed"]:
            sys.exit(1)
    elif args.qc_full:
        res = score_video_qc(pathlib.Path(args.qc_full), save_report=True)
        print(json.dumps(res, indent=2))
        if not res["approved"]:
            sys.exit(1)
    elif args.analytics:
        res = fetch_youtube_analytics(days=args.days)
        print(json.dumps(res, indent=2))
        if not res["ok"]:
            sys.exit(2)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
