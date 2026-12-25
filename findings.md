# Findings

> Cross-stage discovery log. Records research insights and engineering lessons that should survive context compaction and new sessions.

---

# Research Findings

## 2026-12-25 Temporal replay of R034

Of 140 center matches, 14 fail the IoU criterion. Eleven of those are from video 17. The paired examples in [results.md](results.md) show how two center errors within 0.004 pixels of each other can fall on opposite sides of the IoU threshold.

## 2026-04-23 Focused Clean-Versus-Postprocess Nightmare Review

- Ran a focused `/auto-review-loop` on the exact question "is the pure detector-tracker strong enough on its own, and how should it be separated from the polished postprocessed video?"
- Nightmare reviewer result for this narrower question:
  - score `7.0/10`
  - verdict `ALMOST`
- The key conclusion is not that the clean route is weak. It is that the clean route and the polished demo route support different claims:
  - `R033/R034` are the clean, temporally causal detector-tracker evidence;
  - `R020-R017` is the exact-video calibrated detector-level route;
  - `R023b + R030` is the exact-video, post-hoc non-causal single-target refinement route.
- The safest reviewer-facing answer is:
  - yes, the pure route is good enough to be the research result;
  - no, it is not good enough to silently stand in for the polished demo.
- The reviewer's sharpest objection was that showing the polished postprocessed video first would look like laundering a reconstructed trajectory as detector-native performance.
- Practical wording lesson:
  - avoid the sloppy equation "no postprocess = online / with postprocess = offline";
  - instead say `R034` is the clean temporally causal route, `R020-R017` is the exact-video calibrated detector-level route, and `R023b + R030` is the post-hoc non-causal refinement route.
- Added auditable clean-video artifacts for presentation:
  - full `R034` clean overlay videos on groups `01/17/21`;
  - focused `group 17` `R033` clean overlay video for strict-IoU comparison;
  - all rendered MP4 files open and decode correctly.

## 2026-04-23 Focused Experiment-Section Nightmare Review Hardening

- Ran a focused `/auto-review-loop` on the experiment package only, under nightmare-rigor review, instead of another full-manuscript packaging pass.
- External assessment progression for the focused experiment package:
  - primary reviewer before hardening: `8.0/10`, verdict `ALMOST`
  - independent shadow reviewer before hardening: `7.5/10`, verdict `ALMOST`
  - primary reviewer after hardening: `9.1/10`, verdict `READY`
- No hard claim-evidence mismatch was found in the live headline metrics, but three repo-local reviewer-perception risks were real:
  - no-target / `FPR=0.000` wording was too broad unless it was explicitly restricted to the audited `group 17` no-target prefix;
  - clean versus exact-video branches were separated in prose, but the performance ladder still benefited from a stronger in-figure “not directly comparable” boundary;
  - the negative larger-backbone control (`R011`) existed in logs but had not been surfaced into the live paper artifacts.
- Applied hardening fixes:
  - updated `paper/IEEE_JOURNAL_ENGLISH.tex`, `paper/REPORT_XELATEX.tex`, and `paper/REPORT_FINAL.tex` so all no-target claims are explicitly limited to the audited `group 17` negative scope;
  - strengthened figure and caption separation between clean and exact-video evidence regimes;
  - added the `R011` larger-backbone negative result to the live paper narrative;
  - expanded `paper/CLAIM_AUDIT_20260420.md` to include `REPORT_FINAL.tex` as a canonical artifact and to audit additional live-paper experiment numbers (`B2`, `B3`, adaptive detector, `R011`);
  - renamed the `R023b/R030` full-sampled claim-audit rows so their `FPR=0.000` wording explicitly inherits the audited `group 17` no-target-prefix scope;
  - added a regression test that blocks reintroduction of over-broad no-target wording.
- Verification after the hardening pass:
  - `python -m unittest discover -s tests -v` -> `9` tests OK;
  - `.venv/bin/python scripts/generate_ieee_journal_figures.py` -> success;
  - `.venv/bin/python scripts/generate_ieee_journal_figures.py --language zh --output-dir paper/report_final_figures` -> success;
  - `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` -> success;
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` -> success;
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_FINAL.tex` -> success.
- Residual blockers are now mostly experiment-side rather than wording-side:
  - multi-split / split-spread robustness is still unmeasured;
  - the `YOLO v1 -> adaptive -> R009` chain is still a converged systems path rather than a fully factorized causal control study;
  - `R034` component ablations remain a targeted `group 17` mechanism probe rather than a full clean-split ablation across all metrics.
- Final takeaway after re-review: the remaining risk is now scope risk rather than claim-integrity risk; the focused experiment package is `READY` as a bounded case study, but broader generalization claims would still require new experiments.

## 2026-04-23 IEEE English PDFTeX Freeze Hardening Pass

- Ran another nightmare-level `/auto-review-loop` recheck focused on the final English artifact, the code-paper contract, and repo-freeze integrity.
- Important supersession note: the earlier 2026-04-23 English-paper entry below now represents a historical intermediate state only. The current preferred English manuscript is no longer the XeLaTeX + CJK mixed-font version with Chinese glosses; it has been replaced by a PDFTeX, English-only `IEEE_JOURNAL_ENGLISH` artifact.
- Reworked `paper/IEEE_JOURNAL_ENGLISH.tex` into a more standard IEEE-style English manuscript:
  - removed Chinese glosses from the English paper;
  - dropped the XeLaTeX / `fontspec` / `xeCJK` stack for the English artifact;
  - switched to a PDFTeX `mathptmx` Times-like setup;
  - kept the advisor-facing Chinese/XeLaTeX manuscript separate in `paper/REPORT_XELATEX.tex`.
- Closed a real code-paper integrity gap in `scripts/infer_yolo_tiled.py`:
  - detections carrying `track_hint_id` can now attach only to the hinted track during association;
  - this now matches the paper claim that local recoveries extend the same existing track rather than only being blocked from opening a new one.
- Hardened `scripts/evaluate_bbox_intervals.py` so `group 17 hard_1/2/3` are derived from label identity (`group=17`, `subset=difficult`, `target_present=1`) instead of exact float boundaries.
- Strengthened regression coverage:
  - added a direct `hard_1/2/3` subdivision test;
  - added a reversed-track-order test proving that hinted local re-detections still attach to the correct track under both greedy association modes.
- Hardened figure provenance and typography:
  - `scripts/generate_ieee_journal_figures.py` now loads the performance-ladder metrics from experiment JSONs instead of hard-coded values;
  - the English-paper figures now use a consistent sans-serif style distinct from, but visually cleaner than, the manuscript text.
- Updated `paper/CLAIM_AUDIT_20260420.md` so the canonical audited artifacts are now the live LaTeX papers (`IEEE_JOURNAL_ENGLISH` and `REPORT_XELATEX`), while `REPORT_DRAFT.md` and `REPORT_FINAL.md` are labeled synchronized legacy exports.
- Verification after the hardening pass:
  - `python -m unittest discover -s tests -v` -> `8` tests OK;
  - `.venv/bin/python scripts/generate_ieee_journal_figures.py` -> success;
  - `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` -> success;
  - `pdffonts paper/IEEE_JOURNAL_ENGLISH.pdf` shows embedded Nimbus/Courier/math fonts with no Type 3 fonts and no CJK font stack in the English artifact.
- External re-review after the fixes:
  - broader standard: `4.0 -> 4.8`, still `NOT READY`;
  - intended supervisor-facing case-study target: `8.6 -> 9.2`, now `READY`.
- Practical takeaway: the remaining debt is mostly documentation/freeze hygiene rather than scientific or engineering substance.

## 2026-04-23 Focused IEEE Course-Paper Readability Pass

- Ran a focused paper-only `/auto-review-loop` on `paper/IEEE_JOURNAL_ENGLISH.tex` for the final supervisor-facing English artifact.
- Repositioned the manuscript around three explicit ideas:
  - resolution-adaptive RGB dual branch;
  - history-gated motion re-detection;
  - layered evaluation plus failure analysis.
- Rewrote the abstract and contribution framing so the clean story leads, the `hard_3` gain is explicit, and the exact-video engineering branch no longer dominates the opening.
- Added Chinese glosses for key route codes and shorthand directly in the English manuscript:
  - `R033` = `历史引导局部重检`
  - `R034` = `历史门控运动重检`
  - `hard_3` = `最难低分辨率片段`
- Upgraded the figure package for readability:
  - regenerated `paper/figures/method_overview.*` as a clearer end-to-end process figure;
  - added `paper/figures/hard3_gain.*` as a dedicated clean-route `group 17 hard_3` comparison chart.
- Strengthened the negative-evidence and lesson-learning parts of the paper:
  - reframed the ablation table around IR late validation, MOG2, hysteresis, and other rejected follow-ups;
  - added a dedicated `Failure-case analysis` subsection with a compact failure table and the preserved `group 01` miss panel;
  - added a practical deployment note and made the IR-negative conclusion more explicit.
