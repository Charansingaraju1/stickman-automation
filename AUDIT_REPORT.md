# StickNation — Phase 1 Complete Repository, Policy & Performance Audit Report

- **Audit Date:** 2026-11-29 (`HEAD` at `2c837eb`)
- **Repository:** `Charansingaraju1/stickman-automation` (`stickman-daily`)
- **Channel:** `The Stick Nation` (`@StickNationDaily`, Channel ID `UCEg6_uGfdPwTKVCsmWF23Sw`, Country: `US`)
- **Methodology:** Strictly separated **Verified Findings** (directly inspected source files, CI API outputs, official Google Help documentation summaries, live YouTube Data API v3, and live YouTube Analytics API v2) from **Assumptions / Unknowns**.

---

## 1. Executive Summary & Live Channel Telemetry

| Metric | Live Data API v3 (`2026-11-29`) | Live Analytics API v2 (`2026-11-01..2026-11-29`) | Studio Paste (`2026-11-29`) | Notes |
|---|---:|---:|---:|---|
| **Published Public Videos** | `11` | `10` with rows (`rMFGRzAEFzc` <48h lag) | `12` uploaded (`1` deleted dup) | 1 duplicate Hangnail previously deleted |
| **Total Views** | `1,218` | `1,182` | `1,214` | Analytics API lags public counter by ~24–48h |
| **Engaged Views** | N/A (`v3`) | `501` | `506` | ~`42.4%` engaged-to-view ratio |
| **Watch Time** | N/A | `199` min (`3.32` hours) | `3.37` hours | vs `3,000` / `4,000` hrs annual long-form gate |
| **Subscribers** | `7` | `+7` gained / `0` lost | `7` net | vs `500` (Tier 1) & `1,000` (Full YPP) |
| **Avg % Viewed (Channel)** | N/A | `61.53%` (`21s` AVD) | N/A | Skewed by `wbI9xb7hWdw` (`204.29%` APV) |
| **Stayed-to-Watch (7d)** | Not in API v2 | Not exposed in API v2 | `40.4%` (down from `51.9%`) | `~59.6%` swipe away in opening seconds |
| **US Share (Views)** | Channel country `US` | `633 / 1,182` (`53.6%` API views, `274` engaged) | N/A | Secondary: `PH` (`86`), `IN` (`60`) |
| **Traffic Source Mix** | N/A | `SHORTS` `1,059` (`89.6%`), `YT_SEARCH` `101` (`8.5%`) | `87.6%` Shorts feed | `SUBSCRIBER` views = `2` (`0.17%`) |

### Per-Video Live Breakdown (Merged `v3` + `Analytics v2`)

| Video ID | Published (UTC) | Duration | Views (`v3`) | API Views / Engaged | AVD / APV | Likes / Comm / Subs | Hook Pattern & Audit Note |
|---|---|---:|---:|---:|---:|---:|---|
| `YMyQIyYzmb8` | `2026-11-18T22:00Z` | `34s` | `474` | `471` / `229` | `20s` / `60.97%` | `13` / `0` / `+1` | **Winner:** character mistake opener (`Bro Thought It Was a Mint…`), `44.8%` stayed |
| `8x8oMuuP1Xo` | `2026-11-22T22:38Z` | `41s` | `240` | `236` / `94` | `20s` / `49.68%` | `10` / `0` / `+3` | Drop at `0:05–0:08` from jargon (`muscular walls` / `hydrostatic pressure`) |
| `lS36-QgDdaU` | `2026-11-26T02:19Z` | `31s` | `148` | `141` / `56` | `18s` / `59.06%` | `5` / `0` / `0` | Repeated `"Why You Should NEVER..."` template |
| `sMLHuAr5B4c` | `2026-11-25T03:06Z` | `27s` | `104` | `92` / `27` | `19s` / `71.31%` | `1` / `0` / `0` | High APV (`71.31%`), repeated `"Why You Should NEVER..."` prefix |
| `wbI9xb7hWdw` | `2026-11-23T14:35Z` | `30s` | `75` | `73` / `25` | `61s` / **`204.29%`** | `3` / `1` / `+2` | **Massive loop outlier** (`2x` replay), choked early by opening swipe-away |
| `ziXzB6sojZ4` | `2026-11-23T03:02Z` | `58s` | `70` | `68` / `27` | `17s` / **`30.57%`** | `2` / `0` / `0` | Way too long (`58s`), steep mid-video abandonment |
| `eFCxWborPBg` | `2026-11-25T01:12Z` | `28s` | `57` | `55` / `21` | `15s` / `54.80%` | `2` / `0` / `0` | Repeated `"Why You Should NEVER..."` prefix |
| `P02Qlwz36F0` | `2026-11-27T02:19Z` | `30s` | `40` | `38` / `19` | `15s` / `53.23%` | `3` / `0` / `0` | Repeated `"Why You Should NEVER..."` prefix (`54.1%` stayed in Studio) |
| `rMFGRzAEFzc` | `2026-11-28T11:11Z` | `20s` | `8` | lag (<48h) | N/A | `1` / `1` / `0` | Recent remake (`containsSyntheticMedia` returned `None` on `v3` status check) |
| `r-SSMRjYM9Q` | `2026-11-18T01:00Z` | `32s` | `5` | `4` / `1` | `4s` / `14.75%` | `2` / `0` / `0` | No `#shorts` tag in title/weak feed entry (`14.75%` APV) |
| `PjzvXx2s7uI` | `2026-11-19T22:00Z` | `30s` | `3` | `1` / `0` | `0s` / `0%` | `1` / `0` / `0` | Duplicate hangnail upload after cleanup |

