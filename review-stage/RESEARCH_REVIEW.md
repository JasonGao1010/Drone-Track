# Research Review

> Task: end-to-end review of the full drone detection and tracking workspace  
> Mode: `/research-review` local execution using the project-local ARIS skill. No delegated reviewer was used because this turn did not explicitly authorize subagents.  
> Timestamp: 2026-04-20 11:44 CST  
> Full timestamped artifact: `review-stage/RESEARCH_REVIEW_20260420_114439.md`

## Executive Verdict

The workspace is in strong shape for the original undergraduate research mini-project. It shows a real research loop: classical baseline, metric construction, negative RGB-IR and MOG2 ablations, supervised tiled detector, low-resolution failure diagnosis, resolution-adaptive redesign, score-aware filtering, deployment calibration, box de-expansion, dense audit, and final claim-to-evidence audit.

The final report mostly preserves the necessary three-way distinction:

1. **Clean research mainline**: R009/R010, about `0.899-0.902` persistent center F1.
2. **Detector-level deployment route**: R020-R017, `0.972` center F1 and `0.794` IoU@0.5 F1 with zero labeled no-target FPR.
3. **Postprocessed demo route**: R023b, selected dense hard clips reaching center/presence F1 `1.000` under a one-drone motion bridge.

I would rate the project as `9.0 / 10` for the supervisor's stated goal. It is not a top-venue method paper, but it is a strong demonstration of research potential if the final report keeps the claim boundaries visible.

## Critical Findings

### 1. R023b is a strong demo postprocess, not detector proof

R023b reaches selected dense center/presence continuity by adding synthetic interpolated detections and assuming one drone per video. This is acceptable because the report frames it as a deployment postprocess, but the wording must stay that way.

In the full sampled R023b sanity route, most written rows are non-sampled bridge outputs:

| Group | Frame step | Detections | Non-sampled detections | Interpolated detections |
|---|---:|---:|---:|---:|
| `01` | `10` | `4342` | `3906` | `3910` |
| `17` | `10` | `4092` | `3681` | `3703` |
| `21` | `10` | `2472` | `2223` | `2229` |

Recommendation: add one sentence near the R023b section that interpolated boxes are synthetic tracking/postprocess outputs, not direct detector emissions.

### 2. The abstract slightly under-specifies the group 21 selected-scale qualifier

The body correctly says that the group `21 difficult` strict-IoU dense success uses selected scale `21:0.55/0.45` plus R023b. The abstract's "selected dense hard clips" sentence is true at center/presence level, but could be read too broadly.

Recommendation: either keep the abstract to center/presence continuity only, or mention that the strict group-21 IoU result uses a selected clip scale diagnostic.

### 3. The clean mainline remains the defensible research result

R020/R023b are exact-video deployment routes. They use all available labels for calibration and one-target assumptions. They should support the demo, not replace the clean temporal-split mainline in the research claim.

Safe:

- R009/R010 as clean mainline.
- R020-R017 as detector-level deployment route.
- R023b as selected-clip deployment postprocess.

Unsafe:

- detector-only every-frame claims;
- broad RGB-over-IR generalization;
- state-of-the-art anti-UAV claims.

### 4. Small implementation hygiene issues remain

`scripts/infer_yolo_tiled.py` writes summary counters using pre-score-filter totals after `min_track_mean_score` filtering. Existing metrics are safe because evaluators read `detections.csv` and `tracks.json`, but future readers may be confused by `summary.json`.

`scripts/bridge_single_target_gaps.py` hardcodes `persistent_tracks` as `hits >= 4`; current use matches this, but a reusable version should expose `--min-track-hits`.

`refine-logs/EXPERIMENT_TRACKER.md` still lists `R011` heavy single-model check as `MUST / TODO`, although it is no longer required for the final report after the completed bigger-backbone check and final audit.

## Results-To-Claims Matrix

| Claim | Verdict | Safe wording |
|---|---|---|
| Classical RGB motion is a useful baseline but weak | Supported | Tuned RGB motion reaches only about `0.410` center F1 and remains fragmented. |
| IR late validation helps | Not supported | IR late validation sharply reduces recall in this dataset. |
| MOG2/background modeling is better than tuned RGB motion | Not supported | MOG2 increases recall but produces too many false positives. |
| Tiled YOLO is a clear improvement | Supported | Tiled YOLO v1 raises persistent center F1 to about `0.812`. |
| Resolution-adaptive RGB branch improves local tiny-target performance | Supported locally | The clean mainline reaches about `0.899-0.902` center F1. |
| R020-R017 is the robust exact-video detector-level route | Supported with qualifier | It reaches `0.972` center F1, `0.794` IoU@0.5 F1, and zero labeled no-target FPR. |
| R023b reaches continuous selected dense hard-clip tracking | Supported with qualifier | It reaches selected dense center/presence F1 `1.000` using a one-drone motion bridge. |
| Detector-only every-frame perfection | Not supported | Avoid this wording. |
| General anti-UAV or top-venue novelty | Not supported | Position as a diagnosis-driven system project on local videos. |

## Minimum Remaining Actions

1. Tighten the abstract's R023b sentence.
2. Add a short note that R023b interpolated boxes are postprocess outputs.
3. Optionally mark stale `R011` tracker TODO as deferred.
4. Export/format the report to PDF only after preserving the same claim boundaries.

Full details are in `review-stage/RESEARCH_REVIEW_20260420_114439.md`.
