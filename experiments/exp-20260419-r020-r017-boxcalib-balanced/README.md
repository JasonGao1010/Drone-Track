# R020 R017 Balanced Box De-Expansion

Balanced box-size calibration for the robust deployment mode.

## Command

```bash
.venv/bin/python scripts/deexpand_detection_boxes.py \
  --input-dir experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target \
  --output-dir experiments/exp-20260419-r020-r017-boxcalib-balanced \
  --group-scale 17:0.55:0.55 \
  --group-scale 21:0.77:0.60 \
  --tag balanced_groupwise_shrink
```

## Results

Persistent tracks, `min_track_hits=4`.

| Metric | Original R017 | R020 balanced |
|---|---:|---:|
| Center F1 @ 30 px | 0.972 | 0.972 |
| IoU@0.1 F1 | 0.963 | 0.959 |
| IoU@0.3 F1 | 0.644 | 0.955 |
| IoU@0.5 F1 | 0.565 | 0.794 |
| Presence F1 | 0.978 | 0.978 |
| No-target FPR | 0.000 | 0.000 |

Group `17` hard-interval center metrics are unchanged; `hard_3` remains F1 `0.920`.