---

## 2. Verified Policy & YPP Reality Check (`support.google.com`)

1. **Tiered YPP Eligibility (Official YouTube Documentation):**
   - **Tier 1 (Fan Funding / Shopping — NO ad-revenue sharing):** `500` subscribers + `3` valid public uploads in 90 days + (`3,000` qualified public watch hours in 12 months **OR** `3,000,000` qualified Shorts views in 90 days).
   - **Tier 2 (Full YPP — Ads & YouTube Premium revenue sharing):** `1,000` subscribers + (`4,000` qualified public watch hours in 12 months **OR** `10,000,000` qualified Shorts views in 90 days).
   - **Mandatory Channel Baseline:** Clean compliance with monetization policies, supported region, 0 active Community Guidelines strikes, 2-Step Verification enabled, Advanced Features unlocked, linked AdSense account.
2. **YouTube "Inauthentic Content" Policy (Renamed from "Repetitious Content"):**
   - Flooded, mass-produced, templated slideshows/TTS videos or synthetic personas explaining sensitive health/medical topics without genuine original creative vision and human oversight are flagged **regardless of whether synthetic media disclosure is checked**.
   - **Direct impact on this repo:** Both repeating `"Why You Should NEVER..."` openings (`4/11` published Shorts) AND stitching already-published Shorts into blurry `16:9` compilations (`renderers/compile_longform.py`) carry **HIGH Inauthentic Content rejection risk**.

---

## 3. Codebase, Workflow & Content Findings (With Evidence)

