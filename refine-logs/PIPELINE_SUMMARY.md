# Research Pipeline Report

**Direction**: RGB-first drone detection and tracking for complex-background RGB / RGB-IR videos `01`, `17`, and `21`  
**Chosen Idea**: resolution-adaptive RGB detector-tracker with score-aware filtering, then history-guided / history-gated clean recovery for hard tiny-target misses  
**Date**: 2026-04-19 15:03 CST -> 2026-04-22 22:25 CST  
**Pipeline**: idea-discovery / implementation / experiments / auto-review-loop / report hardening / final report freeze / auto-paper-improvement polish / XeLaTeX advisor report / IEEE-style conference pass / continuity-sync integrity pass

## Journey Summary

- Ideas generated and filtered into one active contract: RGB-first, reproducible, audit-friendly detector-tracker rather than RGB-IR fusion first.
- Implementation progressed from RGB motion baseline to tiled YOLO, resolution-adaptive hybrid routing, score-aware filtering, deployment-calibrated demo route, and finally clean-route R033/R034 history-aware improvements.
- Experiments covered the full claim ladder: classical baselines, negative IR/MOG2 ablations, tiled YOLO, adaptive hybrid detector, deployment/demo refinements, continuity fixes, and the final negative closure probes `R035` / `R036`.
- The latest nightmare-rigor packaging re-review ended at overall `7.4/10` `NOT READY` for broad claims but `9.2/10` `READY` for the intended supervisor-facing case-study target.
- The core experimental program is closed; later nightmare-rigor review only reopened repo-local continuity-sync and artifact-freeze hygiene, not new algorithm experiments.
- The current canonical paper pair is the English IEEE manuscript `paper/IEEE_JOURNAL_ENGLISH.tex/.pdf` and its Chinese translation `paper/REPORT_XELATEX.tex/.pdf`.
- Earlier markdown-era report artifacts were intentionally retired from the live `paper/` directory during a conservative cleanup pass so the current deliverables are unambiguous.

## Final Status

- Substantively ready for the intended supervisor-facing submission, with remaining risk concentrated in packaging clarity and external-validity limits rather than missing experiments.
- Preferred English source is available at `paper/IEEE_JOURNAL_ENGLISH.tex`.
- Preferred XeLaTeX source is available at `paper/REPORT_XELATEX.tex`.
- Preferred English PDF artifact is available at `paper/IEEE_JOURNAL_ENGLISH.pdf`.
- Preferred PDF submission artifact is available at `paper/REPORT_XELATEX.pdf` (`7` letter pages, about `1.06 MB`).
- Latest intended-target reviewer verdict is `READY` (`9.2/10`) for the supervisor-facing case-study submission goal.
- Historical report/export lineage remains documented as legacy material in timestamped summaries, review logs, and `findings.md`; it is no longer advertised as live `paper/` content and is not the preferred submission artifact.
- System export helpers are now installed: `pandoc`, `fonts-noto-cjk`, `poppler-utils`, `texlive-xetex`, `texlive-lang-chinese`, `latexmk`, and `texlive-fonts-recommended`.
- Clean-route claim ladder is frozen:
  - `R033` is the best clean strict-IoU@0.5 variant.
  - `R034` is the best clean center/presence and `group 17 hard_3` recall variant.
  - `R020 -> R023b -> R030` remains an explicitly qualified exact-video deployment/demo route, not a generalization claim.
- Current evidence says the clean route is locally saturated under existing detector evidence. `R035` and `R036` were honest negative follow-ups and should not be promoted.

## Remaining TODOs

- Keep the current claim-boundary wording intact in any exported version or oral presentation.
- Keep the active paper pair (`IEEE_JOURNAL_ENGLISH` / `REPORT_XELATEX`) synchronized; do not reintroduce retired markdown-era paper files into `paper/`.
- Use the polished IEEE-style `paper/REPORT_XELATEX.pdf` for supervisor submission.
- If future work is requested, only reopen the clean route when new detector evidence is available; do not spend more time on simple threshold or motion-plumbing sweeps.
- Project-local Python export dependencies are installed in `.venv`; system-level `pandoc`, Noto CJK fonts, and PDF inspection tools are also installed.

## Code Review Note

- Reviewed the final integrity-sensitive paths after the closure loop:
  - `scripts/infer_yolo_tiled.py`
  - `scripts/evaluate_bbox.py`
  - `scripts/evaluate_presence.py`
- The final reviewer-requested fixes are present: `track_hint_id` propagation, provenance export (`source_breakdown` / `source_counts`), and `pre_bridge_hits` alignment across bbox/presence evaluation.
- A later 2026-04-22 sync pass also corrected stale `R010 = 3.33 fragments` markdown rows so the live preferred artifacts now align to the patched continuity metric.

## Key Files

- `paper/IEEE_JOURNAL_ENGLISH.tex`
- `paper/IEEE_JOURNAL_ENGLISH.pdf`
- `paper/REPORT_XELATEX.tex`
- `paper/REPORT_XELATEX.pdf`
- `paper/IEEEtran.cls`
- `paper/figures/`
- `scripts/generate_ieee_journal_figures.py`
- `tests/test_claim_consistency.py`
- `review-stage/AUTO_REVIEW.md`
- `review-stage/REVIEW_STATE.json`
- `refine-logs/EXPERIMENT_LOG.md`
- `MANIFEST.md`
- `findings.md`
