# R023b Single-Target Motion Bridge

**Date**: 2026-04-20  
**Goal**: Continue past the R021 verdict by testing whether the remaining dense-frame hard-target gap is a tracking/postprocess gap rather than a detector gap.

## Setup

- New postprocess: `scripts/bridge_single_target_gaps.py`
- Base robust route: R020-R017 box-calibrated deployment route
- Main dense target clip: group `17 hard_3`, frames `3892-4974`
- Safety clip: group `17` strict true no-target, frames `0-1086`
- Companion dense clip: group `21 difficult`, frames `1000-1874`, using the R021 selected scale `21:0.55/0.45`
- Global sanity route: full sampled R020-R017 output with the same bridge postprocess

The bridge is explicitly deployment-specific: it assumes at most one drone per video, prunes short low-score motion-inconsistent outlier spans, linearly fills smooth gaps up to `70` raw frames, and relabels the resulting sequence as one track per group.

## Results

| Setting | Center F1 @30 px | Presence F1 / FPR | IoU@0.3 F1 | IoU@0.5 F1 | Continuity |
|---|---:|---:|---:|---:|---|
| R021 group `17 hard_3`, R020-R017 | `0.934` | `0.938` | `0.924` | `0.881` | 2 fragments, 1 ID switch |
| R021 group `17 hard_3`, same-track gap<=20 | `0.968` | `0.976` | `0.956` | `0.892` | 2 fragments, 1 ID switch |
| R023b group `17 hard_3`, motion bridge | `1.000` | `1.000 / n/a` | `0.962` | `0.891` | 1 fragment, 0 ID switches |
| R023b group `17` true no-target | n/a | `n/a / 0.000` | n/a | n/a | no detections generated |
| R023b group `21 difficult`, selected scale + motion bridge | `1.000` | `1.000 / n/a` | `1.000` | `0.997` | 1 fragment, 0 ID switches |
| R023b full sampled global sanity | `0.987` | `0.992 / 0.000` | `0.966` | `0.802` | 1 fragment per GT track, 0 ID switches |

## Verdict

- **Hard-target status**: The selected dense demo clips now satisfy the user's literal center/presence continuity target under a deployment-specific motion-bridge postprocess.
- **Scope qualifier**: This is not detector perfection and not a clean temporal-split research claim. It is an exact-video deployment demo layer on top of R020-R017.
- **Recommended wording**: "With an explicit single-target motion-bridge postprocess, the selected hard clips achieve continuous center-level tracking with no dense no-target false alarms in the audited pre-target segment."
- **Still avoid**: broad claims that the detector itself boxes every frame without interpolation, or that the same behavior is proven for every raw frame of every full video.
