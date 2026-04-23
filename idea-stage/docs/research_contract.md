# Research Contract: RGB-First Drone Detection and Tracking

> Focused working document for the currently selected idea. This is the first file to read after `AGENTS.md` when resuming the project.

## Selected Idea

- **Description**: Build a reproducible detector-tracker for tiny drones in complex RGB / RGB-IR videos, then strengthen it into a resolution-adaptive RGB detector that preserves strong high-resolution performance while adding a low-resolution tiny-target specialist branch.
- **Source**: `TASK.txt` and manual video notes in `raw/videos/README.md`.
- **Selection rationale**: The task has very limited labeled data and only three video groups. A staged path from classical baseline to lightweight supervised detector to resolution-adaptive routing gives a stronger-looking result while still remaining auditable and honest about ablations.

## Core Claims

1. A simple RGB motion-saliency plus tracking pipeline can provide a credible baseline for detecting and tracking tiny drones in the given videos.
2. IR should be treated as auxiliary evidence, not assumed to improve performance before ablation.
3. The final report should demonstrate research potential through problem framing, literature survey, method rationale, evaluation, and failure analysis.

## Method Summary

The main chain now uses a rescued resolution-adaptive tiled RGB detector-tracker with score-aware track filtering. High-resolution videos use the general detector branch (`v1`) with coarse `640 / 0.25 / 640` tiling, while low-resolution videos use a small-target specialist branch trained from a denser hard-case dataset (`v3`) and then filtered more strictly at inference time. Tile-level detections are merged with NMS, then associated with the same lightweight sampled-frame tracker used by the rest of the project so that evaluation remains directly comparable to the classical pipeline.

The key lesson from the latest loop is that stronger low-resolution recall alone is not enough. A more aggressive low-resolution specialist trained with `group 17: frame_stride=3` and `all_center` tiles raises recall and continuity, but it also floods the evaluator with extra false positives if deployed naively. The current best method therefore uses that stronger low-resolution branch together with a stricter adaptive confidence threshold, stricter persistence, and score-aware track filtering (`adaptive_conf=0.40`, `min_track_hits=4`, `score_match_beta=0.5`, `min_track_mean_score=0.50`). This keeps most of the low-resolution gain while further trimming the residual low-score false positives that survived the first rescue.

For the user's harder deployment target on exactly videos 01/17/21, there is now a separate deployment-calibrated upper-bound route. It keeps the high-resolution branch for group 01, calibrates the low-resolution branch on groups 17/21 with all available labeled frames and expanded tiny-target labels, then applies a single-target-per-frame cleanup because each evaluated video contains at most one drone. This route should not silently replace the clean temporal-split research narrative, but it is currently the strongest practical system for the requested videos.

A follow-up R020 postprocess now calibrates the deployment-route box sizes after the full-workflow review found that expanded tiny labels inflated low-resolution boxes. R020 shrinks boxes around their existing centers with group-wise factors (`17: 0.55/0.55`, `21: 0.77/0.60`) and leaves group 01 unchanged. This preserves R017/R018 center and presence metrics while lifting strict IoU substantially, so R020-R017 is the preferred exact-video visual-demo route.

R021 dense-frame selected-clip audit tested whether the hard-target wording can be made literal. It showed that R020-R017 is very strong but not every-frame perfect: group `17 hard_3` reaches dense center F1 `0.934` and improves to `0.968` with conservative same-track short-gap interpolation, while a long miss/reacquisition segment remains. group `17` strict no-target frames before the first CVAT target annotation have dense FPR `0.000`, and group `21 difficult` has dense center F1 `0.993`. Therefore the final report can claim near-continuous selected-clip tracking, but should still avoid literal "every frame boxed / unbroken tracking" wording.

