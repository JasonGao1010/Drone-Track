# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking  
**Date**: 2026-04-19 15:11 CST  
**Skill**: `/research-pipeline`  
**Status**: Stage 2 baseline now has weak target-present evaluation.

## What Changed

This pipeline continuation added a weak quantitative evaluation layer:

- `labels/interval_labels.csv`: interval-level target-present labels from `raw/videos/README.md`.
- `scripts/evaluate_presence.py`: frame-level presence evaluator from baseline detections and interval labels.
- `experiments/exp-20260419-151137-presence-eval/`: full RGB baseline run and presence metrics.

## Full Baseline Run

The RGB motion baseline was run over all three RGB videos with sequential decoding and `frame_step=10`.

| Group | Processed sampled frames | Detections | Tracks | Persistent tracks |
|---|---:|---:|---:|---:|
| 01 | 446 | 502 | 182 | 30 |
| 17 | 536 | 535 | 320 | 20 |
| 21 | 249 | 247 | 110 | 15 |

## Presence Evaluation

| Setting | Precision | Recall | F1 | Accuracy | No-target FPR |
|---|---:|---:|---:|---:|---:|
| All detections | 0.953 | 0.417 | 0.580 | 0.460 | 0.176 |
| Persistent tracks only | 0.992 | 0.280 | 0.437 | 0.354 | 0.019 |

## Interpretation

The first measurable trade-off is clear: using temporal persistence strongly suppresses false positives, especially in group 17's no-target interval, but lowers recall.

This supports the research contract's story: a simple RGB motion baseline is credible as an auditable starting point, but it needs explicit false-positive control and failure analysis before IR fusion.

## Next Action

Create a small bounding-box annotation subset and evaluate localization quality. The presence metric is useful for early iteration, but the final report needs sampled-frame precision/recall/F1 with actual boxes or center-distance tolerance.
