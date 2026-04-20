# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking  
**Date**: 2026-04-19 16:03 CST  
**Skill**: `/research-pipeline`  
**Status**: IR late-validation B2 evaluated; IR is not improving the main bbox objective.

## Gate 1: Idea Selection

The repository already contains an active research contract:

- `idea-stage/docs/research_contract.md`
- selected idea: RGB-first drone detection and tracking
- strategy: RGB motion saliency plus temporal tracking, then ablate IR late validation

This pipeline continuation did not restart idea discovery. It treated the existing contract as the chosen idea and continued Stage 2 implementation/evaluation.

## New Artifacts

- `scripts/rgb_ir_late_validation.py`: RGB candidate generation with IR motion-mask late validation.
- `experiments/exp-20260419-b2-ir-late-validation/README.md`: B2 reproduction notes and summary.
- `experiments/exp-20260419-b2-ir-late-validation/`: full B2 run outputs.
- `experiments/exp-20260419-b2-ir-late-validation-eval/`: bbox and presence evaluation outputs.

## B2 Result

Evaluation setting: persistent tracks only, center distance `<= 30 px`, groups `01`, `17`, and `21`, frame step `10`.

| Setting | Precision | Recall | F1 |
|---|---:|---:|---:|
| B2 persistent tracks only | 0.522 | 0.064 | 0.114 |

Interval-level presence evaluation on the same run:

| Setting | Precision | Recall | F1 | No-target FPR |
|---|---:|---:|---:|---:|
| B2 persistent tracks only | 0.956 | 0.047 | 0.089 | 0.019 |

## Comparison to Tuned RGB B1

| Setting | Precision | Recall | F1 | No-target FPR |
|---|---:|---:|---:|---:|
| Tuned RGB B1 persistent tracks only | 0.603 | 0.310 | 0.410 | 0.019 |
| IR late-validation B2 persistent tracks only | 0.522 | 0.064 | 0.114 | 0.019 |

## Interpretation

The B2 experiment is a negative ablation. IR motion-mask validation does not help the sampled-frame bbox objective and sharply reduces recall. The no-target false-positive interval also does not improve relative to tuned RGB B1, so IR is not yet a better primary filter than the RGB persistence gate.

The report story should therefore stay honest and simple:

- RGB B1 is the best reproducible operating point.
- IR is useful as auxiliary evidence for discussion and failure analysis.
- The main research value is in the careful baseline, tuning, and negative fusion result.

## Next Action

Draft the report around:

1. Problem setup and dataset constraints
2. RGB baseline and B1 tuning
3. Negative IR ablation B2
4. Failure analysis and honest conclusions