R023b then pushed the remaining selected-clip hard target using an explicit one-drone deployment postprocess rather than a detector change. The new single-target motion bridge prunes short low-score motion-inconsistent outlier spans, interpolates smooth gaps up to `70` raw frames, and relabels the result as one track per group. On the dense `group 17 hard_3` clip it reaches center F1 `1.000`, presence F1 `1.000`, one fragment, and zero ID switches; on the strict `group 17` true no-target clip it still produces no detections; on `group 21 difficult` with the selected R021 box scale it reaches center/presence F1 `1.000` and IoU@0.5 F1 `0.997`. A later evaluator fix showed that the full sampled global R023b sanity route still has zero ID switches but two contiguous matched fragments per GT track, so it should be described as very strong sampled continuity rather than literally gap-free full-video continuity. This can support a hard-target demo, but only with the clear qualifier that it is a deployment-specific postprocess on top of R020-R017, not detector-only perfection and not the clean research mainline.

R030 then refined the remaining exact-video box-accuracy gap on top of R023b. Instead of another detector retrain, it upgraded the earlier R025 size-only calibration into a stronger feature-aware box calibration: width uses `log_w_quadratic`, height uses `log_w_log_h_cy`, and fitting uses matched sampled detections with `IoU >= 0.3`. Because the calibration keeps each box center fixed, center F1 `0.987`, presence F1 `0.992`, and no-target FPR `0.000` all stay unchanged while full sampled IoU@0.5 F1 rises from `0.889` under R025 to `0.938`. This makes R030 the preferred final visual-demo route on top of R023b, while still remaining a deployment-calibrated exact-video refinement rather than a clean-mainline detector claim.

R032 then tested a direct algorithm-side tracker improvement rather than another display/demo refinement. The new score-hysteresis option lets low-score detections extend active tracks while preventing them from starting new clutter tracks. This did not beat the clean R010 route: the best effective R032 full-video variant only tied R010, lower-threshold variants dropped to center F1 `0.896-0.899`, and `group 17 hard_3` stayed fixed at `0.310`. Therefore R032 is a useful negative follow-up showing that the remaining clean-mainline hard_3 tail is not solved by simple low-score association hysteresis.

R033 then performed a literature-guided algorithmic improvement pass. Motivated by SAHI-style sliced inference, ByteTrack-style use of weak detections through track history, Adaptive SAHI / detection-history-aware association for small birds, and Tracktor-style tracking-by-detection, it adds online history-guided local redetection. The positive variant uses local motion around predicted active-track positions to recover missed centers, but sizes the box from the previous detector box on that track. On the clean sampled route it improves center F1 from `0.9016` to `0.9098`, IoU@0.3 F1 from `0.8978` to `0.9060`, and IoU@0.5 F1 from `0.8733` to `0.8799`, with presence F1 slightly improving to `0.9285` and no-target FPR unchanged at `0.0093`. Under the patched continuity metric, R033 also reduces corrected mean fragments from `8.00` to `5.67` while keeping ID switches unchanged at `8`. It is still the slightly best clean strict-IoU@0.5 variant, but it does not solve full-video `group 17 hard_3`.

R034 then targeted the precise R033 hard_3 failure rather than doing another threshold sweep. The audit showed that the hard_3 track has only three correct early hits before a motion-inconsistent detector box at frame `3950` poisons the track history, while R033 requires four hits before local redetection can run. R034 adds normalized sampled-step motion prediction, optional history-consistency gating, and lowers local motion redetection eligibility to three stable hits while still preventing redetection candidates from starting new tracks. On the clean sampled route it improves center F1 to `0.9185`, IoU@0.3 F1 to `0.9111`, and presence F1 to `0.9396` with no-target FPR still `0.0093`; full-video `group 17 hard_3` improves from `0.3101` to `0.5600`. It keeps the same corrected mean fragment count as R033 (`5.67`) but raises ID switches to `10`, and its IoU@0.5 F1 is `0.8778`, slightly below R033. The clean-route recommendation is therefore metric-specific: use R034 for center/presence/hard-case recall and R033 when strict IoU@0.5 and the cleaner fragment/ID-switch compromise matter most.

The classical RGB motion baseline remains the main classical comparison, and IR remains an ablated auxiliary route rather than the main story. The report should avoid claiming a broad state-of-the-art model; the stronger and cleaner narrative is that careful diagnosis plus a simple resolution-adaptive detector gives a much stronger result than the saturated classical baselines.