- Switched the final English artifact to XeLaTeX while keeping `IEEEtran` single-column layout so the route-code glosses render cleanly.
- Verification after the pass:
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` succeeded;
  - `pdfinfo paper/IEEE_JOURNAL_ENGLISH.pdf` reports a valid 12-page letter PDF;
  - `pdffonts paper/IEEE_JOURNAL_ENGLISH.pdf` shows embedded Charter / Noto CJK fonts and no missing font embedding;
  - focused external re-review result: `9.3/10`, `READY` for the intended supervisor-facing course-paper target.

## 2026-04-22 IEEE Journal Formatting Hardening Pass

- Performed a format-only cleanup pass on `paper/IEEE_JOURNAL_ENGLISH.tex` as the preferred final English submission artifact, without changing any reported metrics or claim boundaries.
- Tightened the front matter toward a more submission-like IEEE appearance:
  - removed the manual title line break;
  - replaced the bare one-line author block with a formal manuscript-note footnote structure instead of leaving the first page looking like an internal draft.
- Eliminated the previous Type 3 font risk from the three quantitative/method figures:
  - updated `scripts/generate_ieee_journal_figures.py` to export vector figures with TrueType-friendly font settings;
  - regenerated `paper/figures/method_overview.*`, `paper/figures/performance_ladder.*`, and `paper/figures/route_tradeoffs.*`;
  - switched the manuscript to embed the regenerated PNG versions so the compiled paper no longer carries Type 3 figure fonts.
- Minor layout cleanup:
  - reduced the clean-frontier table to `\scriptsize` to soften the densest table block.
- Verification after the pass:
  - `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` succeeded;
  - `pdffonts paper/IEEE_JOURNAL_ENGLISH.pdf` shows the figure fonts as `CID TrueType` instead of `Type 3`;
  - remaining warnings are now limited to one float-only text-page warning and one benign underfull alignment warning in the widest clean-frontier table.

## 2026-04-22 Nightmare Auto-Review Integrity Sync Loop

- Ran a fresh `/auto-review-loop` under nightmare-rigor review with `HUMAN_CHECKPOINT=false`, then kept iterating until the reviewer stopped finding substantive repo-local integrity flaws.
- External review progression over the three rounds:
  - Round 1: overall `5.2/10`, `NOT READY`; intended submission `8.4/10`, `ALMOST`
  - Round 2: overall `6.8/10`, `NOT READY`; intended submission `8.9/10`, `ALMOST`
  - Round 3: overall `7.4/10`, `NOT READY`; intended submission `9.2/10`, `READY`
- The key substantive problem was not missing experiments. It was evidence synchronization:
  - patched continuity numbers had to be propagated consistently across LaTeX papers, markdown reports, claim audit, contract, review artifacts, and summary docs;
  - the exact-video `R023b + R030` route needed stronger early provenance wording;
  - current preferred artifacts had to be distinguished from legacy markdown/export copies.
- Applied fixes:
  - synchronized corrected continuity claims in `paper/IEEE_JOURNAL_ENGLISH.tex`, `paper/REPORT_XELATEX.tex`, `paper/REPORT_DRAFT.md`, `paper/REPORT_FINAL.md`, `paper/CLAIM_AUDIT_20260420.md`, `idea-stage/docs/research_contract.md`, and `refine-logs/PIPELINE_SUMMARY.md`;
  - created official corrected-continuity eval dirs `experiments/exp-20260422-r033-contfix-eval/` and `experiments/exp-20260422-r034-contfix-eval/`;
  - surfaced a compact R034 component-ablation table in both manuscripts and audited those rows in `paper/CLAIM_AUDIT_20260420.md`;
  - added `tests/test_evaluation_regressions.py` and `tests/test_claim_consistency.py` as integrity guardrails;
  - refactored `scripts/infer_yolo_tiled.py` source-summary helpers so provenance accounting stays aligned after filtering;
  - regenerated `paper/REPORT_FINAL.html` and `paper/REPORT_FINAL.pdf` from the synced markdown source.
- Verification passed:
  - `python -m unittest discover -s tests -v` -> `6` tests OK
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` -> success
  - `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` -> success
  - `.venv/bin/python scripts/export_report_pdf.py --input paper/REPORT_FINAL.md --html paper/REPORT_FINAL.html --pdf paper/REPORT_FINAL.pdf` -> `14` pages, `1415687` bytes
- Final reviewer conclusion:
  - broader/top-tier claim standard remains blocked by irreducible scope, private-data reproducibility limits, and modest novelty;
  - the intended supervisor-facing undergraduate case-study target is now effectively ready, and any further local work is optional polish only.

## 2026-04-21 English IEEE Journal Manuscript Completion Pass

- Resumed the interrupted English paper run on `paper/IEEE_JOURNAL_ENGLISH.tex` and completed a full two-round `auto-paper-improvement-loop` with an external GPT-5.4 reviewer.
- External review progression improved from `6/10` to `7/10` for the paper's stated case-study scope.
- Major manuscript upgrades:
  - rewrote the abstract, introduction, discussion, and conclusion so the clean temporal-split contribution leads the paper and the exact-video study is clearly secondary;
  - replaced much of the internal route-log tone with more neutral paper-language while still keeping repository IDs available as shorthand;
  - added a key-terms / shorthand table and a full implementation-details / availability table;
  - split the results into clean progression, clean frontier, targeted clean ablations, and application-oriented exact-video study;
  - added explicit archival-paper method details for score-aware association, NMS, local motion search, and the formal data/code-availability statement.
- Final preferred English artifact after this pass:
  - source: `paper/IEEE_JOURNAL_ENGLISH.tex`
  - PDF: `paper/IEEE_JOURNAL_ENGLISH.pdf`
  - archived snapshots:
    - `paper/IEEE_JOURNAL_ENGLISH_resume_round0_20260421_143942.tex`
    - `paper/IEEE_JOURNAL_ENGLISH_resume_round0_20260421_143942.pdf`
    - `paper/IEEE_JOURNAL_ENGLISH_round1_20260421_1453.tex`
    - `paper/IEEE_JOURNAL_ENGLISH_round1_20260421_1453.pdf`
    - `paper/IEEE_JOURNAL_ENGLISH_round2_20260421_1459.tex`
    - `paper/IEEE_JOURNAL_ENGLISH_round2_20260421_1459.pdf`
- Verification passed:
  - `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` succeeded;
  - `pdfinfo`: valid PDF, `9` letter pages, unencrypted, `3962038` bytes;
  - `pdffonts`: embedded Times/Courier-style body fonts and math fonts present;
  - `pdfimages -list`: all `5` qualitative panels remain embedded;
  - remaining warnings are minor only: max overfull `hbox` `6.21 pt` and float-placement notes, with no undefined references or fatal compile issues.
- Practical takeaway: the English manuscript now reads much more like a scoped IEEE journal case study than an internal project report, while still honestly keeping the clean / exact-video / postprocessed evidence boundary intact.

## 2026-04-19 Initial Data Interpretation

- The three video groups contain paired RGB/IR streams.
- Manual notes indicate RGB is generally easier to inspect than IR.
- Group 17 has a useful no-target interval before about 44s, which should be used to evaluate false positives.
- Group 21 has a difficult interval around 40s-1m15s, useful for failure analysis.
- Current research route: establish RGB-only baseline first, then test IR as auxiliary evidence.

# Engineering Findings

## 2026-04-23 Conservative Workspace Governance Pass

- Ran a focused `/auto-review-loop` on repo hygiene itself before pushing the current workspace.
- The first reviewer pass scored the cleanup state at only `4/10` because the active manuscript pair, figure assets, archived review/state files, and tests still existed mostly as local files rather than committed source-of-truth artifacts.
- The correct governance decision was:
  - keep `paper/IEEE_JOURNAL_ENGLISH.*` and `paper/REPORT_XELATEX.*` as the only live paper pair under `paper/`;
  - keep timestamped ARIS review/state and pipeline-summary archives;
  - keep helper scripts and tests already referenced by `MANIFEST.md`;
  - do **not** restore `paper/CLAIM_AUDIT_20260420.md`;
  - instead remove/repoint live references away from that retired path.
- Key cleanup fixes:
  - replaced the deleted `paper/CLAIM_AUDIT_20260420.md` reference in `paper/REPORT_XELATEX.tex` with `MANIFEST.md`;
  - synced `refine-logs/PIPELINE_SUMMARY.md` so it now advertises only the active manuscript pair and labels old report/export lineage as legacy;
  - backfilled missing `MANIFEST.md` rows for `review-stage/AUTO_REVIEW_20260423_193939.md` and `review-stage/REVIEW_STATE_20260423_193939.json`;
  - updated `.gitignore` to ignore LaTeX aux files while explicitly unignoring manuscript-critical PNG assets;
  - added regression checks ensuring active manuscripts reference existing graphics and do not point at retired paper artifacts.
- Verification after the governance pass:
  - `python -m unittest discover -s tests -v` -> `13` tests OK;
  - `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` -> success;
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` -> success;
  - after re-staging the newly rebuilt PDFs, `git diff --name-only` was empty.
- Final reviewer closeout after the fixes was effectively `READY for commit/push`, with the main lesson being that manifest-tracked paper assets must be versioned together with precise ignore exceptions for required figures.

## 2026-04-21 IEEE Font-and-Style Cleanup Pass

- Re-polished `paper/REPORT_XELATEX.tex` using official IEEE Author Center structure guidance and the `IEEEtran` starter-template conventions as formatting references.
- Replaced the previous Latin body font with `Bitstream Charter` while keeping `Noto Serif CJK SC` / `Noto Sans CJK SC` for Chinese text, which visibly reduced the mixed-font feel on the title block and main body.
- Removed the incorrect late-page `\balance` call; the rebuilt `REPORT_XELATEX.pdf` now returns to a stable `5`-page letter layout without the earlier balance warning.
- Tightened the abstract, introduction, related-work positioning, and conclusion into a more conference-paper-like register, while preserving all audited route names, numbers, and claim boundaries.
- Current preferred paper artifact after this pass:
  - source: `paper/REPORT_XELATEX.tex`
  - PDF: `paper/REPORT_XELATEX.pdf`
  - archived snapshot: `paper/REPORT_XELATEX_20260421_135506.tex` and `paper/REPORT_XELATEX_20260421_135506.pdf`

## 2026-04-21 Chinese-Only Manuscript Pass

- Ran another local `/auto-paper-improvement-loop` pass on `paper/REPORT_XELATEX.tex` with a stricter language constraint: write the manuscript in Chinese throughout, except for necessary proper nouns, model names, metric abbreviations, route identifiers, and bibliography titles.
- Reworked the manuscript language globally:
  - converted section titles, abstract label, keyword label, table captions, figure captions, and table headers into Chinese;
  - translated the remaining report text from mixed Chinese-English into mostly Chinese academic phrasing;
  - kept only necessary technical names such as `RGB`, `IR`, `YOLO`, `ByteTrack`, `IoU`, `F1`, `CVAT`, and route names like `R034`.
- Added Chinese-facing IEEE labels in LaTeX:
  - `摘要`
  - `关键词`
  - `表`
  - `图`
  - `参考文献`
- Preserved round-0 and final archives:
  - `paper/REPORT_XELATEX_round0_before_chinese_unify_20260421_133258.tex`
  - `paper/REPORT_XELATEX_round0_before_chinese_unify_20260421_133258.pdf`
  - `paper/REPORT_XELATEX_20260421_133920.tex`
  - `paper/REPORT_XELATEX_20260421_133920.pdf`
- Verification passed:
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` succeeded;
  - `pdfinfo`: valid PDF, `5` letter pages, unencrypted, `1068277` bytes;
  - `pdftotext`: shows `摘要`, `关键词`, Chinese section titles, Chinese table captions, and Chinese figure captions in the generated PDF.
