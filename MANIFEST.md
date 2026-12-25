# Research Output Manifest

> Auto-maintained by ARIS skills. Tracks all generated artifacts across the research lifecycle.
> See `.agents/skills/aris/shared-references/output-manifest.md` for the protocol.

| Timestamp | Skill | File | Stage | Description |
|-----------|-------|------|-------|-------------|
| 2026-12-25 08:39 UTC | Maintenance | `scripts/evaluation.py`, `scripts/compare_boxes.py`, `assets/boxes.svg`, `theory.md`, `results.md` | evaluation | Shared readers and a two-frame comparison from the saved R034 predictions |
| 2026-04-23 21:18 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260423_211810.md` | review | Timestamped workspace-governance review log covering conservative cleanup, artifact staging, verification, and push-readiness |
| 2026-04-23 21:18 | /auto-review-loop | `review-stage/REVIEW_STATE_20260423_211810.json` | review | Timestamped completed state for the workspace-governance review pass (`9.0/10`, ready after final PDF restage) |
| 2026-04-23 21:18 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | review | Logged the conservative workspace-governance pass, remediation steps, verification, and final push-readiness verdict |
| 2026-04-23 21:18 | /auto-review-loop | `findings.md` | review | Recorded the governance lesson that manifest-tracked manuscript assets must be versioned together with precise ignore exceptions for required figures |
| 2026-04-23 21:12 | /auto-review-loop | `refine-logs/PIPELINE_SUMMARY.md` | review | Synced the fixed pipeline summary to the pruned live paper pair and removed stale references to retired markdown-era paper artifacts |
| 2026-04-23 21:12 | /auto-review-loop | `paper/REPORT_XELATEX.tex` | paper | Replaced the retired claim-audit path in the reproducibility table with the live manifest-based artifact ledger |
| 2026-04-23 21:12 | /auto-review-loop | `tests/test_claim_consistency.py` | review | Added guardrails for retired-paper references and ensured active manuscript graphics exist on disk |
| 2026-04-23 20:58 | /auto-review-loop | `paper/` | paper | Pruned `paper/` down to the canonical English IEEE manuscript, the corresponding Chinese translation manuscript, and their direct compile assets; removed legacy exports, snapshots, and build caches |
| 2026-04-23 20:00 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260423_200022.md` | review | Timestamped focused nightmare review on clean-route strength, evidence separation, and online/offline wording |
| 2026-04-23 20:00 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Appended the focused clean-versus-postprocess review summary and raw reviewer response |
| 2026-04-23 20:00 | /auto-review-loop | `review-stage/REVIEW_STATE_20260423_200022.json` | review | Timestamped persisted state for the completed focused clean-versus-postprocess review |
| 2026-04-23 20:00 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Updated the current review-loop state to the completed focused clean-versus-postprocess assessment (`7.0/10`, `ALMOST`) |
| 2026-04-23 20:00 | /auto-review-loop | `scripts/render_tracking_video.py` | implementation | Added `--output-prefix` so clean-route overlay renders are not mislabeled as `r023b` outputs |
| 2026-04-23 20:00 | /auto-review-loop | `experiments/exp-20260423-r034-clean-overlay-videos/render_summary.json` | review | Render summary for full `R034` clean detector-tracker overlay videos on groups `01/17/21` |
| 2026-04-23 20:00 | /auto-review-loop | `experiments/exp-20260423-r033-group17-clean-overlay-video/render_summary.json` | review | Render summary for the focused `group 17` `R033` clean overlay comparison video |
| 2026-04-23 20:00 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | review | Logged the focused clean-route versus postprocess review and the new clean-video rendering artifacts |
| 2026-04-23 20:00 | /auto-review-loop | `findings.md` | review | Recorded that the clean route is good enough as the research result but must remain separate from the polished postprocessed demo |
| 2026-04-23 19:39 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260423_193939.md` | review | Timestamped review log for the Chinese IEEE single-column packaging loop before the later focused clean-versus-postprocess review became the fixed-name summary |
| 2026-04-23 19:39 | /auto-review-loop | `review-stage/REVIEW_STATE_20260423_193939.json` | review | Timestamped completed state for the Chinese IEEE single-column packaging loop preserved during manifest backfill |
| 2026-04-23 19:44 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Finalized the focused experiment-only nightmare review log with the post-fix `9.1/10`, `READY` re-review and residual scope-risk framing |
| 2026-04-23 19:44 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Updated the current focused experiment-review state to the completed post-fix result (`9.1/10`, `READY`) |
| 2026-04-23 19:44 | /auto-review-loop | `paper/CLAIM_AUDIT_20260420.md` | paper | Hardened the remaining full-sampled FPR row names so they explicitly inherit the audited `group 17` no-target-prefix scope |
| 2026-04-23 19:44 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the post-fix external re-review and the shift from integrity risk to bounded scope risk in the focused experiment package |
| 2026-04-23 19:44 | /auto-review-loop | `findings.md` | paper | Recorded that the focused experiment-only nightmare review now ends at `9.1/10`, `READY`, with remaining work requiring new experiments rather than wording fixes |
| 2026-04-23 12:06 | /auto-review-loop | `paper/IEEE_JOURNAL_ENGLISH.tex` | paper | Converted the final English IEEE artifact from the earlier XeLaTeX+CJK intermediate form to a PDFTeX English-only manuscript with lower IEEE-style font risk |
| 2026-04-23 12:06 | /auto-review-loop | `paper/IEEE_JOURNAL_ENGLISH.pdf` | paper | Rebuilt final English PDF after the PDFTeX/font-standardization hardening pass |
| 2026-04-23 12:06 | /auto-review-loop | `scripts/infer_yolo_tiled.py` | implementation | Enforced `track_hint_id` so local recoveries can attach only to the hinted track, matching the manuscript claim |
| 2026-04-23 12:06 | /auto-review-loop | `scripts/evaluate_bbox_intervals.py` | implementation | Replaced brittle exact-float `hard_1/2/3` subdivision triggers with label-identity-based derivation |
| 2026-04-23 12:06 | /auto-review-loop | `tests/test_evaluation_regressions.py` | implementation | Added regression coverage for label-driven `hard_1/2/3` subdivision and same-track hinted recovery under both greedy association modes |
| 2026-04-23 12:06 | /auto-review-loop | `scripts/generate_ieee_journal_figures.py` | paper | Made the English-paper performance ladder load real experiment JSON metrics and refreshed the figure typography |
| 2026-04-23 12:06 | /auto-review-loop | `paper/CLAIM_AUDIT_20260420.md` | paper | Reframed the claim audit around the current canonical LaTeX paper artifacts and marked markdown exports as synchronized legacy copies |
| 2026-04-23 12:06 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260423_120600.md` | review | Timestamped archive of the nightmare-rigor hardening recheck with full raw reviewer responses and final READY verdict for the intended target |
| 2026-04-23 12:06 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Added a superseding note pointing current users to the later PDFTeX freeze-hardening recheck archive |
| 2026-04-23 12:06 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Updated the current review-loop state to the completed 2026-04-23 hardening recheck (`9.2/10`, `READY`) |
| 2026-04-23 12:06 | /auto-review-loop | `review-stage/REVIEW_STATE_20260423_120600.json` | review | Timestamped persisted state for the completed 2026-04-23 hardening recheck |
| 2026-04-23 12:06 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the English PDFTeX freeze-hardening experiment and marked earlier XeLaTeX+CJK English-paper notes as historical intermediate state |
| 2026-04-23 12:06 | /auto-review-loop | `findings.md` | paper | Recorded the final English PDFTeX hardening pass, code-paper contract fix, evaluator hardening, and updated re-review verdict |
| 2026-04-23 11:37 | /auto-review-loop | `paper/IEEE_JOURNAL_ENGLISH.tex` | paper | Refocused the final English manuscript around three explicit ideas, Chinese route glosses, dedicated hard-case/failure analysis, and a more course-paper-oriented narrative |
| 2026-04-23 11:37 | /auto-review-loop | `paper/IEEE_JOURNAL_ENGLISH.pdf` | paper | Final XeLaTeX-built IEEE single-column English PDF after the focused course-paper readability and packaging pass |
| 2026-04-23 11:37 | /auto-review-loop | `scripts/generate_ieee_journal_figures.py` | paper | Extended the English-paper figure generator with a clearer end-to-end process figure and a dedicated `hard3_gain` chart |
| 2026-04-23 11:37 | /auto-review-loop | `paper/figures/method_overview.png` | paper | Regenerated process overview figure emphasizing dual-branch RGB routing, history-gated recovery, and layered evaluation |
| 2026-04-23 11:37 | /auto-review-loop | `paper/figures/hard3_gain.png` | paper | Added dedicated clean-route `group 17 hard_3` comparison chart highlighting the `0.310 -> 0.560` gain |
| 2026-04-23 11:37 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Appended the focused paper-only two-round review/fix/re-review log for `IEEE_JOURNAL_ENGLISH.tex` |
| 2026-04-23 11:37 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260423_113700.md` | review | Timestamped archive of the focused paper-only review log for the final English manuscript |
| 2026-04-23 11:37 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Final completed state for the focused paper-only auto-review loop (`9.3/10`, `READY`) |
| 2026-04-23 11:37 | /auto-review-loop | `review-stage/REVIEW_STATE_20260423_113700.json` | review | Timestamped archive of the focused paper-only review-state snapshot |
| 2026-04-23 11:37 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the focused IEEE course-paper readability and packaging experiment |
| 2026-04-23 11:37 | /auto-review-loop | `findings.md` | paper | Recorded the focused readability pass, XeLaTeX switch, new figures, and final re-review outcome |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/IEEE_JOURNAL_ENGLISH.tex` | paper | Completed the English IEEE journal manuscript with two external review rounds, clearer clean/application evidence separation, and explicit algorithm / availability details |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/IEEE_JOURNAL_ENGLISH.pdf` | paper | Final 9-page English IEEE-style journal PDF with complete figures, tables, and scoped claim boundary |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/IEEE_JOURNAL_ENGLISH_resume_round0_20260421_143942.tex` | paper | Resume-point source snapshot preserved before the English manuscript completion pass |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/IEEE_JOURNAL_ENGLISH_resume_round0_20260421_143942.pdf` | paper | Resume-point PDF snapshot preserved before the English manuscript completion pass |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/IEEE_JOURNAL_ENGLISH_round1_20260421_1453.tex` | paper | Round-1 English manuscript archive after the structural journal-style rewrite |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/IEEE_JOURNAL_ENGLISH_round1_20260421_1453.pdf` | paper | Round-1 English PDF archive after the structural journal-style rewrite |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/IEEE_JOURNAL_ENGLISH_round2_20260421_1459.tex` | paper | Final archived English source after the second-round method-specification and availability fixes |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/IEEE_JOURNAL_ENGLISH_round2_20260421_1459.pdf` | paper | Final archived English PDF after the second-round method-specification and availability fixes |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_LOG.md` | paper | Extended the cumulative paper-improvement log with the completed English IEEE journal manuscript pass |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_STATE.json` | paper | Advanced the paper-improvement state to the completed English IEEE journal manuscript pass |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the resumed English manuscript completion experiment and its verification results |
| 2026-04-21 15:00 | /auto-paper-improvement-loop | `findings.md` | paper | Recorded the English IEEE journal manuscript completion pass, review progression, and final PDF verification |
| 2026-04-21 13:39 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.tex` | paper | Converted the IEEE-style paper into predominantly Chinese academic prose while preserving required technical proper nouns and all audited metrics |
| 2026-04-21 13:39 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.pdf` | paper | Updated preferred advisor-facing IEEE-style PDF; 5 letter pages, 1068277 bytes |
| 2026-04-21 13:39 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260421_133920.tex` | paper | Timestamped archive of the Chinese-only unified IEEE-style XeLaTeX source |
| 2026-04-21 13:39 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260421_133920.pdf` | paper | Timestamped archive of the Chinese-only unified IEEE-style XeLaTeX PDF |
| 2026-04-21 13:32 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_round0_before_chinese_unify_20260421_133258.tex` | paper | Round-0 source snapshot preserved before the Chinese-only manuscript pass |
| 2026-04-21 13:32 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_round0_before_chinese_unify_20260421_133258.pdf` | paper | Round-0 PDF snapshot preserved before the Chinese-only manuscript pass |
| 2026-04-21 13:39 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_LOG.md` | paper | Extended the paper-improvement log with the Chinese-only IEEE manuscript pass |
| 2026-04-21 13:39 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_STATE.json` | paper | Advanced the paper-improvement state to the completed Chinese-only manuscript pass |
| 2026-04-21 13:39 | /auto-paper-improvement-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the Chinese-only manuscript experiment and its verification results |
| 2026-04-21 13:39 | /auto-paper-improvement-loop | `findings.md` | paper | Recorded the global Chinese-language unification pass and final PDF verification |
| 2026-04-21 12:53 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.tex` | paper | Fine-polished the IEEE-style paper wording, tightened claim-boundary phrasing, and improved late-paper layout while preserving all audited metrics |
| 2026-04-21 12:53 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.pdf` | paper | Updated preferred IEEE-style advisor-facing PDF; 6 letter pages, 1062474 bytes |
| 2026-04-21 12:53 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260421_125315.tex` | paper | Timestamped archive of the fine-polished IEEE-style XeLaTeX source |
| 2026-04-21 12:53 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260421_125315.pdf` | paper | Timestamped archive of the fine-polished IEEE-style XeLaTeX PDF |
| 2026-04-21 12:49 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_round0_before_auto_polish_20260421_124931.tex` | paper | Round-0 snapshot preserved before the final IEEE manuscript fine-polish pass |
| 2026-04-21 12:49 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_round0_before_auto_polish_20260421_124931.pdf` | paper | Round-0 PDF snapshot preserved before the final IEEE manuscript fine-polish pass |
| 2026-04-21 12:53 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_LOG.md` | paper | Extended the cumulative paper-improvement log with the final IEEE manuscript fine-polish pass |
| 2026-04-21 12:53 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_STATE.json` | paper | Advanced the paper-improvement state to the completed fine-polish pass |
| 2026-04-21 12:53 | /auto-paper-improvement-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the final IEEE manuscript fine-polish experiment and verification result |
| 2026-04-21 12:53 | /auto-paper-improvement-loop | `findings.md` | paper | Recorded the second IEEE polish pass, archived artifacts, and remaining non-fatal compile warnings |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.tex` | paper | Reworked the XeLaTeX report into a true IEEE-style two-column paper with formal abstract, related-work citations, route matrix, and references |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.pdf` | paper | Preferred IEEE-style advisor-facing PDF submission artifact; 6 letter pages, about 1.07 MB |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260421_112538.tex` | paper | Timestamped archive of the IEEE-style XeLaTeX paper source |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260421_112538.pdf` | paper | Timestamped archive of the IEEE-style XeLaTeX paper PDF |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `paper/IEEEtran.cls` | paper | Local official IEEEtran class asset added so the report compiles on a real IEEE conference class |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_LOG.md` | paper | Extended the paper-improvement log with the IEEE conference-style pass |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_STATE.json` | paper | Advanced the paper-improvement state to the completed IEEE-style pass |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the IEEE-style XeLaTeX conference pass and its verification results |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `refine-logs/PIPELINE_SUMMARY.md` | paper | Updated the latest pipeline summary to mark the IEEE-style paper as the preferred final artifact |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `refine-logs/PIPELINE_SUMMARY_20260421_112538.md` | paper | Timestamped pipeline summary after the IEEE-style conference pass |
| 2026-04-21 11:25 | /auto-paper-improvement-loop | `findings.md` | paper | Recorded the IEEE-style paper conversion, verification, and unchanged claim boundary |
| 2026-04-20 23:09 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.tex` | paper | Polished XeLaTeX source report with cover page, claim-boundary boxes, tables, qualitative figures, limitations, and evidence-entry table |
| 2026-04-20 23:09 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.pdf` | paper | XeLaTeX-compiled advisor-facing PDF; A4, 17 pages, 1.1 MB, text extraction and embedded-image checks passed |
| 2026-04-20 23:09 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260420_230942.tex` | paper | Timestamped archive of the XeLaTeX report source |
| 2026-04-20 23:09 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260420_230942.pdf` | paper | Timestamped archive of the XeLaTeX-compiled PDF report |
| 2026-04-20 23:09 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_STATE.json` | paper | Completed state marker for the XeLaTeX paper improvement pass |
| 2026-04-20 23:09 | /auto-paper-improvement-loop | system packages | paper | Installed minimal XeLaTeX toolchain with `--no-install-recommends`: `texlive-xetex`, `texlive-lang-chinese`, `latexmk`, and `texlive-fonts-recommended` |
| 2026-04-20 23:09 | /auto-paper-improvement-loop | `refine-logs/PIPELINE_SUMMARY.md` | paper | Updated latest pipeline summary to mark `paper/REPORT_XELATEX.pdf` as preferred supervisor submission artifact |
| 2026-04-20 23:09 | /auto-paper-improvement-loop | `refine-logs/PIPELINE_SUMMARY_20260420_230942.md` | paper | Timestamped pipeline summary after XeLaTeX advisor report export |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/REPORT_FINAL.pdf` | paper | Re-exported polished supervisor-facing PDF report; 14 A4 pages, 1.4 MB, text/image sanity checks passed |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/REPORT_FINAL.html` | paper | Re-exported polished HTML report |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/REPORT_FINAL.md` | paper | Added submission summary, contribution list, metric definitions, reproducibility table, limitations, and reference-method table |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/REPORT_FINAL_20260420_225433.md` | paper | Timestamped polished Markdown archive |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/REPORT_FINAL_20260420_225433.html` | paper | Timestamped polished HTML archive |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/REPORT_FINAL_20260420_225433.pdf` | paper | Timestamped polished PDF archive |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/REPORT_FINAL_round0_before_auto_polish_20260420_225102.md` | paper | Pre-polish Markdown snapshot preserved before auto paper improvement |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/REPORT_FINAL_round0_before_auto_polish_20260420_225102.pdf` | paper | Pre-polish PDF snapshot preserved before auto paper improvement |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/PAPER_IMPROVEMENT_LOG.md` | paper | Review/fix/export log for the Markdown-adapted paper improvement loop |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `paper/CLAIM_AUDIT_20260420.md` | paper | Added post-polish note clarifying that headline metrics were unchanged |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `scripts/export_report_pdf.py` | paper | Hardened PDF CSS wrapping for long paths and method names in A4 tables |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `refine-logs/PIPELINE_SUMMARY.md` | paper | Updated pipeline summary to point to the polished 14-page supervisor PDF |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `refine-logs/PIPELINE_SUMMARY_20260420_225433.md` | paper | Timestamped pipeline summary after final paper polish |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the auto paper improvement polish and verification result |
| 2026-04-20 22:55 | /auto-paper-improvement-loop | `findings.md` | paper | Recorded final report polish artifacts and PDF sanity checks |
| 2026-04-20 22:44 | /research-pipeline | `paper/REPORT_FINAL_20260420_224347.pdf` | paper | Timestamped system-font PDF export after installing Noto CJK fonts |
| 2026-04-20 22:44 | /research-pipeline | `paper/REPORT_FINAL_20260420_224347.html` | paper | Timestamped system-font HTML export after installing Noto CJK fonts |
| 2026-04-20 22:44 | /research-pipeline | system packages | paper | Installed `pandoc`, `fonts-noto-cjk`, and `poppler-utils` for report export and PDF inspection |
| 2026-04-20 22:40 | /research-pipeline | `paper/REPORT_FINAL.pdf` | paper | Final exported PDF report generated through project-local WeasyPrint pipeline; 11 pages, about 1.4 MB |
| 2026-04-20 22:40 | /research-pipeline | `paper/REPORT_FINAL.html` | paper | Final exported HTML report generated from the frozen Markdown |
| 2026-04-20 22:40 | /research-pipeline | `paper/REPORT_FINAL_20260420_224002.pdf` | paper | Timestamped archive of the final exported PDF report |
| 2026-04-20 22:40 | /research-pipeline | `paper/REPORT_FINAL_20260420_224002.html` | paper | Timestamped archive of the final exported HTML report |
| 2026-04-20 22:40 | /research-pipeline | `scripts/export_report_pdf.py` | paper | Reusable Markdown-to-HTML/PDF export script with Chinese font handling and PDF sanity checks |
| 2026-04-20 22:40 | /research-pipeline | `requirements.txt` | paper | Added Markdown, WeasyPrint, and pypdf export dependencies |
| 2026-04-20 22:33 | /research-pipeline | `paper/REPORT_FINAL_20260420_223348.md` | paper | Timestamped final Chinese supervisor-facing report with R034-led clean story and scoped R020/R023b/R030 deployment route |
| 2026-04-20 22:33 | /research-pipeline | `paper/REPORT_FINAL.md` | paper | Fixed final-report entry copied from the audited draft and marked as the current submission artifact |
| 2026-04-20 22:33 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_223348.md` | paper | Timestamped pipeline summary after freezing the final Markdown report |
| 2026-04-20 22:33 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | paper | Latest pipeline summary marking final report freezing complete and PDF export optional |
| 2026-04-20 22:33 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the final report artifact freeze and export-tool limitation |
| 2026-04-20 22:33 | /research-pipeline | `findings.md` | paper | Recorded the final report artifact location and claim-boundary preservation note |
| 2026-04-20 22:18 | /novelty-check | `review-stage/NOVELTY_CHECK_20260420_221827.md` | review | Timestamped refreshed novelty check focused on the final R033/R034 mainline and 2024-2026 prior work |
| 2026-04-20 22:18 | /novelty-check | `review-stage/NOVELTY_CHECK.md` | review | Latest novelty assessment concluding that R034 carries the clearest remaining novelty signal but overall method novelty stays modest |
| 2026-04-20 22:18 | /novelty-check | `findings.md` | review | Recorded the refreshed novelty conclusion and final safe positioning after R033/R034 |
| 2026-04-20 22:09 | /research-review | `review-stage/RESEARCH_REVIEW_20260420_220952.md` | review | Timestamped final readiness review focused on wrap-up, IR framing, and presentation risk |
| 2026-04-20 22:09 | /research-review | `review-stage/RESEARCH_REVIEW.md` | review | Latest research review concluding the repo is in wrap-up phase and should not reopen IR or metric chasing |
| 2026-04-20 22:09 | /research-review | `findings.md` | review | Recorded final readiness-review conclusion that remaining risk is presentation drift rather than missing experiments |
| 2026-04-20 21:27 | /auto-review-loop | `experiments/exp-20260420-r037-g17-motion-sizeborrow/` | implementation | Final narrow clean-mainline probe testing detector-size borrowing around motion centers on group 17 |
| 2026-04-20 21:27 | /auto-review-loop | `experiments/exp-20260420-r037-g17-motion-sizeborrow-eval/` | implementation | Evaluation for the negative R037 detector-size-borrow probe |
| 2026-04-20 21:27 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the R037 negative closure probe and updated the clean-route stop condition evidence |
| 2026-04-20 21:27 | /auto-review-loop | `findings.md` | implementation | Recorded that R037 left clean metrics unchanged and further confirmed detector-evidence saturation |
| 2026-04-20 18:20 | /auto-review-loop | `paper/REPORT_DRAFT.md` | paper | Hardened claim hierarchy, added canonical route matrix, surfaced R034 continuity, and quantified R023b/R030 postprocess provenance |
| 2026-04-20 18:20 | /auto-review-loop | `paper/CLAIM_AUDIT_20260420.md` | paper | Extended claim audit to cover R034 continuity plus R023b/R030 provenance and calibration-scope numbers |
| 2026-04-20 18:20 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260420_182008.md` | review | Timestamped autonomous review loop log with two external-review rounds and final READY verdict |
| 2026-04-20 18:20 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Latest cumulative auto-review log including reviewer raw responses, fixes, and final method description |
| 2026-04-20 18:20 | /auto-review-loop | `review-stage/REVIEW_STATE_20260420_182008.json` | review | Timestamped persisted state for the completed 2026-04-20 reviewer-proofing loop |
| 2026-04-20 18:20 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Latest persisted review-loop state marked completed with final score `8.8` and verdict `ready` |
| 2026-04-20 16:45 | /research-pipeline | `scripts/infer_yolo_tiled.py` | implementation | Added normalized motion prediction and history-consistency association gating for R034 |
| 2026-04-20 16:45 | /research-pipeline | `experiments/exp-20260420-r034-history-gated-motion-redetect-summary/README.md` | implementation | R034 failure diagnosis, ablations, metrics, and claim boundary |
| 2026-04-20 16:45 | /research-pipeline | `experiments/exp-20260420-r034-history-gated-motion-redetect-full/` | implementation | Recommended R034 clean center/presence and hard_3 recall run |
| 2026-04-20 16:45 | /research-pipeline | `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/` | implementation | Center, IoU, presence, and interval evaluation for recommended R034 |
| 2026-04-20 16:45 | /research-pipeline | `experiments/exp-20260420-r034-g17-*` | implementation | Focused group 17 R034 probes for motion gate, redetect hit threshold, and residual settings |
| 2026-04-20 16:45 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_164500.md` | implementation | Timestamped pipeline summary for R034 history-gated improvement |
| 2026-04-20 16:45 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after R034 positive clean hard-case improvement |
| 2026-04-20 16:45 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged R034 history-gated motion redetection experiment |
| 2026-04-20 16:45 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Added R034 tracker row and final metrics |
| 2026-04-20 16:45 | /research-pipeline | `findings.md` | implementation | Recorded R034 positive result and metric-specific R033/R034 boundary |
| 2026-04-20 16:45 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract with R034 as clean center/presence and hard_3 recall variant |
| 2026-04-20 16:45 | /research-pipeline | `AGENTS.md` | implementation | Updated top-level project guidance after R034 |
| 2026-04-20 16:45 | /research-pipeline | `paper/REPORT_DRAFT.md` | paper | Updated report draft with R034 method, metrics, and claim boundary |
| 2026-04-20 16:45 | /research-pipeline | `paper/CLAIM_AUDIT_20260420.md` | paper | Updated claim audit with R034 evidence rows |
| 2026-04-20 16:45 | /research-pipeline | `research-wiki/log.md` | implementation | Logged R034 promotion in the project research wiki timeline |
| 2026-04-20 16:45 | /research-pipeline | `review-stage/POTENTIAL_ASSESSMENT_20260420_123443.md` | review | Added R034 addendum noting improved algorithmic originality and presentation strategy |
| 2026-04-20 16:05 | /research-pipeline | `review-stage/METHOD_SCAN_R033_20260420.md` | review | Literature-guided method scan covering SAHI, ByteTrack, detection-history-aware small-object tracking, and Tracktor |
| 2026-04-20 16:05 | /research-pipeline | `scripts/infer_yolo_tiled.py` | implementation | Added history-guided YOLO ROI and local motion redetection around predicted active tracks |
| 2026-04-20 16:05 | /research-pipeline | `experiments/exp-20260420-r033-history-guided-redetect-summary/README.md` | implementation | R033 summary, ablations, metrics, and claim boundary |
| 2026-04-20 16:05 | /research-pipeline | `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full/` | implementation | Recommended R033 clean accuracy run with motion center and track-size box prior |
| 2026-04-20 16:05 | /research-pipeline | `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/` | implementation | Center, IoU, presence, and interval evaluation for recommended R033 |
| 2026-04-20 16:05 | /research-pipeline | `experiments/exp-20260420-r033-history-motion-redetect-full/` | implementation | R033 component-box ablation showing center gains but rougher boxes |
| 2026-04-20 16:05 | /research-pipeline | `experiments/exp-20260420-r033-g17-hard3-sampled-*` | implementation | Focused hard_3 sampled probes for YOLO ROI and motion ROI redetection |
| 2026-04-20 16:05 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_160500.md` | implementation | Timestamped pipeline summary for R033 literature-guided improvement |
| 2026-04-20 16:05 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after R033 positive clean-route improvement |
| 2026-04-20 16:05 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged R033 literature-guided history-aware local redetection experiment |
| 2026-04-20 16:05 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Added R033 tracker row and final metrics |
| 2026-04-20 16:05 | /research-pipeline | `findings.md` | implementation | Recorded R033 positive result and remaining hard_3/continuity caveat |
| 2026-04-20 16:05 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract with R033 as clean sampled accuracy variant |
| 2026-04-20 16:05 | /research-pipeline | `AGENTS.md` | implementation | Updated top-level project guidance after R033 |
| 2026-04-20 16:05 | /research-pipeline | `paper/REPORT_DRAFT.md` | paper | Updated report draft with R033 literature-guided clean accuracy method and results |
| 2026-04-20 16:05 | /research-pipeline | `paper/CLAIM_AUDIT_20260420.md` | paper | Updated claim audit with R033 evidence rows |
| 2026-04-20 15:10 | /research-pipeline | `scripts/infer_yolo_tiled.py` | implementation | Added score-hysteresis controls so low-score detections may extend tracks without starting new clutter tracks |
| 2026-04-20 15:10 | /research-pipeline | `experiments/exp-20260420-r032-hysteresis-summary/README.md` | implementation | R032 algorithmic score-hysteresis probe summary and negative-result verdict |
| 2026-04-20 15:10 | /research-pipeline | `experiments/exp-20260420-r032-hysteresis-c025-start035-v2/` | implementation | Full sampled R032 route with lower adaptive confidence and delayed new-track starts |
| 2026-04-20 15:10 | /research-pipeline | `experiments/exp-20260420-r032-hysteresis-c030-start035/` | implementation | Full sampled R032 route with conservative low-score extension band |
| 2026-04-20 15:10 | /research-pipeline | `experiments/exp-20260420-r032-hysteresis-c030-start035-mean055/` | implementation | Full sampled R032 route with stricter track mean-score filtering |
| 2026-04-20 15:10 | /research-pipeline | `experiments/exp-20260420-r032-hysteresis-c035-start040/` | implementation | R010-confidence R032 sanity check with stricter adaptive track-start threshold |
| 2026-04-20 15:10 | /research-pipeline | `experiments/exp-20260420-r032-hysteresis-g17-c030-start035-gap5/` | implementation | Focused group 17 R032 probe with longer association gap |
| 2026-04-20 15:10 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_151000.md` | implementation | Timestamped pipeline summary for R032 algorithmic improvement attempt |
| 2026-04-20 15:10 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after R032 negative algorithmic follow-up |
| 2026-04-20 15:10 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged R032 detector-tracker hysteresis experiment |
| 2026-04-20 15:10 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Added R032 tracker row and final status |
| 2026-04-20 15:10 | /research-pipeline | `findings.md` | implementation | Recorded R032 negative result and clean-mainline implication |
| 2026-04-19 14:44 | upstream install | `.agents/skills/aris` | setup | Project-local symlink to upstream ARIS Codex skills |
| 2026-04-19 14:44 | upstream install | `.aris/skill-source.txt` | setup | ARIS source metadata, commit, and install mode |
| 2026-04-19 14:45 | upstream install | `tools` | setup | Symlink to upstream ARIS tools |
| 2026-04-19 14:45 | upstream install | `templates` | setup | Symlink to upstream ARIS templates |
| 2026-04-19 14:45 | project setup | `idea-stage/docs/research_contract.md` | setup | Active research contract for drone detection task |
| 2026-04-19 14:45 | project setup | `refine-logs/EXPERIMENT_LOG.md` | setup | Official ARIS experiment log |
| 2026-04-19 14:45 | project setup | `findings.md` | setup | Cross-stage research and engineering findings |
| 2026-04-19 14:46 | research-wiki | `research-wiki/` | setup | Initialized official ARIS persistent research wiki |
| 2026-04-19 15:03 | /research-pipeline | `requirements.txt` | implementation | Minimal CPU dependencies for frame sampling and RGB motion baseline |
| 2026-04-19 15:03 | /research-pipeline | `scripts/sample_frames.py` | implementation | Sequential RGB/IR frame sampler for local video groups |
| 2026-04-19 15:03 | /research-pipeline | `scripts/rgb_motion_baseline.py` | implementation | RGB motion-saliency and simple tracking baseline |
| 2026-04-19 15:03 | /research-pipeline | `experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/README.md` | implementation | Dry-run reproduction notes and baseline result summary |
| 2026-04-19 15:03 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_150324.md` | implementation | Timestamped pipeline summary for RGB-first baseline run |
| 2026-04-19 15:03 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary |
| 2026-04-19 15:03 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged RGB motion baseline dry-run experiment |
| 2026-04-19 15:03 | /research-pipeline | `findings.md` | implementation | Recorded baseline and video-decoding engineering findings |
| 2026-04-19 15:11 | /research-pipeline | `labels/interval_labels.csv` | implementation | Weak target-present interval labels from manual video notes |
| 2026-04-19 15:11 | /research-pipeline | `scripts/evaluate_presence.py` | implementation | Frame-level presence evaluator for baseline detections |
| 2026-04-19 15:11 | /research-pipeline | `experiments/exp-20260419-151137-presence-eval/README.md` | implementation | Presence-evaluation reproduction notes and metrics |
| 2026-04-19 15:11 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_151137.md` | implementation | Timestamped pipeline summary for presence evaluation |
| 2026-04-19 15:11 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary with presence-evaluation metrics |
| 2026-04-19 15:11 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged presence-evaluation experiment |
| 2026-04-19 15:11 | /research-pipeline | `findings.md` | implementation | Recorded B0/B1 false-positive versus recall trade-off |
| 2026-04-19 15:30 | /research-pipeline | `scripts/evaluate_bbox.py` | implementation | CVAT XML bounding-box evaluator for manual RGB drone annotations |
| 2026-04-19 15:30 | /research-pipeline | `experiments/exp-20260419-151137-bbox-eval/README.md` | implementation | Bbox-evaluation reproduction notes and metrics |
| 2026-04-19 15:30 | /research-pipeline | `experiments/exp-20260419-151137-bbox-eval/bbox_eval_all_iou01/bbox_metrics.json` | implementation | All-detection bbox metrics with IoU >= 0.1 matching |
| 2026-04-19 15:30 | /research-pipeline | `experiments/exp-20260419-151137-bbox-eval/bbox_eval_persistent_iou01/bbox_metrics.json` | implementation | Persistent-track bbox metrics with IoU >= 0.1 matching |
| 2026-04-19 15:30 | /research-pipeline | `experiments/exp-20260419-151137-bbox-eval/bbox_eval_all_center30/bbox_metrics.json` | implementation | All-detection bbox metrics with center-distance matching |
| 2026-04-19 15:30 | /research-pipeline | `experiments/exp-20260419-151137-bbox-eval/bbox_eval_persistent_center30/bbox_metrics.json` | implementation | Persistent-track bbox metrics with center-distance matching |
| 2026-04-19 15:30 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_153059.md` | implementation | Timestamped pipeline summary for manual bbox evaluation |
| 2026-04-19 15:30 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary with manual bbox-evaluation metrics |
| 2026-04-19 15:30 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged manual bbox-evaluation experiment |
| 2026-04-19 15:30 | /research-pipeline | `findings.md` | implementation | Recorded manual bbox-evaluation bottlenecks and B1 precision trade-off |
| 2026-04-19 15:30 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated current results and status with manual RGB bbox metrics |
| 2026-04-19 15:30 | /research-pipeline | `AGENTS.md` | implementation | Updated project status and next action after manual bbox evaluation |
| 2026-04-19 15:51 | /research-pipeline | `scripts/sweep_rgb_b1.py` | implementation | Parameter sweep runner for tuning RGB B1 against bbox F1 |
| 2026-04-19 15:51 | /research-pipeline | `scripts/evaluate_bbox.py` | implementation | Added track-continuity metrics and per-track bbox output |
| 2026-04-19 15:51 | /research-pipeline | `experiments/exp-20260419-continued-rgb-b1-sweep/README.md` | implementation | RGB B1 threshold-sweep reproduction notes and interpretation |
| 2026-04-19 15:51 | /research-pipeline | `experiments/exp-20260419-continued-rgb-b1-sweep/sweep_summary.csv` | implementation | Ranked RGB B1 sweep table |
| 2026-04-19 15:51 | /research-pipeline | `experiments/exp-20260419-continued-rgb-b1-sweep/sweep_summary.json` | implementation | Ranked RGB B1 sweep metrics with continuity fields |
| 2026-04-19 15:51 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_155100.md` | implementation | Timestamped pipeline summary for RGB B1 tuning |
| 2026-04-19 15:51 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary with tuned RGB B1 operating point |
| 2026-04-19 15:51 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged RGB B1 threshold-sweep experiment |
| 2026-04-19 15:51 | /research-pipeline | `findings.md` | implementation | Recorded tuned RGB B1 metrics and continuity bottleneck |
| 2026-04-19 15:51 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated current results and next status after RGB B1 tuning |
| 2026-04-19 15:51 | /research-pipeline | `AGENTS.md` | implementation | Updated project status and next action after RGB B1 tuning |
| 2026-04-19 16:03 | /research-pipeline | `scripts/rgb_ir_late_validation.py` | implementation | RGB candidate generation with IR motion-mask late validation |
| 2026-04-19 16:03 | /research-pipeline | `experiments/exp-20260419-b2-ir-late-validation/README.md` | implementation | B2 reproduction notes and negative-ablation summary |
| 2026-04-19 16:03 | /research-pipeline | `experiments/exp-20260419-b2-ir-late-validation/` | implementation | Full B2 run outputs |
| 2026-04-19 16:03 | /research-pipeline | `experiments/exp-20260419-b2-ir-late-validation-eval/` | implementation | B2 bbox and presence evaluation outputs |
| 2026-04-19 16:03 | /research-pipeline | `experiments/exp-20260419-b2-ir-late-validation/run_summary.json` | implementation | Per-group B2 run summary with RGB and IR validation settings |
| 2026-04-19 16:03 | /research-pipeline | `experiments/exp-20260419-b2-ir-late-validation-eval/bbox_all_center30/bbox_metrics.json` | implementation | B2 bbox metrics with center-distance matching |
| 2026-04-19 16:03 | /research-pipeline | `experiments/exp-20260419-b2-ir-late-validation-eval/bbox_persistent_center30/bbox_metrics.json` | implementation | B2 persistent-track bbox metrics with center-distance matching |
| 2026-04-19 16:03 | /research-pipeline | `experiments/exp-20260419-b2-ir-late-validation-eval/presence_all/presence_metrics.json` | implementation | B2 interval presence metrics for all detections |
| 2026-04-19 16:03 | /research-pipeline | `experiments/exp-20260419-b2-ir-late-validation-eval/presence_persistent/presence_metrics.json` | implementation | B2 interval presence metrics for persistent tracks |
| 2026-04-19 16:03 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_160339.md` | implementation | Timestamped pipeline summary for IR late-validation evaluation |
| 2026-04-19 16:03 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary with IR negative ablation result |
| 2026-04-19 16:03 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged IR late-validation B2 experiment |
| 2026-04-19 16:03 | /research-pipeline | `findings.md` | implementation | Recorded IR late-validation negative ablation |
| 2026-04-19 16:03 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated current results and status with IR late-validation B2 |
| 2026-04-19 16:03 | /research-pipeline | `AGENTS.md` | implementation | Updated project status and next action after B2 evaluation |
| 2026-04-19 16:44 | /research-pipeline | `scripts/rgb_motion_baseline.py` | implementation | Added optional MOG2 background-model candidate generator mode |
| 2026-04-19 16:44 | /research-pipeline | `experiments/exp-20260419-b1-association-sweep/` | implementation | Expanded B1 association sweep outputs |
| 2026-04-19 16:44 | /research-pipeline | `experiments/exp-20260419-b1-association-sweep/README.md` | implementation | Expanded B1 sweep reproduction notes and interpretation |
| 2026-04-19 16:44 | /research-pipeline | `experiments/exp-20260419-b3-mog2-default/` | implementation | MOG2 B3 run and evaluation outputs |
| 2026-04-19 16:44 | /research-pipeline | `experiments/exp-20260419-b3-mog2-default/README.md` | implementation | MOG2 B3 reproduction notes and negative-ablation summary |
| 2026-04-19 16:44 | /research-pipeline | `experiments/exp-20260419-b3-mog2-tiny-sweep/` | implementation | Small MOG2 tightening sweep outputs |
| 2026-04-19 16:44 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_164449.md` | implementation | Timestamped pipeline summary for B1 association and MOG2 B3 probes |
| 2026-04-19 16:44 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after B1 association and MOG2 B3 probes |
| 2026-04-19 16:44 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged B1 association sweep and MOG2 B3 probe |
| 2026-04-19 16:44 | /research-pipeline | `findings.md` | implementation | Recorded association/MOG2 negative results and next route |
| 2026-04-19 16:44 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated current results and status with B1 association sweep and MOG2 probe |
| 2026-04-19 16:44 | /research-pipeline | `AGENTS.md` | implementation | Updated pipeline status after B1 association sweep and MOG2 B3 probe |
| 2026-04-19 17:20 | /research-pipeline | `scripts/prepare_yolo_dataset.py` | implementation | CVAT-to-YOLO tiled dataset builder for supervised tiny-drone detection |
| 2026-04-19 17:20 | /research-pipeline | `scripts/train_yolo_detector.py` | implementation | Lightweight YOLO training entrypoint for tiled RGB detector |
| 2026-04-19 17:20 | /research-pipeline | `scripts/infer_yolo_tiled.py` | implementation | Tiled full-video detector inference with baseline-compatible outputs |
| 2026-04-19 17:20 | /research-pipeline | `experiments/exp-20260419-yolo-dataset-v1/` | implementation | Tiled RGB detector dataset built from CVAT tracks |
| 2026-04-19 17:20 | /research-pipeline | `experiments/exp-20260419-yolo-train-v1/` | implementation | YOLOv8n training outputs for detector v1 |
| 2026-04-19 17:20 | /research-pipeline | `experiments/exp-20260419-yolo-infer-v1-fixed/` | implementation | Full-video tiled detector inference outputs after tracking-gap fix |
| 2026-04-19 17:20 | /research-pipeline | `experiments/exp-20260419-yolo-infer-v1-fixed-eval/` | implementation | Detector v1 bbox and presence evaluation outputs |
| 2026-04-19 17:20 | /research-pipeline | `requirements.txt` | implementation | Added ultralytics dependency for supervised detector branch |
| 2026-04-19 17:20 | /research-pipeline | `findings.md` | implementation | Recorded supervised detector bootstrap and v1 metrics |
| 2026-04-19 17:20 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged detector bootstrap and tiled YOLO v1 experiment |
| 2026-04-19 17:20 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Promoted tiled YOLO detector v1 into the active contract and current results |
| 2026-04-19 17:20 | /research-pipeline | `AGENTS.md` | implementation | Updated top-level project status and next action after tiled YOLO v1 |
| 2026-04-19 18:24 | /auto-review-loop | `scripts/prepare_yolo_dataset.py` | review | Added group-specific frame stride overrides and all-center positive tile sampling for hard tiny-target refinement |
| 2026-04-19 18:24 | /auto-review-loop | `scripts/infer_yolo_tiled.py` | review | Added adaptive tiling, adaptive weights, and adaptive confidence routing for resolution-aware detector inference |
| 2026-04-19 18:24 | /auto-review-loop | `experiments/exp-20260419-yolo-dataset-v2/` | review | Dense low-resolution tiled dataset for group 17 refinement |
| 2026-04-19 18:24 | /auto-review-loop | `experiments/exp-20260419-yolo-train-v2-g17/` | review | Small-target specialist detector fine-tuned from YOLO v1 |
| 2026-04-19 18:24 | /auto-review-loop | `experiments/exp-20260419-yolo-infer-v1-adaptive-c020/` | review | Best single-model adaptive tiling inference run |
| 2026-04-19 18:24 | /auto-review-loop | `experiments/exp-20260419-yolo-infer-v1-adaptive-c020-eval/` | review | Evaluation outputs for best single-model adaptive tiling run |
| 2026-04-19 18:24 | /auto-review-loop | `experiments/exp-20260419-yolo-infer-v2-global/` | review | Global replacement test for the small-target specialist branch |
| 2026-04-19 18:24 | /auto-review-loop | `experiments/exp-20260419-yolo-infer-v2-global-eval/` | review | Evaluation outputs showing why global v2 replacement is not acceptable |
| 2026-04-19 18:24 | /auto-review-loop | `experiments/exp-20260419-yolo-infer-hybrid-adaptive/` | review | Resolution-adaptive hybrid detector inference outputs |
| 2026-04-19 18:24 | /auto-review-loop | `experiments/exp-20260419-yolo-infer-hybrid-adaptive-eval/` | review | Evaluation outputs for the new best hybrid detector |
| 2026-04-19 18:24 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260419_182441.md` | review | Timestamped auto-review log for group 17 refinement and hybrid detector integration |
| 2026-04-19 18:24 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Latest auto-review log |
| 2026-04-19 18:24 | /auto-review-loop | `review-stage/REVIEW_STATE_20260419_182441.json` | review | Timestamped auto-review state file |
| 2026-04-19 18:24 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Latest auto-review state file marked completed |
| 2026-04-19 18:24 | /auto-review-loop | `findings.md` | review | Recorded group 17 failure diagnosis and hybrid adaptive detector as the new best method |
| 2026-04-19 18:24 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | review | Logged group 17 refinement, v2 specialist, and hybrid adaptive detector experiment |
| 2026-04-19 18:24 | /auto-review-loop | `idea-stage/docs/research_contract.md` | review | Updated active contract around the hybrid adaptive detector main result |
| 2026-04-19 18:24 | /auto-review-loop | `AGENTS.md` | review | Updated pipeline status and next action after the auto-review improvement loop |
| 2026-04-19 19:48 | /research-review | `review-stage/RESEARCH_REVIEW_20260419_194832.md` | review | Timestamped critical review of the current hybrid adaptive mainline and supported claims |
| 2026-04-19 19:48 | /research-review | `review-stage/RESEARCH_REVIEW.md` | review | Latest critical research review of the current mainline |
| 2026-04-19 19:48 | /research-review | `findings.md` | review | Recorded project-fit assessment, claim boundaries, and report-packaging recommendations from the research review |
| 2026-04-19 19:52 | /novelty-check | `review-stage/NOVELTY_CHECK_20260419_195227.md` | review | Timestamped novelty check against recent anti-UAV, RGB-IR, and small-object detection literature |
| 2026-04-19 19:52 | /novelty-check | `review-stage/NOVELTY_CHECK.md` | review | Latest novelty check for the current project mainline |
| 2026-04-19 19:52 | /novelty-check | `findings.md` | review | Recorded novelty boundaries and safer contribution positioning for the hybrid adaptive detector story |
| 2026-04-19 19:59 | /experiment-plan | `refine-logs/EXPERIMENT_PLAN_20260419_195936.md` | refine | Timestamped claim-driven experiment roadmap for pushing the hybrid adaptive detector toward a stronger near-no-weakness result |
| 2026-04-19 19:59 | /experiment-plan | `refine-logs/EXPERIMENT_PLAN.md` | refine | Latest experiment roadmap focused on hard-interval strengthening, continuity cleanup, and simplicity defense |
| 2026-04-19 19:59 | /experiment-plan | `refine-logs/EXPERIMENT_TRACKER_20260419_195936.md` | refine | Timestamped execution tracker for must-run and nice-to-have follow-up runs |
| 2026-04-19 19:59 | /experiment-plan | `refine-logs/EXPERIMENT_TRACKER.md` | refine | Latest compact tracker for experiment execution order and status |
| 2026-04-19 20:16 | /run-experiment | `experiments/exp-20260419-r001-hybrid-repro/` | implementation | Reproduced the current hybrid adaptive detector inference outputs under the new execution wave |
| 2026-04-19 20:16 | /run-experiment | `experiments/exp-20260419-r001-hybrid-repro-eval/` | implementation | Reproduced persistent bbox and presence evaluation for the current hybrid adaptive detector |
| 2026-04-19 20:16 | /run-experiment | `experiments/exp-20260419-r003-yolo-dataset-v3/` | implementation | Built denser hard-case low-resolution YOLO dataset with `group 17: frame_stride=3` and `all_center` positives |
| 2026-04-19 20:16 | /run-experiment | `experiments/exp-20260419-r004-yolo-train-v3-g17/` | implementation | Ongoing low-resolution specialist training run at `imgsz=896` for the first post-plan strengthening wave |
| 2026-04-19 20:16 | /run-experiment | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Updated tracker statuses after launching and reproducing the first run-experiment wave |
| 2026-04-19 20:16 | /run-experiment | `refine-logs/EXPERIMENT_TRACKER_20260419_195936.md` | implementation | Updated timestamped tracker statuses after launching and reproducing the first run-experiment wave |
| 2026-04-19 20:49 | /research-pipeline | `scripts/evaluate_bbox_intervals.py` | implementation | Added interval-level bbox evaluator with derived `group 17 hard_1/hard_2/hard_3` breakdown support |
| 2026-04-19 20:49 | /research-pipeline | `experiments/exp-20260419-r004-yolo-infer-hybrid-v3/` | implementation | Full-video hybrid inference using the v3 low-resolution specialist branch |
| 2026-04-19 20:49 | /research-pipeline | `experiments/exp-20260419-r004-yolo-infer-hybrid-v3-eval/` | implementation | Bbox, presence, and interval-level evaluation for the v3 hybrid route |
| 2026-04-19 20:49 | /research-pipeline | `experiments/exp-20260419-r004-hybridv3-c035_h3/` | implementation | Running inference-side rescue sweep for the v3 hybrid route with higher adaptive confidence |
| 2026-04-19 20:49 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Updated tracker after finishing R004 and launching the v3 rescue sweep |
| 2026-04-19 20:49 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER_20260419_195936.md` | implementation | Updated timestamped tracker after finishing R004 and launching the v3 rescue sweep |
| 2026-04-19 20:55 | /research-pipeline | `experiments/exp-20260419-r004-hybridv3-c035_h3-eval/` | implementation | Full bbox, presence, and interval evaluation for rescue sweep variant `c035_h3` |
| 2026-04-19 20:55 | /research-pipeline | `experiments/exp-20260419-r004-hybridv3-c035_h4/` | implementation | Rescue sweep variant with higher adaptive confidence and stricter persistence |
| 2026-04-19 20:55 | /research-pipeline | `experiments/exp-20260419-r004-hybridv3-c035_h4-eval/` | implementation | Full bbox, presence, and interval evaluation for rescue sweep variant `c035_h4` |
| 2026-04-19 20:55 | /research-pipeline | `experiments/exp-20260419-r004-hybridv3-c040_h4/` | implementation | Best rescued v3 hybrid inference run with `adaptive_conf=0.40` and `min_track_hits=4` |
| 2026-04-19 20:55 | /research-pipeline | `experiments/exp-20260419-r004-hybridv3-c040_h4-eval/` | implementation | Full bbox, presence, and interval evaluation for the new strongest current method |
| 2026-04-19 20:55 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_205553.md` | implementation | Timestamped pipeline summary after rescuing the v3 hybrid route and establishing the new main method |
| 2026-04-19 20:55 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary naming the rescued v3 hybrid route as the new strongest current method |
| 2026-04-19 20:55 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract and current results after the v3 rescue sweep established a stronger main method |
| 2026-04-19 20:55 | /research-pipeline | `findings.md` | implementation | Recorded the raw v3 near-miss, rescue sweep, and new strongest current method |
| 2026-04-19 20:55 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the denser low-resolution specialist and rescue sweep experiment |
| 2026-04-19 20:55 | /research-pipeline | `AGENTS.md` | implementation | Updated pipeline status and next action after the rescued v3 hybrid route became the new main result |
| 2026-04-19 21:10 | /research-pipeline | `scripts/infer_yolo_tiled.py` | implementation | Added adaptive association overrides, motion-prediction matching, and score-aware track filtering for R007-R009 |
| 2026-04-19 21:10 | /research-pipeline | `experiments/exp-20260419-r007-adaptive-assoc/` | implementation | Adaptive association ablation on top of the rescued v3 mainline |
| 2026-04-19 21:10 | /research-pipeline | `experiments/exp-20260419-r007-adaptive-assoc-eval/` | implementation | Evaluation outputs for the adaptive association ablation |
| 2026-04-19 21:10 | /research-pipeline | `experiments/exp-20260419-r008-motion-relink/` | implementation | Motion-assisted relinking ablation on top of the rescued v3 mainline |
| 2026-04-19 21:10 | /research-pipeline | `experiments/exp-20260419-r008-motion-relink-eval/` | implementation | Evaluation outputs for the motion-assisted relinking ablation |
| 2026-04-19 21:10 | /research-pipeline | `experiments/exp-20260419-r009-score-smooth/` | implementation | Score-aware track filtering run that became the new strongest current method |
| 2026-04-19 21:10 | /research-pipeline | `experiments/exp-20260419-r009-score-smooth-eval/` | implementation | Evaluation outputs for the new strongest score-aware final method |
| 2026-04-19 21:10 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_211029.md` | implementation | Timestamped pipeline summary after completing R007-R009 and promoting the score-aware final method |
| 2026-04-19 21:10 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after the tracking-focused R007-R009 follow-up |
| 2026-04-19 21:10 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract after score-aware filtering became the new strongest current method |
| 2026-04-19 21:10 | /research-pipeline | `findings.md` | implementation | Recorded R007-R009 and promoted score-aware filtering as the key positive tracking follow-up |
| 2026-04-19 21:10 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the tracking follow-up experiment on top of the rescued v3 mainline |
| 2026-04-19 21:10 | /research-pipeline | `AGENTS.md` | implementation | Updated pipeline status and next action after R009 became the new strongest current method |
| 2026-04-19 21:21 | /research-pipeline | `experiments/exp-20260419-r010-hard3-c035_score/` | implementation | Narrow hard_3 recall probe with only `adaptive_conf` lowered to `0.35` on top of the R009 score-aware mainline |
| 2026-04-19 21:21 | /research-pipeline | `experiments/exp-20260419-r010-hard3-c035_score-eval/` | implementation | Bbox, presence, and interval evaluation outputs for the narrow hard_3 recall probe |
| 2026-04-19 21:21 | /research-pipeline | `findings.md` | implementation | Recorded that the narrow adaptive-confidence probe improved difficult interval recall but left `hard_3` unchanged |
| 2026-04-19 21:21 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the narrow hard_3 recall probe as a partial-positive but not truly hard_3-solving follow-up |
| 2026-04-19 21:21 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Added the narrow hard_3 recall probe result and kept R009 as the mainline reference point |
| 2026-04-19 21:21 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_211936.md` | implementation | Timestamped pipeline summary after the narrow hard_3 recall probe |
| 2026-04-19 21:21 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after confirming the narrow hard_3 probe did not move the final tail |
| 2026-04-19 21:47 | /research-pipeline | `experiments/exp-20260419-r011-yolov8s-train-v3-g17/` | implementation | Partial but usable `yolov8s` low-resolution specialist training run for the bigger-backbone reality check |
| 2026-04-19 21:47 | /research-pipeline | `experiments/exp-20260419-r011-yolov8s-hybrid-r010cfg/` | implementation | Video inference run using the heavier `yolov8s` adaptive branch under the same R010 routing/filtering config |
| 2026-04-19 21:47 | /research-pipeline | `experiments/exp-20260419-r011-yolov8s-hybrid-r010cfg-eval/` | implementation | Bbox, presence, and interval evaluation outputs for the bigger-backbone reality check |
| 2026-04-19 21:47 | /research-pipeline | `findings.md` | implementation | Recorded that the heavier `yolov8s` adaptive branch regressed the current best system and did not improve `hard_3` |
| 2026-04-19 21:47 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the bigger-backbone reality check as a negative result |
| 2026-04-19 21:47 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Marked the bigger-backbone reality check complete and negative |
| 2026-04-19 22:27 | /research-pipeline | `scripts/prepare_yolo_dataset.py` | implementation | Added tiny-label expansion and all-train calibration support for deployment-calibrated low-resolution branch |
| 2026-04-19 22:27 | /research-pipeline | `scripts/filter_single_target_per_frame.py` | implementation | Added one-drone-per-frame cleanup postprocess for suppressing duplicate drift boxes |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r012-yolo-dataset-lowres-calib-v4/` | implementation | Low-resolution all-train calibration dataset for groups 17 and 21 with expanded tiny labels |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r012-yolo-train-lowres-calib-v4/` | implementation | Two-epoch deployment-calibrated low-resolution YOLO specialist checkpoint |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r012-lowres-calib-hybrid-c035_score/` | implementation | Calibrated low-resolution hybrid inference showing hard_3 bottleneck breakthrough before single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r012-lowres-calib-hybrid-c035_score-eval/` | implementation | Evaluation outputs for calibrated low-resolution branch before single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r013-lowres-calib-single-target-preserve/` | implementation | First single-target cleanup run on calibrated branch |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r013-lowres-calib-single-target-preserve-eval/` | implementation | Evaluation outputs for first single-target cleanup run |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r013-lowres-calib-single-target/` | implementation | Intermediate single-target cleanup run with recomputed track hits |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r013-lowres-calib-single-target-eval/` | implementation | Evaluation outputs for intermediate recomputed-hit single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r014-basec010-lowres-calib/` | implementation | Raw inference output for base confidence 0.10 sweep before single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r014-basec010-lowres-calib-single-target/` | implementation | Base confidence 0.10 sweep with calibrated low-resolution branch and single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r014-basec010-lowres-calib-single-target-eval/` | implementation | Evaluation outputs for base confidence 0.10 sweep |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r015-basec005-lowres-calib/` | implementation | Raw inference output for base confidence 0.05 sweep before single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r015-basec005-lowres-calib-single-target/` | implementation | Base confidence 0.05 sweep with calibrated low-resolution branch and single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r015-basec005-lowres-calib-single-target-eval/` | implementation | Evaluation outputs for base confidence 0.05 sweep |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r016-basec002-lowres-calib/` | implementation | Raw inference output for base confidence 0.02 sweep before single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r016-basec002-lowres-calib-single-target/` | implementation | Base confidence 0.02 sweep before adaptive confidence sweep |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r016-basec002-lowres-calib-single-target-eval/` | implementation | Evaluation outputs for base confidence 0.02 sweep before adaptive confidence sweep |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r017-basec002-adaptc020-calib/` | implementation | Raw inference output for robust deployment-calibrated operating point before single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target/` | implementation | Robust deployment-calibrated operating point with single-target cleanup and zero no-target FPR |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target-eval/` | implementation | Bbox, presence, and interval evaluation for robust calibrated operating point |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r018-basec002-adaptc010-calib/` | implementation | Raw inference output for aggressive recall operating point before single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r018-basec002-adaptc010-calib-single-target/` | implementation | Aggressive recall operating point with highest bbox F1 but one no-target presence FP |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r018-basec002-adaptc010-calib-single-target-eval/` | implementation | Bbox, presence, and interval evaluation for aggressive recall operating point |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r019-basec002-adaptc015-calib/` | implementation | Raw inference output for midpoint adaptive confidence sweep before single-target cleanup |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r019-basec002-adaptc015-calib-single-target/` | implementation | Midpoint adaptive confidence sweep between robust and aggressive deployment modes |
| 2026-04-19 22:27 | /research-pipeline | `experiments/exp-20260419-r019-basec002-adaptc015-calib-single-target-eval/` | implementation | Evaluation outputs for midpoint adaptive confidence sweep |
| 2026-04-19 22:27 | /research-pipeline | `findings.md` | implementation | Recorded deployment-calibrated low-resolution branch, single-target cleanup, and R017/R018 trade-off |
| 2026-04-19 22:27 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged deployment-calibrated low-resolution branch and single-target cleanup experiment |
| 2026-04-19 22:27 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Added R012-calib, R017, and R018 deployment-calibrated tracker entries |
| 2026-04-19 22:27 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract with deployment-calibrated upper-bound route and R017/R018 metrics |
| 2026-04-19 22:27 | /research-pipeline | `AGENTS.md` | implementation | Updated top-level status to distinguish clean research mainline from deployment-calibrated hard-target route |
| 2026-04-19 22:27 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_222744.md` | implementation | Timestamped pipeline summary for deployment-calibrated hard-target continuation |
| 2026-04-19 22:27 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary for deployment-calibrated hard-target continuation |
| 2026-04-19 22:38 | /research-review | `review-stage/RESEARCH_REVIEW_20260419_223838.md` | review | Timestamped full workflow review identifying claim boundaries, deployment-calibration caveats, and the R017/R018 box-size accuracy issue |
| 2026-04-19 22:38 | /research-review | `review-stage/RESEARCH_REVIEW.md` | review | Latest full workflow research review |
| 2026-04-19 22:38 | /research-review | `findings.md` | review | Recorded full workflow review conclusions and prioritized box de-expansion next step |
| 2026-04-19 22:38 | /research-review | `refine-logs/EXPERIMENT_TRACKER.md` | review | Added follow-up TODOs for box de-expansion, dense-frame audit, and qualitative packaging |
| 2026-04-19 22:51 | /research-pipeline | `scripts/deexpand_detection_boxes.py` | implementation | Box de-expansion postprocess that shrinks detections around existing centers |
| 2026-04-19 22:51 | /research-pipeline | `experiments/exp-20260419-r020-boxcalib-summary/README.md` | implementation | R020 box calibration summary and shrink sweep comparison |
| 2026-04-19 22:51 | /research-pipeline | `experiments/exp-20260419-r020-r017-boxcalib-balanced/` | implementation | Recommended robust R020 deployment route with balanced box de-expansion |
| 2026-04-19 22:51 | /research-pipeline | `experiments/exp-20260419-r020-r017-boxcalib-balanced-eval/` | implementation | Center, IoU, presence, and interval evaluations for robust R020 route |
| 2026-04-19 22:51 | /research-pipeline | `experiments/exp-20260419-r020-r018-boxcalib-balanced/` | implementation | Aggressive R020 deployment route with balanced box de-expansion |
| 2026-04-19 22:51 | /research-pipeline | `experiments/exp-20260419-r020-r018-boxcalib-balanced-eval/` | implementation | Center, IoU, presence, and interval evaluations for aggressive R020 route |
| 2026-04-19 22:51 | /research-pipeline | `experiments/exp-20260419-r020-r017-boxcalib-{ratio,soft,mid,strong,xsoft,xxsoft}/` | implementation | R020 robust-mode shrink sweep variants used to choose balanced scales |
| 2026-04-19 22:51 | /research-pipeline | `experiments/exp-20260419-r020-r018-boxcalib-{ratio,soft,xsoft}/` | implementation | R020 aggressive-mode shrink sanity-check variants |
| 2026-04-19 22:51 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_225134.md` | implementation | Timestamped pipeline summary after R020 box de-expansion calibration |
| 2026-04-19 22:51 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after R020 box de-expansion calibration |
| 2026-04-19 22:51 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged R020 box de-expansion calibration experiment |
| 2026-04-19 22:51 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Marked R020 complete and redirected qualitative packaging to R020-R017 |
| 2026-04-19 22:51 | /research-pipeline | `findings.md` | implementation | Recorded R020 strict-IoU gains and recommended deployment demo route |
| 2026-04-19 22:51 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract with R020 box-calibrated deployment route |
| 2026-04-19 22:51 | /research-pipeline | `AGENTS.md` | implementation | Updated top-level next action and demo-route guidance after R020 |
| 2026-04-19 23:01 | /research-pipeline | `scripts/make_qualitative_panels.py` | implementation | Generated zoomed qualitative comparison panels from video frames, GT boxes, and persistent predictions |
| 2026-04-19 23:01 | /research-pipeline | `experiments/exp-20260419-r013-qualitative-packaging/` | implementation | Report-ready qualitative panels for clear, no-target, hard_3, difficult-background, and failure scenes |
| 2026-04-19 23:01 | /research-pipeline | `paper/REPORT_DRAFT.md` | paper | Initial Chinese report draft for the drone detection and tracking task |
| 2026-04-19 23:01 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260419_230155.md` | implementation | Timestamped pipeline summary after qualitative packaging and report draft |
| 2026-04-19 23:01 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after qualitative packaging and report draft |
| 2026-04-19 23:01 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged R013 qualitative packaging and report draft experiment |
| 2026-04-19 23:01 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Marked R013 complete and kept R021 dense-frame audit as remaining follow-up |
| 2026-04-19 23:01 | /research-pipeline | `findings.md` | implementation | Recorded qualitative panel coverage and report-draft status |
| 2026-04-19 23:01 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract status with qualitative panels and report draft |
| 2026-04-19 23:01 | /research-pipeline | `AGENTS.md` | implementation | Updated top-level next action to report polishing and optional dense-frame audit |
| 2026-04-20 10:23 | /research-pipeline | `scripts/infer_yolo_tiled.py` | implementation | Added per-group clip selection for dense-frame selected-clip audit |
| 2026-04-20 10:23 | /research-pipeline | `scripts/evaluate_bbox.py` | implementation | Made bbox evaluation respect clip metadata in run summaries |
| 2026-04-20 10:23 | /research-pipeline | `scripts/evaluate_presence.py` | implementation | Made presence evaluation respect clip metadata in run summaries |
| 2026-04-20 10:23 | /research-pipeline | `scripts/evaluate_bbox_intervals.py` | implementation | Skipped intervals for groups absent from selected-clip run summaries |
| 2026-04-20 10:23 | /research-pipeline | `scripts/interpolate_track_gaps.py` | implementation | Added conservative same-track short-gap interpolation postprocess |
| 2026-04-20 10:23 | /research-pipeline | `experiments/exp-20260420-r021-dense-frame-audit/README.md` | implementation | Dense-frame selected-clip audit summary and claim-boundary verdict |
| 2026-04-20 10:23 | /research-pipeline | `experiments/exp-20260420-r021-g17-hard3-dense-*` | implementation | R021 group 17 hard_3 dense R020-R017/R018 audit and interpolation sweeps |
| 2026-04-20 10:23 | /research-pipeline | `experiments/exp-20260420-r021-g17-true-notarget-dense-*` | implementation | R021 strict group 17 no-target dense audit before first CVAT target frame |
| 2026-04-20 10:23 | /research-pipeline | `experiments/exp-20260420-r021-g21-difficult-dense-*` | implementation | R021 group 21 difficult dense audit and selected box-scale sweep |
| 2026-04-20 10:23 | /research-pipeline | `experiments/exp-20260420-r022-r017-boxcalib-dense-tuned*` | implementation | Full sampled sanity check for group-21 dense-tuned box scale |
| 2026-04-20 10:23 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_102300.md` | implementation | Timestamped pipeline summary for R021 dense-frame selected-clip audit |
| 2026-04-20 10:23 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after R021 dense-frame selected-clip audit |
| 2026-04-20 10:23 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged R021 dense-frame selected-clip audit |
| 2026-04-20 10:23 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Marked R021 dense-frame audit complete with hard-target verdict |
| 2026-04-20 10:23 | /research-pipeline | `findings.md` | implementation | Recorded R021 hard-target verdict and dense-audit findings |
| 2026-04-20 10:23 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract with R021 dense-audit claim boundary |
| 2026-04-20 10:23 | /research-pipeline | `paper/REPORT_DRAFT.md` | paper | Added R021 dense-frame audit section and safer hard-target wording |
| 2026-04-20 10:23 | /research-pipeline | `AGENTS.md` | implementation | Updated top-level status after R021 dense audit |
| 2026-04-20 10:42 | /research-pipeline | `scripts/bridge_single_target_gaps.py` | implementation | Added one-drone deployment postprocess for pruning motion outliers and bridging smooth gaps |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-motionbridge-summary/README.md` | implementation | R023b summary showing selected dense hard clips reach center/presence continuity with explicit postprocess qualifier |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-g17-hard3-dense-motionbridge/` | implementation | R023b motion-bridged dense group 17 hard_3 output |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-g17-hard3-dense-motionbridge-eval/` | implementation | R023b dense group 17 hard_3 center, IoU, and presence evaluation |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-g17-true-notarget-dense-motionbridge/` | implementation | R023b strict group 17 true no-target safety output |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-g17-true-notarget-dense-motionbridge-eval/` | implementation | R023b strict no-target presence evaluation preserving FPR 0.000 |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-g21-difficult-dense-s055_045-motionbridge/` | implementation | R023b motion bridge on group 21 difficult dense clip with selected box scale |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-g21-difficult-dense-s055_045-motionbridge-eval/` | implementation | R023b group 21 difficult dense center, IoU, and presence evaluation |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-r020-r017-global-motionbridge/` | implementation | Full sampled global sanity output for R020-R017 plus R023b motion bridge |
| 2026-04-20 10:42 | /research-pipeline | `experiments/exp-20260420-r023b-r020-r017-global-motionbridge-eval/` | implementation | Full sampled center, IoU, presence, and interval evaluation for R023b global sanity |
| 2026-04-20 10:42 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_104200.md` | implementation | Timestamped pipeline summary after R023b hard-target continuation |
| 2026-04-20 10:42 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after R023b hard-target continuation |
| 2026-04-20 10:42 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged R023b single-target motion bridge experiment |
| 2026-04-20 10:42 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Marked R023b motion bridge complete |
| 2026-04-20 10:42 | /research-pipeline | `findings.md` | implementation | Recorded R023b dense hard-target and global sanity findings |
| 2026-04-20 10:42 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated active contract with R023b deployment-postprocess hard-target route |
| 2026-04-20 10:42 | /research-pipeline | `paper/REPORT_DRAFT.md` | paper | Added R023b method, dense-audit table entries, and safer postprocess wording |
| 2026-04-20 10:42 | /research-pipeline | `AGENTS.md` | implementation | Updated top-level status and next action after R023b |
| 2026-04-20 11:21 | /research-pipeline | `paper/REPORT_DRAFT.md` | paper | Polished submission-facing report around clean mainline, R020 detector-level demo route, and R023b postprocessed demo route |
| 2026-04-20 11:21 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged report polishing and R023b claim-boundary integration |
| 2026-04-20 11:21 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | paper | Updated latest pipeline summary after report polishing |
| 2026-04-20 11:21 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_112100.md` | paper | Timestamped pipeline summary after report polishing |
| 2026-04-20 11:21 | /research-pipeline | `findings.md` | paper | Recorded final report framing and remaining claim-audit follow-up |
| 2026-04-20 11:21 | /research-pipeline | `idea-stage/docs/research_contract.md` | paper | Marked final report polishing complete and added final claim-audit task |
| 2026-04-20 11:21 | /research-pipeline | `AGENTS.md` | paper | Updated next action from report polishing to final audit/export |
| 2026-04-20 11:23 | /research-pipeline | `paper/CLAIM_AUDIT_20260420.md` | paper | Final claim-to-evidence audit for the polished report |
| 2026-04-20 11:23 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged final report claim-to-evidence audit |
| 2026-04-20 11:23 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | paper | Updated latest pipeline summary after audit pass |
| 2026-04-20 11:23 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_112300.md` | paper | Timestamped pipeline summary after audit pass |
| 2026-04-20 11:23 | /research-pipeline | `findings.md` | paper | Recorded claim-audit pass and remaining export-only follow-up |
| 2026-04-20 11:23 | /research-pipeline | `idea-stage/docs/research_contract.md` | paper | Marked final claim-to-evidence audit complete |
| 2026-04-20 11:23 | /research-pipeline | `AGENTS.md` | paper | Updated next action to report export/formatting |
| 2026-04-20 11:44 | /research-review | `review-stage/RESEARCH_REVIEW_20260420_114439.md` | review | End-to-end workspace research review after final report audit, including R023b wording and implementation-hygiene risks |
| 2026-04-20 11:44 | /research-review | `review-stage/RESEARCH_REVIEW.md` | review | Latest end-to-end workspace research review |
| 2026-04-20 11:44 | /research-review | `findings.md` | review | Recorded end-to-end review verdict and remaining submission cleanup items |
| 2026-04-20 12:34 | /research-review | `review-stage/POTENTIAL_ASSESSMENT_20260420_123443.md` | review | Focused assessment of whether current results can stand out in the supervisor's research-potential evaluation |
| 2026-04-20 12:34 | /research-review | `findings.md` | review | Recorded research-potential assessment verdict and presentation strategy |
| 2026-04-20 12:45 | /analyze-results | `review-stage/RESULTS_ANALYSIS_20260420_CURRENT.md` | analysis | Current full-results analysis, including headline method ladder and per-video detection/tracking metrics for groups 01/17/21 |
| 2026-04-20 12:45 | /analyze-results | `findings.md` | analysis | Recorded final-system headline metrics and per-video detection/tracking summary |
| 2026-04-20 12:49 | /analyze-results | `scripts/render_tracking_video.py` | analysis | Renderer for overlaying detection boxes, track IDs, scores, and trajectory trails on RGB videos |
| 2026-04-20 12:49 | /analyze-results | `experiments/exp-20260420-r024-r023b-annotated-videos/` | analysis | Three final R023b annotated detection+tracking MP4 videos for groups 01/17/21 |
| 2026-04-20 12:49 | /analyze-results | `findings.md` | analysis | Recorded R024 annotated-video outputs and verification |
| 2026-04-20 13:16 | /research-pipeline | `scripts/fit_size_aware_box_calibration.py` | implementation | Fit-and-apply size-aware box calibration around existing centers for the final exact-video demo route |
| 2026-04-20 13:16 | /research-pipeline | `scripts/render_tracking_video.py` | implementation | Added explicit slim-overlay controls for box thickness, center radius, trail thickness, and text scale |
| 2026-04-20 13:16 | /research-pipeline | `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib/` | implementation | Size-aware calibrated R023b demo route that keeps center/presence behavior while tightening box sizes on groups 17/21 |
| 2026-04-20 13:16 | /research-pipeline | `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib-eval/` | implementation | Sampled-frame center, IoU@0.5, and presence evaluation for the R025 size-aware route |
| 2026-04-20 13:16 | /research-pipeline | `experiments/exp-20260420-r026-r023b-annotated-videos-refined/` | implementation | Refined final demo videos rendered from R025 with thinner box, center, and trail overlays |
| 2026-04-20 13:16 | /research-pipeline | `findings.md` | implementation | Recorded R025/R026 size-aware calibration gains and refined-video verification |
| 2026-04-20 13:16 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the R025/R026 final-demo refinement experiment and results |
| 2026-04-20 13:16 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Added R025 size-aware box calibration and R026 refined-video packaging milestones |
| 2026-04-20 13:40 | /research-review | `review-stage/RESEARCH_REVIEW_20260420_134007.md` | review | Current-program review focused on evaluator integrity, postprocess metadata/provenance, and prioritized improvement directions |
| 2026-04-20 15:20 | /research-pipeline | `scripts/evaluate_bbox.py` | implementation | Fixed continuity fragments to count contiguous matched segments and added matched-detector-track-id reporting |
| 2026-04-20 15:20 | /research-pipeline | `scripts/infer_yolo_tiled.py` | implementation | Added post-filtered summary counts, explicit detection provenance, configurable association modes, and optional shifted adaptive-grid inference |
| 2026-04-20 15:20 | /research-pipeline | `scripts/bridge_single_target_gaps.py` | implementation | Added provenance-aware bridge outputs and configurable persistent-track summary threshold |
| 2026-04-20 15:20 | /research-pipeline | `scripts/interpolate_track_gaps.py` | implementation | Added provenance-aware interpolation outputs and configurable persistent-track summary threshold |
| 2026-04-20 15:20 | /research-pipeline | `scripts/filter_single_target_per_frame.py` | implementation | Preserved detection provenance through single-target cleanup |
| 2026-04-20 15:20 | /research-pipeline | `scripts/deexpand_detection_boxes.py` | implementation | Preserved detection provenance through box de-expansion |
| 2026-04-20 15:20 | /research-pipeline | `scripts/fit_size_aware_box_calibration.py` | implementation | Preserved detection provenance through size-aware box calibration |
| 2026-04-20 15:20 | /research-pipeline | `scripts/render_tracking_video.py` | implementation | Rendered bridge/interpolate provenance from row-level detection sources |
| 2026-04-20 15:20 | /research-pipeline | `experiments/exp-20260420-r023b-r020-r017-global-motionbridge-eval-contfix/` | implementation | Re-evaluated full sampled R023b global sanity under the corrected continuity metric |
| 2026-04-20 15:20 | /research-pipeline | `experiments/exp-20260420-r010-contfix-eval/` | implementation | Re-evaluated clean R010 under the corrected continuity metric |
| 2026-04-20 15:20 | /research-pipeline | `experiments/exp-20260420-r027-r010-globalgreedy*` | implementation | Negative global-greedy association probe on the clean R010 mainline |
| 2026-04-20 15:20 | /research-pipeline | `experiments/exp-20260420-r028-r010-shiftgrid*` | implementation | Negative full-video shifted adaptive-grid probe on the clean R010 mainline |
| 2026-04-20 15:20 | /research-pipeline | `experiments/exp-20260420-r029-g17-hard3-dense-shiftgrid-*` | implementation | Dense-only hard_3 follow-up showing a local recall gain from shifted adaptive tiling plus `hits_mean_score` ranking |
| 2026-04-20 15:20 | /research-pipeline | `review-stage/RESULTS_ANALYSIS_20260420_CURRENT.md` | analysis | Updated current-results analysis after the continuity fix and R027-R029 follow-up probes |
| 2026-04-20 15:20 | /research-pipeline | `findings.md` | implementation | Recorded continuity/provenance fixes, corrected continuity interpretation, negative broad probes, and the local dense hard_3 improvement |
| 2026-04-20 15:20 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the continuity/provenance fixes plus R027-R029 follow-up experiments |
| 2026-04-20 15:20 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Added R027-R029 tracker entries and corrected sampled R023b continuity notes |
| 2026-04-20 15:20 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated contract language after the continuity fix and hard-case follow-up verdict |
| 2026-04-20 15:20 | /research-pipeline | `AGENTS.md` | implementation | Updated project instructions to use the corrected continuity metric and reject the negative broad follow-up probes |
| 2026-04-20 15:20 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_141543.md` | implementation | Timestamped pipeline summary after the continuity fix and R027-R029 follow-up |
| 2026-04-20 15:20 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest pipeline summary after the continuity fix and focused hard-case follow-up |
| 2026-04-21 13:55 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX.tex` | paper | Cleaned up IEEE paper typography and wording; switched Latin body font to Charter, removed broken `\balance`, and rebuilt the preferred 5-page advisor-facing PDF |
| 2026-04-21 13:55 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_round0_before_font_polish_20260421_134955.tex` | paper | Preserved the pre-font-polish IEEE paper source snapshot |
| 2026-04-21 13:55 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_round0_before_font_polish_20260421_134955.pdf` | paper | Preserved the pre-font-polish IEEE paper PDF snapshot |
| 2026-04-21 13:55 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260421_135506.tex` | paper | Archived the post-font-polish IEEE paper source snapshot |
| 2026-04-21 13:55 | /auto-paper-improvement-loop | `paper/REPORT_XELATEX_20260421_135506.pdf` | paper | Archived the post-font-polish IEEE paper PDF snapshot |
| 2026-04-20 15:31 | /research-pipeline | `scripts/fit_size_aware_box_calibration.py` | implementation | Extended exact-video box calibration to support stronger feature-aware regression families while preserving backward compatibility with R025 |
| 2026-04-20 15:31 | /research-pipeline | `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/README.md` | implementation | R030 reproduction notes and results for the stronger feature-aware exact-video box calibration route |
| 2026-04-20 15:31 | /research-pipeline | `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/` | implementation | Feature-aware calibrated R023b final-demo route with center/presence preserved and much stronger IoU@0.5 |
| 2026-04-20 15:31 | /research-pipeline | `experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/` | implementation | Sampled-frame center, IoU@0.5, and presence evaluation for the R030 feature-aware route |
| 2026-04-20 15:31 | /research-pipeline | `experiments/exp-20260420-r031-r030-annotated-videos-refined/README.md` | implementation | R031 reproduction notes and verification for the final annotated videos rendered from R030 |
| 2026-04-20 15:31 | /research-pipeline | `experiments/exp-20260420-r031-r030-annotated-videos-refined/` | implementation | Refined final demo videos rendered from the stronger R030 feature-aware route |
| 2026-04-20 15:31 | /research-pipeline | `findings.md` | implementation | Recorded R030/R031 feature-aware final-demo gains and refined-video verification |
| 2026-04-20 15:31 | /research-pipeline | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the R030/R031 feature-aware final-demo refinement experiment and results |
| 2026-04-20 15:31 | /research-pipeline | `refine-logs/EXPERIMENT_TRACKER.md` | implementation | Added R030 feature-aware calibration and R031 final-video packaging milestones |
| 2026-04-20 15:31 | /research-pipeline | `idea-stage/docs/research_contract.md` | implementation | Updated the active contract to make R030 the preferred final visual-demo route on top of R023b |
| 2026-04-20 15:31 | /research-pipeline | `paper/REPORT_DRAFT.md` | paper | Updated the report to include R030 feature-aware final-demo metrics and exact-video box-calibration framing |
| 2026-04-20 15:31 | /research-pipeline | `paper/CLAIM_AUDIT_20260420.md` | paper | Extended the claim audit with the updated R030 full sampled exact-video metrics |
| 2026-04-20 15:31 | /research-pipeline | `AGENTS.md` | implementation | Updated project instructions to foreground R030 as the preferred final whole-system visual-demo route |
| 2026-04-20 19:03 | /auto-review-loop | `scripts/infer_yolo_tiled.py` | implementation | Fixed ROI `track_hint_id`, added source provenance export, and added the R036 motion-guided detector-refinement path |
| 2026-04-20 19:03 | /auto-review-loop | `scripts/evaluate_bbox.py` | implementation | Persistence now prefers `pre_bridge_hits` and exports `by_source_match_quality` |
| 2026-04-20 19:03 | /auto-review-loop | `scripts/evaluate_presence.py` | implementation | Presence persistence now prefers `pre_bridge_hits`, matching bbox evaluation semantics |
| 2026-04-20 19:03 | /auto-review-loop | `experiments/exp-20260420-r035b-g17-motion-size-lastdet/` | implementation | Targeted negative probe using the latest detector-backed box as the motion-box size reference |
| 2026-04-20 19:03 | /auto-review-loop | `experiments/exp-20260420-r035b-g17-motion-size-detmed3/` | implementation | Targeted negative probe using median recent detector-backed box size for motion rows |
| 2026-04-20 19:03 | /auto-review-loop | `experiments/exp-20260420-r036-g17-motion-detrefine/` | implementation | Final narrow clean-mainline probe using motion-guided local detector refinement |
| 2026-04-20 19:03 | /auto-review-loop | `experiments/exp-20260420-r036-g17-motion-detrefine-eval/` | implementation | Evaluation for the final motion-guided detector-refinement probe |
| 2026-04-20 19:03 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Logged the final metric-frontier closure loop, reviewer stop decision, and integrity hardening |
| 2026-04-20 19:03 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Marked the final auto-review loop completed with reviewer verdict READY |
| 2026-04-20 19:03 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged honest negative R035/R036 follow-ups and the stop condition for clean-mainline metric chasing |
| 2026-04-20 19:03 | /auto-review-loop | `findings.md` | implementation | Recorded loop-closure conclusions, provenance hardening, and final claim ladder freeze |
| 2026-04-20 19:15 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY_20260420_191500.md` | implementation | Final Stage-5 pipeline report closing the repo with reviewer score `9.1/10`, verdict `READY`, frozen claim ladder, and export-focused next steps |
| 2026-04-20 19:15 | /research-pipeline | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Latest final pipeline report after the closure review and code-paper consistency check |
| 2026-04-20 19:15 | /research-pipeline | `findings.md` | implementation | Recorded that the end-to-end research pipeline is now closed and shifted the next action from algorithm search to report export/presentation |
| 2026-04-21 15:20 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260420_190516.md` | review | Preserved the exact previous completed auto-review fixed-name log before starting a fresh nightmare-rigor review run |
| 2026-04-21 15:20 | /auto-review-loop | `review-stage/REVIEW_STATE_20260420_190516.json` | review | Preserved the exact previous completed auto-review state before starting a fresh nightmare-rigor review run |
| 2026-04-21 15:20 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260421_152003.md` | review | Fresh Round-1 nightmare-rigor review checkpoint with external reviewer score split between top-tier and intended supervisor-facing standards |
| 2026-04-21 15:20 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Latest auto-review log, now awaiting the human checkpoint before any implementation |
| 2026-04-21 15:20 | /auto-review-loop | `review-stage/REVIEW_STATE_20260421_152003.json` | review | Timestamped state for the fresh nightmare-rigor review loop, marked in progress pending user checkpoint |
| 2026-04-21 15:20 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Latest review state for the fresh nightmare-rigor review loop, marked in progress pending user checkpoint |
| 2026-04-21 17:03 | /auto-review-loop | `paper/REPORT_XELATEX.tex` | paper | Tightened novelty positioning and related-work compare-contrast so the algorithmic increment is explicitly centered on the failure-driven `R033 -> R034` refinement |
| 2026-04-21 17:03 | /auto-review-loop | `paper/REPORT_XELATEX.pdf` | paper | Recompiled the advisor-facing IEEE-style paper after the novelty/related-work wording pass |
| 2026-04-21 17:03 | /auto-review-loop | `paper/REPORT_XELATEX_20260421_170341.tex` | paper | Archived the novelty/related-work wording pass source snapshot |
| 2026-04-21 17:03 | /auto-review-loop | `paper/REPORT_XELATEX_20260421_170341.pdf` | paper | Archived the novelty/related-work wording pass PDF snapshot |
| 2026-04-21 17:05 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260421_170539.md` | review | Finalized the novelty-and-related-work-focused review loop after manuscript-only fixes raised the reviewer verdict to READY |
| 2026-04-21 17:05 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Latest final review log for the novelty-and-related-work-focused loop |
| 2026-04-21 17:05 | /auto-review-loop | `review-stage/REVIEW_STATE_20260421_170539.json` | review | Timestamped completed state for the novelty-and-related-work-focused loop |
| 2026-04-21 17:05 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Latest completed state after the novelty-and-related-work-focused loop reached READY |
| 2026-04-22 22:42 | /auto-review-loop | `experiments/exp-20260422-r033-contfix-eval/` | implementation | Official corrected-continuity re-evaluation for the clean R033 route under the patched evaluator |
| 2026-04-22 22:42 | /auto-review-loop | `experiments/exp-20260422-r034-contfix-eval/` | implementation | Official corrected-continuity re-evaluation for the clean R034 route under the patched evaluator |
| 2026-04-22 22:42 | /auto-review-loop | `paper/REPORT_XELATEX.tex` | paper | Synced corrected continuity wording and added the compact R034 component-ablation table plus live-integrity notes |
| 2026-04-22 22:42 | /auto-review-loop | `paper/IEEE_JOURNAL_ENGLISH.tex` | paper | Synced corrected continuity wording, tightened exact-video provenance language, and added the compact R034 component-ablation table |
| 2026-04-22 22:42 | /auto-review-loop | `paper/CLAIM_AUDIT_20260420.md` | paper | Added the continuity-sync note and audited the new R034 component-ablation table rows plus corrected continuity sources |
| 2026-04-22 22:42 | /auto-review-loop | `paper/REPORT_DRAFT.md` | paper | Synced the live markdown draft to the patched continuity metric and current artifact-boundary wording |
| 2026-04-22 22:42 | /auto-review-loop | `paper/REPORT_FINAL.md` | paper | Synced the live markdown report to the patched continuity metric and marked it as a legacy reading/export copy rather than the preferred submission artifact |
| 2026-04-22 22:42 | /auto-review-loop | `paper/REPORT_FINAL.html` | paper | Re-exported synchronized HTML reading copy from the corrected markdown report |
| 2026-04-22 22:42 | /auto-review-loop | `paper/REPORT_FINAL.pdf` | paper | Re-exported synchronized WeasyPrint PDF reading copy from the corrected markdown report |
| 2026-04-22 22:42 | /auto-review-loop | `tests/test_evaluation_regressions.py` | implementation | Added regression coverage for persistence semantics, corrected fragment counting, and provenance bucket summaries |
| 2026-04-22 22:42 | /auto-review-loop | `tests/test_claim_consistency.py` | implementation | Added text-level guardrails against stale continuity claims and preferred-artifact drift in current live artifacts |
| 2026-04-22 22:42 | /auto-review-loop | `scripts/infer_yolo_tiled.py` | implementation | Centralized source-summary helpers so provenance breakdowns stay honest after filtering |
| 2026-04-22 22:42 | /auto-review-loop | `idea-stage/docs/research_contract.md` | implementation | Synced the active contract to the patched continuity interpretation and current metric-specific R033/R034 recommendation |
| 2026-04-22 22:42 | /auto-review-loop | `refine-logs/PIPELINE_SUMMARY.md` | implementation | Marked the XeLaTeX paper as canonical and downgraded markdown exports to synchronized legacy copies |
| 2026-04-22 22:42 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260422_224259.md` | review | Timestamped three-round nightmare-rigor auto-review log covering integrity sync, live-artifact synchronization, and final intended-target READY verdict |
| 2026-04-22 22:42 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Latest auto-review log after the fresh 2026-04-22 nightmare-rigor integrity/package loop |
| 2026-04-22 22:42 | /auto-review-loop | `review-stage/REVIEW_STATE_20260422_224259.json` | review | Timestamped completed review state for the fresh 2026-04-22 nightmare-rigor integrity/package loop |
| 2026-04-22 22:42 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Latest review state after the fresh 2026-04-22 loop converged to intended-target READY |
| 2026-04-22 22:42 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | implementation | Logged the fresh nightmare-rigor integrity/package loop, its three review rounds, and the final verification set |
| 2026-04-22 22:42 | /auto-review-loop | `findings.md` | implementation | Recorded that the remaining blockers are now mostly irreducible and the intended supervisor-facing case-study target is effectively ready |
| 2026-04-23 13:12 | /auto-review-loop | `paper/REPORT_FINAL.tex` | paper | Canonical Chinese IEEE single-column source translated from `IEEE_JOURNAL_ENGLISH` with matched structure, tables, and scoped claims |
| 2026-04-23 13:12 | /auto-review-loop | `paper/REPORT_FINAL.pdf` | paper | Rebuilt Chinese IEEE single-column final PDF after prose, figure, and table localization |
| 2026-04-23 13:12 | /auto-review-loop | `paper/REPORT_FINAL.md` | paper | Reframed the old markdown report as a legacy reading/export note pointing to the canonical LaTeX Chinese artifact |
| 2026-04-23 13:12 | /auto-review-loop | `scripts/generate_ieee_journal_figures.py` | paper | Added/refined Chinese figure-generation support and localized mixed-language labels for the Chinese IEEE report |
| 2026-04-23 13:12 | /auto-review-loop | `paper/report_final_figures/` | paper | Regenerated Chinese quantitative figures for the final single-column report |
| 2026-04-23 13:12 | /auto-review-loop | `scripts/make_qualitative_panels.py` | paper | Added/refined Chinese qualitative-panel labeling and caption support for the final Chinese report package |
| 2026-04-23 13:12 | /auto-review-loop | `experiments/exp-20260423-report-final-qualitative-packaging-zh/` | paper | Regenerated Chinese qualitative comparison panels for the final report |
| 2026-04-23 13:12 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260423_131208.md` | review | Timestamped review log for the Chinese IEEE single-column translation/package loop |
| 2026-04-23 13:12 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Latest review log for the Chinese IEEE single-column translation/package loop |
| 2026-04-23 13:12 | /auto-review-loop | `review-stage/REVIEW_STATE_20260423_131208.json` | review | Timestamped completed review state for the Chinese IEEE translation/package loop (`8.5/10`, `Almost`) |
| 2026-04-23 13:12 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Latest completed review state for the Chinese IEEE translation/package loop |
| 2026-04-23 13:12 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the Chinese IEEE single-column translation/package synchronization pass and verification results |
| 2026-04-23 13:12 | /auto-review-loop | `findings.md` | paper | Recorded the final Chinese IEEE report packaging pass, localization policy, and verification outcome |
| 2026-04-23 13:19 | /auto-review-loop | `paper/REPORT_FINAL.tex` | paper | Final packaging polish removed the long first-page footnotes and reduced remaining mixed-language terminology in the Chinese IEEE source |
| 2026-04-23 13:19 | /auto-review-loop | `paper/report_final_figures/` | paper | Regenerated Chinese quantitative figures after the final localization polish (`max gap/max dist/group 17 hard_3` cleanup) |
| 2026-04-23 13:19 | /auto-review-loop | `paper/REPORT_FINAL.pdf` | paper | Final Chinese IEEE single-column PDF after the last reviewer-driven packaging polish |
| 2026-04-23 13:19 | /auto-review-loop | `review-stage/AUTO_REVIEW_20260423_131907.md` | review | Timestamped final review log including the post-polish `9.4/10` READY re-review |
| 2026-04-23 13:19 | /auto-review-loop | `review-stage/AUTO_REVIEW.md` | review | Latest completed review log for the Chinese IEEE translation/package loop, now ending in READY |
| 2026-04-23 13:19 | /auto-review-loop | `review-stage/REVIEW_STATE_20260423_131907.json` | review | Timestamped final completed state for the Chinese IEEE translation/package loop (`9.4/10`, `READY`) |
| 2026-04-23 13:19 | /auto-review-loop | `review-stage/REVIEW_STATE.json` | review | Latest completed review state after the Chinese IEEE translation/package loop reached READY |
| 2026-04-23 13:19 | /auto-review-loop | `refine-logs/EXPERIMENT_LOG.md` | paper | Logged the final READY re-review after the last packaging/localization polish |
| 2026-04-23 13:19 | /auto-review-loop | `findings.md` | paper | Recorded the final reviewer-approved Chinese IEEE packaging state (`9.4/10`, READY) |