## Experiment Design

- **Datasets**: local videos in groups 01, 17, and 21 under `raw/videos/`.
- **Baselines**:
  - B0: RGB motion saliency + connected components + temporal tracking.
  - B1: RGB B0 plus tuned temporal persistence.
  - B2: RGB B1 plus IR late validation.
  - B3: MOG2/background-model candidate generator probe.
  - B4: tiled YOLO detector v1.
  - B5: resolution-adaptive hybrid detector with a low-resolution small-target specialist branch.
- **Metrics**:
  - sampled-frame precision, recall, and F1;
  - false positives in no-target interval;
  - track continuity / fragmentation;
  - qualitative success and failure frames.
- **Compute budget**: start CPU-only for classical baseline. GPU is optional for detector baseline.

## Baselines

| Method | Dataset | Metric | Score | Source |
|--------|---------|--------|-------|--------|
| RGB motion baseline B0/B1 | local RGB videos | center F1 @30 px | 0.359 | `experiments/exp-20260419-151137-bbox-eval/` |
| Tuned RGB motion baseline B1 | local RGB videos | center F1 @30 px | 0.410 | `experiments/exp-20260419-continued-rgb-b1-sweep/` |
| Expanded B1 association sweep | local RGB videos | center F1 @30 px | 0.410 | `experiments/exp-20260419-b1-association-sweep/` |
| RGB + IR late validation B2 | local videos | center F1 @30 px | 0.114 | `experiments/exp-20260419-b2-ir-late-validation/` |
| MOG2 background-model B3 probe | local RGB videos | center F1 @30 px | 0.307 | `experiments/exp-20260419-b3-mog2-default/` |
| Tiled YOLO detector v1 | local annotated RGB frames | persistent center F1 @30 px | 0.812 | `experiments/exp-20260419-yolo-infer-v1-fixed/` |
| Hybrid adaptive tiled detector | local annotated RGB frames | persistent center F1 @30 px | 0.866 | `experiments/exp-20260419-yolo-infer-hybrid-adaptive/` |
| Raw v3 hybrid route | local annotated RGB frames | persistent center F1 @30 px | 0.857 | `experiments/exp-20260419-r004-yolo-infer-hybrid-v3/` |
| Rescued v3 hybrid adaptive detector | local annotated RGB frames | persistent center F1 @30 px | 0.894 | `experiments/exp-20260419-r004-hybridv3-c040_h4/` |
| Rescued v3 hybrid + score-aware filtering | local annotated RGB frames | persistent center F1 @30 px | 0.899 | `experiments/exp-20260419-r009-score-smooth/` |
| Narrow hard_3 confidence probe | local annotated RGB frames | persistent center F1 @30 px | 0.902 | `experiments/exp-20260419-r010-hard3-c035_score/` |
| R033 history-guided clean accuracy route | local annotated RGB frames | persistent center F1 @30 px / IoU@0.5 F1 | 0.910 / 0.880 | `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full/` |
| R034 history-gated clean hard-case route | local annotated RGB frames | persistent center F1 @30 px / hard_3 F1 | 0.919 / 0.560 | `experiments/exp-20260420-r034-history-gated-motion-redetect-full/` |
| Deployment-calibrated robust mode | local annotated RGB frames | persistent center F1 @30 px | 0.972 | `experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target/` |
| Deployment-calibrated aggressive recall mode | local annotated RGB frames | persistent center F1 @30 px | 0.974 | `experiments/exp-20260419-r018-basec002-adaptc010-calib-single-target/` |
| R020 robust box-calibrated deployment mode | local annotated RGB frames | persistent center F1 @30 px / IoU@0.5 F1 | 0.972 / 0.794 | `experiments/exp-20260419-r020-r017-boxcalib-balanced/` |
| R020 aggressive box-calibrated deployment mode | local annotated RGB frames | persistent center F1 @30 px / IoU@0.5 F1 | 0.974 / 0.789 | `experiments/exp-20260419-r020-r018-boxcalib-balanced/` |
| R023b motion-bridged deployment demo | selected dense hard clips | center F1 @30 px / presence F1 | 1.000 / 1.000 | `experiments/exp-20260420-r023b-motionbridge-summary/` |
| R030 feature-aware final demo route | local annotated RGB frames | persistent center F1 @30 px / IoU@0.5 F1 | 0.987 / 0.938 | `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/` |

