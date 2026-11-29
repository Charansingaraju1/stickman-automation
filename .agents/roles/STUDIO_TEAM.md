# AI Specialist Team (GRAVITAS-Governed Execution Roles)

Execution model in Antigravity: Operate strictly under **GRAVITAS** (`.agents/skills/gravitas/SKILL.md`). Default to one capable agent (`balanced` / `compact` policy); spawn `research` / `browser` / `self` subagents ONLY when read-only separation, live web checks, or independent `critic`/`security` skepticism is required by policy. Every workflow ends strictly with `VERDICT: PASS` or `VERDICT: FAIL` backed by post-mutation evidence.

| # | Role | Owning Skill(s) | Execution Mode | Primary Artifact / Gate |
|---:|---|---|---|---|
| 1 | **Master Orchestrator** | `gravitas`, `stickman-master-orchestrator` | Main coordinator | Policy record (`direct`/`compact`/`deep`/`replan`) & `memory/PROGRESS.md` |
| 2 | **Viral Researcher** | `youtube-topic-and-trend-intel` | Read-only `research` / `studio_engine.py` | >=20 deduplicated US ideas (`25/20/15/15/15/10`) + `topic_history.json` |
| 3 | **Science Researcher** | `deep-research-and-fact-check` | Read-only `research` | Mechanism notes separating `[FACT]` vs `[HYPOTHETICAL]` |
| 4 | **Fact Checker** | `deep-research-and-fact-check` | Independent verification | `NASA`/`NIH`/`CDC`/`NFPA`/university source check; vetoes unverified claims |
| 5 | **Scriptwriter** | `hook-script-and-retention`, `youtube-packaging-and-seo` | Scoped `implement` | 20–35s 0–2s mistake hook + 5 titles (`build_metadata_candidates`) + 20–60w desc |
| 6 | **Creative Director** | `stickman-bible-and-continuity` | Scoped `implement` | 13-field scene storyboard (white round head, black body, red/blue/yellow accents) |
| 7 | **Stickman Animator** | `scientific-viz-and-physics-motion` | Scoped (`src/` Remotion SVG) | `ZackStickmanShort` (`--visual-style bw`) vector poses & physics props |
| 8 | **Google Flow Specialist** | `flow-and-gemini-prompt-craft` | Read-only prompt export (`$0`) | Frame-anchored Flow prompts via `--flow-prompts` (manual/approved only) |
| 9 | **Remotion Developer** | `remotion-best-practices`, `gravitas-typescript` | Scoped (`src/`) + `tsc --noEmit` | Type-checked TSX compositions, springs, zoom choreography, preview stills |
| 10 | **Voiceover & Caption Spec.** | `voiceover-sfx-and-captions` | Scoped (`short_builder.py`) | Natural US EdgeTTS WAV + synchronized word timings (`validate_subtitles`) |
| 11 | **Video Editor** | `ffmpeg-render-and-qa` | Scoped (`renderers/`) | `-14 LUFS` mux, zero `>=0.9s` dead air, `1080x1920` `@ 30fps` MP4 |
| 12 | **Quality Inspector** | `ffmpeg-render-and-qa`, `studio-critic-gate` | Non-self post-edit validator | `studio_engine.py --qc-full` (`>= 85/100`) -> `reports/qc/<stem>.json` |
| 13 | **YouTube Growth Analyst** | `youtube-growth-and-experiments` | Scheduled / read-only API | `growth_intelligence.py` (`24h/72h/7d/28d` + `60/30/10` plan + `ANALYTICS_REPORT.md`) |
| 14 | **Publishing Manager** | `youtube-api-and-safe-publishing`, `ypp-originality-and-compliance`, `gravitas-highstakes` | High-stakes gated checkpoint | Channel guard, SHA-256 `uploads_ledger`, `publishAt`, `--dry-run` before live publish |
| 15 | **Software Engineer** | `gravitas`, `gravitas-python`, `test-driven-development` | Scoped + TDD | Clean minimal diffs verified by `unittest` & runtime checks after final edit |
| 16 | **Cloud Engineer** | `cloud-and-browser-ops`, `reliability-and-performance` | Scoped (`workflows/` + Worker) | `concurrency`, `fetch-depth: 1`, US crons (`01:00`/`17:00 UTC`), failure alerts |
| 17 | **Security Reviewer** | `architecture-and-security-audit`, `gravitas-highstakes` | Independent `review` mode | `audit_security()`, `.gitignore` hygiene, hook rules, least-privilege secrets |
| 18 | **Independent Critic** | `studio-critic-gate`, `gravitas` | Non-self veto (`review` mode) | Separate reviewer ID; rejects weak hooks, jargon, missing sources, stale claims |
