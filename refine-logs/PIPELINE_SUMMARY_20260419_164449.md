# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking
**Date**: 2026-04-19 16:44 CST
**Skill**: `/research-pipeline`
**Status**: B1 association expansion and MOG2 B3 probe completed; tuned RGB B1 remains the best classical operating point.

## Gate 1: Idea Selection

The repository already contains an active research contract:

- `idea-stage/docs/research_contract.md`
- selected idea: RGB-first drone detection and tracking
- strategy: RGB motion saliency plus temporal tracking, then ablate IR and alternative classical candidate generators

This continuation did not restart idea discovery. It treated the existing contract as the chosen idea and focused on whether the current unsatisfactory results can be improved with honest classical-method changes.

## New Artifacts

- `scripts/rgb_motion_baseline.py`: added optional `--motion-mode mog2`.
- `experiments/exp-20260419-b1-association-sweep/`: expanded B1 association sweep.
- `experiments/exp-20260419-b1-association-sweep/README.md`: B1 sweep notes.
- `experiments/exp-20260419-b3-mog2-default/`: MOG2 B3 run and evaluation.
- `experiments/exp-20260419-b3-mog2-default/README.md`: MOG2 B3 notes.
- `experiments/exp-20260419-b3-mog2-tiny-sweep/`: small MOG2 tightening sweep.

## Results

Evaluation setting: persistent tracks only, center distance `<= 30 px`, groups `01`, `17`, and `21`, frame step `10`.

| Setting | Precision | Recall | F1 | Track coverage | Mean fragments | ID switches |
|---|---:|---:|---:|---:|---:|---:|
| Tuned RGB B1 | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |
| Expanded B1 association sweep best | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |
| B3 MOG2 default | 0.266 | 0.361 | 0.307 | 0.361 | 10.00 | 35 |
| B2 IR late validation | 0.522 | 0.064 | 0.114 | - | - | - |

## Interpretation

The expanded B1 sweep did not beat the existing tuned operating point. Lowering the threshold to `8` did not improve recall enough, and larger association distance/gap settings mostly pulled more clutter into persistent tracks.

MOG2 is also a negative ablation as a main method. It raises recall and slightly reduces fragmentation, but precision collapses because complex background motion becomes foreground. A small MOG2 tightening sweep did not recover B1-level F1.

## Recommendation

If the goal is to make the result visibly stronger rather than only write the report, the next honest route is a lightweight supervised detector using the existing CVAT boxes, followed by temporal tracking. Keep RGB B1, B2 IR, and MOG2 as baselines/ablations.

If compute or time is constrained, draft the report around tuned RGB B1 as the best classical baseline, with B2 and MOG2 as negative ablations that demonstrate scientific judgment.
