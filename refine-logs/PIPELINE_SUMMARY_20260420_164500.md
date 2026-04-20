# Research Pipeline Summary

**Direction**: continue algorithmic improvement and innovation for RGB drone detection/tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-20 16:45 CST  
**Skill**: `/research-pipeline` with project-local ARIS workflow  
**Status**: R034 is a positive clean-route hard-case improvement. It becomes the strongest clean center/presence and `group 17 hard_3` recall variant, while R033 remains slightly better for strict clean IoU@0.5.

## Diagnosis

R033 improved clean sampled metrics but left full-video `group 17 hard_3` unchanged. A focused audit found the key failure:

- frames `3900`, `3910`, and `3930` are correct detector hits;
- R033 requires `track_redetect_min_track_hits=4`, so local redetection is not active yet;
- frame `3950` attaches a motion-inconsistent detector box about `57 px` away from GT;
- that bad hit poisons the track history and moves later local search away from the drone.

## What Changed

`scripts/infer_yolo_tiled.py` now supports:

- `Track.prev_frame` for velocity normalization;
- `--normalize-motion-prediction`;
- `--max-motion-step`;
- `--motion-gate-min-hits`;
- `--motion-gate-max-residual`.

The recommended R034 route uses normalized motion prediction, a residual gate of `35 px`, and starts local motion redetection after `3` stable hits instead of `4`.

## Key Results

| Setting | Center F1 @30 px | IoU@0.3 F1 | IoU@0.5 F1 | Presence F1 / FPR | Verdict |
|---|---:|---:|---:|---:|---|
| clean `R010` reference | `0.9016` | `0.8978` | `0.8733` | `0.9273 / 0.0093` | previous clean route |
| R033 history motion redetect | `0.9098` | `0.9060` | `0.8799` | `0.9285 / 0.0093` | best clean strict-IoU route |
| R034 history-gated motion redetect | `0.9185` | `0.9111` | `0.8778` | `0.9396 / 0.0093` | best clean center/presence and hard_3 recall route |

Group-wise center F1:

| Route | Group 01 | Group 17 | Group 21 |
|---|---:|---:|---:|
| R033 | `0.9804` | `0.8074` | `0.9414` |
| R034 | `0.9804` | `0.8378` | `0.9370` |

Full-video `group 17 hard_3` improves from F1 `0.3101` to `0.5600`, with precision `1.0000` and recall `0.3889`.

## Claim Boundary

R034 is a clean online inference improvement, not an exact-video deployment calibration or offline bridge. It improves center/presence and hard-case recall, but it does not make hard_3 perfect. R023b/R030 remain the final demo route. R033 should remain in the report as the slightly stronger strict-IoU clean route.

## Best Current Artifacts

R034 summary:

`experiments/exp-20260420-r034-history-gated-motion-redetect-summary/README.md`

Recommended R034 run:

`experiments/exp-20260420-r034-history-gated-motion-redetect-full/`

R034 evaluation:

`experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/`

Final deployment/demo route remains:

`experiments/exp-20260420-r030-r023b-featureaware-boxcalib/`

