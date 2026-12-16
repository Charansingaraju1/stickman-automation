"""Stage C Growth Intelligence: 24h/72h/7d/28d Analytics Sync, Public Competitor Intel, Root-Cause Diagnosis & 60/30/10 Learning."""

from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import re
import statistics
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from upload_to_youtube import _call_with_backoff, load_viral_queue, send_telegram_alert

CHANNEL_ID = "UCEg6_uGfdPwTKVCsmWF23Sw"
DEFAULT_COMPETITOR_HANDLES = ("@ZackDFilms", "@Vsauce", "@MinutePhysics")
TARGET_STAYED_PCT = 70.0  # Provisional V2.0 target (Studio manual paste only)
TARGET_APV_PCT = 85.0     # Provisional V2.0 short-video target
MIN_SAMPLE_VIEWS = 50     # Section 20: avoid strong conclusions on tiny samples

YPP_TIER1 = {"subscribers": 500, "shorts_views_90d": 3_000_000, "watch_hours_365d": 3_000}
YPP_TIER2_FULL = {"subscribers": 1_000, "shorts_views_90d": 10_000_000, "watch_hours_365d": 4_000}


def parse_iso_duration(iso_dur: str) -> int:
    """Convert ISO-8601 YouTube duration (e.g. 'PT34S' or 'PT1M12S') to whole seconds."""
    m = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", iso_dur or "")
    if not m:
        return 0
    h, mins, s = (int(g or 0) for g in m.groups())
    return h * 3600 + mins * 60 + s


