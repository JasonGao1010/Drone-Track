# Research Pipeline Summary

**Direction**: hard-target RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-20 10:42 CST  
**Skill**: `/research-pipeline`  
**Status**: R023b continues past the R021 audit. The literal selected-clip hard target is now reached at center/presence continuity level, but only with an explicit one-drone deployment motion-bridge postprocess.

## What Changed

- Added `scripts/bridge_single_target_gaps.py`.
- The postprocess:
  - prunes short low-score motion-inconsistent outlier spans;
  - bridges smooth gaps up to `70` raw frames;
  - relabels selected outputs as one track per group under the one-drone video assumption.
- Ran R023b on:
  - group `17 hard_3` dense clip;
  - group `17` strict true no-target dense clip;
  - group `21 difficult` dense clip with selected scale `21:0.55/0.45`;
  - full sampled R020-R017 route as a sanity check.

## Key Results

| Setting | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 | Continuity |
|---|---:|---:|---:|---|
| `17 hard_3` R020-R017 dense baseline | `0.934` | `0.938` | `0.881` | 2 fragments, 1 ID switch |
| `17 hard_3` R021 same-track gap<=20 | `0.968` | `0.976` | `0.892` | 2 fragments, 1 ID switch |
| `17 hard_3` R023b motion bridge | `1.000` | `1.000` | `0.891` | 1 fragment, 0 ID switches |
| `17` true no-target R023b | n/a | FPR `0.000` | n/a | no detections generated |
| `21 difficult` selected scale + R023b | `1.000` | `1.000` | `0.997` | 1 fragment, 0 ID switches |
| full sampled R020-R017 + R023b | `0.987` | `0.992 / 0.000` | `0.802` | 1 fragment per GT track, 0 ID switches |

## Best Current Artifacts

Clean research mainline remains:

`experiments/exp-20260419-r009-score-smooth/`

Robust detector-level exact-video demo route remains:

`experiments/exp-20260419-r020-r017-boxcalib-balanced/`

Motion-bridged hard-target selected-clip demo route:

`experiments/exp-20260420-r023b-motionbridge-summary/`

`experiments/exp-20260420-r023b-g17-hard3-dense-motionbridge/`

`experiments/exp-20260420-r023b-g21-difficult-dense-s055_045-motionbridge/`

Global sampled sanity for the motion bridge:

`experiments/exp-20260420-r023b-r020-r017-global-motionbridge/`

## Final Claim Boundary

Now safe:

- "with an explicit one-drone deployment motion bridge, selected dense hard clips reach continuous center-level tracking"
- "strict group 17 pre-target no-target dense clip remains at FPR 0.000"
- "full sampled sanity improves to center F1 0.987 while preserving no-target FPR 0.000"

Still unsafe:

- "the detector itself boxes every frame"
- "the clean temporal-split method has unbroken tracking"
- "the behavior is proven for every raw frame of all full videos"

## Remaining Follow-Up

Polish `paper/REPORT_DRAFT.md` into the final submission report, explicitly separating:

- clean mainline: R009/R010;
- robust detector-level deployment route: R020-R017;
- hard-target postprocessed demo route: R023b.