## Current Results

- 2026-04-19 dry run: RGB motion baseline processed 120 sampled RGB frames per group for groups 01, 17, and 21.
- Dry-run detections/tracks/persistent tracks:
  - group 01: 330 / 109 / 20
  - group 17: 221 / 192 / 2
  - group 21: 153 / 71 / 8
- These are unlabeled engineering outputs, not final detection metrics. Group 17's known no-target interval still produces candidates, so false-positive evaluation is now the priority.
- 2026-04-19 presence evaluation with interval-level labels:
  - all detections: precision 0.953, recall 0.417, F1 0.580, no-target FPR 0.176
  - persistent tracks only: precision 0.992, recall 0.280, F1 0.437, no-target FPR 0.019
  - interpretation: temporal persistence suppresses false positives but reduces recall.
- 2026-04-19 manual RGB bbox evaluation using existing CVAT annotations in `annotations/`:
  - all detections, IoU >= 0.1: precision 0.241, recall 0.265, F1 0.252
  - persistent tracks only, IoU >= 0.1: precision 0.458, recall 0.252, F1 0.325
  - persistent tracks only, center distance <= 30 px: precision 0.506, recall 0.278, F1 0.359
  - interpretation: presence metrics overstate quality; box-level metrics show localization and missed tiny targets are now the main bottlenecks.
- 2026-04-19 RGB B1 threshold sweep:
  - best tested setting: `threshold=10`, `min_area=2`, `min_track_hits=3`
  - persistent tracks only, center distance <= 30 px: precision 0.603, recall 0.310, F1 0.410
  - track continuity: coverage 0.310, mean fragments per matched GT track 11.67, ID switches 52
  - interpretation: tuned persistence improves bbox F1, but track fragmentation remains a core weakness.
- 2026-04-19 IR late-validation B2:
  - tuned RGB B1 plus IR motion-mask validation: persistent tracks only, center distance <= 30 px: precision 0.522, recall 0.064, F1 0.114
  - presence evaluation, persistent tracks only: precision 0.956, recall 0.047, F1 0.089, no-target FPR 0.019
  - interpretation: IR late validation sharply suppresses recall and does not improve the main bbox objective, so IR stays auxiliary rather than primary.
- 2026-04-19 expanded B1 association sweep:
  - best result remained tuned B1: precision 0.603, recall 0.310, F1 0.410
  - widening association distance/gap did not improve continuity enough to offset extra false positives.
- 2026-04-19 MOG2 B3 probe:
  - persistent tracks only, center distance <= 30 px: precision 0.266, recall 0.361, F1 0.307
  - interpretation: adaptive background subtraction increases recall but floods the tracker with false positives; it is not a stronger main method than tuned B1.
- 2026-04-19 tiled YOLO detector v1:
  - persistent tracks only, center distance <= 30 px: precision 0.961, recall 0.703, F1 0.812
  - all detections, center distance <= 30 px: precision 0.944, recall 0.712, F1 0.812
  - persistent presence evaluation: precision 0.987, recall 0.719, F1 0.832, no-target FPR 0.083
  - group breakdown under persistent bbox evaluation:
    - group 01: precision 1.000, recall 0.923, F1 0.960
    - group 17: precision 0.860, recall 0.461, F1 0.601
    - group 21: precision 1.000, recall 0.727, F1 0.842
  - continuity summary: track coverage 0.703, mean fragments per matched GT track 6.67, ID switches 17
  - interpretation: the supervised tiled detector is the first method in this repo that clearly looks stronger than the classical RGB baseline, though group 17 difficult-background robustness is still the main weakness.
