# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking  
**Date**: 2026-04-19 21:10 CST  
**Skill**: `/research-pipeline`  
**Status**: score-aware track filtering on top of the rescued `v3` hybrid route is now the strongest current method; looser association and motion relinking did not improve the headline result.

## Pipeline Continuation

This continuation did not restart idea discovery. It started from the rescued `v3` hybrid mainline and ran the planned tracking-focused follow-up (`R007-R009`) specifically against the remaining `hard_3` / continuity bottleneck.

## New Artifacts

- `scripts/infer_yolo_tiled.py`: added adaptive association overrides, motion-prediction matching, and score-aware track filtering.
- `experiments/exp-20260419-r007-adaptive-assoc/`: adaptive association loosening run.
- `experiments/exp-20260419-r008-motion-relink/`: motion-assisted relinking run.
- `experiments/exp-20260419-r009-score-smooth/`: score-aware filtering run.

## Results

Evaluation setting: persistent tracks only, center distance `<= 30 px`, groups `01`, `17`, and `21`, frame step `10`.

| Setting | Precision | Recall | F1 | Group 17 F1 | Hard_3 F1 | Presence F1 |
|---|---:|---:|---:|---:|---:|---:|
| Rescued `v3` base (`c040_h4`) | 0.937 | 0.855 | 0.894 | 0.787 | 0.299 | 0.928 |
| `R007` adaptive association | 0.933 | 0.856 | 0.892 | 0.785 | 0.299 | 0.928 |
| `R008` motion relink | 0.934 | 0.856 | 0.893 | 0.787 | 0.299 | 0.928 |
| `R009` score-aware filtering | 0.949 | 0.855 | 0.899 | 0.801 | 0.310 | 0.925 |

## Interpretation

The tracking follow-up cleanly separated two hypotheses:

1. **Maybe the remaining gap is mainly a relinking problem.**
   - Not strongly supported.
   - Looser adaptive association and motion prediction slightly changed continuity, but they did not improve the main bbox result.

2. **Maybe the remaining gap is mainly residual low-score clutter after recall has already been restored.**
   - Supported.
   - Score-aware filtering improved precision while keeping recall flat, which is exactly the pattern needed at this stage.

So the strongest current method is now:

- rescued `v3` low-resolution branch
- strict adaptive confidence / persistence
- score-aware track filtering

## Best Current Method

`experiments/exp-20260419-r009-score-smooth/`

- persistent bbox: precision `0.949`, recall `0.855`, F1 `0.899`
- `group 17`: precision `0.924`, recall `0.707`, F1 `0.801`
- `group 17 hard_3`: precision `0.952`, recall `0.185`, F1 `0.310`

## Next Action

The next useful pipeline step is no longer another tracking sweep by default. The strongest evidence now favors:

1. report packaging around `r009-score-smooth`,
2. one narrow follow-up only if it is explicitly targeted at `hard_3`,
3. qualitative figures that show the progression:
   - previous hybrid
   - raw `v3`
   - rescued `v3`
   - `r009` final method

