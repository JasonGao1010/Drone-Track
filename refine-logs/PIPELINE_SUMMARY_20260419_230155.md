# Research Pipeline Summary

**Direction**: hard-target RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-19 23:01 CST  
**Skill**: `/research-pipeline`  
**Status**: R013 qualitative packaging is complete and the first Chinese report draft has been created. R020-R017 remains the recommended exact-video visual demo route; R009/R010 remain the clean research mainline.

## What Changed

- Added `scripts/make_qualitative_panels.py`.
- Generated report-ready qualitative panels under `experiments/exp-20260419-r013-qualitative-packaging/`.
- Compared tuned B1, tiled YOLO v1, clean R010, and R020-R017 on selected scenes.
- Started `paper/REPORT_DRAFT.md` with the required report structure:
  - task/data
  - complex-background small-target method survey
  - method
  - experiments and ablations
  - qualitative analysis
  - limitations and conclusion

## Qualitative Panels

| Panel | Scene | Purpose |
|---|---|---|
| `g01_clear_stable.png` | group `01`, frame `50` | clear high-resolution case; detector routes are stable while B1 still shows clutter |
| `g17_no_target_fp.png` | group `17`, frame `600` | no-target interval; B1 false positives versus detector no-target control |
| `g17_hard3_recovery.png` | group `17`, frame `3890` | hard_3 tiny-target recovery by R020-R017 |
| `g21_difficult_background.png` | group `21`, frame `1280` | difficult background comparison |
| `g01_remaining_failure.png` | group `01`, frame `3700` | honest remaining miss case |

## Current Report Narrative

The report should lead with the clean research story:

1. Classical RGB motion baseline is useful but limited.
2. IR late validation and MOG2 are honest negative ablations.
3. Tiled YOLO v1 gives the first major jump.
4. Resolution-adaptive RGB branching and score-aware track filtering form the clean mainline.
5. R020-R017/R020-R018 are deployment-calibrated exact-video demo variants, not broad generalization claims.

## Best Current Demo Artifact

`experiments/exp-20260419-r020-r017-boxcalib-balanced/`

- center F1 @30 px: `0.972`
- IoU@0.3 F1: `0.955`
- IoU@0.5 F1: `0.794`
- presence F1: `0.978`
- no-target FPR: `0.000`

## Remaining Follow-Up

R021 dense-frame selected-clip audit remains open. It is only needed if the final wording wants to approach literal "有目标必有框 / 不断跟" claims rather than the currently supported sampled-frame claims.
