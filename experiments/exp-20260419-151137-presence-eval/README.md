# Presence Evaluation for RGB Motion Baseline

**Date**: 2026-04-19 15:11 CST  
**Skill**: `/research-pipeline`  
**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking

## Purpose

This run adds the first quantitative evaluation layer on top of the RGB motion baseline. Because bounding-box labels are not yet available, it uses interval-level target-present labels derived from `raw/videos/README.md`.

This is a weak evaluation, not a final detector benchmark. It answers:

- Does the RGB baseline emit candidates when a target should be present?
- Does it stay quiet during known no-target intervals?
- How much does temporal persistence reduce false positives?

## Labels

Labels are stored in:

```bash
labels/interval_labels.csv
```

The labels mark intervals as:

- `1`: target expected to be present
- `0`: target expected to be absent
- `ignore`: bad/abnormal frames ignored for metrics

## Commands

Run the full RGB baseline with sequential decoding:

```bash
.venv/bin/python scripts/rgb_motion_baseline.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --preview-every 60
```

Evaluate all detections:

```bash
.venv/bin/python scripts/evaluate_presence.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --labels labels/interval_labels.csv \
  --output-dir experiments/exp-20260419-151137-presence-eval/presence_eval_all_detections
```

Evaluate only persistent tracks:

```bash
.venv/bin/python scripts/evaluate_presence.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --labels labels/interval_labels.csv \
  --output-dir experiments/exp-20260419-151137-presence-eval/presence_eval_persistent \
  --require-persistent \
  --min-track-hits 3
```

## Full Baseline Output

| Group | Processed sampled frames | Detections | Tracks | Persistent tracks |
|---|---:|---:|---:|---:|
| 01 | 446 | 502 | 182 | 30 |
| 17 | 536 | 535 | 320 | 20 |
| 21 | 249 | 247 | 110 | 15 |

## Presence Metrics

| Setting | Precision | Recall | F1 | Accuracy | No-target FPR |
|---|---:|---:|---:|---:|---:|
| All detections | 0.953 | 0.417 | 0.580 | 0.460 | 0.176 |
| Persistent tracks only | 0.992 | 0.280 | 0.437 | 0.354 | 0.019 |

## Group-Level Metrics

### All Detections

| Group | Precision | Recall | F1 | No-target FPR |
|---|---:|---:|---:|---:|
| 01 | 1.000 | 0.406 | 0.578 | 0.000 |
| 17 | 0.885 | 0.376 | 0.528 | 0.176 |
| 21 | 1.000 | 0.507 | 0.673 | 0.000 |

### Persistent Tracks Only

| Group | Precision | Recall | F1 | No-target FPR |
|---|---:|---:|---:|---:|
| 01 | 1.000 | 0.294 | 0.454 | 0.000 |
| 17 | 0.976 | 0.211 | 0.347 | 0.019 |
| 21 | 1.000 | 0.385 | 0.556 | 0.000 |

## Interpretation

Temporal persistence is effective for suppressing false positives in the known no-target interval of group 17. The false-positive rate drops from 0.176 to 0.019 when only persistent tracks are counted.

The cost is lower recall: 0.417 to 0.280 overall. This is the first measurable trade-off for the report: B1-style persistence improves reliability but misses intermittent or weak target observations.

The weakest intervals are group 01 difficult segment, group 17 difficult segment, and group 21 late clear segment. The last one needs visual inspection because manual notes say it is clear, yet the current motion baseline has low recall there, suggesting low target motion or poor thresholding rather than scene clutter alone.

## Limitations

- This is interval-level target-present evaluation, not bounding-box IoU evaluation.
- Positive intervals assume the target is visible throughout the interval, which is only approximately true.
- No manual target boxes are available yet.

## Next Steps

1. Add a small bounding-box annotation subset.
2. Evaluate candidate localization with IoU or center-distance tolerance.
3. Tune threshold, area limits, and persistence settings.
4. Add IR late validation only after the RGB-only trade-off is understood.
