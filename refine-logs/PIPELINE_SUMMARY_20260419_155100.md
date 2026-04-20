# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking  
**Date**: 2026-04-19 15:51 CST  
**Skill**: `/research-pipeline`  
**Status**: RGB B1 threshold sweep completed; tuned RGB-only operating point selected.

## Gate 1: Idea Selection

The repository already contains an active research contract:

- `idea-stage/docs/research_contract.md`
- selected idea: RGB-first drone detection and tracking
- strategy: RGB motion saliency plus temporal tracking, then ablate IR late validation

This pipeline continuation did not restart idea discovery. It treated the existing contract as the chosen idea and continued Stage 2 implementation/evaluation.

## New Artifacts

- `scripts/sweep_rgb_b1.py`: runs RGB baseline parameter grids and evaluates each run against CVAT bbox annotations.
- `scripts/evaluate_bbox.py`: extended with `track_continuity` metrics and `bbox_by_track.csv`.
- `experiments/exp-20260419-continued-rgb-b1-sweep/README.md`: reproduction notes and interpretation.
- `experiments/exp-20260419-continued-rgb-b1-sweep/sweep_summary.csv`: ranked sweep results.
- `experiments/exp-20260419-continued-rgb-b1-sweep/sweep_summary.json`: ranked sweep results with full metrics.

## Best RGB B1 Result

Evaluation setting: persistent tracks only, center distance `<= 30 px`, groups `01`, `17`, and `21`, frame step `10`.

| threshold | min area | min track hits | Precision | Recall | F1 | Track coverage | Mean fragments | ID switches |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 2 | 3 | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |

`threshold=10, min_area=3, min_track_hits=3` ties this score, so `min_area` was not sensitive in the tested grid.

## Comparison to Previous Operating Point

| Setting | Precision | Recall | F1 | Track coverage | Mean fragments | ID switches |
|---|---:|---:|---:|---:|---:|---:|
| Previous B1: threshold 18, min hits 3 | 0.506 | 0.278 | 0.359 | 0.278 | 13.67 | 64 |
| Tuned B1: threshold 10, min hits 3 | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |

## Interpretation

The tuned RGB baseline is still modest, but the change is real and reportable: center-match F1 improves from 0.359 to 0.410, and trajectory fragmentation decreases slightly. The main remaining weakness is track continuity: even the best configuration splits each matched ground-truth track into many detector tracks.

## Next Action

Implement B2: IR late validation on top of tuned RGB B1. Compare B1 vs B2 with the same bbox metrics, track-continuity metrics, and group 17 no-target false-positive interval.
