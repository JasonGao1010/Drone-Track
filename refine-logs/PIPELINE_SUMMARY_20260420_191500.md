# Research Pipeline Report

**Direction**: RGB-first drone detection and tracking for complex-background RGB / RGB-IR videos `01`, `17`, and `21`  
**Chosen Idea**: resolution-adaptive RGB detector-tracker with score-aware filtering, then history-guided / history-gated clean recovery for hard tiny-target misses  
**Date**: 2026-04-19 15:03 CST -> 2026-04-20 19:03 CST  
**Pipeline**: idea-discovery / implementation / experiments / auto-review-loop / report hardening

## Journey Summary

- Ideas generated and filtered into one active contract: RGB-first, reproducible, audit-friendly detector-tracker rather than RGB-IR fusion first.
- Implementation progressed from RGB motion baseline to tiled YOLO, resolution-adaptive hybrid routing, score-aware filtering, deployment-calibrated demo route, and finally clean-route R033/R034 history-aware improvements.
- Experiments covered the full claim ladder: classical baselines, negative IR/MOG2 ablations, tiled YOLO, adaptive hybrid detector, deployment/demo refinements, continuity fixes, and the final negative closure probes `R035` / `R036`.
- Review loop completed with a final reviewer score of `9.1/10` and verdict `READY`, explicitly recommending that metric chasing stop.

## Final Status

- `READY` for the intended supervisor-facing submission.
- Clean-route claim ladder is frozen:
  - `R033` is the best clean strict-IoU@0.5 variant.
  - `R034` is the best clean center/presence and `group 17 hard_3` recall variant.
  - `R020 -> R023b -> R030` remains an explicitly qualified exact-video deployment/demo route, not a generalization claim.
- Current evidence says the clean route is locally saturated under existing detector evidence. `R035` and `R036` were honest negative follow-ups and should not be promoted.

## Remaining TODOs

- Export / format the final report artifact if a PDF or submission-formatted version is needed.
- Keep the current claim-boundary wording intact in any exported version or oral presentation.
- If future work is requested, only reopen the clean route when new detector evidence is available; do not spend more time on simple threshold or motion-plumbing sweeps.

## Code Review Note

- Reviewed the final integrity-sensitive paths after the closure loop:
  - `scripts/infer_yolo_tiled.py`
  - `scripts/evaluate_bbox.py`
  - `scripts/evaluate_presence.py`
- The final reviewer-requested fixes are present: `track_hint_id` propagation, provenance export (`source_breakdown` / `source_counts`), and `pre_bridge_hits` alignment across bbox/presence evaluation.
- No new code-paper contradiction was found during this pass.

## Key Files

- `paper/REPORT_DRAFT.md`
- `paper/CLAIM_AUDIT_20260420.md`
- `review-stage/AUTO_REVIEW.md`
- `review-stage/REVIEW_STATE.json`
- `refine-logs/EXPERIMENT_LOG.md`
- `findings.md`