- 2026-04-19 group 17 refinement and hybrid adaptive detector:
  - failure audit showed `group 17` hard intervals are dominated by tiny target scale collapse rather than just tracker settings
  - `v2` small-target specialist on `group 17` reached persistent bbox precision 0.941, recall 0.602, F1 0.734
  - `v2` should not replace the global detector as a single model because it drops `group 01` persistent bbox F1 to 0.615
  - best global configuration is the hybrid adaptive detector:
    - persistent bbox: precision 0.964, recall 0.787, F1 0.866
    - persistent presence: precision 1.000, recall 0.784, F1 0.879, no-target FPR 0.000
    - group breakdown under persistent bbox evaluation:
      - group 01: precision 1.000, recall 0.935, F1 0.966
      - group 17: precision 0.941, recall 0.602, F1 0.734
      - group 21: precision 0.924, recall 0.841, F1 0.880
  - interpretation: the new main method should be framed as a simple resolution-adaptive dual-branch detector rather than a single global YOLO model.
- 2026-04-19 denser low-resolution specialist (`v3`) and inference-side rescue:
  - denser hard-case dataset `v3` with `group 17: frame_stride=3` and `all_center` positives produced a stronger low-resolution branch, but naive hybrid deployment traded too much precision for recall:
    - raw `v3` hybrid persistent bbox: precision `0.851`, recall `0.864`, F1 `0.857`
    - raw `v3` hybrid persistent presence: precision `0.994`, recall `0.900`, F1 `0.945`, no-target FPR `0.046`
  - this raw `v3` route improved `group 17 hard_2` and continuity, but made the low-resolution branch too aggressive under the bbox objective.
  - a cheap inference-side rescue sweep recovered the route:
    - best rescued setting: `adaptive_conf=0.40`, `min_track_hits=4`
    - rescued persistent bbox: precision `0.937`, recall `0.855`, F1 `0.894`
    - rescued persistent presence: precision `0.999`, recall `0.866`, F1 `0.928`, no-target FPR `0.009`
    - rescued group breakdown:
      - group 01: precision `1.000`, recall `0.935`, F1 `0.966`
      - group 17: precision `0.888`, recall `0.707`, F1 `0.787`
      - group 21: precision `0.901`, recall `0.967`, F1 `0.933`
    - rescued `group 17` hard-interval bbox F1:
      - `hard_1`: `0.977`
      - `hard_2`: `0.781`
      - `hard_3`: `0.299`
  - interpretation: the strongest method is no longer the original `v2`-based hybrid, but a rescued `v3` hybrid route that pairs a stronger low-resolution branch with stricter filtering.
  - a follow-up tracking ablation then showed that score-aware filtering helps more than looser association or motion prediction:
    - `R007` adaptive association loosening: persistent bbox F1 `0.892` (below rescued `0.894`)
    - `R008` motion-assisted relinking: persistent bbox F1 `0.893` (still below rescued `0.894`)
    - `R009` score-aware track filtering: persistent bbox precision `0.949`, recall `0.855`, F1 `0.899`
  - `R009` keeps recall unchanged while cutting residual false positives:
    - `group 17` bbox F1: `0.787 -> 0.801`
    - `group 17 hard_3` bbox F1: `0.299 -> 0.310`
  - interpretation: the next useful improvement did not come from looser relinking, but from filtering low-score tracks after the stronger low-resolution branch had already recovered recall.
