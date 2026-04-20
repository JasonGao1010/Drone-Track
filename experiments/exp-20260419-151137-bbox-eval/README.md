# Bounding-Box Evaluation for RGB Motion Baseline

**Date**: 2026-04-19 15:30 CST  
**Skill**: `/research-pipeline`  
**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking

## Purpose

This run connects the manually prepared RGB CVAT annotations in `annotations/` to the existing full RGB motion baseline:

```bash
experiments/exp-20260419-151137-presence-eval/rgb_motion_full
```

The previous interval-label evaluation measured whether the baseline fired during target-present intervals. This evaluation measures whether detections localize the annotated drone boxes on sampled frames.

## Annotation Inputs

| Group | XML | Source video | Size | Valid annotated frames | Ignored bad frames | Evaluated sampled frames |
|---|---|---|---:|---:|---:|---:|
| 01 | `annotations/01/annotations.xml` | `192.168.1.64_01_20251211164226672.mp4` | 4459 | 4413 | 38 | 443 |
| 17 | `annotations/17/annotations.xml` | `192.168.1.64_01_20260106074624921.mp4` | 5359 | 4269 | 1 | 536 |
| 21 | `annotations/21/annotations.xml` | `192.168.1.64_01_20260106081611954.mp4` | 2484 | 2449 | 32 | 245 |

The evaluator parses CVAT interpolation XML, keeps `label="drone"` boxes, ignores `outside=1`, and skips frames marked `bad_frame=true`.

## Commands

All detections, IoU matching:

```bash
.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-151137-bbox-eval/bbox_eval_all_iou01 \
  --match iou \
  --iou-threshold 0.1
```

Persistent tracks only, IoU matching:

```bash
.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-151137-bbox-eval/bbox_eval_persistent_iou01 \
  --match iou \
  --iou-threshold 0.1 \
  --require-persistent \
  --min-track-hits 3
```

All detections, center-distance matching:

```bash
.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-151137-bbox-eval/bbox_eval_all_center30 \
  --match center \
  --center-threshold 30
```

Persistent tracks only, center-distance matching:

```bash
.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-151137-bbox-eval/bbox_eval_persistent_center30 \
  --match center \
  --center-threshold 30 \
  --require-persistent \
  --min-track-hits 3
```

## Overall Metrics

| Setting | Match rule | TP | FP | FN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| All detections | IoU >= 0.1 | 295 | 931 | 820 | 0.241 | 0.265 | 0.252 |
| Persistent tracks only | IoU >= 0.1 | 281 | 332 | 834 | 0.458 | 0.252 | 0.325 |
| All detections | center <= 30 px | 323 | 903 | 792 | 0.263 | 0.290 | 0.276 |
| Persistent tracks only | center <= 30 px | 310 | 303 | 805 | 0.506 | 0.278 | 0.359 |

## Group Metrics

### Persistent Tracks, Center <= 30 px

| Group | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| 01 | 99 | 199 | 344 | 0.332 | 0.223 | 0.267 |
| 17 | 104 | 77 | 323 | 0.575 | 0.244 | 0.342 |
| 21 | 107 | 27 | 138 | 0.799 | 0.437 | 0.565 |

### All Detections, IoU >= 0.1

| Group | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| 01 | 97 | 377 | 346 | 0.205 | 0.219 | 0.212 |
| 17 | 93 | 442 | 334 | 0.174 | 0.218 | 0.193 |
| 21 | 105 | 112 | 140 | 0.484 | 0.429 | 0.455 |

## Interpretation

The manual RGB boxes substantially tighten the evaluation. The earlier presence metric made the baseline look reliable because it only asked whether at least one candidate appeared during a positive interval. The box-level metric shows that localization and clutter rejection remain weak.

Temporal persistence still helps: under center-distance matching, precision rises from 0.263 to 0.506, while recall only changes from 0.290 to 0.278. This makes persistent-track filtering a useful B1 baseline rather than only a false-positive patch.

Group 21 is easiest for the current baseline. Groups 01 and 17 remain the main failure cases, especially for recall. The next method step should focus on recovering missed tiny targets without reintroducing the group 17 no-target false positives.

## Artifacts

- `scripts/evaluate_bbox.py`: CVAT XML bbox evaluator.
- `bbox_eval_all_iou01/bbox_metrics.json`: full metrics and per-frame rows for all detections with IoU matching.
- `bbox_eval_persistent_iou01/bbox_metrics.json`: persistent-track metrics with IoU matching.
- `bbox_eval_all_center30/bbox_metrics.json`: full metrics with center-distance matching.
- `bbox_eval_persistent_center30/bbox_metrics.json`: persistent-track metrics with center-distance matching.
- `*/bbox_by_frame.csv`: compact frame-level counts for each evaluation setting.

## Next Steps

1. Tune RGB B1 thresholds against bbox F1, not only presence F1.
2. Add a track-level continuity metric from matched detections.
3. Implement IR late validation as B2 only after the RGB B1 operating point is fixed.
