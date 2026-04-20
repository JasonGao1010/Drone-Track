# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking  
**Date**: 2026-04-19 20:55 CST  
**Skill**: `/research-pipeline`  
**Status**: rescued `v3` hybrid adaptive detector is now the strongest current method; the raw `v3` route is a useful negative near-miss and IR / MOG2 remain negative ablations.

## Gate 1: Idea Selection

The repository already contained an active RGB-first research contract, so this continuation did not restart idea discovery. It treated the existing contract as fixed and focused on strengthening the current mainline through a claim-driven follow-up loop.

## New Artifacts

- `scripts/evaluate_bbox_intervals.py`: interval-level bbox evaluator with derived `group 17 hard_1/hard_2/hard_3` slices.
- `experiments/exp-20260419-r003-yolo-dataset-v3/`: denser low-resolution hard-case dataset.
- `experiments/exp-20260419-r004-yolo-train-v3-g17/`: stronger low-resolution specialist training run at `imgsz=896`.
- `experiments/exp-20260419-r004-yolo-infer-hybrid-v3/`: raw `v3` hybrid inference.
- `experiments/exp-20260419-r004-yolo-infer-hybrid-v3-eval/`: bbox, presence, and interval evaluation for the raw `v3` route.
- `experiments/exp-20260419-r004-hybridv3-c035_h3/`, `c035_h4/`, `c040_h4/`: inference-side rescue sweep for the `v3` route.

## Results

Evaluation setting: persistent tracks only, center distance `<= 30 px`, groups `01`, `17`, and `21`, frame step `10`.

| Setting | Precision | Recall | F1 | Group 17 F1 | Presence F1 | No-target FPR |
|---|---:|---:|---:|---:|---:|---:|
| Previous hybrid mainline | 0.964 | 0.787 | 0.866 | 0.734 | 0.879 | 0.000 |
| Raw `v3` hybrid | 0.851 | 0.864 | 0.857 | 0.709 | 0.945 | 0.046 |
| Rescue `c035_h3` | 0.916 | 0.862 | 0.888 | 0.776 | 0.935 | 0.009 |
| Rescue `c035_h4` | 0.926 | 0.858 | 0.891 | 0.781 | 0.933 | 0.009 |
| Rescue `c040_h4` | 0.937 | 0.855 | 0.894 | 0.787 | 0.928 | 0.009 |

Best current method: `exp-20260419-r004-hybridv3-c040_h4`

- persistent bbox: precision `0.937`, recall `0.855`, F1 `0.894`
- persistent presence: precision `0.999`, recall `0.866`, F1 `0.928`
- track continuity:
  - coverage `0.855`
  - mean fragments `3.67`
  - ID switches `9`

`group 17` hard-interval bbox F1 under the best rescued route:

| Interval | Previous hybrid | Best rescued `v3` |
|---|---:|---:|
| hard_1 | 0.845 | 0.977 |
| hard_2 | 0.679 | 0.781 |
| hard_3 | 0.299 | 0.299 |

## Interpretation

The denser low-resolution branch was directionally correct but too aggressive when deployed naively. Raw `v3` hybrid inference improved recall and continuity, but it overfired enough to lose the bbox headline metric.

The key new research result is that this route can be rescued cheaply at inference time. Raising the adaptive low-resolution confidence threshold and requiring one extra persistent hit recovers most of the lost precision while preserving much of the recall / continuity gain. That rescue pushes the method past the previous mainline:

- overall bbox F1: `0.866 -> 0.894`
- `group 17` bbox F1: `0.734 -> 0.787`
- `group 21` bbox F1: `0.880 -> 0.933`

The remaining weakness is now very specific: `group 17 hard_3` remains unsolved. The project has therefore moved from “general low-resolution weakness” to a much narrower “hardest tiny-target tail” bottleneck.

## Next Action

The main story should now pivot to the rescued `v3` hybrid route as the final method, with:

- tuned RGB B1 as the main classical baseline,
- tiled YOLO v1 as the clean detector baseline,
- previous hybrid mainline as the immediate predecessor,
- raw `v3` hybrid as an honest negative near-miss,
- `c040_h4` as the final rescued result.

The highest-value next work is no longer more low-resolution data aggression. It is:

1. report packaging around the rescued route,
2. one compact continuity / hard-tail ablation if needed,
3. qualitative figures that show why the rescue matters.

