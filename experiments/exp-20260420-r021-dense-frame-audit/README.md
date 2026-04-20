# R021 Dense-Frame Selected-Clip Audit

**Date**: 2026-04-20  
**Goal**: Check whether the deployment-calibrated demo route supports literal hard-target claims such as "every frame has a box", "unbroken tracking", and "zero no-target false positives".

## Setup

- Base route: R020-R017 robust deployment route.
- Inference density: `frame_step=1`.
- Time-equivalent tracker gap: `max_gap=30`, matching the previous sampled route's `frame_step=10, max_gap=3`.
- Clips:
  - group `17` strict no-target: frames `0-1086`
  - group `17 hard_3`: frames `3892-4974`
  - group `21 difficult`: frames `1000-1874`
- Added support code:
  - `scripts/infer_yolo_tiled.py` now supports `--clip GROUP:START_FRAME:END_FRAME`.
  - `scripts/evaluate_bbox.py` and `scripts/evaluate_presence.py` now respect clip metadata in `run_summary.json`.
  - `scripts/interpolate_track_gaps.py` fills short within-track gaps for a conservative tracking postprocess.

## Results

| Clip / Variant | Center F1 @30 px | Presence F1 | IoU@0.3 F1 | IoU@0.5 F1 | Key takeaway |
|---|---:|---:|---:|---:|---|
| group 17 strict no-target, R020-R017 | n/a | FPR `0.000` | n/a | n/a | No persistent background drift before the first annotated target frame. |
| group 17 hard_3, R020-R017 | `0.934` | `0.938` | `0.924` | `0.881` | Strong but not literal every-frame tracking: 130 center misses over 1083 frames. |
| group 17 hard_3, R020-R018 | `0.909` | `0.924` | `0.889` | `0.846` | Aggressive sampled-frame mode did not improve dense hard_3 behavior. |
| group 17 hard_3, R020-R017 + same-track interpolation gap<=20 | `0.968` | `0.976` | `0.956` | `0.892` | Short-gap interpolation helps substantially, but a long miss remains. |
| group 21 difficult, R020-R017 | `0.993` | `0.993` | `0.977` | `0.069` | Center tracking is nearly continuous, but R020's balanced group-21 boxes are too large for strict IoU@0.5 in this clip. |
| group 21 difficult, selected scale `21:0.55:0.45` | `0.993` | `0.993` | `0.993` | `0.990` | Clip-specific shrink fixes box tightness, but it should not replace the global R020 scale without a broader trade-off check. |

## Diagnostics

- The apparent group 17 no-target false positives in the broader `0-1100` run occur at frames `1094-1099` (`43.76-43.96s`), where CVAT already annotates the target. This is a coarse interval-label boundary issue, not background drift.
- In group 17 hard_3, most R020-R017 misses are short holes, but there is one long missing/reacquisition segment around frames `4197-4252`. Same-track interpolation with `max_gap_frames=20` removes many short holes while leaving this long segment honest.
- In group 21 difficult, center localization is excellent; strict IoU fails because the balanced R020 group-21 box scale remains too large for this particular dense clip.
- A global sampled sanity check with group-21 scale `0.55/0.45` reduced full-run IoU@0.5 F1 (`0.794 -> 0.775`), so the final report should keep R020 balanced as the global demo route and mention the group-21 dense scale only as a clip-level diagnostic.

## Verdict

The hard target is **not literally achieved**. The project is now near the hard target for demo purposes, and conservative interpolation pushes the hardest dense clip closer, but the evidence still does not support "every frame boxed" or "unbroken tracking" without qualifiers.

Safe report wording:

- "near-continuous tracking on selected dense audit clips"
- "zero persistent background false positives before the annotated target onset in group 17"
- "remaining long-gap failure in group 17 hard_3"
- "box tightness is strong globally after R020, but group-specific scale trade-offs remain under dense scrutiny"