| ID | Severity | Area | Verified Finding & Evidence | Recommended Fix | Priority |
|---|---|---|---|---|---|
| **AUD-01** | **CRITICAL** | Policy / Long-Form (`renderers/compile_longform.py`, `.github/workflows/weekly_compilations.yml`) | `compile_longform.py` concatenates existing 9:16 `videos/*.mp4` over blurred background (`L97-L120`) without new educational narration/framing. Violates V2.0 Section 22 & triggers YouTube **Inauthentic Content** rejection risk. Also `compilation_history.json` does not exist in repo yet. | Disable auto-publish on simple stitcher; convert long-form workflow into original multi-chapter `16:9` deep-dives with fresh intro/transitions/voiceover commentary before enabling `compile_longform.py --publish`. | **P0** |
| **AUD-02** | **HIGH** | Visual Identity (`src/components/Stickman.tsx`, `src/CloudShort.tsx`, `renderers/cloud_short_factory.py`) | Section 6 defines: *"Black stickman body. White round head. Clean white, black, and gray environments + selective red/blue/yellow accents."* Currently: `Stickman.tsx:394-399` draws `fill="#000000"` black head; `cloud_short_factory.py` + `CloudShort.tsx` render dark-navy `#090D16` full-bleed AI JPGs; newly added `ZackStickmanShort.tsx` (`#FAFAFA` canvas) is registered in `Root.tsx` but not wired into `cloud_short_factory.py`. | Update `Stickman.tsx` with configurable/default white round head + black stroke/body on `#FAFAFA`/`#F3F4F6` neutral scenes and selective `#FF3B30` red / `#2563EB` blue / `#FACC15` yellow accents; wire `ZackStickmanShort` into factory behind clean A/B flag. | **P1** |
| **AUD-03** | **HIGH** | Viral Hook & Retention (`renderers/cloud_short_factory.py:68-268`, `renderers/short_builder.py:39-86`) | `CLOUD_PROFILES` (`nosebleed_tilt`, `stay_awake`, `reaper_water`, `hotel_kettle`, `bleach_vinegar`, `grease_fire`, `superglue_shirt`) open with `"Stop..."` or `"Never..."` lecture lines rather than `0–2s` funny stickman scenarios (`YMyQIyYzmb8` proof). `short_builder.py` `mentos_cola` (`L86`) still hardcodes failing `en-US-AndrewMultilingualNeural`, and `fish_bone`/`qtip_ear` still contain banned clinical jargon (`esophagus`, `PHARYNGEAL`, `CERUMEN IMPACTION`). | Refactor queued scripts in `cloud_short_factory.py` & `short_builder.py` to open `0–2s` on stickman mistake action (`20–29s` total), enforce plain 5th-grade speech through `0:05–0:15`, and replace `AndrewMultilingualNeural`. | **P0** |
| **AUD-04** | **HIGH** | Repo Size & Binary Bloat (`.git/`, `videos/`, `public/`) | `.git` is `272.9 MB` (`729` objects) and `videos/` holds `43.23 MB` (`14` files) while all 4 CI workflows clone with `fetch-depth: 0` (`daily_shorts.yml:20`, `cloud_auto_stock.yml:25`, `weekly_compilations.yml:19`, `render_short.yml:26`). `cloud_auto_stock.yml` commits new MP4s directly to `main`, causing unbounded repo growth. | Stop committing rendered `.mp4`s long-term to git history; switch workflows that don't need full history to `fetch-depth: 1`, store intermediate renders in GitHub Actions Artifacts / Releases, and prune published MP4 binaries from repo working tree once verified live. | **P1** |
| **AUD-05** | **HIGH** | Quality Control Gate (`agents/studio_engine.py`, `agents/run_agents.py`) | V2.0 Section 16 requires a `100`-point per-video QC rubric (`>= 85/100`: Hook 20, Storytelling 15, Visual 15, Originality 15, Science 15, Audio 10, Captions/Tech 10) + per-video JSON QC report + independent check. Currently `studio_engine.py:166-216` only runs `ffprobe` + `silencedetect` and `run_agents.py` only checks text regexes. | Implement Section 16 unified 100-pt QC scorer + `reports/qc/<id>.json` generator, subtitle-vs-audio duration/overlap check, and distinct-critic separation before upload eligibility. | **P1** |
| **AUD-06** | **MEDIUM** | Research Engine & Fact-Checking Weights (`agents/studio_engine.py:17-75`, `96-119`) | `TOPIC_WEIGHTS` uses 8 legacy keys (`opening_hook: 20, curiosity: 20...`) and a static 30-tuple list `SEED_CONCEPTS` instead of V2.0 Section 7's 6 weights (`Curiosity: 25, Visual Storytelling: 20, Originality: 15, Audience Relevance: 15, Evidence & Factual Reliability: 15, Story Payoff: 10`), multi-source authorized feeds (`YouTube Data API v3`, public trends/publications), `topic_history.json` dedup, and NASA/NIH/CDC source citation records. | Align `TOPIC_WEIGHTS` to exact 25/20/15/15/15/10 V2.0 rubric, add `YouTube Data API v3` public trend/competitor research & `sources` ledger enforcement (no fabricated trends), and enforce dedup against published + queued topics. | **P1** |
| **AUD-07** | **MEDIUM** | Scheduling, Retry & Idempotency (`daily_shorts.yml`, `upload_to_youtube.py`, `upload_to_instagram.py`) | `daily_shorts.yml` uses `0 15,22 * * *` (not Section 17 US test slots `0 1 * * *` & `0 17 * * *`), lacks `concurrency:` groups, uses `python-version: '3.10'` vs local `3.15`, has no exponential backoff / quota counter / YouTube `publishAt` scheduling, `upload_video()` retries blindly if response ambiguity happens, `ig_uploaded_history.json` is absent, and `rMFGRzAEFzc` showed `synth=None` on `v3` status despite `contains_synthetic_media: true`. | Add workflow `concurrency:`, align crons on approval (`0 1 * * *` & `0 17 * * *`), support YouTube scheduled `publishAt`, add upload lock/idempotency ledger + exponential backoff + explicit `v3` `status` check (`containsSyntheticMedia` verification), and align Python `3.12`/`3.13`. | **P1** |
| **AUD-08** | **MEDIUM** | Automated Analytics Loop (`agents/studio_engine.py`, CI workflows) | Live Analytics API v2 now works locally (`ANALYTICS_EXIT:0` after Cloud Console enablement), yet **no scheduled GitHub Action pulls 24h/72h/7d/28d analytics** automatically, tracks `ANALYTICS_REPORT.md` / experiment windows (`EXP-001`..`EXP-005`), or compares new videos against channel median (`199` mins, `61.53%` APV). | Add scheduled read-only `analytics_sync.yml` (24h/72h/7d/28d windows + daily Telegram/Markdown report) using `YOUTUBE_TOKEN_JSON` secret once user syncs local `token.json` to GitHub. | **P2** |
| **AUD-09** | **MEDIUM** | Security Hygiene (Git history + Secrets sync + Cloudflare `GH_TOKEN`) | `HEAD` is clean (`audit_security()` = `ok: True`, `BOT_TOKEN` moved to `.env` and Cloudflare Secret). **Residual Risks:** (a) prior git commits contain old rotated Telegram token; (b) GitHub Secret `YOUTUBE_TOKEN_JSON` still holds pre-analytics token until user updates it from local `token.json`; (c) GitHub Secret `TELEGRAM_BOT_TOKEN` & Cloudflare `GH_TOKEN` await confirmation. | Verify GitHub Secrets sync (`YOUTUBE_TOKEN_JSON`, `TELEGRAM_BOT_TOKEN`), optionally bind fine-grained `GH_TOKEN` to Cloudflare for `/upload` dispatch; consider BFG/filter-repo history scrub only with explicit user approval. | **P0** |