- Remaining compile issues are minor font-fallback warnings only; the paper now reads as a genuinely Chinese advisor-facing IEEE-style short manuscript rather than a Chinese-English mixed draft.

## 2026-04-21 IEEE Manuscript Fine-Polish Pass

- Performed a second local `/auto-paper-improvement-loop` polish pass on `paper/REPORT_XELATEX.tex` after the first IEEE-style conversion, focusing on advisor-facing readability rather than new content.
- Shortened the title so it emphasizes the clean methodological contribution, while leaving deployment / demo scope inside the abstract and route-boundary table instead of overloading the paper title.
- Rewrote the abstract, introduction, discussion, and conclusion in a more formal academic register:
  - reduced report-like and AI-like phrasing;
  - tightened the clean / deployment / demo boundary wording;
  - preserved every audited headline metric and claim ladder.
- Improved typography and page rhythm:
  - switched the monospaced route/path font to `Noto Sans Mono CJK SC`;
  - shortened the longest limitations label to remove the previous underfull hbox hotspot;
  - changed the preserved failure-case panel to a single-column figure so the late-paper layout reads more naturally.
- Preserved round-0 and final archives:
  - `paper/REPORT_XELATEX_round0_before_auto_polish_20260421_124931.tex`
  - `paper/REPORT_XELATEX_round0_before_auto_polish_20260421_124931.pdf`
  - `paper/REPORT_XELATEX_20260421_125315.tex`
  - `paper/REPORT_XELATEX_20260421_125315.pdf`
- Verification passed:
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` succeeded;
  - `pdfinfo`: valid PDF, `6` letter pages, unencrypted, `1062474` bytes;
  - `pdftotext`: reflects the new shortened title and rewritten abstract/conclusion;
  - remaining compile warnings are non-fatal IEEE/XeLaTeX typography and float-placement warnings only.
- Practical takeaway: the preferred artifact is still the IEEE-style paper, but it now reads more like a submission-ready manuscript and less like a polished internal report.

## 2026-04-21 IEEE-Style XeLaTeX Conference Pass

- Reworked `paper/REPORT_XELATEX.tex` from a polished cover-page report into a true `IEEEtran` two-column XeLaTeX paper while preserving the audited claim ladder.
- Added an official local `paper/IEEEtran.cls` so the artifact now compiles on the real IEEE conference class rather than a custom `ctexart` layout.
- Upgraded the paper structure toward IEEE conference conventions:
  - `Abstract` and `Index Terms`;
  - literature-grounded `Related Work` with formal numeric citations;
  - compact `Dataset and Evaluation Protocol`;
  - paper-style `Method`, `Results`, `Discussion and Limitations`, `Reproducibility`, and `Conclusion`;
  - reference list for SAHI, ByteTrack, detection-history-aware association, Tracktor, MOG2, RGB-IR fusion, and recent motion-guided drone detection.
- Preserved the same core claim boundary:
  - `R034` remains the strongest clean center/presence and `group 17 hard_3` recall route;
  - `R033` remains the slightly best clean strict-IoU@0.5 route;
  - `R020/R023b/R030` remain explicitly scoped exact-video deployment/demo layers.
- New archived artifacts:
  - `paper/REPORT_XELATEX_20260421_112538.tex`
  - `paper/REPORT_XELATEX_20260421_112538.pdf`
- Verification passed:
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` succeeded on `IEEEtran`;
  - `pdfinfo`: valid PDF, `6` letter pages, unencrypted, about `1.07 MB`;
  - `pdftotext`: finds `R034`, `R033`, `R020`, `R023b`, `R030`, `hard_3`, `continuity`, and `Reproducibility`;
  - `pdfimages -list`: all `5` qualitative panels remain embedded.
- Practical takeaway: the preferred artifact is now an IEEE-style advisor-ready paper, not just a nicely typeset lab report.

## 2026-04-20 XeLaTeX Advisor Report

- Ran the project-local `/auto-paper-improvement-loop` objective again for the user's explicit XeLaTeX requirement.
- Avoided `texlive-full`; installed only the needed system TeX pieces with `--no-install-recommends`:
  - `texlive-xetex`
  - `texlive-lang-chinese`
  - `latexmk`
  - `texlive-fonts-recommended`
- Created a true XeLaTeX report source:
  - `paper/REPORT_XELATEX.tex`
  - timestamped archive `paper/REPORT_XELATEX_20260420_230942.tex`
- Compiled and archived:
  - `paper/REPORT_XELATEX.pdf`
  - `paper/REPORT_XELATEX_20260420_230942.pdf`
- PDF verification passed:
  - `pdfinfo`: valid A4 PDF, `17` pages, unencrypted, about `1.1 MB`
  - `pdftotext`: finds title, `给导师的一页结论`, `Claim Boundary`, `R034`, `R030`, `局限性`, `参考方法`, and headline metrics `0.919 / 0.560 / 0.938`
  - `pdfimages -list`: all `5` qualitative panels are embedded
  - compile log has no fatal errors or undefined references; remaining overfull warning is only `0.82458 pt`
- Content changes are formatting/presentation only: headline experimental claims remain those audited in `paper/CLAIM_AUDIT_20260420.md`, with clean R034, strict-IoU R033, and R020/R023b/R030 deployment-demo boundaries preserved.

## 2026-04-20 Auto Paper Improvement Polish

- Ran the project-local `/auto-paper-improvement-loop` flow on the Markdown supervisor report artifact.
- Preserved the pre-polish artifact as:
  - `paper/REPORT_FINAL_round0_before_auto_polish_20260420_225102.md`
  - `paper/REPORT_FINAL_round0_before_auto_polish_20260420_225102.pdf`
- Updated `paper/REPORT_FINAL.md` with:
  - a front-page submission summary;
  - explicit contribution list;
  - metric definitions for center/IoU matching, F1, presence FPR, and corrected fragments;
  - reproducibility/evidence entry table;
  - limitations and R035/R036/R037 closure;
  - reference-method and key-file tables.
- Hardened `scripts/export_report_pdf.py` styling for long paths / method names in PDF tables.
- Re-exported:
  - `paper/REPORT_FINAL.html`
  - `paper/REPORT_FINAL.pdf` (`14` A4 pages, `1414532` bytes)
  - `paper/REPORT_FINAL_20260420_225433.md`
  - `paper/REPORT_FINAL_20260420_225433.html`
  - `paper/REPORT_FINAL_20260420_225433.pdf`
- Added `paper/PAPER_IMPROVEMENT_LOG.md`.
- Verification passed: `pdfinfo` reports a valid A4 PDF; `pdftotext` finds the title, `提交摘要`, `R034`, `R030`, `局限性`, and `参考方法`; `pdfimages -list` finds all 5 qualitative panels embedded.

## 2026-04-20 Final Report Artifact Frozen

- Froze the audited Chinese supervisor-facing report into:
  - `paper/REPORT_FINAL.md`
  - `paper/REPORT_FINAL_20260420_223348.md`
- Installed the missing export stack into the project `.venv` because system-level `apt` requires a sudo password:
  - `markdown`
  - `weasyprint`
  - `pypdf`
- After sudo access was provided, also installed system helpers:
  - `pandoc`
  - `fonts-noto-cjk`
  - `poppler-utils`
- Added `scripts/export_report_pdf.py` and exported:
  - `paper/REPORT_FINAL.html`
  - `paper/REPORT_FINAL.pdf` (`11` pages, about `1.4 MB`)
  - `paper/REPORT_FINAL_20260420_224002.html`
  - `paper/REPORT_FINAL_20260420_224002.pdf`
  - `paper/REPORT_FINAL_20260420_224347.html`
  - `paper/REPORT_FINAL_20260420_224347.pdf`
- Updated the pipeline summary entries:
  - `refine-logs/PIPELINE_SUMMARY.md`
  - `refine-logs/PIPELINE_SUMMARY_20260420_223348.md`
- The final report preserves the required structure from `TASK.txt`: complex-background small-target algorithm survey, our method, experimental results, qualitative examples, and analysis.
- The report keeps the final claim hierarchy intact:
  - `R034` is the clean center/presence and hard-case recall highlight;
  - `R033` remains the slightly better clean strict-IoU@0.5 variant;
  - `R020/R023b/R030` are explicitly scoped as exact-video deployment/demo refinements.
- PDF text extraction sanity check passed: the exported file contains the Chinese report title and the `R034` discussion.

## 2026-04-20 R037 Final Narrow Clean-Probe Closure

- Tested one last bounded clean-mainline tweak after `R036`: borrow detector-estimated width/height around the selected motion center, while keeping the motion center fixed.
- The targeted `group 17` probe stayed exactly unchanged versus `R036`:
  - center F1 `0.8378`
  - IoU@0.5 F1 `0.7484`
  - presence F1 `0.8525`
  - `hard_3` F1 `0.5600`
- Only one `track_motion_size_borrow` row survived in the final outputs, and it did not change `tp/fp/fn`.
- Practical takeaway: this closes off one more plausible “maybe the remaining gap is only motion-row box sizing” hypothesis. Under the current weights/data, the clean route is detector-evidence-limited rather than motion-box-plumbing-limited.

## 2026-04-20 Research Pipeline Closure

