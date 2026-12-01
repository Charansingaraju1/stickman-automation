# CHANGELOG — StickNation Autonomous YouTube Growth System

## [2.0.0 — `dev/v2-foundation`] — 2026-11-29

### Stage A — Policy Containment & Visual Brand Foundation (`6b5fc9c`)
- **CI Safety:** Updated `.github/workflows/daily_shorts.yml` to US audience test windows (`0 1 * * *`, `0 17 * * *`), added workflow `concurrency`, Python 3.12, and non-fatal `Check runner location` (`ipinfo.io`).
- **YPP Long-Form Guard:** Blocked `renderers/compile_longform.py` `--publish` by default (`--allow-legacy-stitch` required) at entry of `build_compilation()`.
- **Stickman Visual Identity:** Added `whiteHead` (`#FFFFFF` + black outline) to `src/components/Stickman.tsx` and `#FAFAFA` stage to `src/ZackStickmanShort.tsx`; visually verified rendered still `out/zack_bw_pilot_preview.png`.
- **Voice, Hooks & Research Engine:** Fixed `mentos_cola` voice in `renderers/short_builder.py`, upgraded 7 `CLOUD_PROFILES` to 0–2s character-mistake hooks, aligned `TOPIC_WEIGHTS` (`25/20/15/15/15/10`), added `QC_WEIGHTS` / `score_video_qc()` (`--qc-full`), and added `publishAt` + pre-upload channel check in `upload_to_youtube.py`.

### Stage B & C — Intelligence Loop, Subtitle/Title Gates & CI Hardening
- **Packaging & Subtitles (`agents/studio_engine.py`):** Added `validate_subtitles()`, `build_metadata_candidates()` (5 titles, 20–60w description, 3–5 hashtags), `record_approved_topic()`, and non-self critic check (`reviewer_id`) in `score_video_qc()`.
- **Vector Factory Mode (`renderers/cloud_short_factory.py`):** Added `--visual-style {cloud,bw}` supporting `ZackStickmanShort` B&W renders plus mandatory `validate_subtitles()` + `score_video_qc()` before queuing.
- **Growth Intelligence Engine (`agents/growth_intelligence.py`):** Added multi-window (`24h/72h/7d/28d`) Analytics v2 + Data API v3 sync, public competitor benchmarking (`@ZackDFilms`, `@Vsauce`, `@MinutePhysics`), root-cause diagnosis (`confirmed`/`probable`/`insufficient_evidence`), `60/30/10` learning plan, 60-day YPP progress calculator, and `ANALYTICS_REPORT.md` / `reports/DAILY_REPORT.md` generator.
- **Upload & Workflow Hardening (`upload_to_youtube.py`, `upload_to_instagram.py`, `.github/workflows/`):** Added SHA-256 `uploads_ledger` ambiguous-response verification, daily YouTube quota guard (`YT_DAILY_QUOTA_LIMIT`), exponential backoff for idempotent calls, new `analytics_sync.yml`, disabled scheduled `weekly_compilations.yml` cron, switched CI checkouts to `fetch-depth: 1`, `python-version: '3.12'`, `concurrency` groups, artifact uploads, and failure alerts.
- **Documentation & Tests:** Added `memory/MONETIZATION_ROADMAP.md`, `memory/QUALITY_CONTROL.md`, `memory/POLICY_COMPLIANCE.md`, `CHANGELOG.md`, `ANALYTICS_REPORT.md`; updated `memory/ARCHITECTURE.md`, `memory/COST_TRACKER.md`, `memory/PROGRESS.md`, and expanded `tests/test_studio_engine.py`.

### GRAVITAS Brain & Growth Strategy Reframe
- **Project Skills:** Added `.agents/skills/gravitas`, `gravitas-highstakes`, `gravitas-python`, and `gravitas-typescript` (`udaysharmadev/Gravitas @ e0d22cd`).
- **Workspace Brain & Strategy Sync:** Reframed `AGENTS.md`, `agents/prompts.py`, `.agents/roles/STUDIO_TEAM.md`, `.agents/skills/stickman-master-orchestrator/SKILL.md`, `memory/CONTENT_STRATEGY.md` (60-day V2.0 plan), `memory/DECISIONS.md` (`ADR-005`), `.agents/hooks/validate-tool-call.mjs`, and `agents/run_agents.py` around GRAVITAS's 6 invariants and post-mutation verification hierarchy.

