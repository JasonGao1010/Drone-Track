# Novelty Check Report

> Task: `/novelty-check` refreshed novelty assessment for the current final project mainline after R033/R034  
> Mode: local execution with web literature search and project-local ARIS `novelty-check` skill  
> Timestamp: 2026-04-20 22:18 CST  
> Full timestamped artifact: `review-stage/NOVELTY_CHECK_20260420_221827.md`

## Executive Summary

The final project still does **not** look strongly novel as a top-venue method paper, but it remains solid and defensible as an undergraduate research project.

The broad ingredients all have visible prior art:

- anti-UAV detector-tracker pipelines;
- RGB-IR fusion for small targets;
- adaptive slicing / tiling for tiny objects;
- tracker-guided ROI prediction and motion-guided search;
- detection-history-aware association.

What remains defensible is narrower and more specific:

- RGB-first plus negative IR late-validation evidence on this dataset;
- the exact resolution-adaptive routing + filtering combination on the local videos;
- and especially the `R033 -> R034` failure-driven refinement story, where `R034` adds history-consistency gating to protect local redetection from contaminated track history.

## Refreshed Assessment

- **Top-venue method novelty**: `4.6 / 10`
- **Undergraduate / course-style project novelty and research value**: `7.8 / 10`
- **Recommendation**: `PROCEED WITH CAUTION`

## Safest Positioning

Frame the work as:

- a diagnosis-driven RGB-first system study for tiny drone detection/tracking on local paired RGB/IR videos;
- with an honest negative multimodal result;
- and a clean-route algorithmic refinement in `R034`, not a brand-new universal detector/tracker architecture.

Recommended emphasis:

- `R034` is the best clean center/presence and hard-case recall route.
- `R033` is the slightly better clean strict-IoU route.
- IR fusion is not the novelty and not the mainline.
- The main value is careful diagnosis, ablation, and claim-bounded engineering.

## Avoid

- "novel multimodal anti-UAV framework"
- "new small-target detection architecture"
- "first adaptive routing method for drone detection"
- "general RGB-over-IR superiority"

## Bottom Line

No exact paper duplicate was found for the final recipe, but the surrounding literature is crowded enough that the project should not be sold as a strongly original method. The honest differentiator is the failure-driven design loop and the disciplined separation between clean research claims and deployment/demo layers.