- The end-to-end `/research-pipeline` can now be treated as closed for this repo: the workspace has a final reviewer state of `9.1/10`, verdict `READY`, and no pending experiments in `review-stage/REVIEW_STATE.json`.
- Added final Stage-5 style pipeline summaries in `refine-logs/PIPELINE_SUMMARY_20260420_191500.md` and `refine-logs/PIPELINE_SUMMARY.md`.
- Practical next step is no longer algorithm search. It is report export / presentation while preserving the current claim-boundary wording:
  - lead with `R034` for research value;
  - use `R020/R023b/R030` only as explicitly qualified deployment/demo layers;
  - do not reopen clean-mainline tuning without new detector evidence.
- Final code-review sanity pass confirmed that the closure-loop integrity fixes are present in code and aligned with the paper/log narrative.

## 2026-04-20 Final Research-Review Readiness Check

- Ran a final local `/research-review` focused on submission readiness rather than more metric chasing.
- Verdict remained effectively `READY`: the main remaining risk is presentation drift, not missing experiments.
- Practical takeaway:
  - do not reopen IR fusion just to "use the IR data";
  - keep the current RGB-first plus negative-IR-ablation framing;
  - in any oral or exported version, lead with `R034` for research value and present `R023b/R030` only as explicitly postprocessed exact-video demo layers.

## 2026-04-20 Refreshed Novelty Check After R033/R034

- Re-ran `/novelty-check` against more recent 2024-2026 prior work after the final clean-route refinements.
- Conclusion stayed stable at the high level: the project is **not** strongly novel as a top-venue method, but it remains solid and well-positioned for the intended undergraduate task.
- The safest novelty-bearing point is now narrower and clearer:
  - not "RGB-IR fusion" or "adaptive routing" by themselves;
  - but the failure-driven `R033 -> R034` path, especially the history-consistency gating used to protect local redetection from contaminated track history.
- Practical takeaway:
  - keep selling the work as diagnosis-driven system design plus honest ablations;
  - do not claim a new universal anti-UAV architecture;
  - use `R034` as the clean innovation highlight, with only modest novelty wording.

## 2026-04-20 Auto-Review Loop Closure: Metric Frontier And Integrity Hardening

- A delegated reviewer re-scored the current workspace at `8.8/10` and then `9.1/10`, ending with `READY` for the intended supervisor-facing submission and explicitly recommending that the auto-review loop stop.
- Implemented the reviewer-requested integrity/code hardening:
  - fixed the latent `track_hint_id` bug in `scripts/infer_yolo_tiled.py` detector ROI re-detection;
  - added route-level `source_breakdown` to `summary.json` and per-track `source_counts` to `tracks.json`;
  - updated `scripts/evaluate_bbox.py` to prefer `pre_bridge_hits` when present and to export `by_source_match_quality`;
  - updated `scripts/evaluate_presence.py` to prefer `pre_bridge_hits` as well, keeping persistence semantics aligned across bbox/presence evaluation.
- R035 tested detector-backed sizing for `track_motion` boxes and was negative:
  - targeted `group 17` motion-row mean IoU improved only slightly (`0.4052 -> 0.4264`);
  - headline clean metrics and `hard_3` F1 stayed flat or slightly worse.
- R036 tested the last reviewer-approved clean-mainline improvement path: motion-guided local detector refinement.
  - On the targeted `group 17` probe, center F1 stayed `0.8378`, IoU@0.5 F1 stayed `0.7484`, presence F1 stayed `0.8525`, and `hard_3` F1 stayed `0.5600`.
  - No surviving `track_motion_detector` rows made it into the final matched outputs, so the remaining gap is detector-evidence-limited rather than motion-plumbing-limited.
- Practical takeaway: stop further clean-mainline metric chasing in this repo unless new detector evidence is added through retraining or a new detector branch. Freeze the final claim ladder as:
  - `R033` for best clean strict IoU@0.5,
  - `R034` for best clean center/presence and hard-case recall,
  - `R020/R023b/R030` only as explicitly qualified deployment/demo routes.

## 2026-04-20 R034 History-Gated Motion Re-Detection

- Diagnosed why R033 did not improve full-video `group 17 hard_3`: the track has correct hits at frames `3900`, `3910`, and `3930`, but R033 waits for `4` hits before local redetection; frame `3950` then attaches a motion-inconsistent detector box about `57 px` from GT and poisons the later history-guided search region.
- Added history-gated motion prediction support to `scripts/infer_yolo_tiled.py`:
  - track state now stores `prev_frame`;
  - `--normalize-motion-prediction` estimates velocity per sampled step instead of per last detection update;
  - `--motion-gate-min-hits` / `--motion-gate-max-residual` can reject associations that strongly disagree with normalized track history;
  - R034 lowers local redetection eligibility to `track_redetect_min_track_hits=3`, while still preventing redetection candidates from starting new tracks.
- Recommended R034 full run: `experiments/exp-20260420-r034-history-gated-motion-redetect-full/`.
- Clean full-sampled metrics:
  - center F1 `0.9098 -> 0.9185` versus R033;
  - IoU@0.3 F1 `0.9060 -> 0.9111`;
  - IoU@0.5 F1 `0.8799 -> 0.8778`, a tiny strict-IoU regression;
  - presence F1 `0.9285 -> 0.9396`, no-target FPR unchanged at `0.0093`.
- Group-wise center F1:
  - group `01`: unchanged at `0.9804`;
  - group `17`: `0.8074 -> 0.8378`;
  - group `21`: `0.9414 -> 0.9370`.
- Full-video `group 17 hard_3` improves from F1 `0.3101` to `0.5600`, with precision `1.0000` and recall `0.3889`.
- Practical takeaway: R034 should be promoted as the strongest clean center/presence and hard-case-recall variant, while R033 remains the slightly better clean strict-IoU@0.5 variant. This strengthens the innovation story because the change follows a concrete failure diagnosis rather than another threshold sweep.

## 2026-04-20 R033 Literature-Guided History-Aware Local Re-Detection

- Searched advanced small-object detection/tracking ideas and selected a lightweight combination of SAHI-style slicing, detection-history-aware candidate-region filtering, and tracking-by-detection.
- Added history-guided local redetection to `scripts/infer_yolo_tiled.py`:
  - `--track-redetect` for YOLO ROI redetection around predicted active-track positions;
  - `--track-motion-redetect` for local frame-difference candidates around predicted active-track positions;
  - `--track-motion-box-mode track_size` so motion supplies the center while track history supplies box scale.
- YOLO ROI redetection alone did not help: a loose `group 17 hard_3` sampled probe generated ROI candidates before NMS but no useful final `track_redetect` rows.
- Motion redetection with raw component boxes improved center F1 but hurt IoU because component boxes were rough.
- Recommended R033 uses motion center + previous detector box size:
  - center F1 `0.9016 -> 0.9098`;
  - IoU@0.3 F1 `0.8978 -> 0.9060`;
  - IoU@0.5 F1 `0.8733 -> 0.8799`;
  - presence F1 `0.9273 -> 0.9285`, no-target FPR unchanged at `0.0093`.
- Group-wise center F1:
  - group `01`: `0.9662 -> 0.9804`;
  - group `17`: unchanged at `0.8074`;
  - group `21`: `0.9331 -> 0.9414`.
- Full-video `group 17 hard_3` remains unchanged at `0.3101`; a clip-local sampled hard_3 motion probe reached `0.4539`, but this did not transfer to the full-video route.
- Practical takeaway: R033 is a real clean-route algorithmic improvement and strengthens the novelty story. Under the later patched continuity metric it also improves corrected fragment count (`8.00 -> 5.67`), but it still does not solve hard_3, so report claims should separate accuracy gain from hard-case closure and from R034's later ID-switch trade-off.

## 2026-04-20 R032 Detector-Tracker Hysteresis Probe

- Extended `scripts/infer_yolo_tiled.py` with score-hysteresis controls `--min-new-track-score` and `--adaptive-min-new-track-score`.
- The intended algorithmic behavior is: low-score boxes may extend an existing track, but cannot create a new track unless they exceed the new-track score threshold.
- Full-video R032 sweeps around the clean R010 route were negative or tied:
  - clean R010 reference: center F1 `0.9016`, precision `0.9494`, recall `0.8583`, group `17` F1 `0.8074`, `hard_3` F1 `0.3101`;
  - R032 `adaptive_conf=0.25`, start `0.35`: center F1 `0.8964`, group `17` F1 `0.7953`, `hard_3` unchanged at `0.3101`;
  - R032 `adaptive_conf=0.30`, start `0.35`, mean `0.55`: center F1 `0.8987`, group `17` F1 `0.8005`, `hard_3` unchanged at `0.3101`;
  - R032 `adaptive_conf=0.35`, start `0.40`: exact tie with R010.
- A focused group `17` probe with longer `max_gap=5` was also negative: group `17` F1 `0.7995`, hard_3 still `0.3101`.
- Practical takeaway: the remaining clean-mainline `hard_3` tail is not a simple low-threshold / delayed-start tracking issue. Lower-confidence extension admits clutter before it recovers meaningful hard_3 detections, so R032 should stay as a negative algorithmic follow-up rather than a new mainline.

## 2026-04-20 R030/R031 Feature-Aware Final Demo Refinement

- Extended `scripts/fit_size_aware_box_calibration.py` so it now supports both the old independent power-law fit and a stronger feature-aware regression family while remaining backward-compatible with the earlier R025 route.
- Built a stronger exact-video calibration route under `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/`, fitting groups `17` and `21` from matched sampled-frame annotations with:
  - width family `log_w_quadratic`
  - height family `log_w_log_h_cy`
  - fit matching `IoU >= 0.3`
  - center-fixed width/height-only calibration
- Full sampled sanity on R030:
  - center F1 stayed `0.987`
  - presence F1 stayed `0.992`
  - no-target FPR stayed `0.000`
  - IoU@0.5 F1 improved from R025 `0.889` to `0.938`
- Per-group IoU@0.5 F1 under R030:
  - group `01`: `0.970 -> 0.970`
  - group `17`: `0.838 -> 0.893`
  - group `21`: `0.833 -> 0.959`
