---
name: stickman-master-orchestrator
description: GRAVITAS-governed end-to-end controller for The Stick Nation V2.0 Studio ($0). Enforces grounded recon, task scope, post-mutation evidence gates (tsc, unittest, --qc-full >=85, --dry-run), and continuous analytics learning.
---

# Stickman Master Orchestrator (GRAVITAS Runtime)

## Governing Invariants (`.agents/skills/gravitas/SKILL.md`)
1. **Ground before mutating:** Read `memory/PROGRESS.md`, `memory/BUGS.md`, `ANALYTICS_REPORT.md`, target files, and live APIs before changing anything.
2. **Stay in declared scope:** Keep experimental changes on isolated branches (`dev/*`); never touch `main` or unrelated files without explicit amendment.
3. **Completion needs post-mutation proof:** Every pass ends with `VERDICT: PASS` or `VERDICT: FAIL` cited from *fresh* commands run after the last edit.
4. **Never exact-retry failures:** Diagnose failed renders, hooks, or API calls cleanly before retrying; ambiguous YouTube uploads are checked against `uploads_ledger` first.
5. **Satisfy the full contract:** All V2.0 gates (sources, subtitles, non-self `>=85/100` QC, YPP compliance, `$0.00` lock) must pass.
6. **Honest confidence & gaps:** Label analytics verdicts `confirmed`, `probable`, or `insufficient_evidence` (`<50` views) and list skipped checks explicitly.

## Step-by-Step Workflow
1. **Recon & Policy Record:** Set planning depth (`direct` / `compact` / `deep` / `replan`), inspect baseline tests (`py -3.15 -m unittest discover -s tests -v`), and verify `audit_security()` + `$0.00` lock.
2. **Grounded Research & Sourcing (`studio_engine.py`):** Pull `generate_research_pack()` (`25/20/15/15/15/10`), verify authoritative source (`NASA`/`NIH`/`CDC`/`NFPA`/universities), and check dedup against `memory/topic_history.json`.
3. **Packaging & Script (`prompts.py`, `run_agents.py`, `studio_engine.py`):** Generate 5 varied curiosity titles + 20–60w description (`build_metadata_candidates`), produce `20–35s` script opening on `0–2s` Stickman mistake action, clear `audit_script()`, and pass non-self `studio-critic-gate`.
4. **Vector Render & Audio (`cloud_short_factory.py --visual-style bw`):** Build 13-field storyboard, render white-head B&W SVG `ZackStickmanShort` (`#FAFAFA` + `#FF3B30`/`#2563EB`/`#EAB308`), validate synchronized captions (`validate_subtitles`), mix `-14 LUFS`, and visually inspect a preview frame when UI/visuals change.
5. **Pre-Publish QC & High-Stakes Gate (`gravitas-highstakes`):** Run `py -3.15 agents/studio_engine.py --qc-full <mp4>` (`>= 85/100`, non-self `reviewer_id`), run `upload_to_youtube.py --dry-run`, verify `compile_longform.py` stitch block remains intact, and require explicit authorization before any live public publish.
6. **Analytics Sync & Learning (`growth_intelligence.py`):** Sync `24h/72h/7d/28d` official APIs, run `diagnose_videos()`, update `ANALYTICS_REPORT.md`, emit `60/30/10` next-batch allocation, and update `memory/PROGRESS.md` strictly with verified outputs.
