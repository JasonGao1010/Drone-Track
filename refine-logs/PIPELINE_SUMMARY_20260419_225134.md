# Research Pipeline Summary

**Direction**: hard-target RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-19 22:51 CST  
**Skill**: `/research-pipeline`  
**Status**: R020 box de-expansion calibrated the deployment routes. Robust `R020-R017` is now the recommended exact-video visual demo route; the clean research mainline remains R009/R010.

## What Changed

- Added `scripts/deexpand_detection_boxes.py` for shrink-around-center box calibration.
- Re-evaluated original R017/R018 under IoU@0.1, IoU@0.3, and IoU@0.5 to quantify the inflated-box issue.
- Ran R020 shrink sweeps over R017/R018 outputs.
- Selected balanced group-wise scales:
  - group `01`: unchanged
  - group `17`: width/height `0.55/0.55`
  - group `21`: width/height `0.77/0.60`
- Wrote R020 summary artifacts under `experiments/exp-20260419-r020-boxcalib-summary/`.

## Key Results

Persistent bbox evaluation uses sampled frames, persistent tracks with `min_track_hits=4`, and the same annotations as earlier runs.

| Setting | Center F1 @30 px | IoU@0.1 F1 | IoU@0.3 F1 | IoU@0.5 F1 | Presence F1 | No-target FPR |
|---|---:|---:|---:|---:|---:|---:|
| R017 original robust | 0.972 | 0.963 | 0.644 | 0.565 | 0.978 | 0.000 |
| R020-R017 balanced | 0.972 | 0.959 | 0.955 | 0.794 | 0.978 | 0.000 |
| R018 original aggressive | 0.974 | 0.961 | 0.640 | 0.562 | 0.985 | 0.009 |
| R020-R018 balanced | 0.974 | 0.957 | 0.951 | 0.789 | 0.985 | 0.009 |

## Interpretation

The box-size review concern was real, but it was highly fixable. Deployment calibration with expanded tiny labels made the low-resolution boxes too large; shrinking the boxes around their existing centers recovers strict IoU while preserving the near-hard-target center and presence behavior.

R020-R017 is now the best robust exact-video demo route because it keeps R017's zero no-target FPR and center F1 while improving IoU@0.5 from `0.565` to `0.794`. R020-R018 remains the aggressive high-recall route with the same one no-target false positive as R018.

## Best Current Deployment Mode

`experiments/exp-20260419-r020-r017-boxcalib-balanced/`

- center F1 @30 px: `0.972`
- IoU@0.3 F1: `0.955`
- IoU@0.5 F1: `0.794`
- presence F1: `0.978`
- no-target FPR: `0.000`
- `group 17 hard_3` center F1 remains `0.920`

## Caveat

R020 improves box tightness for the deployment-calibrated route, but it does not remove the transductive scope qualifier. The report should still present R009/R010 as the clean research mainline and R020-R017/R020-R018 as polished exact-video deployment variants.