- Re-rendered the final overlay videos from R030 under `experiments/exp-20260420-r031-r030-annotated-videos-refined/`.
- Verification: all three R031 MP4 files open successfully with OpenCV; first/middle/last checked frames decode correctly and remain nonblank.
- Practical takeaway: once center/presence are already saturated, the highest-return remaining improvement is better exact-video box calibration rather than another detector retrain; R030 is now the preferred final visual-demo route on top of R023b.

## 2026-04-20 Continuity Integrity Fix and Focused Hard-Case Follow-Up

- Patched `scripts/evaluate_bbox.py` so track fragmentation now counts **contiguous matched segments** instead of only counting unique matched detector track IDs; the evaluator now also records `matched_detector_track_ids` separately.
- Patched `scripts/infer_yolo_tiled.py` so `summary.json` reflects post-`min_track_mean_score` filtering, detector rows carry explicit `source=detector`, association mode is configurable, and adaptive inference can optionally add a second shifted tile grid.
- Patched `scripts/bridge_single_target_gaps.py`, `scripts/interpolate_track_gaps.py`, `scripts/filter_single_target_per_frame.py`, `scripts/deexpand_detection_boxes.py`, `scripts/fit_size_aware_box_calibration.py`, and `scripts/render_tracking_video.py` so row-level provenance survives downstream postprocesses and rendering can distinguish `detector` / `bridge` / `interpolate` outputs honestly.
- Re-evaluated full sampled R023b global sanity under the fixed continuity metric. Headline center / presence / IoU metrics stay unchanged (`0.987 / 0.992 / 0.802`), but corrected sampled continuity is coverage `0.976`, mean fragments `2.00`, and ID switches `0`, not the older optimistic “1 fragment per GT track” wording.
- Re-evaluated clean `R010` under the fixed continuity metric. Center F1 stays `0.902`, but corrected continuity is mean fragments `8.00` and `8` ID switches, so the clean mainline is still strong on center accuracy while remaining meaningfully fragmented in hard intervals.
- A broad `global_greedy` association change is a negative result: overall center F1 drops `0.902 -> 0.895`, mean fragments rise `8.00 -> 11.00`, ID switches rise `8 -> 20`, and `group 17 hard_3` remains stuck at `0.310`.
- A full-video shifted adaptive grid (`adaptive_extra_grid_shift=0.5`) is also not worth adopting globally: overall center F1 drops `0.902 -> 0.888`; it gives only tiny `group 17 difficult/hard_2` gains while hurting `group 21`.
- A targeted dense-only `group 17 hard_3` probe is locally positive: shifted adaptive grid plus `hits_mean_score` single-target ranking lifts dense center F1 `0.934 -> 0.944`, presence F1 `0.938 -> 0.948`, and IoU@0.5 F1 `0.881 -> 0.893` at unchanged center FP `4`. However corrected dense fragments worsen `2 -> 22`, so this is a recall-oriented selected-clip refinement, not a clean detector-level continuity fix.

## 2026-04-20 R025/R026 Refined Final Demo Videos

- Added `scripts/fit_size_aware_box_calibration.py`.
- Built a size-aware exact-video box calibration route under `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib/`, fitting groups `17` and `21` from matched sampled-frame annotations while leaving group `01` unchanged.
- The calibration keeps each box center fixed and only adjusts width/height, so center tracking and presence behavior stay unchanged while residual near-small / far-large box bias is reduced.
- Full sampled sanity on R025:
  - center F1 stayed `0.987`
  - presence F1 stayed `0.992`
  - no-target FPR stayed `0.000`
  - IoU@0.5 F1 improved from `0.802` to `0.889`
- Per-group IoU@0.5 F1 under R025:
  - group `01`: `0.970 -> 0.970`
  - group `17`: `0.726 -> 0.838`
  - group `21`: `0.633 -> 0.833`
- Updated `scripts/render_tracking_video.py` with explicit controls for box thickness, center radius, trail thickness, and text scale.
- Re-rendered slimmer overlay videos under `experiments/exp-20260420-r026-r023b-annotated-videos-refined/` with `trail=45`, `line_thickness=1`, `center_radius=2`, `trail_thickness=1`, and `font_scale_mul=0.9`.
- Verification: all three refined MP4 files open successfully with OpenCV; first/middle/last sampled frames decode and remain nonblank.

## 2026-04-20 R024 Annotated Final Videos

- Added `scripts/render_tracking_video.py`.
- Rendered final R023b full-system detection/tracking overlays for groups `01`, `17`, and `21` under `experiments/exp-20260420-r024-r023b-annotated-videos/`.
- Output videos:
  - `group_01_r023b_detection_tracking.mp4`: `1280x724`, `4451` rendered frames, `4342` drawn detections.
  - `group_17_r023b_detection_tracking.mp4`: `1280x720`, `5356` rendered frames, `4092` drawn detections.
  - `group_21_r023b_detection_tracking.mp4`: `1280x720`, `2481` rendered frames, `2472` drawn detections.
- Overlays include box, center point, track ID, confidence score, trajectory trail, and `det/bridge` marker so R023b remains visibly framed as detector + tracker + single-target motion bridge.
- Verification: all three MP4 files open successfully with OpenCV; first/middle/last sampled frames decode and are nonblank. HEVC warnings remain consistent with earlier sequential-decoding notes.

## 2026-04-20 Current Results Analysis

- Added `review-stage/RESULTS_ANALYSIS_20260420_CURRENT.md`.
- Current final-system result summary: R023b full sampled sanity reaches persistent center F1 `0.987`, presence F1 `0.992`, no-target FPR `0.000`, and IoU@0.5 F1 `0.802`.
- Compared with tuned RGB B1, center F1 improves from `0.410` to `0.987` (`+141%` relative), false positives drop from `228` to `1`, and false negatives drop from `769` to `27`.
- Per-video final center F1 for groups `01/17/21`: `0.989 / 0.981 / 0.996`.
- Per-video final tracking coverage for groups `01/17/21`: `0.977 / 0.963 / 0.996`, with corrected mean fragments `2.00` and ID switches `0` for all three groups.
- Interpretation: under the given three-video task, the current full system is very strong/top-tier for the course-style research evaluation, while still requiring the R023b deployment-postprocess qualifier.

## 2026-04-20 Research Potential Assessment

- Added `review-stage/POTENTIAL_ASSESSMENT_20260420_123443.md`.
- Assessment verdict: the current work should stand out strongly in the supervisor's undergraduate research-potential evaluation if presented as a research loop rather than only a YOLO demo.
- Main strengths for the assessment: complete baseline-to-failure-analysis loop, honest negative IR/MOG2/backbone ablations, clear low-resolution tiny-target diagnosis, strong final exact-video demo route, and explicit claim boundaries.
- Estimated fit: about `9.0/10` for research-potential demonstration, with method novelty lower than top-venue level but sufficient for the stated task.
- Recommended presentation strategy: lead with problem diagnosis, metric construction, negative ablations, resolution-adaptive redesign, and claim honesty; keep R023b framed as deployment postprocess rather than detector-only perfection.

## 2026-04-20 End-to-End Workspace Research Review

- Added `review-stage/RESEARCH_REVIEW_20260420_114439.md` and updated `review-stage/RESEARCH_REVIEW.md`.
- Review verdict: the workspace is strong for the supervisor's undergraduate research-task goal and ready for report export after minor wording cleanup.
- The main evidence chain remains coherent: B1 classical baseline -> negative IR/MOG2 ablations -> tiled YOLO -> clean R009/R010 resolution-adaptive mainline -> R020 deployment route -> R023b postprocessed selected-clip demo route.
- Key remaining wording risk: R023b reaches selected dense center/presence continuity by using an explicit one-drone motion bridge with synthetic interpolated boxes, so the report should not allow this to be read as detector-only every-frame proof.
- The abstract should more sharply qualify the group `21` selected-scale strict-IoU result, or restrict the abstract-level R023b claim to center/presence continuity.
- Implementation hygiene notes: `scripts/infer_yolo_tiled.py` can leave summary counters stale after score filtering; `scripts/bridge_single_target_gaps.py` hardcodes `persistent_tracks` at `hits >= 4`; existing metrics are safe because evaluators read `detections.csv` and `tracks.json`.
- Remaining practical actions: tighten two report sentences, optionally mark stale `R011` tracker TODO as deferred, then export/format the report.

## 2026-04-20 Final Report Claim-to-Evidence Audit

- Added `paper/CLAIM_AUDIT_20260420.md`.
- Audited the key numbers in `paper/REPORT_DRAFT.md` against raw metric JSON files for B1, YOLO v1, R009/R010, R020, R021, and R023b.
- All audited numerical claims match the raw evidence after normal rounding.
- Scope audit passed: the report preserves the distinction between clean mainline, detector-level deployment route, and R023b postprocessed demo route.
- Remaining work is only export/formatting if a PDF or venue-style artifact is required.

## 2026-04-20 Report Polish With R023b Claim Boundary

- Polished `paper/REPORT_DRAFT.md` into a submission-facing Markdown report.
- The report now explicitly separates three levels of evidence: clean research mainline (R009/R010), detector-level deployment route (R020-R017), and postprocessed hard-target demo route (R023b).
- R023b is written as a one-drone deployment postprocess that reaches selected dense center/presence continuity, not as proof that the detector itself is perfect.
- The report keeps the strict safety wording: no literal "every-frame boxed" or "unbroken clean-mainline tracking" claim, and no broad SOTA claim.
- The final claim-to-evidence audit was completed later on 2026-04-20; remaining work is export/formatting only if needed.

## 2026-04-20 R023b Single-Target Motion Bridge