def _load_json(path: pathlib.Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _get_yt_clients() -> tuple[Any | None, Any | None, list[str]]:
    token_path = ROOT / "token.json"
    if not token_path.exists():
        return None, None, ["MISSING_TOKEN_JSON"]
    token_info = json.loads(token_path.read_text(encoding="utf-8"))
    granted = set(token_info.get("scopes") or [])
    needed = [
        "https://www.googleapis.com/auth/youtube.readonly",
        "https://www.googleapis.com/auth/yt-analytics.readonly",
    ]
    missing = [s for s in needed if s not in granted]
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    creds = Credentials.from_authorized_user_info(token_info, scopes=list(granted))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_path.write_text(creds.to_json(), encoding="utf-8")

    granted_str = " ".join(granted)
    can_read_v3 = ("youtube.readonly" in granted_str) or ("youtube.force-ssl" in granted_str) or not missing
    yt_v3 = build("youtube", "v3", credentials=creds) if can_read_v3 else None
    yt_an = build("youtubeAnalytics", "v2", credentials=creds) if "https://www.googleapis.com/auth/yt-analytics.readonly" in granted else None
    return yt_v3, yt_an, missing


def _map_analytics_rows(column_headers: list[str], rows: list[list[Any]]) -> dict[str, dict[str, Any]]:
    mapped: dict[str, dict[str, Any]] = {}
    for row in rows:
        rec = dict(zip(column_headers, row))
        vid = rec.get("video")
        if vid:
            mapped[str(vid)] = rec
    return mapped


def collect_analytics_suite(windows: tuple[int, ...] = (1, 3, 7, 28)) -> dict[str, Any]:
    """Pull Data API v3 live video stats + Analytics API v2 across 24h/72h/7d/28d windows."""
    yt_v3, yt_an, missing = _get_yt_clients()
    if not yt_v3 and not yt_an:
        return {"ok": False, "error": "NO_AUTHORIZED_CLIENTS", "missing_scopes": missing}

    now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    channel_stats: dict[str, Any] = {}
    published_videos: list[dict[str, Any]] = []

    if yt_v3:
        ch_resp = _call_with_backoff(lambda: yt_v3.channels().list(mine=True, part="id,snippet,statistics,contentDetails").execute())
        items = ch_resp.get("items") or []
        if items:
            ch = items[0]
            stats = ch.get("statistics", {})
            channel_stats = {
                "channel_id": ch.get("id"),
                "title": ch.get("snippet", {}).get("title"),
                "country": ch.get("snippet", {}).get("country"),
                "subscribers": int(stats.get("subscriberCount", 0)),
                "total_views": int(stats.get("viewCount", 0)),
                "video_count": int(stats.get("videoCount", 0)),
            }
            uploads_pl = ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
            if uploads_pl:
                pl_resp = _call_with_backoff(lambda: yt_v3.playlistItems().list(playlistId=uploads_pl, part="contentDetails", maxResults=50).execute())
                vid_ids = [it["contentDetails"]["videoId"] for it in pl_resp.get("items", []) if it.get("contentDetails")]
                if vid_ids:
                    v_resp = _call_with_backoff(lambda: yt_v3.videos().list(
                        id=",".join(vid_ids[:50]),
                        part="snippet,contentDetails,status,statistics",
                    ).execute())
                    for v in v_resp.get("items", []):
                        vs = v.get("statistics", {})
                        published_videos.append({
                            "video_id": v.get("id"),
                            "title": v.get("snippet", {}).get("title"),
                            "published_at": v.get("snippet", {}).get("publishedAt"),
                            "duration_sec": parse_iso_duration(v.get("contentDetails", {}).get("duration", "")),
                            "privacy_status": v.get("status", {}).get("privacyStatus"),
                            "contains_synthetic_media": v.get("status", {}).get("containsSyntheticMedia"),
                            "views_v3": int(vs.get("viewCount", 0)),
                            "likes_v3": int(vs.get("likeCount", 0)),
                            "comments_v3": int(vs.get("commentCount", 0)),
                        })

    window_snapshots: dict[str, Any] = {}
    geo_us_share: dict[str, Any] = {}
    traffic_mix: dict[str, Any] = {}
    per_video_us: dict[str, dict[str, Any]] = {}
    if yt_an:
        end_d = datetime.date.today()
        for d in windows:
            start_d = end_d - datetime.timedelta(days=max(0, d - 1))
            resp = _call_with_backoff(lambda sd=start_d: yt_an.reports().query(
                ids="channel==MINE",
                startDate=sd.isoformat(),
                endDate=end_d.isoformat(),
                metrics="views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares",
                dimensions="video",
                sort="-views",
                maxResults=25,
            ).execute())
            headers = [h.get("name") for h in resp.get("columnHeaders", [])]
            window_snapshots[f"{d}d"] = {"headers": headers, "rows": resp.get("rows", [])}

        start_28 = end_d - datetime.timedelta(days=27)
        window28 = window_snapshots.get("28d") or {}
        by_video_28 = _map_analytics_rows(window28.get("headers", []), window28.get("rows", []))
        for pv in published_videos[:8]:
            vid = pv.get("video_id")
            if not vid:
                continue
            try:
                vc = _call_with_backoff(lambda v=vid: yt_an.reports().query(
                    ids="channel==MINE",
                    startDate=start_28.isoformat(),
                    endDate=end_d.isoformat(),
                    metrics="views",
                    dimensions="country",
                    filters=f"video=={v}",
                    sort="-views",
                    maxResults=25,
                ).execute())
                rows_c = vc.get("rows", [])
                tot_c = (by_video_28.get(vid) or {}).get("views")
                us_c = next((int(r[1]) for r in rows_c if r[0] == "US"), None)
                if tot_c and us_c is not None and 0 <= us_c <= tot_c:
                    per_video_us[vid] = {"us_views": us_c, "total_views": tot_c, "us_share_pct": round(us_c * 100.0 / tot_c, 1)}
            except Exception:
                pass
        country_resp = _call_with_backoff(lambda: yt_an.reports().query(
            ids="channel==MINE",
            startDate=start_28.isoformat(),
            endDate=end_d.isoformat(),
            metrics="views,engagedViews",
            dimensions="country",
            sort="-views",
            maxResults=10,
        ).execute())
        c_rows = country_resp.get("rows", [])
        tot_reported_c = sum(int(r[1]) for r in c_rows) or 0
        try:
            tot_rows = _call_with_backoff(lambda: yt_an.reports().query(
                ids="channel==MINE",
                startDate=start_28.isoformat(),
                endDate=end_d.isoformat(),
                metrics="views",
            ).execute()).get("rows", [])
        except Exception:
            tot_rows = []
        tot_28d_views = int(tot_rows[0][0]) if tot_rows else None
        us_row = next((r for r in c_rows if r[0] == "US"), None)
        us_v = int(us_row[1]) if us_row else None
        geo_us_share = {
            "total_country_views": tot_28d_views,
            "reported_top_countries_views": tot_reported_c,
            "us_views": us_v,
            "us_engaged_views": int(us_row[2]) if us_row and len(us_row) > 2 else None,
            "us_share_pct": round((us_v * 100.0 / tot_28d_views), 1) if us_row and tot_28d_views else None,
            "top_countries": [{"country": r[0], "views": r[1], "engaged": r[2]} for r in c_rows[:5]],
        }

        traf_resp = _call_with_backoff(lambda: yt_an.reports().query(
            ids="channel==MINE",
            startDate=start_28.isoformat(),
            endDate=end_d.isoformat(),
            metrics="views,engagedViews",
            dimensions="insightTrafficSourceType",
            sort="-views",
            maxResults=10,
        ).execute())
        traffic_mix = {
            "sources": [{"source": r[0], "views": r[1], "engaged": r[2]} for r in traf_resp.get("rows", [])]
        }

    # Update persistent VIDEO_HISTORY.json cleanly preserving existing queue fields
    vh_path = ROOT / "memory" / "VIDEO_HISTORY.json"
    vh = _load_json(vh_path, {"channel": "@StickNationDaily", "channel_id": CHANNEL_ID})
    if published_videos:
        vh["live_published_videos"] = published_videos
    if channel_stats:
        vh["channel_stats"] = channel_stats
    vh["last_synced_utc"] = now_utc
    vh_path.write_text(json.dumps(vh, indent=2), encoding="utf-8")

    # Append unified snapshot cleanly to ANALYTICS_HISTORY.json
    ah_path = ROOT / "memory" / "ANALYTICS_HISTORY.json"
    ah = _load_json(ah_path, {"channel": "@StickNationDaily", "snapshots": []})
    ah["analytics_status"] = "active" if yt_an else "partial_data_only"
    ah["latest_sync_utc"] = now_utc
    if channel_stats:
        ah["latest_channel_stats"] = channel_stats
    if geo_us_share:
        ah["latest_geography_28d"] = geo_us_share
    if traffic_mix:
        ah["latest_traffic_28d"] = traffic_mix
    if per_video_us:
        merged_us = ah.get("per_video_us_share") or {}
        merged_us.update(per_video_us)
        ah["per_video_us_share"] = merged_us
    if window_snapshots:
        w7 = window_snapshots.get("7d") or next(iter(window_snapshots.values()))
        w28_map = _map_analytics_rows(
            (window_snapshots.get("28d") or {}).get("headers") or w7["headers"],
            (window_snapshots.get("28d") or {}).get("rows") or w7["rows"],
        )
        # Capture/update matured >=24h checkpoint strictly from YouTube Analytics v2 (never backfill views_v3)
        checkpoints = ah.setdefault("cohort_age_24h", {})
        now_dt = datetime.datetime.now(datetime.timezone.utc)
        for pv in published_videos:
            vid = pv.get("video_id")
            raw_pub = str(pv.get("published_at") or "")
            if not vid or not raw_pub or pv.get("privacy_status") != "public":
                continue
            try:
                pub_dt = datetime.datetime.fromisoformat(raw_pub.replace("Z", "+00:00"))
                age_h = (now_dt - pub_dt).total_seconds() / 3600.0
            except Exception:
                continue
            if age_h >= 24:
                prev_cp = checkpoints.get(vid) or {}
                if all(prev_cp.get(k) is not None for k in ("views", "apv_pct", "subs_gained", "us_views")):
                    continue
                an_row = by_video_28.get(vid, {})
                us_row = per_video_us.get(vid, {})
                if prev_cp and not an_row and not us_row:
                    continue
                checkpoints[vid] = {
                    "captured_at_utc": now_utc,
                    "age_hours": int(age_h * 100) / 100,
                    "views": an_row.get("views") if an_row.get("views") is not None else prev_cp.get("views"),
                    "apv_pct": an_row.get("averageViewPercentage") if an_row.get("averageViewPercentage") is not None else prev_cp.get("apv_pct"),
                    "subs_gained": an_row.get("subscribersGained") if an_row.get("subscribersGained") is not None else prev_cp.get("subs_gained"),
                    "us_share_pct": us_row.get("us_share_pct") if us_row.get("us_share_pct") is not None else prev_cp.get("us_share_pct"),
                    "us_views": us_row.get("us_views") if us_row.get("us_views") is not None else prev_cp.get("us_views"),
                }
        ah.setdefault("snapshots", []).append({
            "fetched_at_utc": now_utc,
            "source": "api_v2_multiwindow",
            "window_days": 7,
            "column_headers": w7["headers"],
            "rows": w7["rows"],
            "windows_available": list(window_snapshots.keys()),
            "window_28d_rows": (window_snapshots.get("28d") or {}).get("rows", []),
        })
    ah_path.write_text(json.dumps(ah, indent=2), encoding="utf-8")
    return {
        "ok": True,
        "synced_at_utc": now_utc,
        "channel_stats": channel_stats,
        "published_count": len(published_videos),
        "windows": list(window_snapshots.keys()),
        "geo_us_share": geo_us_share,
        "traffic_mix": traffic_mix,
        "missing_scopes": missing,
    }


def fetch_public_competitors(
    handles: tuple[str, ...] = DEFAULT_COMPETITOR_HANDLES,
    max_videos: int = 8,
) -> dict[str, Any]:
    """Read ONLY public metadata from educational science Shorts channels (3 quota units/channel)."""
    yt_v3, _, missing = _get_yt_clients()
    if not yt_v3:
        return {"ok": False, "error": "MISSING_YT_READONLY", "missing_scopes": missing}

    channels_out: list[dict[str, Any]] = []
    for handle in handles:
        clean_h = handle if handle.startswith("@") else f"@{handle}"
        try:
            ch = _call_with_backoff(lambda h=clean_h: yt_v3.channels().list(forHandle=h, part="id,snippet,statistics,contentDetails").execute())
            items = ch.get("items") or []
            if not items:
                continue
            c = items[0]
            uploads_pl = c.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
            videos: list[dict[str, Any]] = []
            if uploads_pl:
                pl = _call_with_backoff(lambda p=uploads_pl: yt_v3.playlistItems().list(playlistId=p, part="contentDetails", maxResults=max_videos).execute())
                ids = [x["contentDetails"]["videoId"] for x in pl.get("items", []) if x.get("contentDetails")]
                if ids:
                    vr = _call_with_backoff(lambda i=ids: yt_v3.videos().list(id=",".join(i), part="snippet,contentDetails,statistics").execute())
                    for v in vr.get("items", []):
                        dur = parse_iso_duration(v.get("contentDetails", {}).get("duration", ""))
                        vs = v.get("statistics", {})
                        videos.append({
                            "video_id": v.get("id"),
                            "title": v.get("snippet", {}).get("title"),
                            "published_at": v.get("snippet", {}).get("publishedAt"),
                            "duration_sec": dur,
                            "views": int(vs.get("viewCount", 0)),
                            "likes": int(vs.get("likeCount", 0)),
                        })
            views_list = [x["views"] for x in videos]
            shorts_durs = [x["duration_sec"] for x in videos if 0 < x["duration_sec"] <= 60]
            channels_out.append({
                "handle": clean_h,
                "title": c.get("snippet", {}).get("title"),
                "subscribers_public": int(c.get("statistics", {}).get("subscriberCount", 0)),
                "median_recent_views": int(statistics.median(views_list)) if views_list else 0,
                "median_short_duration_sec": int(statistics.median(shorts_durs)) if shorts_durs else 0,
                "sample_titles": [x["title"] for x in videos[:5]],
                "private_retention_unavailable": True,
                "private_revenue_unavailable": True,
            })
        except Exception as exc:
            channels_out.append({"handle": clean_h, "error": str(exc)[:200]})

    out = {
        "fetched_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "data_scope": "public_youtube_data_api_v3_only",
        "channels": channels_out,
    }
    comp_path = ROOT / "memory" / "COMPETITOR_BENCHMARKS.json"
    comp_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    return {"ok": True, "path": str(comp_path), "channels": channels_out}


def diagnose_videos(
    videos: list[dict[str, Any]],
    analytics_by_video: dict[str, dict[str, Any]],
    studio_by_video: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compare videos against channel median + V2.0 provisional targets with strict confidence labels."""
    studio_by_video = studio_by_video or {}
    merged: list[dict[str, Any]] = []
    for v in videos:
        vid = str(v.get("video_id") or "")
        an = analytics_by_video.get(vid, {})
        st = studio_by_video.get(vid, {})
        views = int(an.get("views") or v.get("views_v3") or 0)
        apv = float(an.get("averageViewPercentage") or st.get("avg_percentage_viewed_pct") or 0.0)
        avd = float(an.get("averageViewDuration") or 0.0)
        stayed = st.get("stayed_to_watch_pct")
        merged.append({
            "video_id": vid,
            "title": str(v.get("title") or st.get("title") or ""),
            "duration_sec": int(v.get("duration_sec") or 0),
            "views": views,
            "engaged_views": int(an.get("engagedViews") or st.get("engaged_views") or 0),
            "apv_pct": round(apv, 2),
            "avd_sec": round(avd, 1),
            "stayed_to_watch_pct": stayed,
            "subs_gained": int(an.get("subscribersGained") or 0),
        })

    sample_views = [m["views"] for m in merged if m["views"] > 0]
    apvs = [m["apv_pct"] for m in merged if m["apv_pct"] > 0]
    med_views = float(statistics.median(sample_views)) if sample_views else 0.0
    med_apv = float(statistics.median(apvs)) if apvs else 0.0

    findings: list[dict[str, Any]] = []
    for m in merged:
        reasons: list[str] = []
        title_low = m["title"].lower()
        if m["views"] < MIN_SAMPLE_VIEWS:
            confidence = "insufficient_evidence"
            reasons.append(f"Tiny sample ({m['views']} views < {MIN_SAMPLE_VIEWS}); avoid early conclusion.")
        else:
            if title_low.startswith("why you should never"):
                reasons.append("Repetitive 'Why You Should NEVER...' opening template (feed swipe fatigue).")
            if m["duration_sec"] > 38:
                reasons.append(f"Duration {m['duration_sec']}s exceeds 20-35s sweet spot (mid-video drop risk).")
            if m["stayed_to_watch_pct"] is not None and m["stayed_to_watch_pct"] < TARGET_STAYED_PCT:
                reasons.append(f"Stayed-to-watch {m['stayed_to_watch_pct']}% < provisional {TARGET_STAYED_PCT:.0f}% target (weak 0-2s hook).")
            if 0 < m["apv_pct"] < TARGET_APV_PCT:
                reasons.append(f"APV {m['apv_pct']}% < provisional {TARGET_APV_PCT:.0f}% Shorts target.")
            has_hard_metrics = (m["apv_pct"] > 0) and (m["stayed_to_watch_pct"] is not None or m["views"] >= 100)
            confidence = "confirmed" if (has_hard_metrics and reasons) else ("probable" if reasons else "confirmed")

        findings.append({
            **m,
            "vs_median_views_ratio": round(m["views"] / med_views, 2) if med_views > 0 else 0.0,
            "confidence": confidence,
            "diagnoses": reasons or ["Meeting or beating current channel baseline."],
        })

    return {
        "channel_median_views": round(med_views, 1),
        "channel_median_apv_pct": round(med_apv, 2),
        "findings": findings,
    }


def compute_learning_plan(diag: dict[str, Any]) -> dict[str, Any]:
    """Generate V2.0 Section 21 continuous learning insights + 60/30/10 next-batch allocation."""
    findings = [f for f in diag.get("findings", []) if f["views"] >= MIN_SAMPLE_VIEWS]
    sorted_by_views = sorted(findings, key=lambda x: x["views"], reverse=True)
    top = sorted_by_views[0] if sorted_by_views else None
    weakest = sorted_by_views[-1] if len(sorted_by_views) > 1 else None
    short_apvs = [f["apv_pct"] for f in findings if 15 <= f["duration_sec"] <= 35 and f["apv_pct"] > 0]
    long_apvs = [f["apv_pct"] for f in findings if f["duration_sec"] > 35 and f["apv_pct"] > 0]

    return {
        "best_performing": top,
        "weakest_performing": weakest,
        "duration_comparison": {
            "under_35s_avg_apv": round(statistics.mean(short_apvs), 2) if short_apvs else None,
            "over_35s_avg_apv": round(statistics.mean(long_apvs), 2) if long_apvs else None,
        },
        "next_batch_allocation_pct": {
            "proven_formats_60": "Character-mistake 0-2s hooks on everyday science/body traps (20-30s runtime).",
            "related_experiments_30": "A/B B&W white-head SVG (EXP-001) & 16-22s rapid loops (EXP-002).",
            "new_concepts_10": "Space anomalies, survival chemistry, and historical science mysteries.",
        },
    }


def compute_monetization_status(subs: int, shorts_views_90d: int, watch_hours_365d: float, days_elapsed: int = 12, window_days: int = 60) -> dict[str, Any]:
    """Compute honest Tier 1 & Tier 2 YPP progress and daily velocity check without false guarantees."""
    rem_days = max(1, window_days - max(1, days_elapsed))
    rem_subs_t1 = max(0, YPP_TIER1["subscribers"] - subs)
    rem_subs_t2 = max(0, YPP_TIER2_FULL["subscribers"] - subs)
    rem_shorts_t2 = max(0, YPP_TIER2_FULL["shorts_views_90d"] - shorts_views_90d)
    actual_views_per_day = round(shorts_views_90d / max(1, days_elapsed), 1)
    required_views_per_day_t2 = round(rem_shorts_t2 / rem_days, 1)
    required_subs_per_day_t2 = round(rem_subs_t2 / rem_days, 2)
    on_track_60d = actual_views_per_day >= required_views_per_day_t2 and (subs / max(1, days_elapsed)) >= required_subs_per_day_t2

    return {
        "target_window_days": window_days,
        "days_elapsed_estimate": days_elapsed,
        "days_remaining": rem_days,
        "current": {"subscribers": subs, "shorts_views_public_approx": shorts_views_90d, "watch_hours_approx": round(watch_hours_365d, 2)},
        "remaining_tier1_fan_funding": {"subscribers": rem_subs_t1, "shorts_views_or_hours": f"{max(0, YPP_TIER1['shorts_views_90d'] - shorts_views_90d):,} views OR {max(0.0, YPP_TIER1['watch_hours_365d'] - watch_hours_365d):,.1f} hrs"},
        "remaining_tier2_full_ads": {"subscribers": rem_subs_t2, "shorts_views": rem_shorts_t2, "watch_hours": round(max(0.0, YPP_TIER2_FULL["watch_hours_365d"] - watch_hours_365d), 1)},
        "daily_pace": {
            "actual_views_per_day": actual_views_per_day,
            "required_views_per_day_for_60d_tier2": required_views_per_day_t2,
            "required_subs_per_day_for_60d_tier2": required_subs_per_day_t2,
            "on_track_at_current_rate": on_track_60d,
            "pace_assessment": "BEHIND_TARGET — requires higher Shorts Feed stayed-to-watch (>=70%) & breakout views per upload, not mere upload volume." if not on_track_60d else "ON_TRACK",
        },
    }


def analyze_stagnation(videos: list[dict[str, Any]], now_utc: datetime.datetime | None = None) -> dict[str, Any]:
    """Detect upload-cadence stalls and consecutive title template fatigue causing view stagnation."""
    now = now_utc or datetime.datetime.now(datetime.timezone.utc)
    dated: list[tuple[datetime.datetime, dict[str, Any]]] = []
    for v in videos:
        raw = str(v.get("published_at") or "").strip()
        if not raw:
            continue
        try:
            dt = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
            dated.append((dt, v))
        except Exception:
            continue
    dated.sort(key=lambda x: x[0], reverse=True)
    hours_since = round((now - dated[0][0]).total_seconds() / 3600.0, 1) if dated else None
    recent_titles = [str(v.get("title") or "").lower() for _, v in dated[:5]]
    never_streak = sum(1 for t in recent_titles if t.startswith("why you should never") or t.startswith("never "))
    causes: list[str] = []
    if hours_since is not None and hours_since >= 36.0:
        causes.append(f"UPLOAD_STALL: {hours_since}h since last public upload (Shorts feed velocity drops without fresh releases).")
    if never_streak >= 2:
        causes.append(f"TEMPLATE_FATIGUE: {never_streak} recent uploads used 'Why You Should NEVER'/'Never' titles.")
    return {
        "latest_upload_utc": dated[0][0].isoformat() if dated else None,
        "hours_since_last_upload": hours_since,
        "recent_never_prefix_count": never_streak,
        "stagnation_risk": "HIGH" if causes else "LOW",
        "causes": causes or ["Upload cadence and title variety within healthy targets."],
    }


def _checkpoint(history: dict[str, Any], video_id: str | None) -> dict[str, Any]:
    record = (history.get("cohort_age_24h") or {}).get(str(video_id or "")) or {}
    age = record.get("age_hours")
    return record if isinstance(age, (int, float)) and age >= 24 else {}


def subs_per_thousand(row: dict[str, Any]) -> float | None:
    views, gained = row.get("views"), row.get("subscribersGained")
    if not views or gained is None:
        return None
    return round(gained * 1000 / views, 2)


def _show(value: Any, suffix: str = "") -> str:
    return f"{value}{suffix}" if value is not None else "Unavailable"


def _recap(vh: dict[str, Any], ah: dict[str, Any], now: datetime.datetime) -> str:
    messages: list[str] = []
    for video in vh.get("live_published_videos", []):
        vid = video.get("video_id")
        if video.get("privacy_status") != "public" or not vid:
            continue
        cp = _checkpoint(ah, vid)
        try:
            captured = datetime.datetime.fromisoformat(str(cp["captured_at_utc"]).replace("Z", "+00:00"))
            if not datetime.timedelta() <= now - captured < datetime.timedelta(hours=24):
                continue
        except (KeyError, TypeError, ValueError):
            continue
        messages.append(
            f"YouTube public at {cp['age_hours']}h | https://youtu.be/{vid}\n"
            f"Views {_show(cp.get('views'))} | Subs gained {_show(cp.get('subs_gained'))} | "
            f"US {_show(cp.get('us_share_pct'), '%')} | APV {_show(cp.get('apv_pct'), '%')}\n"
            "Stayed to watch unavailable via API. Analytics may lag."
        )
    return "\n".join(messages[:3]) or "No new 24-27h YouTube sample."


def build_cohort_and_earn_section(
    queue_all: list[dict[str, Any]],
    vh: dict[str, Any],
    ah: dict[str, Any],
    ig: dict[str, Any],
    an_by_vid: dict[str, dict[str, Any]],
    studio_by_vid: dict[str, dict[str, Any]],
) -> list[str]:
    """Build 24h verified platform links, same-age 5-Short comparison, and YouTube Studio Earn block."""
    yt_ledger = vh.get("uploads_ledger") or {}
    ig_ledger = vh.get("ig_uploads_ledger") or {}
    ig_by_title = {
        ((r.get("title_line") or "").strip().lower()): r
        for r in (ig.get("reels") or [])
        if r.get("title_line")
    }
    pub_by_vid = {str(v.get("video_id")): v for v in (vh.get("live_published_videos") or []) if v.get("video_id")}

    tracked = [
        q for q in queue_all
        if q.get("id") == "us_sleep_start_hypnic_jerk_trial" or q.get("experiment_cohort") == "dec7_early_payoff_5"
    ]
    lines: list[str] = [
        "",
        "## 7. 24-Hour Platform Links, Early-Payoff Cohort Comparison & Studio Earn",
        "",
        "| Queue Slot | YT Status & Link | IG Status & Link | Age | Views | Stayed % | APV % | Subs | US Share % |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    now_dt = datetime.datetime.now(datetime.timezone.utc)
    for item in tracked:
        qid = item["id"]
        yl = yt_ledger.get(qid) or {}
        vid = yl.get("video_id")
        pv = pub_by_vid.get(str(vid or ""), {})
        yt_link = f"[{vid}](https://youtube.com/shorts/{vid})" if vid else "Queued (`Unavailable`)"
        if vid and pv and pv.get("privacy_status") != "public":
            yt_link = "Public status unverified"
        il = ig_ledger.get(qid) or {}
        ig_rec = ig_by_title.get(item["title"].strip().lower())
        ig_perm = il.get("permalink") or (ig_rec or {}).get("permalink")
        ig_link = f"[Reel]({ig_perm})" if ig_perm else ("Published (`Link unavailable`)" if il.get("media_id") else "Queued (`Unavailable`)")

        cp = _checkpoint(ah, vid) if (not pv or pv.get("privacy_status") == "public") else {}
        st = studio_by_vid.get(str(vid or ""), {})
        an_row = an_by_vid.get(str(vid or ""), {}) if (not pv or pv.get("privacy_status") == "public") else {}
        us_rec = (ah.get("per_video_us_share") or {}).get(str(vid or ""), {})
        raw_pub = str(pv.get("published_at") or "")
        age_str = "Not published"
        age_h = None
        if raw_pub:
            try:
                age_h = (now_dt - datetime.datetime.fromisoformat(raw_pub.replace("Z", "+00:00"))).total_seconds() / 3600.0
                age_str = f"{round(age_h, 1)}h"
            except Exception:
                age_str = "Unavailable"
        elif cp.get("age_hours") is not None:
            age_h = float(cp["age_hours"])
            age_str = f"{cp['age_hours']}h"

        matured = age_h is None or age_h >= 24.0
        views_val = cp.get("views") if cp.get("views") is not None else (an_row.get("views") if matured else None)
        stayed_val = cp.get("stayed_to_watch_pct") if cp.get("stayed_to_watch_pct") is not None else st.get("stayed_to_watch_pct")
        apv_val = cp.get("apv_pct") if cp.get("apv_pct") is not None else (an_row.get("averageViewPercentage") if matured else None)
        subs_val = cp.get("subs_gained") if cp.get("subs_gained") is not None else (an_row.get("subscribersGained") if matured else None)
        us_val = cp.get("us_share_pct") if cp.get("us_share_pct") is not None else (us_rec.get("us_share_pct") if matured else None)

        lines.append(
            f"| `{qid}` | {yt_link} | {ig_link} | {age_str} | "
            f"{views_val if views_val is not None else 'Unavailable'} | "
            f"{f'{stayed_val}%' if stayed_val is not None else 'Unavailable'} | "
            f"{f'{round(float(apv_val), 2)}%' if apv_val is not None else 'Unavailable'} | "
            f"{subs_val if subs_val is not None else 'Unavailable'} | "
            f"{f'{us_val}%' if us_val is not None else 'Unavailable'} |"
        )

    earn = ah.get("studio_earn_counters") or {}
    if earn:
        lines.append(
            f"- **YouTube Studio Earn Counters (Owner Recorded {earn.get('recorded_utc', 'N/A')}):** "
            f"`{earn.get('subscribers', 'Unavailable')}` subs | `{earn.get('qualified_shorts_views_90d', 'Unavailable')}` qualified 90d Shorts views | `{earn.get('valid_watch_hours_365d', 'Unavailable')}` valid 365d watch hours."
        )
    else:
        lines.append(
            "- **YouTube Studio Earn Counters:** `Unavailable` via public API (paste YouTube Studio -> Earn tab counters into `memory/ANALYTICS_HISTORY.json` -> `studio_earn_counters` to track official YPP monetization progress)."
        )
    return lines


def evaluate_two_per_day_test(
    vh: dict[str, Any],
    ah: dict[str, Any],
    an_by_vid: dict[str, dict[str, Any]],
    studio_by_vid: dict[str, dict[str, Any]],
    now_utc: datetime.datetime | None = None,
) -> dict[str, Any]:
    """Compare 7-day 2/day test vs preceding 7-day 1/day baseline using public 24-27h checkpoints."""
    now = now_utc or datetime.datetime.now(datetime.timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=datetime.timezone.utc)
    else:
        now = now.astimezone(datetime.timezone.utc)

    test_meta = vh.get("two_per_day_test") or {}
    videos = vh.get("live_published_videos") or []

    def _window_stats(start_dt: datetime.datetime, end_dt: datetime.datetime) -> dict[str, Any]:
        days = [0] * 7
        samples: dict[str, dict[str, Any]] = {}
        under_24h = 0
        for video in videos:
            vid = str(video.get("video_id") or "")
            if not vid or vid in samples or video.get("privacy_status") != "public":
                continue
            if (video.get("duration_sec") or 0) > 180:
                continue
            try:
                pub = datetime.datetime.fromisoformat(str(video["published_at"]).replace("Z", "+00:00"))
                if not start_dt <= pub < end_dt:
                    continue
            except (KeyError, TypeError, ValueError, AttributeError):
                continue
            if now - pub < datetime.timedelta(hours=24):
                under_24h += 1
                continue
            days[(pub - start_dt).days] += 1
            samples[vid] = _checkpoint(ah, vid)

        def _total(key: str) -> float | int | None:
            vals = [cp.get(key) for cp in samples.values()]
            return sum(vals) if vals and None not in vals else None

        views, apv = _total("views"), _total("apv_pct")
        return {
            "days": days,
            "matured_count": len(samples),
            "excluded_under_24h": under_24h,
            "daily_views": round(views / 7.0, 1) if views is not None else None,
            "total_views": views,
            "us_views": _total("us_views"),
            "subscribers_gained": _total("subs_gained"),
            "avg_apv_pct": round(apv / len(samples), 2) if apv is not None else None,
        }

    started_raw = test_meta.get("started_utc")
    if not started_raw:
        base_stats = _window_stats(now - datetime.timedelta(days=7), now)
        return {
            "decision": "WAITING_SLOT1_RELIABILITY",
            "baseline": base_stats,
            "test": {"matured_count": 0, "excluded_under_24h": 0, "daily_views": None, "us_views": None, "subscribers_gained": None, "avg_apv_pct": None},
            "note": "Slot 2 (18:00 UTC) remains armed and dormant until Slot 1 logs >=2 consecutive successes.",
        }

    start_dt = datetime.datetime.fromisoformat(str(started_raw).replace("Z", "+00:00")).astimezone(datetime.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    end_dt = start_dt + datetime.timedelta(days=7)
    base_stats = _window_stats(start_dt - datetime.timedelta(days=7), start_dt)
    test_stats = _window_stats(start_dt, end_dt)

    req_fields = ("daily_views", "us_views", "subscribers_gained", "avg_apv_pct")
    if now < end_dt + datetime.timedelta(hours=24) or test_stats["excluded_under_24h"] > 0:
        decision = "IN_PROGRESS_WAITING_24H"
    elif (
        base_stats["days"] != [1] * 7
        or test_stats["days"] != [2] * 7
        or any(row[key] is None for row in (base_stats, test_stats) for key in req_fields)
    ):
        decision = "INSUFFICIENT_EVIDENCE"
    else:
        grew_audience = (
            test_stats["us_views"] > base_stats["us_views"]
            and test_stats["daily_views"] > base_stats["daily_views"]
            and test_stats["subscribers_gained"] >= base_stats["subscribers_gained"]
        )
        retention_ok = test_stats["avg_apv_pct"] >= base_stats["avg_apv_pct"] - 3.0
        decision = "KEEP_TWO_PER_DAY" if (grew_audience and retention_ok) else "REVERT_TO_ONE_PER_DAY"

    return {
        "decision": decision,
        "started_utc": started_raw,
        "baseline": base_stats,
        "test": test_stats,
        "note": "Requires seven complete days per group with public 24-27h samples. Missing data blocks a verdict.",
    }


def generate_daily_report(write_files: bool = True, notify: bool = False) -> dict[str, Any]:
    """Assemble Section 26 Daily Growth Report + root ANALYTICS_REPORT.md purely from recorded JSON state."""
    ah = _load_json(ROOT / "memory" / "ANALYTICS_HISTORY.json", {"snapshots": []})
    vh = _load_json(ROOT / "memory" / "VIDEO_HISTORY.json", {})
    comp = _load_json(ROOT / "memory" / "COMPETITOR_BENCHMARKS.json", {})
    uploaded_hist = _load_json(ROOT / "uploaded_history.json", [])
    queue_all = load_viral_queue()

    # Merge latest Studio paste (for stayed-to-watch unavailable in API) + latest API v2 rows
    snapshots = ah.get("snapshots") or []
    studio_snap = next((s for s in reversed(snapshots) if s.get("source") == "youtube_studio_ui_paste_by_owner"), {})
    studio_by_vid = {str(v.get("video_id")): v for v in studio_snap.get("videos", []) if v.get("video_id")}
    api_snap = next((s for s in reversed(snapshots) if s.get("rows") and s.get("source") != "youtube_studio_ui_paste_by_owner"), {})
    an_by_vid = _map_analytics_rows(api_snap.get("column_headers", []), api_snap.get("window_28d_rows") or api_snap.get("rows", []))

    videos = vh.get("live_published_videos") or []
    if not videos:
        videos = [{"video_id": vid, **info} for vid, info in studio_by_vid.items()]

    diag = diagnose_videos(videos, an_by_vid, studio_by_vid)
    stagnation = analyze_stagnation(videos)
    learn = compute_learning_plan(diag)

    earn = ah.get("studio_earn_counters") or {}
    ch_stats = vh.get("channel_stats") or ah.get("latest_channel_stats") or {}
    subs = ch_stats.get("subscribers")
    if subs is None:
        subs = earn.get("subscribers")
    total_views = ch_stats.get("total_views", studio_snap.get("lifetime_views"))
    engaged_vals = [row.get("engagedViews") for row in an_by_vid.values()]
    engaged_28 = sum(engaged_vals) if engaged_vals and None not in engaged_vals else None
    monetization = {
        "qualified_shorts_views_90d": earn.get("qualified_shorts_views_90d"),
        "valid_watch_hours_365d": earn.get("valid_watch_hours_365d"),
        "recorded_utc": earn.get("recorded_utc"),
        "remaining_subscribers": max(0, 1000 - int(subs)) if subs is not None else None,
    }
    conversions = {vid: subs_per_thousand(row) for vid, row in an_by_vid.items()}

    ready_queued = [q["id"] for q in queue_all if q["id"] not in set(uploaded_hist)]
    best = learn.get("best_performing") or {}
    weak = learn.get("weakest_performing") or {}
    geo = ah.get("latest_geography_28d") or {}
    ig = _load_json(ROOT / "memory" / "IG_ANALYTICS.json", {})
    cohort_block = build_cohort_and_earn_section(queue_all, vh, ah, ig, an_by_vid, studio_by_vid)
    two_eval = evaluate_two_per_day_test(vh, ah, an_by_vid, studio_by_vid)
    b_ev, t_ev = two_eval["baseline"], two_eval["test"]
    b_apv = f"{b_ev['avg_apv_pct']}%" if b_ev["avg_apv_pct"] is not None else "Unavailable"
    t_apv = f"{t_ev['avg_apv_pct']}%" if t_ev["avg_apv_pct"] is not None else "Unavailable"
    two_eval_block = [
        "",
        "## 8. Two-Per-Day (7d) Experiment vs Baseline (1/Day) Evaluation",
        f"- **Decision:** `{two_eval['decision']}` ({two_eval['note']})",
        "| Window | Matured (>=24h) | Excluded (<24h) | Daily Views | US Views | Subs Gained | Avg APV % |",
        "|---|---:|---:|---:|---:|---:|---:|",
        f"| Baseline (Prior 7d @ 1/day) | `{b_ev['matured_count']}` | `{b_ev['excluded_under_24h']}` | `{b_ev['daily_views'] if b_ev['daily_views'] is not None else 'Unavailable'}` | `{b_ev['us_views'] if b_ev['us_views'] is not None else 'Unavailable'}` | `{b_ev['subscribers_gained'] if b_ev['subscribers_gained'] is not None else 'Unavailable'}` | `{b_apv}` |",
        f"| Test (7d @ 2/day, 18:00 UTC Slot 2) | `{t_ev['matured_count']}` | `{t_ev['excluded_under_24h']}` | `{t_ev['daily_views'] if t_ev['daily_views'] is not None else 'Unavailable'}` | `{t_ev['us_views'] if t_ev['us_views'] is not None else 'Unavailable'}` | `{t_ev['subscribers_gained'] if t_ev['subscribers_gained'] is not None else 'Unavailable'}` | `{t_apv}` |",
    ]
    ig_block: list[str] = []
    if ig.get("ok"):
        ig_block = [
            "",
            f"## 6. Instagram Reels (@{ig.get('username', 'stick_man_nation')})",
            f"- **Followers:** `{ig.get('followers', 0)}` | **Reels Posted:** `{ig.get('media_count', 0)}` | **Likes:** `{ig.get('total_likes', 0)}` | **Comments:** `{ig.get('total_comments', 0)}`",
        ]

    md = "\n".join([
        "# The Stick Nation — Analytics & Daily Growth Report",
        "",
        f"- **Generated (UTC):** {datetime.datetime.now(datetime.timezone.utc).isoformat()}",
        f"- **Operating Cost:** `$0.00` (Strict `$0` lock; free GitHub Actions + Remotion + EdgeTTS)",
        f"- **Data Caveat:** API v2 metrics (`views`, `engagedViews`, `APV`, `country`) exclude `Stayed to Watch` and `Qualified Monetization Views` (marked `[Studio manual paste]` or `Missing / API unavailable` when absent).",
        "",
        "## 1. Production & Pipeline Status",
        f"- **Published Queue IDs Recorded:** `{len(uploaded_hist)}`",
        f"- **Ready Stocked in Queue (`cloud_queue.json` + built-in):** `{len(ready_queued)}` (`{', '.join(ready_queued[:8])}`)",
        f"- **Upload Stagnation Check:** `{stagnation['stagnation_risk']}` ({stagnation['hours_since_last_upload']}h since last upload; {'; '.join(stagnation['causes'])})",
        "- **16:9 Watch-Hour Engine:** Transformative narrated mode ready (`compile_longform.py --original-commentary`; legacy un-narrated stitch still blocked)",
        "",
        "## 2. Channel Performance & Audience Mix",
        f"- **Public Channel Views:** `{_show(total_views)}` | **Subscribers:** `{_show(subs)}`",
        f"- **Engaged Views (Latest Window):** `{_show(engaged_28)}`",
        f"- **US Share (28d Analytics v2):** `{_show(geo.get('us_share_pct'), '%')}`",
        f"- **Channel Medians:** `{diag['channel_median_views']}` views | `{diag['channel_median_apv_pct']}%` APV",
        "",
        "## 3. Top vs Weakest Topics & Root-Cause Diagnosis",
        f"- **Best Performing:** `{best.get('title', 'Unavailable')}` (`{best.get('views', 0)}` views, `{best.get('apv_pct', 0)}%` APV)",
        f"- **Weakest (Sample >= 50 views):** `{weak.get('title', 'Unavailable')}` (`{weak.get('views', 0)}` views, `{weak.get('apv_pct', 0)}%` APV)",
        "",
        "| Video ID | Views | Dur | APV % | Subs / 1k views (API window) | Confidence | Diagnosis |",
        "|---|---:|---:|---:|---:|---|---|",
        *[
            f"| `{f['video_id']}` | `{f['views']}` | `{f['duration_sec']}s` | `{_show(f['apv_pct'] if f['apv_pct'] > 0 else None, '%')}` | `{_show(conversions.get(f['video_id']))}` | `{f['confidence']}` | {'; '.join(f['diagnoses'])} |"
            for f in sorted(diag["findings"], key=lambda x: x["views"], reverse=True)[:12]
        ],
        "",
        "## 4. 60/30/10 Learning Allocation & Next Experiments",
        f"- **60% Proven Formats:** {learn['next_batch_allocation_pct']['proven_formats_60']}",
        f"- **30% Related Experiments:** {learn['next_batch_allocation_pct']['related_experiments_30']}",
        f"- **10% New Concepts:** {learn['next_batch_allocation_pct']['new_concepts_10']}",
        f"- **Competitor Benchmarks Recorded:** `{len(comp.get('channels', []))}` channels (`public Data API v3 only; private retention unavailable`)",
        "",
        "## 5. YouTube Studio Earn (Never Estimated From Public API)",
        f"- **Subscribers Remaining to 1,000:** `{_show(monetization['remaining_subscribers'])}` (Current: `{_show(subs)}`)",
        f"- **Qualified Shorts Views (90d):** `{_show(monetization['qualified_shorts_views_90d'])}`",
        f"- **Valid Public Watch Hours (365d):** `{_show(monetization['valid_watch_hours_365d'])}`",
        *ig_block,
        *cohort_block,
        *two_eval_block,
    ]) + "\n"

    summary = {
        "total_views": total_views,
        "subscribers": subs,
        "ready_queued": len(ready_queued),
        "subs_per_1000_views": conversions,
        "stagnation": stagnation,
        "monetization": monetization,
        "learning_plan": learn,
        "diagnosis_count": len(diag["findings"]),
        "ig_followers": ig.get("followers"),
    }
    if write_files:
        (ROOT / "ANALYTICS_REPORT.md").write_text(md, encoding="utf-8")
        rep_dir = ROOT / "reports"
        rep_dir.mkdir(parents=True, exist_ok=True)
        (rep_dir / "DAILY_REPORT.md").write_text(md, encoding="utf-8")

    if notify:
        send_telegram_alert(
            f"Stick Nation | Latest recorded stats\n"
            f"Public views {_show(total_views)} | Subs {_show(subs)}/1,000 | US {_show(geo.get('us_share_pct'), '%')}\n"
            f"Studio Earn | 90d Shorts {_show(monetization['qualified_shorts_views_90d'])} | "
            f"365d hours {_show(monetization['valid_watch_hours_365d'])}\n"
            f"Ready Queue {len(ready_queued)} | {two_eval['decision']}\n"
            + _recap(vh, ah, datetime.datetime.now(datetime.timezone.utc))
        )
    return summary


def find_stagnant_title_candidates(videos: list[dict[str, Any]], rescued_ids: set[str], min_age_hours: float = 48.0, max_views: int = 200, now_utc: datetime.datetime | None = None) -> list[dict[str, Any]]:
    """Identify old, low-view Shorts using fatigued or weak FAQ titles suitable for one-time rescue."""
    from agents.studio_engine import build_metadata_candidates

    now = now_utc or datetime.datetime.now(datetime.timezone.utc)
    out: list[dict[str, Any]] = []
    weak_prefixes = (
        "why you should never", "what if", "what happens", "does ", "how ",
        "tilting back",
    )
    for v in sorted(videos, key=lambda item: int(item.get("views_v3") or item.get("views") or 0)):
        vid = str(v.get("video_id") or "")
        title = str(v.get("title") or "").strip()
        views = int(v.get("views_v3") or v.get("views") or 0)
        raw_ts = str(v.get("published_at") or "").strip()
        if not vid or not title or vid in rescued_ids or views >= max_views or not raw_ts:
            continue
        try:
            age_h = (now - datetime.datetime.fromisoformat(raw_ts.replace("Z", "+00:00"))).total_seconds() / 3600.0
        except Exception:
            continue
        low = title.lower()
        if age_h < min_age_hours or low.startswith("bro ") or (vid in {"Ezo2Xt80Aws", "vSExXJkAV8M"} and age_h < 336.0):
            continue
        if not (low.startswith(weak_prefixes) or len(title) > 52):
            continue
        cleaned = re.sub(r"\s*#shorts\b", "", title, flags=re.IGNORECASE).rstrip(" .?!…😵☕😱💀🩸🔥🥜🍉⚡🛗🫁🔴👁️🤏😬🧊🧂")
        cand_raw = build_metadata_candidates(cleaned, cleaned, pillar="Science")["selected_title"]
        cand = cand_raw[:44].rsplit(" ", 1)[0].rstrip(" .,-") if len(cand_raw) > 44 else cand_raw.rstrip(" .,-")
        if "#shorts" not in cand.lower():
            cand = f"{cand} #shorts" if len(cand) <= 60 else cand
        if cand.lower() != low:
            out.append({"video_id": vid, "old_title": title, "new_title": cand, "views": views, "age_hours": round(age_h, 1)})
    return out


def rescue_stagnant_titles(max_updates: int = 1, dry_run: bool = True) -> dict[str, Any]:
    """Safely rewrite stagnant >48h low-view titles once and record in memory/VIDEO_HISTORY.json."""
    vh_path = ROOT / "memory" / "VIDEO_HISTORY.json"
    vh = _load_json(vh_path, {})
    rescued = vh.get("title_rescues") or {}
    cands = find_stagnant_title_candidates(vh.get("live_published_videos") or [], set(rescued.keys()))
    planned = cands[:max(0, max_updates)]
    if dry_run or not planned:
        return {"ok": True, "dry_run": True, "candidates": planned}

    from upload_to_youtube import get_authenticated_service

    yt = get_authenticated_service()
    applied = []
    for item in planned:
        vid = item["video_id"]
        v_resp = yt.videos().list(id=vid, part="snippet").execute()
        rows = v_resp.get("items") or []
        if not rows:
            continue
        snip = dict(rows[0]["snippet"])
        snip["title"] = item["new_title"]
        if "#shorts" not in (snip.get("description") or "").lower():
            snip["description"] = f"{(snip.get('description') or '').strip()} #shorts".strip()
        yt.videos().update(part="snippet", body={"id": vid, "snippet": snip}).execute()
        rescued[vid] = {**item, "updated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
        applied.append(item)
    vh["title_rescues"] = rescued
    vh_path.parent.mkdir(parents=True, exist_ok=True)
    vh_path.write_text(json.dumps(vh, indent=2), encoding="utf-8")
    return {"ok": True, "dry_run": False, "applied": applied}


def main() -> None:
    p = argparse.ArgumentParser(description="Stick Nation Stage C Growth Intelligence Engine ($0)")
    p.add_argument("--sync-analytics", action="store_true", help="Pull 24h/72h/7d/28d YouTube Analytics & Data API v3")
    p.add_argument("--competitors", action="store_true", help="Fetch public competitor benchmarks via YouTube Data API v3")
    p.add_argument("--daily-report", action="store_true", help="Generate ANALYTICS_REPORT.md & reports/DAILY_REPORT.md")
    p.add_argument("--notify", action="store_true", help="Send concise summary alert to Telegram")
    p.add_argument("--rescue-titles", action="store_true", help="Preview (or with --apply-rescue, apply) low-CTR >48h title rescue")
    p.add_argument("--apply-rescue", action="store_true", help="Execute live YouTube title update for top stagnant candidate")
    args = p.parse_args()

    ran = False
    if args.sync_analytics:
        print(json.dumps(collect_analytics_suite(), indent=2))
        ran = True
    if args.competitors:
        print(json.dumps(fetch_public_competitors(), indent=2))
        ran = True
    if args.rescue_titles:
        print(json.dumps(rescue_stagnant_titles(max_updates=1, dry_run=not args.apply_rescue), indent=2))
        ran = True
    if args.daily_report:
        print(json.dumps(generate_daily_report(write_files=True, notify=args.notify), indent=2))
        ran = True
    if not ran:
        p.print_help()


if __name__ == "__main__":
    main()