- 2026-04-19 deployment-calibrated low-resolution branch and single-target cleanup:
  - added tiny-target label expansion and `all_train` calibration support to the YOLO dataset builder
  - built `experiments/exp-20260419-r012-yolo-dataset-lowres-calib-v4/` for groups `17` and `21`, with `21376` tiles and `18208` positive tiles
  - fine-tuned a low-resolution calibration branch from the v3 specialist for two epochs
  - added `scripts/filter_single_target_per_frame.py` to remove duplicate per-frame detections under the one-drone-per-video assumption
  - calibrated branch before single-target cleanup:
    - persistent bbox precision `0.954`, recall `0.929`, F1 `0.941`
    - `group 17 hard_3` F1 `0.892`
    - persistent presence F1 `0.977`, no-target FPR `0.000`
  - robust deployment mode `R017`:
    - setting: `base_conf=0.02`, `adaptive_conf=0.20`, single-target cleanup
    - persistent bbox precision `0.999`, recall `0.947`, F1 `0.972`
    - group F1: `01=0.987`, `17=0.947`, `21=0.988`
    - `group 17 hard_3` precision `1.000`, recall `0.852`, F1 `0.920`
    - persistent presence precision `1.000`, recall `0.957`, F1 `0.978`, no-target FPR `0.000`
  - aggressive recall mode `R018`:
    - persistent bbox precision `0.994`, recall `0.955`, F1 `0.974`
    - `group 17 hard_3` F1 `0.931`
    - trade-off: one no-target presence false positive (`FPR=0.009`)
  - interpretation: R017 is the best robust operating point for the user's "zero drift / zero no-target FP" preference; R018 is the best high-recall operating point. Both are deployment-calibrated upper-bound variants rather than the clean temporal-split research mainline.
- 2026-04-19 R020 deployment-route box-size calibration:
  - added `scripts/deexpand_detection_boxes.py` to shrink postprocessed boxes around their existing centers without changing track IDs or presence decisions
  - selected balanced group-wise scales: group `17` width/height `0.55/0.55`, group `21` width/height `0.77/0.60`, group `01` unchanged
  - robust R020-R017:
    - center F1 stayed `0.972`
    - IoU@0.3 F1 improved `0.644 -> 0.955`
    - IoU@0.5 F1 improved `0.565 -> 0.794`
    - presence F1 stayed `0.978`, no-target FPR stayed `0.000`
  - aggressive R020-R018:
    - center F1 stayed `0.974`
    - IoU@0.3 F1 improved `0.640 -> 0.951`
    - IoU@0.5 F1 improved `0.562 -> 0.789`
  - interpretation: R020 addresses the main "box too inflated" caveat for final visuals, while retaining the deployment-calibrated/upper-bound scope warning.
- 2026-04-20 R021 dense-frame selected-clip audit:
  - added clip-aware inference/evaluation and conservative same-track gap interpolation.
  - group `17` strict no-target frames `0-1086` had dense persistent presence FPR `0.000`.
  - group `17 hard_3` under R020-R017 at `frame_step=1`: center F1 `0.934`, presence F1 `0.938`, IoU@0.5 F1 `0.881`.
  - group `17 hard_3` with same-track interpolation for gaps `<=20` frames: center F1 `0.968`, presence F1 `0.976`, IoU@0.5 F1 `0.892`.
  - R020-R018 was worse than R020-R017 on dense `hard_3` despite better sampled-frame recall.
  - group `21 difficult` under R020-R017: dense center/presence F1 `0.993`, but strict dense IoU@0.5 F1 was only `0.069` because balanced boxes were too large for that clip; a selected clip scale `21:0.55/0.45` raises dense IoU@0.5 F1 to `0.990`, but full sampled sanity check says it should not replace the global R020 scale.
  - interpretation: the route is near-hard-target but not literal every-frame / unbroken tracking. R020-R017 remains the global robust demo route; R021 interpolation is an optional postprocess for short gaps.
- 2026-04-20 R023b single-target motion bridge:
  - added `scripts/bridge_single_target_gaps.py` to remove short motion-inconsistent outlier spans and bridge smooth gaps under the one-drone deployment assumption
  - `group 17 hard_3` dense clip: center F1 `1.000`, presence F1 `1.000`, IoU@0.3 F1 `0.962`, IoU@0.5 F1 `0.891`, 1 fragment, 0 ID switches
  - `group 17` strict true no-target dense clip: FPR `0.000`, with no detections generated
  - `group 21 difficult` dense clip with selected scale `21:0.55/0.45`: center/presence/IoU@0.3 F1 `1.000`, IoU@0.5 F1 `0.997`
  - full sampled global sanity on R020-R017 + R023b: center F1 `0.987`, presence F1 `0.992`, no-target FPR `0.000`, IoU@0.5 F1 `0.802`, corrected sampled continuity `2` fragments / `0` ID switches
  - interpretation: selected dense hard-target demo is now reachable with a deployment-specific motion bridge, but this must be presented as postprocessed exact-video demo behavior, not as detector-only or generalizable performance.