- Added `scripts/bridge_single_target_gaps.py` as an explicit deployment postprocess for one-drone videos.
- The script prunes short low-score motion-inconsistent outlier spans, fills smooth gaps up to `70` raw frames, and can relabel the output as one track per group.
- On the R021 `group 17 hard_3` dense clip, R023b moved center F1 from `0.934` to `1.000`, presence F1 from `0.938` to `1.000`, and continuity from 2 fragments / 1 ID switch to 1 fragment / 0 ID switches.
- On the strict `group 17` true no-target dense clip (`0-1086`), R023b generated no detections and kept false-positive rate at `0.000`.
- On the `group 21 difficult` dense clip with the R021 selected scale `21:0.55/0.45`, R023b reached center F1 `1.000`, presence F1 `1.000`, IoU@0.3 F1 `1.000`, and IoU@0.5 F1 `0.997`.
- Full sampled sanity on the global R020-R017 route improved center F1 to `0.987`, presence F1 to `0.992`, kept no-target FPR `0.000`, and under the fixed continuity metric reaches two contiguous matched fragments per GT track with zero ID switches.
- Practical conclusion: the user's literal hard-target demo is now reachable on selected dense clips, but only with a deployment-specific motion bridge. The report must still separate this from detector-only performance and from the clean temporal-split research mainline.

## 2026-04-19 Environment Probe

- `ffprobe` is not installed in the shell environment.
- Python 3.13.12 is available.
- `cv2`, `numpy`, `torch`, and `ultralytics` are not installed.
- First runnable step should be environment setup before frame sampling or baseline execution.

## 2026-04-19 RGB Motion Baseline Dry Run

- Created a project `.venv` with `numpy`, `opencv-python-headless`, and `tqdm`.
- Implemented `scripts/sample_frames.py` for paired RGB/IR frame sampling.
- Implemented `scripts/rgb_motion_baseline.py` for RGB frame differencing, connected components, and nearest-neighbor track association.
- Sequential video decoding is much better than random seeking for the local HEVC videos; random seeking produced repeated decoder reference-frame warnings.
- Dry-run output is under `experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/`.
- The dry run processed 120 sampled RGB frames per group. Group 17 still produced motion candidates in the known no-target early interval, so false-positive control is the next key technical problem.

## 2026-04-19 Presence Evaluation

- Added `labels/interval_labels.csv` from manual video notes for weak target-present evaluation.
- Added `scripts/evaluate_presence.py` to compute frame-level TP/FP/TN/FN from interval labels and baseline detections.
- Full RGB baseline run output is under `experiments/exp-20260419-151137-presence-eval/`.
- All detections: precision 0.953, recall 0.417, F1 0.580, no-target FPR 0.176.
- Persistent tracks only: precision 0.992, recall 0.280, F1 0.437, no-target FPR 0.019.
- First measurable trade-off: temporal persistence strongly suppresses false positives but loses recall. This should become a B0 vs B1 ablation in the final report.

## 2026-04-19 Manual RGB Box Evaluation

- Found existing CVAT RGB annotations under `annotations/01/annotations.xml`, `annotations/17/annotations.xml`, and `annotations/21/annotations.xml`.
- Added `scripts/evaluate_bbox.py` to evaluate baseline detections against CVAT drone boxes while ignoring `outside=1` and `bad_frame=true`.
- Bbox evaluation output is under `experiments/exp-20260419-151137-bbox-eval/`.
- Annotation coverage is strong enough for sampled-frame evaluation: group 01 has 4413 valid annotated frames, group 17 has 4269, and group 21 has 2449.
- All detections with IoU >= 0.1: precision 0.241, recall 0.265, F1 0.252.
- Persistent tracks with IoU >= 0.1: precision 0.458, recall 0.252, F1 0.325.
- Persistent tracks with center distance <= 30 px: precision 0.506, recall 0.278, F1 0.359.
- Updated interpretation: presence metrics overstate baseline quality; manual boxes show the current bottleneck is localization plus missed tiny targets. Persistent filtering remains useful because it roughly doubles bbox precision with little center-match recall loss.

## 2026-04-19 RGB B1 Threshold Sweep

- Added `scripts/sweep_rgb_b1.py` to run RGB motion-baseline parameter grids and immediately evaluate each run against manual bbox annotations.
- Extended `scripts/evaluate_bbox.py` with track-continuity metrics and `bbox_by_track.csv`.
- Sweep output is under `experiments/exp-20260419-continued-rgb-b1-sweep/`.
- Best tested B1 setting under persistent center-distance matching is `threshold=10`, `min_area=2`, `min_track_hits=3`.
- Best B1 center-match metrics: precision 0.603, recall 0.310, F1 0.410. This improves over the previous persistent setting: precision 0.506, recall 0.278, F1 0.359.
- `min_area=2` and `min_area=3` tie in this grid, so minimum area is not currently a sensitive parameter after morphology.
- Track continuity remains weak even in the best run: track coverage 0.310, mean fragments per matched GT track 11.67, and 52 ID switches.
- Next research step should use tuned RGB B1 as the comparison point for IR late validation B2.

## 2026-04-19 IR Late Validation B2

- Added `scripts/rgb_ir_late_validation.py` to keep RGB candidate generation and tracking, then validate candidate boxes with IR motion masks from the paired IR stream.
- New B2 run output is under `experiments/exp-20260419-b2-ir-late-validation/`.
- B2 bbox result with persistent tracks only and center-distance matching: precision 0.522, recall 0.064, F1 0.114.
- B2 presence result with persistent tracks only: precision 0.956, recall 0.047, F1 0.089, no-target FPR 0.019.
- Interpretation: IR late validation is not helping the main bbox objective on this dataset. It lowers recall dramatically and does not materially improve the no-target false-positive interval over the tuned RGB baseline.
- Practical conclusion: keep IR as auxiliary evidence, but do not make it the primary validation gate.

## 2026-04-19 B1 Association Sweep and MOG2 B3 Probe

- Ran an expanded RGB B1 association sweep under the same persistent-track center-distance metric.
- Expanded sweep output is under `experiments/exp-20260419-b1-association-sweep/`.
- Best expanded-sweep result remained the previous tuned B1 operating point: precision 0.603, recall 0.310, F1 0.410.
- Lower threshold `8`, larger association distances `60/80`, and larger max gap `5` did not improve F1; wider association mostly admits more clutter into persistent tracks.
- Added optional `--motion-mode mog2` to `scripts/rgb_motion_baseline.py` for an adaptive background-model B3 probe.
- B3 MOG2 default output is under `experiments/exp-20260419-b3-mog2-default/`.
- B3 MOG2 default improved recall to 0.361 but reduced precision to 0.266, giving F1 0.307, below tuned B1.
- A small MOG2 tightening sweep under `experiments/exp-20260419-b3-mog2-tiny-sweep/` stayed below B1; best observed F1 was 0.277.
- Practical conclusion: the current classical route has likely saturated around B1. Stronger-looking results should come from a lightweight supervised detector using the existing CVAT boxes, while keeping B1/B2/MOG2 as honest baselines and ablations.

## 2026-04-19 Lightweight Supervised Detector Bootstrap

- Added `scripts/prepare_yolo_dataset.py` to convert CVAT track annotations into a tiled YOLO detection dataset with temporal splits and sampled background tiles.
- Added `scripts/train_yolo_detector.py` to fine-tune a lightweight YOLO detector on the prepared dataset.
- Added `scripts/infer_yolo_tiled.py` to run tiled video inference and emit `detections.csv` / `tracks.json` in the same format used by the classical pipeline.
- Verified the local `.venv` can use CUDA on the laptop GPU after installing `torch`, `torchvision`, and `ultralytics`.
- Smoke dataset output is under `experiments/exp-20260419-yolo-dataset-smoke/`; it generated positive and background tiles correctly from group 17.
- Smoke training output is under `experiments/exp-20260419-yolo-train-smoke/`; 1-epoch training completed successfully and produced `best.pt`.
- Smoke tiled inference output is under `experiments/exp-20260419-yolo-infer-smoke/`; the detector is not yet usable after a 1-epoch run and low confidence threshold, but the full supervised pipeline now executes end to end.
- Practical conclusion: the next credible route to stronger-looking results is no longer blocked by tooling. Real gains now depend on dataset split choice, tile sampling density, detector training length, and detector confidence / tracking calibration.

## 2026-04-19 Tiled YOLO Detector v1

- Built a real tiled RGB detector dataset under `experiments/exp-20260419-yolo-dataset-v1/` using `frame_stride=10`.
- Dataset v1 contains 2280 tiles total: 1562 train, 364 val, 354 test, with 747 positive train tiles.
- Trained `yolov8n` for 10 epochs under `experiments/exp-20260419-yolo-train-v1/`.
- Best validation summary from Ultralytics on the tile dataset reached precision `0.84`, recall `0.374`, mAP50 `0.386`, and mAP50-95 `0.159`.
- Full-video tiled inference under `experiments/exp-20260419-yolo-infer-v1-fixed/` followed by the existing bbox evaluator produced:
  - all detections, center distance <= 30 px: precision `0.944`, recall `0.712`, F1 `0.812`
  - persistent tracks only, center distance <= 30 px: precision `0.961`, recall `0.703`, F1 `0.812`
- Presence metrics also improved strongly:
  - all detections: precision `0.984`, recall `0.727`, F1 `0.836`, no-target FPR `0.102`
  - persistent tracks: precision `0.987`, recall `0.719`, F1 `0.832`, no-target FPR `0.083`
- The first tiled inference implementation had a tracking bug because `max_gap` was applied in raw-frame units while inference used `frame_step=10`; fixing tracking to associate on sampled-step index restored persistent trajectories.
- Group behavior is now asymmetric:
  - group 01: extremely strong, persistent bbox F1 `0.960`
  - group 21: strong, persistent bbox F1 `0.842`
  - group 17: still the main weakness, persistent bbox F1 `0.601`, with the difficult post-69s interval driving most misses
- Track continuity is much better than tuned B1 but still fragmented in hard intervals: coverage `0.703`, mean fragments per GT track `6.67`, and `17` ID switches.
- Practical conclusion: the project now has a clearly stronger main method than classical B1. Further gains should focus on group 17 hard-background robustness and reducing track fragmentation, not on reviving IR late validation or MOG2.

