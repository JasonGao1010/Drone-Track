# R020 Box De-Expansion Calibration

**Date**: 2026-04-19 22:51 CST  
**Purpose**: Fix the deployment-calibrated route's inflated boxes without changing target centers, track IDs, or presence decisions.

## Setup

- Postprocess: `scripts/deexpand_detection_boxes.py`
- Input robust mode: `experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target/`
- Input aggressive mode: `experiments/exp-20260419-r018-basec002-adaptc010-calib-single-target/`
- Recommended balanced scales:
  - group `01`: unchanged
  - group `17`: width `0.55`, height `0.55`
  - group `21`: width `0.77`, height `0.60`

The postprocess shrinks each predicted box around its existing center, so center-distance metrics and presence metrics are expected to stay unchanged. The goal is stricter IoU recovery after the deployment calibration branch learned expanded tiny-object labels.

## Main Results

| Variant | Center F1 | IoU@0.1 F1 | IoU@0.3 F1 | IoU@0.5 F1 | Presence F1 | No-target FPR |
|---|---:|---:|---:|---:|---:|---:|
| R017 original robust | 0.972 | 0.963 | 0.644 | 0.565 | 0.978 | 0.000 |
| R017 + balanced de-expansion | 0.972 | 0.959 | 0.955 | 0.794 | 0.978 | 0.000 |
| R018 original aggressive | 0.974 | 0.961 | 0.640 | 0.562 | 0.985 | 0.009 |
| R018 + balanced de-expansion | 0.974 | 0.957 | 0.951 | 0.789 | 0.985 | 0.009 |

## Sweep Notes

The initial ratio-derived shrink (`17:0.42/0.43`, `21:0.77/0.60`) fixed group `21` but over-shrank group `17`. A softer group `17` shrink and ratio-style group `21` shrink gave the best overall strict-IoU compromise.

R017 IoU@0.5 sweep:

| Setting | Group 17 scale | Group 21 scale | Overall F1 |
|---|---|---|---:|
| Original | `1.00 / 1.00` | `1.00 / 1.00` | 0.565 |
| Ratio | `0.42 / 0.43` | `0.77 / 0.60` | 0.755 |
| Soft | `0.50 / 0.50` | `0.85 / 0.70` | 0.767 |
| X-soft | `0.55 / 0.55` | `0.90 / 0.75` | 0.776 |
| Balanced | `0.55 / 0.55` | `0.77 / 0.60` | 0.794 |

## Verdict

R020 supports using the deployment-calibrated route for visual demo/report figures more safely. The robust recommendation is now:

`experiments/exp-20260419-r020-r017-boxcalib-balanced/`

It keeps R017's center-match performance and zero no-target FPR while substantially improving strict box overlap. The remaining caution is unchanged: this is still a deployment-calibrated upper-bound route, not the clean temporal-split research mainline.
