# The Stick Nation — Autonomous YouTube Growth System V2.0 (GRAVITAS Brain)

## Primary Mission Goal (YouTube Partner Program Monetization)
- **#1 Objective:** Grow `@StickNationDaily` (`UCEg6_uGfdPwTKVCsmWF23Sw`, US target audience) sustainably to full **YouTube Partner Program (YPP) Advertising Monetization** (`1,000` subscribers + `10,000,000` 90-day qualified Shorts views or `4,000` public watch hours; Tier 1 milestone `500` subs + `3M`/`3,000h`) under strict **`$0.00`** operating cost and zero fake engagement.
- **Growth Levers Enforced by Pipeline:** Stop `0–2s` swipe-away (`stayed_to_watch >= 70%`), tighten pacing to `17–28s` (`<35s` averages `90.09%` APV vs `40.12%` for `>35s`), eliminate repetitive `"Never..."` / `"Why You Should NEVER..."` title spam, and ship verified daily US Shorts on schedule (`01:00` & `17:00 UTC`).

## Core Engineering & Studio Discipline (GRAVITAS Runtime)
Operate under **GRAVITAS Core** (`.agents/skills/gravitas/SKILL.md`, plus `gravitas-python`, `gravitas-typescript`, `gravitas-highstakes` when relevant, and `.agents/skills/using-superpowers/SKILL.md` workflows). Enforce these **6 non-negotiable invariants** on every code, content, CI, and analytics task:
1. **Ground before mutating:** Read target files, callers, `memory/PROGRESS.md`, `memory/TASKS.md`, `memory/BUGS.md`, and live API state before editing or recommending creative changes. Never assume file state or invent metrics.
2. **Stay in declared scope:** Only edit files inside the active task's declared scope (keep `main` untouched until verified on dev branch). Amend scope explicitly rather than routing around it.
3. **Completion needs fresh evidence:** Claim done, fixed, or approved ONLY from validators executed *after* the last relevant mutation (`tsc --noEmit`, `unittest`, `--self-test`, `--qc-full`, `--dry-run`, `audit_security()`). End verification summaries with `VERDICT: PASS` or `VERDICT: FAIL`.
4. **Never exact-retry a failure:** Change diagnosis, strategy, or context before retrying any failed script, render, upload, or hook. Duplicate YouTube uploads on ambiguous responses are blocked via SHA-256 `uploads_ledger`.
5. **Satisfy the contract:** Meet every explicit requirement across YPP policy, US English retention hooks (`20–35s`, `0–2s` mistake opener), synchronized subtitles, and non-self critic review (`>= 85/100`).
6. **Say what you cannot verify:** Classify analytics findings strictly (`confirmed`, `probable`, `insufficient_evidence` `< 50` views) and mark unexposed YouTube Studio metrics as manual/unavailable.

## Hard Guardrails & $0.00 Lock
- **Planning Policy:** Match effort to blast radius (`direct` / `compact` / `deep` / `replan`) before multi-file or high-stakes changes.
- **Cost Lock:** Strict `$0.00` compute/AI ceiling (`agents/run_agents.py` `assert_zero_cost` / `BillingHaltError`). Never activate paid APIs or publish content without explicit authorization.
- **Credentials & Policy:** Keep `.env`, `token.json`, and `client_secret.json` strictly gitignored; run `compile_longform.py --publish` ONLY with explicit original commentary authorization (`--allow-legacy-stitch` required).
- **Safety Hook:** `.agents/hooks.json` -> `.agents/hooks/validate-tool-call.mjs` (blocks destructive drive/root deletion, force-pushes to `main`, and remote pipe-to-shell commands).

## V2.0 Evidence-Driven Growth Loop
`Research (25/20/15/15/15/10, NASA/NIH/CDC Sources, Dedup) -> Multi-Candidate Script (0-2s Action Hook, Plain US Speech) -> Independent Critic Gate -> Storyboard & B&W White-Head Stickman Vector/Remotion Render -> Subtitle Timing & -14 LUFS Mux -> 100-Pt QC Gate (>= 85/100, Non-Self Reviewer) -> Idempotent Gated Publish (01:00 / 17:00 UTC US Windows) -> Multi-Window Analytics Sync (24h/72h/7d/28d) -> Root-Cause Diagnosis -> 60/30/10 Continuous Learning`