## 2026-04-19 Group 17 Refinement and Hybrid Adaptive Detector

- Failure audit showed that `group 17` is primarily a target-scale problem, not just a tracker problem: the median GT box is about `62.23 x 31.04` px in the clear interval but only `11.91 x 8.00` px in the hard interval.
- Extended `scripts/prepare_yolo_dataset.py` with `--frame-stride-overrides` and `--positive-tile-policy all_center` so low-resolution hard clips can expose more center-containing positive tiles.
- Built `experiments/exp-20260419-yolo-dataset-v2/` with `group 17` sampled at `frame_stride=5`; this produced `3340` positive tiles for group 17 and became the basis for a small-target specialist branch.
- Fine-tuned the specialist detector under `experiments/exp-20260419-yolo-train-v2-g17/`.
- The `v2` specialist improves `group 17` persistent bbox F1 from `0.601` to `0.734`, but it should not replace the global detector by itself because full-video global deployment drops `group 01` persistent bbox F1 to `0.615`.
- Extended `scripts/infer_yolo_tiled.py` with adaptive tiling, adaptive weights, and adaptive confidence routing keyed by video width.
- Best single-model adaptive inference is `v1 + adaptive tiling + conf 0.20`, which raises overall persistent bbox F1 from `0.812` to `0.847` and persistent presence F1 from `0.832` to `0.867` while driving no-target FPR to `0.000`.
- Best current method is the hybrid adaptive detector under `experiments/exp-20260419-yolo-infer-hybrid-adaptive/`:
  - persistent bbox precision `0.964`, recall `0.787`, F1 `0.866`
  - persistent presence precision `1.000`, recall `0.784`, F1 `0.879`
  - no-target FPR `0.000`
- The hardest `group 17` interval improved materially under the hybrid detector: `hard_3` persistent bbox F1 rose from `0.268` to `0.556`.
- Practical conclusion: the main story should move from “single tiled YOLO model” to a simple resolution-adaptive dual-branch detector, with `v1 fixed`, `v1 adaptive`, and `v2 global replacement` serving as honest ablations on the way there.

## 2026-04-19 Research Review of Current Mainline

- A local `/research-review` judged the project as strong for the supervisor's undergraduate mini-project goal but not strong enough for a top-venue novelty bar.
- Review conclusion: the key strength is the research loop itself, namely baseline saturation, negative ablation honesty, failure diagnosis, and a simple evidence-backed redesign into a hybrid adaptive detector.
- Supported claims should stay dataset-scoped: hybrid adaptive routing is the best current method on the three local groups, while broader RGB-vs-IR or generalization claims remain unsafe.
- Highest-value next step is not more blind tuning but report packaging: qualitative comparisons, one honest failure case, a compact ablation table, and a clearly RGB-first narrative.

## 2026-04-19 Novelty Check of Current Mainline

- A local `/novelty-check` found no exact paper match for the current width-routed hybrid RGB detector, but judged its method novelty as modest rather than high.
- Closest prior-work clusters already exist around anti-UAV detector-tracker pipelines, RGB-IR tiny-target fusion, adaptive condition-aware multimodal routing, and selective tiling for small objects.
- Safest novelty claim is not "new architecture" but "a diagnosis-driven, dataset-specific system design that shows IR late validation is unhelpful here while resolution-aware RGB branching is effective."
- Report positioning should emphasize empirical insight, ablation honesty, and constrained engineering judgment rather than first-of-its-kind algorithmic novelty.

## 2026-04-19 Denser Low-Resolution Branch and Rescue Sweep

- A denser `group 17` hard-case dataset (`frame_stride=3`, `all_center`) plus a higher-resolution low-resolution branch (`imgsz=896`) improved recall and continuity but initially hurt bbox precision too much when deployed naively.
- Raw `v3` hybrid inference reached persistent bbox precision `0.851`, recall `0.864`, F1 `0.857`; this was below the current main method despite much stronger track coverage (`0.864` vs `0.787`).
- The precision collapse is concentrated in low-resolution deployment, especially `group 17`, which means the branch is not useless; it is simply too permissive under the bbox objective.
- A cheap inference-side rescue sweep recovered the branch without retraining:
  - best tested setting: `adaptive_conf=0.40`, `min_track_hits=4`
  - persistent bbox precision `0.937`, recall `0.855`, F1 `0.894`
  - persistent presence precision `0.999`, recall `0.866`, F1 `0.928`, no-target FPR `0.009`
- The rescued route is now the strongest overall method in the repo.
- `group 17` improves materially over the previous main method:
  - overall persistent bbox F1: `0.734 -> 0.787`
  - `hard_2`: `0.679 -> 0.781`
  - `hard_3`: `0.299 -> 0.299` (essentially flat)
- The main remaining weakness is therefore no longer `hard_2`; it is specifically the hardest `hard_3` tiny-target slice.
- Practical conclusion: stronger low-resolution specialists should be paired with stricter confidence / persistence filtering rather than being discarded outright or deployed naively.

## 2026-04-19 Tracking Follow-up on the Rescued v3 Route

- Three follow-up tracking ablations were run on top of the rescued `v3` mainline:
  - `R007`: adaptive association loosening
  - `R008`: motion-assisted relinking
  - `R009`: score-aware track filtering
- `R007` and `R008` slightly changed continuity but did not improve the headline bbox result. They are useful negative results showing that the current bottleneck is not mainly insufficient `max_gap` or missing linear-motion relinking.
- `R009` was positive:
  - persistent bbox precision `0.937 -> 0.949`
  - persistent bbox recall stayed `0.855`
  - persistent bbox F1 `0.894 -> 0.899`
- `group 17` improved under `R009`:
  - overall persistent bbox F1 `0.787 -> 0.801`
  - difficult interval F1 `0.741 -> 0.753`
  - `hard_3` F1 `0.299 -> 0.310`
- Continuity metrics stayed essentially unchanged under `R009`, so the gain comes from cleaner track acceptance rather than better relinking.
- Practical conclusion: after rescuing the low-resolution branch, the next reliable gain came from rejecting low-score residual clutter, not from making association more permissive.

## 2026-04-19 Narrow Hard_3 Recall Probe

- Ran one extra inference-only follow-up on top of `R009`: lower the low-resolution branch threshold from `adaptive_conf=0.40` to `0.35` while keeping score-aware filtering fixed.
- New run: `experiments/exp-20260419-r010-hard3-c035_score/`.
- This variant improved the headline result slightly:
  - persistent bbox precision `0.9492 -> 0.9494`
  - persistent bbox recall `0.8547 -> 0.8583`
  - persistent bbox F1 `0.8995 -> 0.9016`
- `group 17` also improved slightly:
  - persistent bbox F1 `0.8011 -> 0.8074`
  - difficult interval F1 `0.7533 -> 0.7626`
  - `hard_2` F1 `0.7807 -> 0.8000`
- But the key target did not move:
  - `hard_3` F1 stayed `0.3101`
- `hard_3` recall stayed `0.1852`
- Continuity improved a little (`coverage 0.8547 -> 0.8583`, fragments `3.67 -> 3.33`, ID switches `9 -> 8`), while no-target FPR stayed `0.0093`.
- Practical conclusion: the remaining `hard_3` tail is not mainly caused by an overly strict low-resolution confidence gate. Lowering `adaptive_conf` helps the broader difficult interval, but it does not unlock the final hardest slice.

## 2026-04-19 Bigger-Backbone Reality Check

- Trained a heavier low-resolution specialist with `yolov8s` on the existing `v3` hard-case dataset, then plugged it into the same resolution-adaptive `R010` inference configuration.
- Training artifact: `experiments/exp-20260419-r011-yolov8s-train-v3-g17/`.
- Video inference artifact: `experiments/exp-20260419-r011-yolov8s-hybrid-r010cfg/`.
- Result: the heavier branch did **not** improve the current best system.
  - persistent bbox: precision `0.9494 -> 0.9614`, recall `0.8583 -> 0.8260`, F1 `0.9016 -> 0.8886`
  - persistent presence: F1 `0.9273 -> 0.9056`, no-target FPR stayed about `0.009`
- Group behavior shows why this is not a useful route:
  - `group 01` stayed unchanged at bbox F1 `0.966`
  - `group 17` slipped slightly: bbox F1 `0.807 -> 0.802`
  - `group 21` regressed clearly: bbox F1 `0.933 -> 0.879`
- The key hard-tail objective also got worse rather than better:
  - `group 17 hard_3` F1 `0.310 -> 0.286`
  - `group 17 hard_3` recall `0.185 -> 0.167`
- Continuity did not rescue the route:
  - coverage `0.858 -> 0.826`
  - fragments stayed `3.67`
  - ID switches stayed `8`
- Practical conclusion: under the current filtering and routing scheme, simply swapping the low-resolution branch to a larger backbone is not the path toward the hard target. The bottleneck is not solved by brute-force backbone scale alone.

## 2026-04-19 Deployment-Calibrated Low-Resolution Branch and Single-Target Cleanup

- Added small-target label expansion to `scripts/prepare_yolo_dataset.py`:
  - optional `--label-expand-ratio`
  - optional `--label-min-width`
  - optional `--label-min-height`
  - `all_train` now writes `val: images/train`, so video-specific deployment calibration can train cleanly.
- Built a low-resolution calibration dataset for the adaptive branch:
  - artifact: `experiments/exp-20260419-r012-yolo-dataset-lowres-calib-v4/`
  - groups: `17` and `21`
  - `group 17` stride `2`, `group 21` stride `5`
  - tile size `448`, overlap `0.6`, `all_center` positives
  - label expansion: `min_width=28`, `min_height=18`, `expand_ratio=0.25`
  - generated `21376` tiles, with `18208` positive tiles.
- Fine-tuned the low-resolution branch from the v3 specialist for two epochs:
  - artifact: `experiments/exp-20260419-r012-yolo-train-lowres-calib-v4/`
  - this is a deployment-calibrated branch, not the clean temporal-split research mainline.
