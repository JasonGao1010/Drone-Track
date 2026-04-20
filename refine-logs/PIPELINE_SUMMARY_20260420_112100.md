# Research Pipeline Summary

**Direction**: hard-target RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-20 11:21 CST  
**Skill**: `/research-pipeline`  
**Status**: the R023b hard-target continuation has been folded into the polished report draft with explicit claim boundaries.

## What Changed

- Polished `paper/REPORT_DRAFT.md` into the current submission-facing Markdown report.
- The report now separates:
  - clean mainline: R009/R010 rescued v3 resolution-adaptive detector with score-aware filtering;
  - detector-level deployment route: R020-R017 box-calibrated exact-video demo route;
  - postprocessed demo route: R023b single-target motion bridge.
- The report uses R023b for the user's selected dense hard-target demo, while keeping it clearly labeled as one-drone deployment postprocessing.
- Qualitative panels from `experiments/exp-20260419-r013-qualitative-packaging/` are linked in the report.

## Key Reported Results

| Setting | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 | Scope |
|---|---:|---:|---:|---|
| clean mainline R009/R010 | `0.899-0.902` | strong sampled-frame route | n/a | clean research method |
| R020-R017 detector-level demo | `0.972` | FPR `0.000` | `0.794` | exact-video deployment route |
| `17 hard_3` R023b dense demo | `1.000` | `1.000` | `0.891` | selected dense hard clip |
| `17` true no-target R023b | n/a | FPR `0.000` | n/a | strict no-target safety clip |
| `21 difficult` selected scale + R023b | `1.000` | `1.000` | `0.997` | selected dense hard clip |
| full sampled R020-R017 + R023b | `0.987` | `0.992 / 0.000` | `0.802` | global sanity check |

## Claim Boundary

Safe wording:

- "with an explicit one-drone deployment motion bridge, selected dense hard clips reach continuous center-level tracking"
- "the strict group 17 pre-target no-target dense clip remains at FPR 0.000"
- "the clean research mainline improves strongly over classical RGB and tiled YOLO baselines"

Unsafe wording:

- "the detector itself boxes every frame"
- "the clean temporal-split method has unbroken tracking"
- "the result proves broad state-of-the-art generalization"

## Remaining Follow-Up

Run a final claim-to-evidence audit on `paper/REPORT_DRAFT.md`, then export/compile the report if needed.
