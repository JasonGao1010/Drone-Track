# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking  
**Date**: 2026-04-19 21:19 CST  
**Skill**: `/research-pipeline`  
**Status**: `R009` remains the mainline reference point for the report, while one extra narrow hard_3 recall probe (`R010`) slightly improved the overall metric but still failed to move the final `hard_3` bottleneck.

## Pipeline Continuation

This continuation did not restart idea discovery. It resumed from the rescued `v3` hybrid mainline, completed the tracking-focused follow-up (`R007-R009`), and then ran one extra very narrow inference-only probe aimed specifically at the remaining `group 17 hard_3` miss pattern.

## New Artifacts

- `scripts/infer_yolo_tiled.py`: added adaptive association overrides, motion-prediction matching, and score-aware track filtering.
- `experiments/exp-20260419-r007-adaptive-assoc/`: adaptive association loosening run.
- `experiments/exp-20260419-r008-motion-relink/`: motion-assisted relinking run.
- `experiments/exp-20260419-r009-score-smooth/`: score-aware filtering run.
- `experiments/exp-20260419-r010-hard3-c035_score/`: narrow hard_3 recall probe with only `adaptive_conf` lowered from `0.40` to `0.35`.

## Results

Evaluation setting: persistent tracks only, center distance `<= 30 px`, groups `01`, `17`, and `21`, frame step `10`.

| Setting | Precision | Recall | F1 | Group 17 F1 | Hard_3 F1 | Presence F1 |
|---|---:|---:|---:|---:|---:|---:|
| Rescued `v3` base (`c040_h4`) | 0.937 | 0.855 | 0.894 | 0.787 | 0.299 | 0.928 |
| `R007` adaptive association | 0.933 | 0.856 | 0.892 | 0.785 | 0.299 | 0.928 |
| `R008` motion relink | 0.934 | 0.856 | 0.893 | 0.787 | 0.299 | 0.928 |
| `R009` score-aware filtering | 0.949 | 0.855 | 0.899 | 0.801 | 0.310 | 0.925 |
| `R010` narrow hard_3 probe | 0.949 | 0.858 | 0.902 | 0.807 | 0.310 | 0.927 |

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

The extra `R010` probe adds one more precise lesson:

3. **Maybe `hard_3` is still just slightly over-thresholded by the low-resolution branch.**
   - Only weakly supported.
   - Lowering `adaptive_conf` from `0.40` to `0.35` improved the broader difficult interval and `hard_2`, but `hard_3` itself stayed flat at `0.310`.

## Best Current Method

`experiments/exp-20260419-r009-score-smooth/`

- persistent bbox: precision `0.949`, recall `0.855`, F1 `0.899`
- `group 17`: precision `0.924`, recall `0.707`, F1 `0.801`
- `group 17 hard_3`: precision `0.952`, recall `0.185`, F1 `0.310`

`R010` is still useful as a note in the ablation story:

- `experiments/exp-20260419-r010-hard3-c035_score/`
- persistent bbox: precision `0.949`, recall `0.858`, F1 `0.902`
- `group 17`: precision `0.924`, recall `0.717`, F1 `0.807`
- `group 17 hard_3`: still `0.310`
- interpretation: softening the low-resolution confidence gate helps the larger difficult slice, but not the final hardest tail

## Next Action

The next useful pipeline step is no longer another tiny confidence sweep by default. The strongest evidence now favors:

1. report packaging around `r009-score-smooth` as the clean main method,
2. include `R010` as an honest “partial gain but not hard_3-solving” follow-up,
3. only attempt another experiment if it is qualitatively different from threshold nudging,
4. qualitative figures that show the progression:
   - previous hybrid
   - raw `v3`
   - rescued `v3`
   - `r009` final method
