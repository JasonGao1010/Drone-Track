# B3 MOG2 Background-Model Candidate

**Date**: 2026-04-19 16:44 CST
**Skill**: `/research-pipeline`
**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking

## Purpose

This experiment tests whether a classical adaptive background model can provide a stronger candidate generator than the RGB frame-difference baseline. It keeps the same connected-component filtering and nearest-neighbor tracking structure, but replaces frame differencing with OpenCV MOG2 foreground masks.

## Setup

- Runner: `scripts/rgb_motion_baseline.py`
- New mode: `--motion-mode mog2`
- Groups: `01`, `17`, `21`
- Frame step: `10`
- Matching: persistent tracks only, center distance `<= 30 px`
- MOG2 defaults:
  - `history=300`
  - `var_threshold=16`
  - `learning_rate=-1`
  - `warmup_frames=25`

## Result

| Method | Precision | Recall | F1 | Track coverage | Mean fragments | ID switches |
|---|---:|---:|---:|---:|---:|---:|
| Tuned RGB B1 frame-diff | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |
| B3 MOG2 default | 0.266 | 0.361 | 0.307 | 0.361 | 10.00 | 35 |

Group-level MOG2 F1:

| Group | Precision | Recall | F1 |
|---|---:|---:|---:|
| 01 | 0.256 | 0.264 | 0.260 |
| 17 | 0.183 | 0.304 | 0.229 |
| 21 | 0.450 | 0.637 | 0.527 |

## Interpretation

MOG2 increases recall and slightly improves continuity statistics, but it also produces many more false positives. This makes it worse than tuned RGB B1 on the main center-distance F1 objective. A small MOG2 tightening sweep (`var_threshold=32/64/96`, `min_area=3/5`, `max_area=200`, `max_box=40`, `warmup_frames=50`) also remained below B1, with best observed F1 `0.277`.

Report implication: MOG2 is a useful negative candidate-generator ablation. It supports the claim that stronger-looking results require more discriminative evidence, not just a denser foreground mask.

## Command

```bash
.venv/bin/python scripts/rgb_motion_baseline.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-b3-mog2-default/run \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --motion-mode mog2 \
  --min-area 2 \
  --max-area 300 \
  --max-box 48 \
  --max-distance 40 \
  --max-gap 3 \
  --min-track-hits 3 \
  --mog2-history 300 \
  --mog2-var-threshold 16 \
  --mog2-learning-rate -1 \
  --mog2-warmup-frames 25 \
  --preview-every 10000

.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-b3-mog2-default/run \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-b3-mog2-default/eval_persistent_center30 \
  --match center \
  --center-threshold 30 \
  --require-persistent \
  --min-track-hits 3
```

## Artifacts

- `run/`: MOG2 detector-tracker outputs.
- `eval_persistent_center30/bbox_metrics.json`: main bbox and continuity evaluation.
- `experiments/exp-20260419-b3-mog2-tiny-sweep/`: small tightening sweep outputs.
