# Research Pipeline Summary

**Direction**: literature-guided algorithmic improvement for RGB drone detection and tracking on videos `01`, `17`, and `21`  
**Date**: 2026-04-20 16:05 CST  
**Skill**: `/research-pipeline` with `AUTO_PROCEED=true`  
**Status**: R033 is a positive clean-route accuracy improvement inspired by SAHI, ByteTrack, detection-history-aware small-object tracking, and tracking-by-detection.

## Literature-Informed Choice

Recent relevant methods suggest three useful principles:

- sliced inference helps small/far objects;
- low-confidence evidence should be filtered through track history instead of blindly discarded;
- tiny-object trackers can reduce candidate regions using detection history.

R032 had already tested the low-score association idea and did not improve the mainline. Therefore R033 selected the more promising idea: **history-guided local redetection**.

## What Changed

`scripts/infer_yolo_tiled.py` now supports:

- YOLO ROI redetection around predicted active-track positions;
- local frame-difference motion redetection around predicted active-track positions;
- track-size box prior, where motion recovers center and the previous detector box supplies box size.

The recommended artifact is:

`experiments/exp-20260420-r033-history-motion-redetect-tracksize-full/`

## Key Results

| Setting | Center F1 @30 px | IoU@0.3 F1 | IoU@0.5 F1 | Presence F1 / FPR | Verdict |
|---|---:|---:|---:|---:|---|
| clean `R010` reference | `0.9016` | `0.8978` | `0.8733` | `0.9273 / 0.0093` | previous clean route |
| R033 component-box motion | `0.9098` | `0.8911` | `0.8668` | `0.9285 / 0.0093` | center positive, box rough |
| R033 track-size motion | `0.9098` | `0.9060` | `0.8799` | `0.9285 / 0.0093` | recommended |

Group-wise center F1:

| Route | Group 01 | Group 17 | Group 21 |
|---|---:|---:|---:|
| R010 | `0.9662` | `0.8074` | `0.9331` |
| R033 track-size motion | `0.9804` | `0.8074` | `0.9414` |

## Claim Boundary

R033 improves clean sampled accuracy and gives a more innovative method story than plain tiled YOLO. However:

- full-video `group 17 hard_3` remains unchanged at `0.3101`;
- corrected mean fragments worsen from `3.33` to `5.67`;
- R033 should be framed as an accuracy-oriented clean-route improvement, not a continuity or hard_3 solution.

## Best Current Artifacts

Literature scan:

`review-stage/METHOD_SCAN_R033_20260420.md`

R033 summary:

`experiments/exp-20260420-r033-history-guided-redetect-summary/README.md`

Recommended R033 clean accuracy run:

`experiments/exp-20260420-r033-history-motion-redetect-tracksize-full/`

Clean continuity reference still useful:

`experiments/exp-20260419-r010-hard3-c035_score/`

Final deployment/demo route remains:

`experiments/exp-20260420-r030-r023b-featureaware-boxcalib/`

## Remaining Follow-Up

If the report is updated, present R033 as a literature-guided algorithmic variant that improves sampled center and IoU metrics, while preserving the existing caveat that hard_3 continuity still needs the deployment-specific R023b/R030 route.

