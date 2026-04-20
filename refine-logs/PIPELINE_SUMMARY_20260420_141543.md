# Research Pipeline Summary

**Direction**: hard-target RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-20 14:15 CST  
**Skill**: `/research-pipeline`  
**Status**: continuity / provenance issues are fixed, the report-facing evidence has been updated to the corrected continuity metric, and no new global replacement route beat the current mainline or robust demo route.

## What Changed

- Patched `scripts/evaluate_bbox.py` so `fragments` counts contiguous matched segments rather than only unique matched detector track IDs.
- Patched tiled inference and downstream postprocesses to keep filtered summary counts and row-level provenance (`detector` / `bridge` / `interpolate`) honest through rendering.
- Re-evaluated full sampled R023b global sanity and clean `R010` under the corrected continuity metric.
- Ran two broad follow-up probes on the clean `R010` route:
  - `R027`: `global_greedy` association;
  - `R028`: shifted adaptive grid (`adaptive_extra_grid_shift=0.5`).
- Ran one targeted dense-only hard-case probe:
  - `R029`: shifted adaptive grid plus `hits_mean_score` ranking on dense `group 17 hard_3`.

## Key Results

| Setting | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 | Continuity / Verdict |
|---|---:|---:|---:|---|
| full sampled R023b global sanity, corrected metric | `0.987` | `0.992 / 0.000` | `0.802` | `2.00` contiguous fragments per GT track, `0` ID switches |
| clean `R010`, corrected metric | `0.902` | existing headline unchanged | existing headline unchanged | `8.00` fragments, `8` ID switches |
| `R027` global-greedy association | `0.895` | `0.925 / 0.009` | n/a | negative; `group 17 hard_3` stays `0.310`, switches worsen |
| `R028` shifted adaptive grid on full videos | `0.888` | `0.928 / 0.009` | n/a | negative overall; only tiny `group 17 difficult/hard_2` gains |
| `R029` dense `17 hard_3` shifted grid + `hits_mean_score` | `0.944` | `0.948 / 0.000` | `0.893` | local dense-only gain, but fragments worsen `2 -> 22` |

## Best Current Artifacts

Clean research mainline remains:

`experiments/exp-20260419-r010-hard3-c035_score/`

Robust detector-level exact-video demo route remains:

`experiments/exp-20260419-r020-r017-boxcalib-balanced/`

Selected-clip motion-bridged demo route remains:

`experiments/exp-20260420-r023b-motionbridge-summary/`

Corrected sampled-continuity sanity for R023b:

`experiments/exp-20260420-r023b-r020-r017-global-motionbridge-eval-contfix/`

Optional dense-only hard-case refinement:

`experiments/exp-20260420-r029-g17-hard3-dense-shiftgrid-boxcalib-hitsmean-eval/`

## Final Claim Boundary

Now safe:

- "selected dense hard clips reach literal center/presence continuity after the explicit one-drone R023b postprocess"
- "full sampled R023b sanity reaches center F1 `0.987`, presence F1 `0.992`, no-target FPR `0.000`, and zero ID switches"
- "corrected sampled continuity is very strong but not literally gap-free: `2.00` contiguous fragments per GT track"

Still unsafe:

- "the detector itself boxes every frame of the full videos"
- "global R023b sampled sanity is 1 fragment per GT track"
- "R027/R028 are new stronger global routes"
- "R029 solves detector-level continuity cleanly"

## Remaining Follow-Up

Export/format `paper/REPORT_DRAFT.md` if a PDF or venue-style artifact is required. If more effect improvement is desired beyond report export, the highest-value target is still detector-level continuity on `group 17 hard_3`, not another broad global sweep.
