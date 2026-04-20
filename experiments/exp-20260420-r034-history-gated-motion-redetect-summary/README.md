# R034 History-Gated Motion Re-Detection

**Date**: 2026-04-20

## Goal

Continue the `/research-pipeline` algorithm-improvement loop after R033 by targeting the remaining clean-route `group 17 hard_3` failure with a detector/tracker-side mechanism rather than another threshold sweep.

## Failure Diagnosis

R033 improved clean sampled accuracy overall, but full-video `group 17 hard_3` stayed fixed at center F1 `0.3101`. A frame-level audit showed the mechanism:

- frames `3900`, `3910`, and `3930` are correct detector hits;
- R033 requires `track_redetect_min_track_hits=4`, so local redetection is not allowed yet;
- frame `3950` attaches a detector box that is motion-inconsistent and about `57 px` from the GT center;
- that bad fourth hit poisons the track history, moving the later local redetection search region away from the drone.

R034 therefore tests a history-gated version of R033:

1. store the previous hit frame in each track;
2. normalize motion prediction by sampled-step interval;
3. optionally gate associations by residual to the normalized motion prediction;
4. allow local motion redetection after `3` stable hits instead of `4`.

Redetection candidates still cannot start new tracks; they can only extend existing track history.

## Implementation

Patched `scripts/infer_yolo_tiled.py`:

- added `Track.prev_frame`;
- added `--normalize-motion-prediction`;
- added `--max-motion-step`;
- added `--motion-gate-min-hits`;
- added `--motion-gate-max-residual`;
- passed normalized motion prediction into association and local redetection.

Recommended R034 command:

```bash
.venv/bin/python scripts/infer_yolo_tiled.py \
  --weights experiments/exp-20260419-yolo-train-v1/weights/best.pt \
  --adaptive-weights experiments/exp-20260419-r004-yolo-train-v3-g17/weights/best.pt \
  --output-dir experiments/exp-20260420-r034-history-gated-motion-redetect-full \
  --frame-step 10 \
  --tile-size 640 --tile-overlap 0.25 --imgsz 640 \
  --adaptive-width-threshold 1400 \
  --adaptive-tile-size 448 --adaptive-tile-overlap 0.6 --adaptive-imgsz 896 \
  --conf 0.20 --adaptive-conf 0.35 \
  --max-distance 70 --max-gap 3 \
  --score-match-beta 0.5 --min-track-mean-score 0.5 --min-track-hits 4 \
  --normalize-motion-prediction \
  --motion-gate-min-hits 3 \
  --motion-gate-max-residual 35 \
  --track-motion-redetect \
  --track-redetect-roi-size 256 \
  --track-redetect-max-gap 3 \
  --track-redetect-min-track-hits 3 \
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
| clean R010 reference | `0.9016` | `0.8978` | `0.8733` | `0.9273 / 0.0093` | previous clean route |
| R033 history motion redetect | `0.9098` | `0.9060` | `0.8799` | `0.9285 / 0.0093` | best clean strict-IoU route |
| R034 history-gated motion redetect | `0.9185` | `0.9111` | `0.8778` | `0.9396 / 0.0093` | best clean center/presence and hard_3 recall route |

Group-wise center F1:

| Route | Group 01 | Group 17 | Group 21 |
|---|---:|---:|---:|
| R033 | `0.9804` | `0.8074` | `0.9414` |
| R034 | `0.9804` | `0.8378` | `0.9370` |

Group `17 hard_3` full-video interval:

| Route | Precision | Recall | F1 |
|---|---:|---:|---:|
| R010/R033 | `0.9524` | `0.1852` | `0.3101` |
| R034 | `1.0000` | `0.3889` | `0.5600` |

Source audit for R034:

- group `01`: `12` motion redetections before NMS;
- group `17`: `25` motion redetections before NMS;
- group `21`: `4` motion redetections before NMS.

## Ablation Notes

- Existing `--use-motion-prediction` alone did not change group `17` metrics.
- Motion gate with the old `track_redetect_min_track_hits=4` was negative because it prevented some normal associations without enabling earlier redetection.
- Lowering the redetect hit threshold to `3` was the key unlock; the motion gate then reduced the FP cost relative to no-gate `hits=3`.

## Verdict

R034 is a positive clean online-inference improvement. It is now the strongest clean route for center F1, presence F1, and the full-video `group 17 hard_3` interval. R033 should still be cited as the slightly stronger strict IoU@0.5 clean variant (`0.8799` vs R034 `0.8778`), while R034 is the stronger hard-case recall and innovation story.

