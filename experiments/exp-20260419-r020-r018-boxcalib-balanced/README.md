# R020 R018 Balanced Box De-Expansion

Balanced box-size calibration for the aggressive recall deployment mode.

## Command

```bash
.venv/bin/python scripts/deexpand_detection_boxes.py \
  --input-dir experiments/exp-20260419-r018-basec002-adaptc010-calib-single-target \
  --output-dir experiments/exp-20260419-r020-r018-boxcalib-balanced \
  --group-scale 17:0.55:0.55 \
  --group-scale 21:0.77:0.60 \
  --tag balanced_groupwise_shrink
```

## Results

Persistent tracks, `min_track_hits=4`.

| Metric | Original R018 | R020 balanced |
|---|---:|---:|
| Center F1 @ 30 px | 0.974 | 0.974 |
| IoU@0.1 F1 | 0.961 | 0.957 |
| IoU@0.3 F1 | 0.640 | 0.951 |
| IoU@0.5 F1 | 0.562 | 0.789 |
| Presence F1 | 0.985 | 0.985 |
| No-target FPR | 0.009 | 0.009 |

This remains the high-recall mode, with the same one no-target presence false positive as the original R018.
