# Research Pipeline Summary

**Direction**: hard-target RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-19 22:27 CST  
**Skill**: `/research-pipeline`  
**Status**: Deployment-calibrated upper-bound route established. Robust mode `R017` is recommended for zero no-target FPR; aggressive mode `R018` has the highest bbox F1 with one no-target false positive.

## What Changed

- Added tiny-target label expansion and `all_train` calibration support to `scripts/prepare_yolo_dataset.py`.
- Added `scripts/filter_single_target_per_frame.py` for the one-drone-per-video cleanup.
- Built a low-resolution calibration dataset for groups `17` and `21` with `21376` tiles and `18208` positive tiles.
- Fine-tuned the adaptive low-resolution branch for two epochs from the v3 specialist.
- Swept base/adaptive confidence and single-target cleanup operating points.

## Key Results

Persistent bbox evaluation uses center distance `<=30 px`, sampled frame step `10`, and `min_track_hits=4`.

| Setting | Bbox Precision | Bbox Recall | Bbox F1 | Group 01 F1 | Group 17 F1 | Group 21 F1 | Presence F1 | No-target FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Previous R010 | 0.949 | 0.858 | 0.902 | 0.966 | 0.807 | 0.933 | 0.927 | 0.009 |
| R012 calibrated branch | 0.954 | 0.929 | 0.941 | 0.966 | 0.915 | 0.943 | 0.977 | 0.000 |
| R017 robust mode | 0.999 | 0.947 | 0.972 | 0.987 | 0.947 | 0.988 | 0.978 | 0.000 |
| R018 aggressive mode | 0.994 | 0.955 | 0.974 | 0.987 | 0.953 | 0.988 | 0.985 | 0.009 |

## Interpretation

The previously flat `group 17 hard_3` bottleneck moved from `F1=0.310` under R010 to `0.920` under robust R017 and `0.931` under aggressive R018. The improvement did not come from a bigger backbone or generic optical/MIL tracking; it came from video-specific low-resolution calibration with expanded tiny labels plus single-target cleanup.

R017 should be treated as the robust demo setting because it preserves zero no-target FPR. R018 is valuable as an aggressive recall setting, but it has one no-target presence false positive.

## Best Current Deployment Mode

`experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target/`

- persistent bbox: precision `0.999`, recall `0.947`, F1 `0.972`
- group F1: `01=0.987`, `17=0.947`, `21=0.988`
- `group 17 hard_3`: precision `1.000`, recall `0.852`, F1 `0.920`
- presence F1 `0.978`, no-target FPR `0.000`

## Caveat

This is a deployment-calibrated upper-bound route because it uses all available low-resolution labeled frames from groups `17` and `21`. The clean report mainline should still distinguish this from the stricter temporal-split rescued v3 hybrid route.
