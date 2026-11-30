# CONTENT STRATEGY & 60-DAY MONETIZATION GROWTH PLAN (V2.0 + GRAVITAS)

## Primary Goal: YouTube Partner Program (YPP) Full Monetization
- **Target Thresholds:** `1,000` subscribers + (`10,000,000` qualified 90d Shorts views **OR** `4,000` annual public watch hours); Tier 1 unlocks at `500` subscribers + (`3M` 90d Shorts views **OR** `3,000` watch hours).
- **Honest Assessment:** At the early baseline (`1,233` views, `7` subs), hitting `10M` Shorts views in 60 days requires lifting `stayed_to_watch` from `40%–45%` to `>=70%` and capturing breakout Shorts (`50k–1M+` views) OR combining Shorts discovery with original `16:9` Watch-Hour deep dives (`4,000` hours is ~`200x` lower volume risk and higher RPM once monetized). Zero fake views or bots ever.

## Dual-Engine Content & Distribution Architecture
1. **Engine A — US Shorts Feed Velocity (`17–28s`, `01:00` & `17:00 UTC`):**
   - **Audience:** United States (`en-US`, plain visual American English — zero clinical jargon).
   - **Brand Identity:** White-head (`#FFFFFF` + black outline) B&W stickman on `#FAFAFA` stages with `#FF3B30` red, `#2563EB` blue, `#EAB308` yellow focal cues via `ZackStickmanShort` (`--visual-style bw`, 2-word punch captions).
   - **Hook Formula:** Frame-0 mistake/curiosity action + story titles (`Bro Mixed...`, `72 Hours Awake...`, `#shorts`), blocking consecutive `"Never"` / `"Why You Should NEVER"` templates (`validate_ypp_compliance`).
   - **Duration Rule:** Keep Shorts strictly in **`17–29s`** (`<35s` Shorts averaged **`90.09%` APV** vs **`40.12%`** for `>35s`).
2. **Engine B — Shorts -> Original 16:9 Watch-Hour Funnel (Optional Scale Track):**
   - Plain stitched Shorts compilations stay blocked (`compile_longform.py` `--allow-legacy-stitch` guard). Any future `16:9` upload must feature original `16:9` narrative commentary and deep-dive explanations linking related Shorts.

## Live Trend & 60/30/10 Continuous Learning Loop
- Harvest real US Science & Tech trends via `studio_engine.py --trending` (`YouTube Data API v3` `mostPopular` US Category 28) + competitor structure checks (`growth_intelligence.py --competitors`).
- Maintain **60%** proven mistake-hook formats, **30%** single-variable tests (`EXP-001` B&W Vector vs Dark Hybrid, `EXP-002` `17–20s` vs `24–28s`, `EXP-003` story titles), **10%** new trend pillars.
- Trigger `analyze_stagnation()` automatically whenever `>= 36h` elapses between uploads or title repetition occurs.