---

## 4. Assumptions & Missing Access / Data Inventory

- **Assumptions Clearly Labeled:**
  - Exact failure traceback of earlier scheduled GitHub Actions runs `46170835330`, `46096196258`, and `46190295554` is inferred from commit timestamps & failing step names (`cloud_auto_stock` Step 7 -> fixed by `8056fba` OAuth lazy import; `agents_pipeline.yml` Step 4 -> likely LLM schema/API failure before `8651a8d`), because raw GitHub Actions job logs require authenticated `gh` CLI login (`gh auth status` failed).
  - YouTube Studio "Stayed to watch" (`40.4%` 7d) and 90-day "Qualified Monetization Views" are **not returned by YouTube Analytics API v2**; those figures come strictly from the channel owner's manual Studio paste.
- **Missing Integrations / Approvals Required:**
  - `gh` CLI authentication on local workstation (needed if automated GitHub log inspection or secret management is desired).
  - Sync of newly authorized local `token.json` (which now has all 4 scopes) -> GitHub Repo Secret `YOUTUBE_TOKEN_JSON`.
  - Confirmation of `TELEGRAM_BOT_TOKEN` in GitHub Repo Secrets and keeping `vars.AUTO_PUBLISH_ENABLED` unset/`false` until a development-branch test batch passes QA (`>= 85/100`).

---

## 5. Priority Implementation Roadmap (Pending Approval for Dev Branch)

1. **Stage A (Policy & Risk Containment — `dev/v2-foundation` branch):** Halt naive stitching in `compile_longform.py`, rotate/confirm GitHub Secrets sync, fix `Stickman.tsx` visual identity (`White round head, Black body`, clean `#FAFAFA`/gray background + Red/Blue/Yellow selective accents) and wire `ZackStickmanShort` into factory.
2. **Stage B (Research, Script, Subtitle & 85/100 QC Engine):** Update `studio_engine.py` weights to `25/20/15/15/15/10`, add authorized YouTube Data API v3 competitor & US trend collector + source citation validator, upgrade `CLOUD_PROFILES` & `short_builder.py` hooks/voices (`20–29s`, `0–2s` character mistake, 0 jargon), and build deterministic 100-pt QC gate (`>= 85/100`).
3. **Stage C (CI Workflows, Analytics Loop & Binary Decoupling):** Create `analytics_sync.yml` + `DAILY_REPORT` generator + root-cause diagnosis engine, add workflow concurrency/backoff/idempotency + YouTube `publishAt` support + US cron test windows (`0 1 * * *`, `0 17 * * *`) behind explicit dry-run verification.