### YPP Monetization Pipeline Upgrade & Automated Publishing Activation (`2026-11-30`)
- Anchored primary project mission on YPP Tier 2 (`1,000` subs + `10M` Shorts / `4,000h` Dual-Engine strategy) across `AGENTS.md`, `memory/PROJECT.md`, `memory/CONTENT_STRATEGY.md`, `memory/MONETIZATION_ROADMAP.md`.
- Upgraded `cloud_queue.json` & `renderers/cloud_short_factory.py` titles/queue order (`bleach_vinegar_gas` `17.27s` first) and tightened `src/ZackStickmanShort.tsx` captions to 2-word bursts.
- Added `fetch_live_us_trending_topics()` (`--trending`) in `agents/studio_engine.py`, `analyze_stagnation()` in `agents/growth_intelligence.py`, pre-upload `inspect_video_qc()` + `#shorts`/anti-repetition gates in `upload_to_youtube.py`, and switched `.github/workflows/daily_shorts.yml` to live US slots (with `AUTO_PUBLISH_ENABLED=false` opt-out kill switch) and `.github/workflows/cloud_auto_stock.yml` to `--visual-style bw`.

### Cloudflare Worker CDN Queue Fix, HTTP 429 Resilience & Workflow Failure Alerts (`2026-12-01`)
- Fixed intermittent empty `readyOnDeck` in `cloudflare_worker/worker.js` by replacing rate-limited GitHub REST API `/contents/videos` calls with CDN `HEAD` checks on raw file URLs, added shared `dispatchWorkflow()` across `/upload`, `/sync`, `/stock`, `/agents` with clear `GH_TOKEN` setup guidance, and deployed live to `sticknation-bot` while preserving `BOT_TOKEN`.
- Updated `agents/run_agents.py` so HTTP `429` rate limits on GitHub Models fall back deterministically instead of falsely firing `BillingHaltError` (reserved for `402`/billing), added Telegram failure alerts to `cloud_auto_stock.yml` and `render_short.yml`, and added regression tests in `tests/test_studio_engine.py`.
- Added `google-api-python-client google-auth-oauthlib google-auth-httplib2` to `agents_pipeline.yml`, moved `MediaFileUpload` import after size/idempotency validation in `upload_to_youtube.py`, and fixed `Notify Failure on Telegram` `if: failure()` expressions across all 5 workflows so failure alerts actually fire.

### Ask Studio Retention Optimization & Frame-0 Motion Fix (`2026-12-01`)
- Recorded full Ask Studio swipe/drop telemetry in `memory/ANALYTICS_HISTORY.json` and regenerated `ANALYTICS_REPORT.md`.
- Eliminated static Frame-0 character freeze across `Stickman.tsx`, `ZackStickmanShort.tsx`, and `CloudShort.tsx`, separated walk-cycle arms from torso collapse, moved `ZackStickmanShort` captions cleanly below the ground line (`bottom: 270`, visually verified via extracted JPG frames), rewrote `CLOUD_PROFILES` opening beats to active first-person POV lines, shortened all queued titles to `<38`-char `"Bro..."` story hooks, and re-rendered `stay_awake`, `hotel_kettle`, and `knuckle_cracking` in dynamic B&W (`qc=100/100`).
- Added `0.20s` SFX-first voice delay in `short_builder.py`, Frame `0–15` kinetic speed lines + `1.15x` zoom punch in `ZackStickmanShort.tsx`, new `illusion` fixation target prop in `StickmanPhysicsStage.tsx`, `4` non-warning viral `CLOUD_PROFILES` (`afterimage_dot`, `elevator_jump`, `hold_breath_passout`, `foil_microwave`), `1/day` calibration cron in `daily_shorts.yml`, and built `stickman_afterimage_dot_bw.mp4` (`17.76s`, `qc=100/100`).
- Added bespoke animated SVG object props (`sleep` espresso/bolt, `microwave` plasma sparks, `elevator` shaft drop, `kettle` boiling heating coil) in `StickmanPhysicsStage.tsx`, hardened `send_telegram_alert` (`25s` + retry) & `run_agents.py` HTTP `429` retry, built & visually verified `stay_awake`, `elevator_jump`, `foil_microwave`, `hotel_kettle`, and `hold_breath_passout` (`qc=100/100`), prioritized all v2.2 non-warning & bespoke-prop B&W Shorts at the head of `cloud_queue.json`, and added contract tests in `tests/test_studio_engine.py`.
