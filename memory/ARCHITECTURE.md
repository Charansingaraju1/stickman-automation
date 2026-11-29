# ARCHITECTURE (Autonomous YouTube Growth System V2.0)

```text
[18 Specialist Roles / Workspace Skills (.agents/skills + .agents/roles/STUDIO_TEAM.md)]
        |
        v
Research & Packaging Engine (agents/studio_engine.py)
  - 30-idea cycle scored out of 100 (25/20/15/15/15/10) + verified org source tags
  - Duplicate prevention ledger (memory/topic_history.json + uploaded_history.json + cloud_queue.json)
  - 5 curiosity title candidates + 20-60w descriptions (build_metadata_candidates)
        |
        v
Script & Storyboard Builder (agents/run_agents.py + agents/prompts.py)
  - 20-29s 5-beat narrative + 0-2s mistake hook + seamless loop + YPP/jargon check + $0 BillingHaltError
        |
        +--> Programmatic Vector Renderer (B&W Identity Mode, --visual-style bw, $0):
        |      src/ZackStickmanShort.tsx + Stickman.tsx (whiteHead) + StickmanPhysicsStage.tsx
        |
        +--> Hybrid 3D Cloud Factory (--visual-style cloud, $0):
        |      src/CloudShort.tsx + public/scenes/* -> Remotion @1080x1920
        |
        +--> Optional Frame-Anchored Prompt Exporter (Google Flow / Gemini):
               studio_engine.py --flow-prompts (manual/paid-gated only)
        |
        v
Audio, Subtitles, Mux & QC Gate (renderers/short_builder.py + studio_engine.py)
  - EdgeTTS US voices -> SFX + BGM (-14 LUFS) -> validate_subtitles timing/overlap check
  - 100-pt independent QC gate >= 85/100 (--qc-full) -> reports/qc/<stem>.json
        |
        v
Safe Publisher & Idempotency Guard (upload_to_youtube.py + upload_to_instagram.py + daily_shorts.yml)
  - US slots 01:00 UTC & 17:00 UTC, SHA-256 + uploads_ledger ambiguous check, quota guard, publishAt, channel guard
  - Legacy 16:9 stitcher (compile_longform.py) blocked by default (--allow-legacy-stitch required)
        |
        v
Growth Intelligence Loop (agents/growth_intelligence.py + analytics_sync.yml)
  - Multi-window Data API v3 + Analytics API v2 (24h/72h/7d/28d) + public Competitor Benchmarks
  - Root-Cause Diagnosis (confirmed / probable / insufficient_evidence) + 60/30/10 plan + Daily Report
```

## Recovery & Rollback
- Development work happens on isolated branches (e.g., `dev/v2-foundation`) before merging to `main`.
- Scheduled uploads respect `vars.AUTO_PUBLISH_ENABLED == 'true'` and leave `workflow_dispatch` manual control intact.
- To roll back immediately to pre-V2.0 baseline: `git checkout main` and keep `AUTO_PUBLISH_ENABLED` unset.
