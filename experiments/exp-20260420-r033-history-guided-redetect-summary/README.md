# R033 History-Guided Local Re-Detection

**Date**: 2026-04-20

## Goal

Use recent small-object tracking ideas to improve the algorithm itself, not just final video display postprocessing. The selected direction combines:

- SAHI-style global sliced detection;
- detection-history-aware candidate-region filtering;
- tracking-by-detection style use of track history.

## Implementation

`scripts/infer_yolo_tiled.py` now supports:

- `--track-redetect`: YOLO ROI redetection around predicted active-track positions;
- `--track-motion-redetect`: local motion redetection around predicted active-track positions;
- `--track-motion-box-mode track_size`: use motion only to recover the center, while the box size comes from the previous detector box on that track.

The recommended R033 route is:

```bash
.venv/bin/python scripts/infer_yolo_tiled.py \
  --weights experiments/exp-20260419-yolo-train-v1/weights/best.pt \
  --adaptive-weights experiments/exp-20260419-r004-yolo-train-v3-g17/weights/best.pt \
  --output-dir experiments/exp-20260420-r033-history-motion-redetect-tracksize-full \
  --frame-step 10 \
  --tile-size 640 --tile-overlap 0.25 --imgsz 640 \
  --adaptive-width-threshold 1400 \
  --adaptive-tile-size 448 --adaptive-tile-overlap 0.6 --adaptive-imgsz 896 \
  --conf 0.20 --adaptive-conf 0.35 \
  --max-distance 70 --max-gap 3 \
  --score-match-beta 0.5 --min-track-mean-score 0.5 --min-track-hits 4 \
  --track-motion-redetect \
  --track-redetect-roi-size 256 \
  --track-redetect-max-gap 3 \
  --track-redetect-min-track-hits 4 \
  --track-redetect-max-distance 70 \
  --track-redetect-skip-distance 25 \
  --track-redetect-use-motion \
  --track-motion-threshold 8 \
  --track-motion-min-area 1 \
  --track-motion-max-area 300 \
  --track-motion-box-pad 6 \
  --track-motion-box-mode track_size \
  --track-motion-size-scale 1.0 \
  --track-motion-score 0.60
```

## Results

| Route | Center F1 @30 px | IoU@0.3 F1 | IoU@0.5 F1 | Presence F1 / FPR | Notes |
|---|---:|---:|---:|---:|---|
| clean R010 reference | `0.9016` | `0.8978` | `0.8733` | `0.9273 / 0.0093` | rescued v3 + score-aware filtering |
| R033 component-box motion | `0.9098` | `0.8911` | `0.8668` | `0.9285 / 0.0093` | center improves, boxes too rough |
| R033 track-size motion | `0.9098` | `0.9060` | `0.8799` | `0.9285 / 0.0093` | recommended R033 |

Group-wise center F1:

| Route | Group 01 | Group 17 | Group 21 |
|---|---:|---:|---:|
| R010 | `0.9662` | `0.8074` | `0.9331` |
| R033 track-size motion | `0.9804` | `0.8074` | `0.9414` |

Source audit for recommended R033:

| Group | Detector rows | Motion rows | Motion candidates before NMS |
|---|---:|---:|---:|
| `01` | `414` | `12` | `12` |
| `17` | `349` | `0` | `1` |
| `21` | `274` | `4` | `4` |

Focused `group 17 hard_3` sampled clip:

- YOLO ROI redetection produced no useful final ROI detections.
- Motion ROI redetection can improve a clip-local hard_3 sampled run to center F1 `0.4539`, but the full-video R033 route still leaves `hard_3` unchanged at `0.3101`.

## Verdict

R033 is a genuine clean-route improvement and should be promoted as a literature-guided algorithmic variant when discussing innovation:

- center F1 improves `0.9016 -> 0.9098`;
- IoU@0.3 improves `0.8978 -> 0.9060`;
- IoU@0.5 improves `0.8733 -> 0.8799`;
- presence F1 improves slightly while no-target FPR remains `0.0093`.

However, R033 should not be described as solving the hardest `group 17 hard_3` long-gap failure. It improves the clean detector-tracker on easier continuity gaps in groups `01` and `21`, while the hard_3 tail still requires either deployment calibration/bridge handling or a stronger detector-side hard-case model.

