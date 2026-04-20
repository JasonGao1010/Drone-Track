# Research Pipeline Summary

**Direction**: improve the algorithmic detector-tracker mainline for RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-20 15:10 CST  
**Skill**: `/research-pipeline`  
**Status**: an algorithmic score-hysteresis tracker extension was implemented and evaluated, but it did not improve the clean R010 mainline.

## What Changed

- Added `--min-new-track-score` and `--adaptive-min-new-track-score` to `scripts/infer_yolo_tiled.py`.
- New behavior: low-score detections can extend an existing track, but cannot start new tracks unless they exceed the new-track threshold.
- Ran full sampled-video R032 sweeps around the clean R010 route:
  - lower adaptive confidence with delayed new-track starts;
  - stricter track mean-score filtering;
  - R010 confidence with a stricter new-track threshold.
- Ran a focused `group 17` probe with a longer `max_gap=5`.

## Key Results

| Setting | Center F1 @30 px | Precision | Recall | Group 17 F1 | Hard_3 F1 | Verdict |
|---|---:|---:|---:|---:|---:|---|
| clean `R010` reference | `0.9016` | `0.9494` | `0.8583` | `0.8074` | `0.3101` | keep |
| R032 `conf=0.25`, start `0.35` | `0.8964` | `0.9348` | `0.8610` | `0.7953` | `0.3101` | reject |
| R032 `conf=0.30`, start `0.35` | `0.8970` | `0.9383` | `0.8592` | `0.7964` | `0.3101` | reject |
| R032 `conf=0.30`, start `0.35`, mean `0.55` | `0.8987` | `0.9420` | `0.8592` | `0.8005` | `0.3101` | reject |
| R032 `conf=0.35`, start `0.40` | `0.9016` | `0.9494` | `0.8583` | `0.8074` | `0.3101` | tie with R010 |

Focused `group 17` R032 with `max_gap=5` reached group `17` F1 `0.7995`, below R010's group `17` F1 `0.8074`, and hard_3 stayed `0.3101`.

## Interpretation

The R032 mechanism is a clean algorithmic extension, but the evidence says it should not replace the current mainline. Lower adaptive thresholds add a little recall but admit enough clutter to reduce F1, while the hard_3 tail is unchanged across all comparable runs. This makes R032 a useful negative follow-up: the remaining clean-mainline bottleneck likely requires better detector evidence for the hardest small-target segment, not another simple score-threshold or association hysteresis tweak.

## Best Current Artifacts

Clean research mainline remains:

`experiments/exp-20260419-r010-hard3-c035_score/`

R032 negative follow-up summary:

`experiments/exp-20260420-r032-hysteresis-summary/`

Robust detector-level exact-video demo route remains:

`experiments/exp-20260419-r020-r017-boxcalib-balanced/`

Selected-clip motion-bridged demo route remains:

`experiments/exp-20260420-r023b-motionbridge-summary/`

Final visual-demo box-calibrated route remains:

`experiments/exp-20260420-r030-r023b-featureaware-boxcalib/`

## Remaining Follow-Up

If further algorithmic improvement is still desired, the next highest-value direction is not another threshold sweep. It should be a detector-side hard_3 evidence improvement, such as a better cleanly separated hard-case training protocol or a non-video-specific temporal detection model, with the clean/deployment split preserved.

