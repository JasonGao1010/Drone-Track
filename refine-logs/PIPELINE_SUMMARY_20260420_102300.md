# Research Pipeline Summary

**Direction**: hard-target RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-20 10:23 CST  
**Skill**: `/research-pipeline`  
**Status**: R021 dense-frame selected-clip audit is complete. The deployment route is near the user's hard target, but still does not support literal "every-frame boxed / unbroken tracking" claims.

## What Changed

- Added clip-aware dense inference via `scripts/infer_yolo_tiled.py --clip GROUP:START_FRAME:END_FRAME`.
- Updated bbox and presence evaluators to respect clip metadata.
- Added `scripts/interpolate_track_gaps.py` for conservative same-track short-gap interpolation.
- Ran dense audits for:
  - group `17` strict no-target frames `0-1086`
  - group `17 hard_3` frames `3892-4974`
  - group `21 difficult` frames `1000-1874`
- Updated `paper/REPORT_DRAFT.md`, `findings.md`, `idea-stage/docs/research_contract.md`, and `refine-logs/EXPERIMENT_LOG.md` with the R021 verdict.

## Dense-Audit Takeaways

| Clip / Variant | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 | Takeaway |
|---|---:|---:|---:|---|
| group `17` true no-target, R020-R017 | n/a | FPR `0.000` | n/a | No persistent background drift before first CVAT target frame. |
| group `17 hard_3`, R020-R017 | `0.934` | `0.938` | `0.881` | Strong but not every-frame perfect. |
| group `17 hard_3`, R020-R018 | `0.909` | `0.924` | `0.846` | Aggressive sampled mode is worse in dense hard_3. |
| group `17 hard_3`, R020-R017 + gap<=20 interpolation | `0.968` | `0.976` | `0.892` | Short-gap tracking postprocess helps, long gap remains. |
| group `21 difficult`, R020-R017 | `0.993` | `0.993` | `0.069` | Center tracking near-continuous; dense strict box scale still off. |
| group `21 difficult`, selected scale `21:0.55:0.45` | `0.993` | `0.993` | `0.990` | Clip-specific box-scale diagnostic, not global replacement. |

## Best Current Demo Artifact

Global robust demo route remains:

`experiments/exp-20260419-r020-r017-boxcalib-balanced/`

- center F1 @30 px: `0.972`
- IoU@0.3 F1: `0.955`
- IoU@0.5 F1: `0.794`
- presence F1: `0.978`
- no-target FPR: `0.000`

Optional R021 dense hard_3 postprocess:

`experiments/exp-20260420-r021-g17-hard3-dense-interp20/`

- dense group `17 hard_3` center F1: `0.968`
- dense group `17 hard_3` presence F1: `0.976`
- should be described as same-track interpolation for short gaps, not detector perfection.

## Final Claim Boundary

Safe wording:

- "near-hard-target demo behavior"
- "near-continuous tracking on selected dense audit clips"
- "zero persistent background false positives before annotated target onset in group 17"

Unsafe wording:

- "every frame has a box"
- "unbroken tracking"
- "zero misses"
- "box-perfect tracking on all frames"

## Remaining Follow-Up

Polish `paper/REPORT_DRAFT.md` into the final submission report, using the R021 wording above.
