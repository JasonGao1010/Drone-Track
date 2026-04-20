# RGB B1 Threshold Sweep

**Date**: 2026-04-19 15:51 CST  
**Skill**: `/research-pipeline`  
**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking

## Purpose

This experiment tunes the RGB B1 operating point against manual RGB bounding-box annotations rather than interval-level target presence. It also adds a track-continuity view so the report can discuss not only detection F1, but also trajectory fragmentation.

## Sweep Grid

- Groups: `01`, `17`, `21`
- Frame step: `10`
- Matching: persistent tracks only, center distance `<= 30 px`
- Motion thresholds: `10, 14, 18, 22`
- Minimum component area: `2, 3`
- Maximum area: `300`
- Maximum box side: `48`
- Maximum association distance: `40`
- Maximum gap: `3`
- Minimum persistent-track hits: `2, 3`

The grid produced 16 full RGB baseline runs and 16 bbox evaluations.

## Command

```bash
.venv/bin/python scripts/sweep_rgb_b1.py \
  --output-dir experiments/exp-20260419-continued-rgb-b1-sweep \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --thresholds 10,14,18,22 \
  --min-areas 2,3 \
  --max-areas 300 \
  --max-boxes 48 \
  --max-distances 40 \
  --max-gaps 3 \
  --min-track-hits 2,3 \
  --match center \
  --center-threshold 30 \
  --preview-every 10000
```

## Best Configuration

| threshold | min area | min track hits | Precision | Recall | F1 | Track coverage | Mean fragments | ID switches |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 2 | 3 | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |

The same score is obtained with `min_area=3`, so `min_area` is not a sensitive parameter in this grid after the current morphology operations.

## Comparison to Previous Operating Point

| Setting | Precision | Recall | F1 | Track coverage | Mean fragments | ID switches |
|---|---:|---:|---:|---:|---:|---:|
| Previous B1: threshold 18, min hits 3 | 0.506 | 0.278 | 0.359 | 0.278 | 13.67 | 64 |
| Tuned B1: threshold 10, min hits 3 | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |

## Group Metrics for Tuned B1

| Group | Precision | Recall | F1 |
|---|---:|---:|---:|
| 01 | 0.495 | 0.246 | 0.329 |
| 17 | 0.527 | 0.276 | 0.363 |
| 21 | 0.915 | 0.486 | 0.635 |

## Interpretation

Lowering the motion threshold from 18 to 10 improves both recall and precision when paired with `min_track_hits=3`. The likely reason is that weaker true target motion becomes detectable, while the persistence filter removes many one-frame clutter candidates.

The track-continuity metrics show that the current tracker still fragments each ground-truth trajectory heavily. Even the best setting averages 11.67 detector-track fragments per matched ground-truth track and 52 ID switches over the sampled frames. This is now a concrete failure mode for the report and for the next algorithmic step.

## Artifacts

- `scripts/sweep_rgb_b1.py`: parameter-sweep runner.
- `scripts/evaluate_bbox.py`: now also writes track-continuity metrics.
- `sweep_summary.csv`: ranked sweep table.
- `sweep_summary.json`: ranked sweep table with full metrics.
- `runs/*`: per-configuration RGB baseline outputs.
- `evals/*`: per-configuration bbox and track-continuity evaluations.

## Next Step

Use tuned B1 as the RGB-only comparison point, then implement IR late validation as B2 and compare against the same manual RGB boxes plus no-target false-positive intervals.
