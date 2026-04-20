# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking  
**Date**: 2026-04-19 15:30 CST  
**Skill**: `/research-pipeline`  
**Status**: Stage 2 baseline now has manual RGB bounding-box evaluation.

## Gate 1: Idea Selection

The repository already contains an active research contract:

- `idea-stage/docs/research_contract.md`
- selected idea: RGB-first drone detection and tracking
- strategy: RGB motion saliency plus temporal tracking, then ablate IR late validation

Therefore this pipeline run did not restart idea discovery. It treated the existing contract as the chosen idea and moved to implementation and evaluation.

## Implemented Artifacts

- `requirements.txt`: minimal CPU dependencies.
- `scripts/sample_frames.py`: sequential RGB/IR frame sampler.
- `scripts/rgb_motion_baseline.py`: RGB frame-difference motion saliency, connected components filtering, and nearest-neighbor temporal association.
- `labels/interval_labels.csv`: interval-level target-present labels from manual video notes.
- `scripts/evaluate_presence.py`: weak frame-level target-present evaluator.
- `scripts/evaluate_bbox.py`: CVAT XML bounding-box evaluator for manual RGB annotations.
- `experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/README.md`: dry-run summary.
- `experiments/exp-20260419-151137-presence-eval/README.md`: full baseline and presence-evaluation results.
- `experiments/exp-20260419-151137-bbox-eval/README.md`: manual bbox-evaluation results.

## Manual Annotation Check

Existing CVAT XML annotations were found in:

- `annotations/01/annotations.xml`
- `annotations/17/annotations.xml`
- `annotations/21/annotations.xml`

Coverage is sufficient for sampled-frame bbox evaluation:

| Group | Valid annotated frames | Ignored bad frames | Evaluated sampled frames |
|---|---:|---:|---:|
| 01 | 4413 | 38 | 443 |
| 17 | 4269 | 1 | 536 |
| 21 | 2449 | 32 | 245 |

## Latest Bbox Evaluation

The RGB motion baseline was evaluated against manual RGB boxes from all three groups. The baseline detections came from:

```bash
experiments/exp-20260419-151137-presence-eval/rgb_motion_full
```

| Setting | Match rule | Precision | Recall | F1 |
|---|---|---:|---:|---:|
| All detections | IoU >= 0.1 | 0.241 | 0.265 | 0.252 |
| Persistent tracks only | IoU >= 0.1 | 0.458 | 0.252 | 0.325 |
| All detections | center <= 30 px | 0.263 | 0.290 | 0.276 |
| Persistent tracks only | center <= 30 px | 0.506 | 0.278 | 0.359 |

Persistent tracks with center-distance matching are the best current operating point.

## Prior Presence Evaluation

The previous weak interval-level evaluation remains useful for false-positive analysis:

| Setting | Precision | Recall | F1 | Accuracy | No-target FPR |
|---|---:|---:|---:|---:|---:|
| All detections | 0.953 | 0.417 | 0.580 | 0.460 | 0.176 |
| Persistent tracks only | 0.992 | 0.280 | 0.437 | 0.354 | 0.019 |

## Key Finding

Presence metrics overstate detection quality because they only ask whether any candidate appears during a positive interval. Manual box evaluation shows the current baseline is reproducible but weak: localization, clutter rejection, and missed tiny targets are the main bottlenecks.

Temporal persistence remains promising. Under center-distance matching, it improves precision from 0.263 to 0.506 while recall changes from 0.290 to 0.278.

## Engineering Note

OpenCV can read the videos, but HEVC random seeking produced decoder reference-frame warnings. The baseline and evaluators should continue to use sequential-decoding outputs or cached baseline detections.

## Next Action

Tune the RGB B1 operating point using manual bbox F1:

1. Sweep motion threshold, area range, morphology, and persistence.
2. Add track continuity / fragmentation metrics from matched detections.
3. Add IR late validation as B2 after RGB B1 is fixed.
4. Compare RGB-only B1 vs RGB+IR B2 with the same manual boxes.
