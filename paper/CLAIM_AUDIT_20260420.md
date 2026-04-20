# Claim-to-Evidence Audit

**Date**: 2026-04-20 18:17 CST  
**Audited artifact**: `paper/REPORT_DRAFT.md`  
**Verdict**: PASS, with the existing scope caveat that R023b/R030 remain deployment-calibrated postprocess/demo routes rather than detector-only claims.

## Audited Claims

| Report claim | Report value | Evidence file | Raw value | Verdict |
|---|---:|---|---:|---|
| Tuned RGB B1 center F1 | `0.410` | `experiments/exp-20260419-continued-rgb-b1-sweep/evals/004_thr10_mina3_maxa300_box48_dist40_gap3_hits3/bbox_metrics.json` | `0.409710` | PASS |
| Tiled YOLO v1 center F1 | `0.812` | `experiments/exp-20260419-yolo-infer-v1-fixed-eval/bbox_persistent_center30/bbox_metrics.json` | `0.812015` | PASS |
| R009 clean mainline center F1 | `0.899` | `experiments/exp-20260419-r009-score-smooth-eval/bbox_persistent_center30/bbox_metrics.json` | `0.899481` | PASS |
| R010 narrow hard_3 probe center F1 | `0.902` | `experiments/exp-20260419-r010-hard3-c035_score-eval/bbox_persistent_center30/bbox_metrics.json` | `0.901554` | PASS |
| R033 clean center / IoU@0.5 F1 | `0.910 / 0.880` | `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_persistent_center30/bbox_metrics.json`; `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_persistent_iou05/bbox_metrics.json` | `0.909771 / 0.879850` | PASS |
| R033 IoU@0.3 F1 | `0.906` | `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_persistent_iou03/bbox_metrics.json` | `0.906031` | PASS |
| R033 presence/FPR | `0.9285 / 0.0093` | `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/presence_persistent/presence_metrics.json` | `0.928530 / 0.009259` | PASS |
| R033 group 01 / 17 / 21 center F1 | `0.9804 / 0.8074 / 0.9414` | `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_persistent_center30/bbox_metrics.json` | `0.980437 / 0.807388 / 0.941406` | PASS |
| R033 hard_3 unchanged | `0.3101` | `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_interval_persistent_center30/bbox_interval_metrics.json` | `0.310078` | PASS |
| R034 clean center / presence F1 | `0.919 / 0.940` | `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_persistent_center30/bbox_metrics.json`; `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/presence_persistent/presence_metrics.json` | `0.918519 / 0.939620` | PASS |
| R034 clean IoU@0.3 / IoU@0.5 F1 | `0.911 / 0.878` | `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_persistent_iou03/bbox_metrics.json`; `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_persistent_iou05/bbox_metrics.json` | `0.911111 / 0.877778` | PASS |
| R034 group 01 / 17 / 21 center F1 | `0.9804 / 0.8378 / 0.9370` | `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_persistent_center30/bbox_metrics.json` | `0.980437 / 0.837803 / 0.937008` | PASS |
| R034 hard_3 F1 | `0.5600` | `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_interval_persistent_center30/bbox_interval_metrics.json` | `0.560000` | PASS |
| R010 / R033 / R034 continuity | `0.858 / 3.33 / 8`; `0.873 / 5.67 / 8`; `0.890 / 5.67 / 10` | `experiments/exp-20260419-r010-hard3-c035_score-eval/bbox_persistent_center30/bbox_metrics.json`; `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_persistent_center30/bbox_metrics.json`; `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_persistent_center30/bbox_metrics.json` | `0.858296 / 3.333333 / 8`; `0.872646 / 5.666667 / 8`; `0.889686 / 5.666667 / 10` | PASS |
| R020-R017 center F1 | `0.972` | `experiments/exp-20260419-r020-r017-boxcalib-balanced-eval/bbox_persistent_center30/bbox_metrics.json` | `0.972376` | PASS |
| R020-R017 IoU@0.5 F1 | `0.794` | `experiments/exp-20260419-r020-r017-boxcalib-balanced-eval/bbox_persistent_iou05/bbox_metrics.json` | `0.793738` | PASS |
| R020-R017 no-target FPR | `0.000` | `experiments/exp-20260419-r020-r017-boxcalib-balanced-eval/presence_persistent/presence_metrics.json` | `0.000000` | PASS |
| R020-R018 center / IoU@0.5 F1 | `0.974 / 0.789` | `experiments/exp-20260419-r020-r018-boxcalib-balanced-eval/bbox_persistent_center30/bbox_metrics.json`; `experiments/exp-20260419-r020-r018-boxcalib-balanced-eval/bbox_persistent_iou05/bbox_metrics.json` | `0.974382 / 0.788655` | PASS |
| R021 group 17 hard_3 dense center/presence/IoU@0.5 | `0.934 / 0.938 / 0.881` | `experiments/exp-20260420-r021-g17-hard3-dense-eval/` | `0.934314 / 0.938235 / 0.881373` | PASS |
| R021 gap<=20 group 17 hard_3 center/presence/IoU@0.5 | `0.968 / 0.976 / 0.892` | `experiments/exp-20260420-r021-g17-hard3-dense-interp20-eval/` | `0.967864 / 0.976371 / 0.892250` | PASS |
| R021 group 21 difficult center/presence/IoU@0.5 | `0.993 / 0.993 / 0.069` | `experiments/exp-20260420-r021-g21-difficult-dense-eval/` | `0.993096 / 0.993096 / 0.069045` | PASS |
| R023b group 17 hard_3 dense center/presence/IoU@0.5 | `1.000 / 1.000 / 0.891` | `experiments/exp-20260420-r023b-g17-hard3-dense-motionbridge-eval/` | `1.000000 / 1.000000 / 0.891043` | PASS |
| R023b group 17 no-target FPR | `0.000` | `experiments/exp-20260420-r023b-g17-true-notarget-dense-motionbridge-eval/presence_persistent/presence_metrics.json` | `0.000000` | PASS |
| R023b group 21 selected dense center/presence/IoU@0.5 | `1.000 / 1.000 / 0.997` | `experiments/exp-20260420-r023b-g21-difficult-dense-s055_045-motionbridge-eval/` | `1.000000 / 1.000000 / 0.996571` | PASS |
| R023b full sampled center/presence/FPR/IoU@0.5 | `0.987 / 0.992 / 0.000 / 0.802` | `experiments/exp-20260420-r023b-r020-r017-global-motionbridge-eval/` | `0.987296 / 0.991790 / 0.000000 / 0.802178` | PASS |
| R023b postprocess provenance overall | `10906` final detections, `9842` bridge-added (`90.2%`) | `experiments/exp-20260420-r023b-r020-r017-global-motionbridge/run_summary.json` | `10906 / 9842 / 0.902439` | PASS |
| R030 full sampled center/presence/FPR/IoU@0.5 | `0.987 / 0.992 / 0.000 / 0.938` | `experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/` | `0.987296 / 0.991790 / 0.000000 / 0.938294` | PASS |
| R030 calibration fit scope | group `17`: `390` matches, mean IoU `0.560 -> 0.771`; group `21`: `241` matches, mean IoU `0.592 -> 0.715` | `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/run_summary.json` | group `17`: `390`, `0.560256 -> 0.771182`; group `21`: `241`, `0.592196 -> 0.715427` | PASS |

## Scope Check

- The report keeps clean R010/R033/R034 results separate from detector-level deployment calibration and from R023b/R030 postprocessing.
- The report does not claim that the detector itself boxes every frame.
- The report does not claim unbroken clean-mainline tracking.
- The report does not claim broad state-of-the-art generalization.

## Remaining Submission Step

The Markdown report is ready for export/formatting. Any PDF or external submission should preserve the same claim boundary.
