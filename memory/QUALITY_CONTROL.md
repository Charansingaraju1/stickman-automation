# QUALITY CONTROL SPECIFICATION (Section 14–16)

## Pre-Upload Hard Gate (`score_video_qc`, Threshold `>= 85/100`)
| Dimension | Max Points | Verification Basis |
|---|---:|---|
| Opening Hook (`0–2s` curiosity/mistake) | 20 | Independent review + `audit_script` |
| Storytelling & Pacing | 15 | 5-beat flow (`validate_storyboard`) |
| Visual Quality & Continuity | 15 | White-head B&W SVG / 3D assets, clean framing |
| Originality & YPP Value | 15 | Zero reused compilation / template spam |
| Scientific Accuracy & Sources | 15 | Verified org source record (`NASA`, `NIH`, `CDC`, universities) |
| Voiceover & Audio Mix | 10 | `ffprobe` audio stream + zero `>=0.9s` dead silence |
| Captions & Technical Quality | 10 | `1080x1920`, `validate_subtitles` overlap/bounds check |

## Automatic Rejection Rules
- Unsupported factual claims (`has_sources=False`).
- Producer self-rating only (`reviewer_id` in `{"", "self", "same_model", "producer"}`).
- Missing/overlapping/out-of-bounds subtitles (`validate_subtitles`).
- Broken audio, `>=0.9s` dead-air silence, wrong resolution, or runtime outside `[10s, 59s]` (`inspect_video_qc`).
- Reports saved cleanly per video under ignored `reports/qc/<stem>.json` (`py -3.15 agents/studio_engine.py --qc-full <mp4>`).