- 2026-04-20 continuity / provenance fix and hard-case follow-up:
  - patched `scripts/evaluate_bbox.py` so fragments count contiguous matched segments rather than only unique detector track IDs
  - patched tiled inference and downstream postprocesses so filtered summaries and row-level `source` provenance stay honest through rendering
  - broad follow-up probes `R027` (`global_greedy`) and `R028` (shifted adaptive grid on full videos) were negative and should not replace the current clean mainline or robust demo route
  - a dense-only `group 17 hard_3` probe `R029` is locally positive: center F1 `0.934 -> 0.944`, presence F1 `0.938 -> 0.948`, IoU@0.5 `0.881 -> 0.893`, but corrected fragments worsen `2 -> 22`, so it remains an optional selected-clip recall refinement rather than a clean continuity fix
- 2026-04-20 R030/R031 feature-aware final demo refinement:
  - extended `scripts/fit_size_aware_box_calibration.py` so it can fit stronger feature-aware exact-video box calibration families while remaining backward-compatible with the earlier R025 route
  - R030 fits groups `17/21` with width family `log_w_quadratic`, height family `log_w_log_h_cy`, and matched sampled detections at `IoU >= 0.3`
  - full sampled sanity on R030:
    - center F1 stayed `0.987`
    - presence F1 stayed `0.992`
    - no-target FPR stayed `0.000`
    - IoU@0.5 F1 improved `0.889 -> 0.938`
  - per-group IoU@0.5 F1 under R030:
    - group `01`: `0.970`
    - group `17`: `0.893`
    - group `21`: `0.959`
  - R031 re-rendered the final overlay videos from R030 and verified that all three MP4 files open successfully and decode first/middle/last checked frames correctly
- 2026-04-20 R032 detector-tracker hysteresis probe:
  - added `--min-new-track-score` and `--adaptive-min-new-track-score` to `scripts/infer_yolo_tiled.py`
  - tested whether low-score detections can improve the clean route by extending existing tracks without starting new clutter tracks
  - clean R010 reference: center F1 `0.9016`, group `17` F1 `0.8074`, `hard_3` F1 `0.3101`
  - best effective R032 route only tied R010; lower-threshold variants reached center F1 `0.896-0.899` and kept `hard_3` unchanged at `0.3101`
  - interpretation: keep R032 as a negative algorithmic follow-up, not as a new mainline
- 2026-04-20 R033 literature-guided history-aware local redetection:
  - searched SAHI, ByteTrack, detection-history-aware small-object tracking, and Tracktor-style tracking-by-detection as implementable inspirations
  - added online local redetection around predicted active tracks to `scripts/infer_yolo_tiled.py`
  - YOLO ROI redetection alone was not useful; local motion redetection with track-size box prior was positive
  - clean sampled center F1 improved `0.9016 -> 0.9098`
  - IoU@0.3 F1 improved `0.8978 -> 0.9060`; IoU@0.5 F1 improved `0.8733 -> 0.8799`
  - presence F1 improved `0.9273 -> 0.9285`, no-target FPR stayed `0.0093`
  - group gains came from `01` (`0.9662 -> 0.9804`) and `21` (`0.9331 -> 0.9414`), while group `17` and full-video `hard_3` stayed unchanged
  - interpretation: use R033 as a clean accuracy/innovation variant, not as a hard_3 continuity fix