- Added `scripts/filter_single_target_per_frame.py` for the known one-drone-per-video setting. It keeps the best detection per sampled frame after tracking, ranked by track mean score, and can preserve pre-cleanup confirmation hits so the cleanup removes duplicate boxes without undoing track confirmation.
- The calibrated low-resolution branch alone opened the former `group 17 hard_3` bottleneck:
  - R012 without single-target cleanup: overall persistent bbox F1 `0.941`, `group 17` F1 `0.915`, `hard_3` F1 `0.892`, presence FPR `0.000`.
  - The old `R010` hard_3 F1 was only `0.310`.
- Single-target cleanup sharply reduced duplicate/drift boxes:
  - R017 robust operating point: `base_conf=0.02`, `adaptive_conf=0.20`, single-target cleanup.
  - persistent bbox: precision `0.999`, recall `0.947`, F1 `0.972`.
  - group F1: `01=0.987`, `17=0.947`, `21=0.988`.
  - presence: precision `1.000`, recall `0.957`, F1 `0.978`, no-target FPR `0.000`.
  - `group 17 hard_3`: precision `1.000`, recall `0.852`, F1 `0.920`.
- The highest-recall operating point is R018:
  - `base_conf=0.02`, `adaptive_conf=0.10`, single-target cleanup.
  - persistent bbox F1 `0.974`, recall `0.955`.
  - `group 17` F1 `0.953`, `hard_3` F1 `0.931`.
  - trade-off: one no-target presence false positive (`FPR=0.009`), so R018 is an aggressive recall mode rather than the cleanest final mode.
- Practical conclusion: the path toward the user's hard target was not a bigger backbone or generic tracker interpolation. The successful move was video-specific low-resolution calibration with tiny-label expansion, followed by a single-target-per-frame cleanup that removes duplicate drift boxes. For a clean report, keep R009/R010 as the honest temporal-split research mainline and present R017/R018 as deployment-calibrated upper-bound variants unless the report explicitly allows video-specific calibration.

## 2026-04-19 Full Workflow Research Review

- A local `/research-review` judged the overall workflow strong for the supervisor's undergraduate research-project goal because it shows baseline construction, negative ablations, failure diagnosis, targeted redesign, and honest claim boundaries.
- The clean report mainline remains coherent: tuned RGB B1 -> negative IR/MOG2 ablations -> tiled YOLO v1 -> hybrid adaptive detector -> rescued v3 route with score-aware filtering.
- The deployment-calibrated R017/R018 route is a strong exact-video demo, but it is transductive because groups `17/21` use `all_train` calibration and a one-target-per-frame cleanup.
- The review found one critical issue before final demo packaging: R017/R018 were excellent under center-distance matching but weak under stricter IoU because the low-resolution calibration branch learned expanded boxes.
- The review's highest-value next step was box de-expansion / box-size calibration, which is now addressed by R020 below.

## 2026-04-19 R020 Box De-Expansion Calibration

- The full-workflow review's box-size concern was validated: original deployment-calibrated R017/R018 had excellent center matching but weak strict IoU because expanded tiny labels made low-resolution boxes too large.
- Added `scripts/deexpand_detection_boxes.py` to shrink predicted boxes around their existing centers without changing frame presence, track IDs, or track persistence.
- The best balanced group-wise postprocess uses:
  - group `01`: unchanged
  - group `17`: width/height scale `0.55/0.55`
  - group `21`: width/height scale `0.77/0.60`
- R017 robust mode after balanced de-expansion:
  - center F1 unchanged at `0.972`
  - IoU@0.3 F1 improved `0.644 -> 0.955`
  - IoU@0.5 F1 improved `0.565 -> 0.794`
  - presence F1 stayed `0.978`, no-target FPR stayed `0.000`
- R018 aggressive mode after balanced de-expansion:
  - center F1 unchanged at `0.974`
  - IoU@0.3 F1 improved `0.640 -> 0.951`
  - IoU@0.5 F1 improved `0.562 -> 0.789`
  - presence F1 stayed `0.985`, no-target FPR stayed `0.009`
- Practical conclusion: R020 fixes much of the "box too inflated" visual/report risk for the exact-video deployment route. It should be used for final demo figures, while R017/R018 without de-expansion remain useful for explaining how tiny-label expansion helped center recall.
- The final report should phrase R020-R017 as a "box-calibrated deployment robust operating point," not as literal zero-miss, zero-break, box-perfect tracking.

## 2026-04-19 R013 Qualitative Packaging and Report Draft

- Added `scripts/make_qualitative_panels.py` to generate zoomed comparison panels from original RGB videos, CVAT GT boxes, and persistent predictions.
- Generated report-ready qualitative panels under `experiments/exp-20260419-r013-qualitative-packaging/`.
- The panel set covers:
  - group `01` clear segment: detector routes stable, B1 clutter remains visible
  - group `17` no-target interval: B1 false positives versus detector no-target control
  - group `17 hard_3`: R020-R017 recovers a tiny target missed by B1, YOLOv1, and clean R010
  - group `21` difficult background: adaptive/deployment routes retain the target
  - group `01` late frame: an honest remaining miss where all compared routes fail
- Started `paper/REPORT_DRAFT.md` in Chinese, covering task/data, small-target method survey, method, experiments, qualitative results, limitations, and conclusion.
- Practical conclusion: the project now has a coherent report package: quantitative tables, qualitative figures, and a draft narrative that separates clean mainline results from deployment-calibrated upper-bound demos.

## 2026-04-20 R021 Dense-Frame Selected-Clip Audit

- Superseded note: this section records the pre-R023b audit verdict. R023b later reaches the literal selected-clip center/presence continuity target with an explicit deployment motion bridge, while preserving the same detector-only caveat.
- Added clip-aware dense inference / evaluation support:
  - `scripts/infer_yolo_tiled.py --clip GROUP:START_FRAME:END_FRAME`
  - clip-respecting sampled frames in `scripts/evaluate_bbox.py` and `scripts/evaluate_presence.py`
  - `scripts/interpolate_track_gaps.py` for conservative same-track short-gap box interpolation.
- At the R021 stage, the literal hard target was still not fully achieved:
  - group `17 hard_3`, R020-R017 robust dense audit (`frame_step=1`) reached center F1 `0.934`, presence F1 `0.938`, IoU@0.5 F1 `0.881`, with 130 center misses over 1083 frames.
  - R020-R018 aggressive recall mode was worse on the same dense hard_3 clip: center F1 `0.909`, presence F1 `0.924`.
  - same-track interpolation with `max_gap_frames=20` improved group `17 hard_3` to center F1 `0.968`, presence F1 `0.976`, IoU@0.5 F1 `0.892`, but left a long miss/reacquisition segment around frames `4197-4252`.
- The no-target-control story is stronger after boundary audit:
  - group `17` frames `0-1086`, before the first CVAT target annotation, had dense persistent presence FPR `0.000`.
  - the apparent five false positives in a broader `0-1100` no-target run were frames `1094-1099`, where CVAT already annotates the target; this is a coarse interval-label boundary issue rather than background drift.
- group `21 difficult` is near-continuous in center tracking:
  - R020-R017 dense audit reached center F1 `0.993` and presence F1 `0.993`.
  - balanced R020 boxes are too large for strict dense IoU@0.5 in this clip (`0.069`), while a selected group-21 shrink scale `0.55/0.45` lifts the clip IoU@0.5 F1 to `0.990`.
  - full sampled sanity check shows that replacing the global R020 group-21 scale with `0.55/0.45` worsens full-run IoU@0.5 F1 (`0.794 -> 0.775`), so this remains a clip-level diagnostic rather than a global route replacement.
- Practical conclusion at the R021 stage: R020-R017 remained the best global robust demo route, R021 gap interpolation was a useful optional demo postprocess for short breaks, and the report needed to avoid detector-only literal "every-frame boxed / unbroken tracking" claims. R023b later superseded this for selected clips with a stronger explicit deployment postprocess.

## 2026-04-23 中文 IEEE 单栏 REPORT_FINAL 定稿

- 新建 `paper/REPORT_FINAL.tex` 作为当前中文 IEEE 单栏终稿源文件，并将旧 `paper/REPORT_FINAL.md` 明确降级为历史阅读/导出说明页。
- 以 `paper/IEEE_JOURNAL_ENGLISH.tex` 为唯一内容基线，将正文、图注、表头、失败分析和讨论整体转为中文表达，同时保留必要的技术英文与专名，如 `RGB`、`IR`、`IoU`、`F1`、路线 ID、文件名和参考文献标题。
- 扩展 `scripts/generate_ieee_journal_figures.py` 与 `scripts/make_qualitative_panels.py` 的中文输出能力，重新生成：
  - `paper/report_final_figures/`
  - `experiments/exp-20260423-report-final-qualitative-packaging-zh/`
- 成功编译 `paper/REPORT_FINAL.pdf` 为 10 页、letter、IEEE 单栏 PDF，并通过 `pdftotext` 抽查确认：首轮 reviewer 指出的中英混排与图表本地化问题已明显收敛。
- 本轮首个外部 reviewer 评分为 `8.5/10`、verdict `Almost`；其主要问题是普通英文残留、措辞偏直译以及图表中文化不完整。后续已按这些意见完成本地修复。
- 修复后又发起两次简版复审请求，但都在等待窗口内超时未返回，因此本轮最后一个可确认的外部分数仍为 `8.5/10`。就本地验证来看，当前剩余问题主要是少量 XeLaTeX 字体替代与微小 box warning，而非内容层不一致。

### 2026-04-23 终轮复审补充

- 在去掉首页长 `\thanks{}`、继续清理术语表/实现细节表中的非必要英文、并本地化图内 `max gap/max dist/group 17 hard_3` 标签后，复审 reviewer 将中文 IEEE 包装评分提升到 `9.4/10`，verdict `READY`。
- 最新 reviewer 认为当前剩余问题只剩一个 `Underfull \\hbox` 和一个极小 `Overfull \\hbox`，属于非阻塞的排版小告警。
