# B1 Association Sweep

**Date**: 2026-04-19 16:44 CST
**Skill**: `/research-pipeline`
**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking

## Purpose

This experiment tests whether the tuned RGB B1 result can be improved by widening the search over detector sensitivity and tracker association parameters.

The previous best B1 operating point was:

- `threshold=10`
- `min_area=2` or `3`
- `max_box=48`
- `max_distance=40`
- `max_gap=3`
- `min_track_hits=3`

## Sweep Grid

- Groups: `01`, `17`, `21`
- Frame step: `10`
- Matching: persistent tracks only, center distance `<= 30 px`
- Motion thresholds: `8, 10, 12`
- Minimum component area: `2, 3`
- Maximum area: `300`
- Maximum box side: `48, 64`
- Maximum association distance: `40, 60, 80`
- Maximum gap: `3, 5`
- Minimum persistent-track hits: `3`

## Result

The expanded grid did not improve over the tuned B1 setting.

| Setting | Precision | Recall | F1 | Track coverage | Mean fragments | ID switches |
|---|---:|---:|---:|---:|---:|---:|
| Best expanded sweep | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |
| Previous tuned B1 | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |

The best expanded-sweep configuration is still `threshold=10`, `max_distance=40`, `max_gap=3`, `min_track_hits=3`.

## Interpretation

Lowering the threshold to `8` slightly increases candidate sensitivity but does not improve recall enough to offset false positives. Increasing `max_gap` to `5` and `max_distance` to `60/80` generally admits more clutter into persistent tracks, reducing F1. The evidence supports keeping the stricter B1 association settings.

This is useful negative evidence: track fragmentation is not solved by simply allowing longer gaps or larger jumps. A stronger next method needs either a better candidate generator, a learned detector, or a more discriminative track-level validation score.

## Command

```bash
.venv/bin/python scripts/sweep_rgb_b1.py \
  --output-dir experiments/exp-20260419-b1-association-sweep \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --thresholds 8,10,12 \
  --min-areas 2,3 \
  --max-areas 300 \
  --max-boxes 48,64 \
  --max-distances 40,60,80 \
  --max-gaps 3,5 \
  --min-track-hits 3 \
  --match center \
  --center-threshold 30 \
  --preview-every 10000
```

## Artifacts

- `sweep_summary.csv`: ranked sweep table.
- `sweep_summary.json`: ranked sweep table with full metrics.
- `runs/*`: per-configuration RGB baseline outputs.
- `evals/*`: per-configuration bbox and track-continuity evaluations.