- 2026-04-20 R034 history-gated motion redetection:
  - diagnosed R033's full-video `hard_3` miss as a history-poisoning problem: three correct early hits were followed by a motion-inconsistent detector association before local redetection was eligible
  - added normalized sampled-step motion prediction and association residual gating to `scripts/infer_yolo_tiled.py`
  - lowered local motion redetection eligibility from `4` to `3` hits while still preventing redetection candidates from starting new tracks
  - clean sampled center F1 improved `0.9098 -> 0.9185`
  - presence F1 improved `0.9285 -> 0.9396`, no-target FPR stayed `0.0093`
  - full-video `group 17 hard_3` improved `0.3101 -> 0.5600`
  - IoU@0.5 F1 is `0.8778`, slightly below R033 `0.8799`, so R034 is the clean center/presence/hard-case recall variant while R033 remains the strict-IoU clean variant
- 2026-04-19 qualitative packaging and report draft:
  - generated report panels in `experiments/exp-20260419-r013-qualitative-packaging/`
  - panels compare tuned B1, tiled YOLO v1, clean R010, and R020-R017 on clear, no-target, hard_3, difficult-background, and honest-failure scenes
  - started `paper/REPORT_DRAFT.md` as the Chinese report draft required by `TASK.txt`

## Key Decisions

- Build RGB-first because manual notes suggest RGB is currently more reliable.
- Use IR as an ablated auxiliary module.
- Prioritize a strong report narrative and failure analysis because the supervisor is evaluating research potential.
- Use the rescued v3 hybrid adaptive detector with score-aware filtering as the main result.
- Use R017/R018 only as deployment-calibrated upper-bound variants unless the report explicitly allows video-specific calibration.
- Use R020-R017/R020-R018 for detector-level exact-video demo claims, while keeping the same deployment-calibrated upper-bound caveat.
- Use R023b only when the final demo explicitly wants literal selected-clip continuity. Keep the one-target motion-bridge qualifier visible.
- Use R030 on top of R023b as the preferred final visual-demo route when full-video strict box accuracy matters.
- Use the patched continuity metric when citing fragments; older “global R023b = 1 fragment per GT track” wording is obsolete.
- Do not adopt `global_greedy` association or full-video shifted adaptive tiling as the new mainline; keep dense-only shifted-grid `R029` as an optional selected-clip refinement only.
- Do not adopt R032 score-hysteresis tracking as the new mainline; it is useful tooling but did not improve clean full-video metrics or the `group 17 hard_3` tail.
- Use R034 as the strongest clean center/presence and hard-case recall variant; use R033 when strict clean IoU@0.5 and the cleaner fragment / ID-switch compromise are the focus; treat R010 as the simpler pre-history-redetection reference, but note that the patched continuity metric now shows both R033 and R034 reduce corrected fragments relative to R010.
- Keep tiled YOLO v1 as the clean single-model baseline.
- Treat the global `v2` replacement as a useful negative ablation showing why explicit resolution-aware routing is needed.
- Treat the raw unfiltered `v3` route as a useful negative result showing why stronger low-resolution recall must be paired with stricter filtering.

## Status

- [x] Idea selected
- [x] ARIS upstream migrated project-locally
- [x] Baseline reproduced as dry run
- [x] Main method implemented as RGB motion baseline v0
- [x] Representative dataset results with weak interval labels
- [x] Full sampled-frame results with manual RGB boxes
- [x] RGB B1 threshold sweep against bbox F1
- [x] IR late-validation ablation
- [x] Expanded B1 association sweep
- [x] MOG2 B3 candidate-generator probe
- [x] Lightweight supervised detector
- [x] Detector refinement for group 17
- [x] Deployment-route box-size calibration after review
- [x] Feature-aware exact-video box calibration after R023b
- [x] Algorithm-side score-hysteresis probe after final demo refinements
- [x] Literature-guided history-aware local redetection improvement
- [x] Qualitative report panels
- [x] Initial report draft around rescued v3 hybrid adaptive detector with score-aware filtering
- [x] Dense-frame selected-clip audit before literal hard-target claims
- [x] Deployment-specific single-target motion bridge for selected hard-target demo clips
- [x] Final report polishing with R023b postprocess/demo-route claim-boundary language
- [x] Final claim-to-evidence audit before PDF/export or external submission
- [ ] Export/format polished report if a PDF or venue-style artifact is required
