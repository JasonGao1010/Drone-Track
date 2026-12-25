# Experiment Log

> Complete record of all experiments run in this project. Every experiment gets an entry, successful or not.

## 2026-12-25 R034 evaluation replay

Replayed the [documented commands](../README.md#replay-the-stored-detections) before and after consolidating the evaluators. All eight CSV and JSON artifacts were byte-identical. Center and IoU matching recovered 140 and 126 of 184 boxes. Presence had 42 hits in 72 positive frames. The same three development videos and stored tracks were used throughout. See [frame examples](../results.md#two-nearly-identical-center-errors).

## Experiment: Conservative Workspace Governance And Push Freeze

**Date**: 2026-04-23  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Run a focused `/auto-review-loop` on repo hygiene itself, conservatively clean the workspace, keep only the active paper layer in `paper/`, preserve timestamped ARIS artifacts, and verify that the repo is genuinely safe to commit and push.

### Setup

- **Reviewer mode**:
  - delegated external reviewer via `gpt-5.4`
  - `reasoning_effort=xhigh`
  - focus: repo hygiene / artifact governance / conservative cleanup
- **Governance target**:
  - keep the active paper pair:
    - `paper/IEEE_JOURNAL_ENGLISH.tex/.pdf`
    - `paper/REPORT_XELATEX.tex/.pdf`
  - keep timestamped `review-stage/*` and `refine-logs/PIPELINE_SUMMARY_*.md` artifacts
  - delete retired `paper/REPORT_DRAFT.md` and `paper/CLAIM_AUDIT_20260420.md`
  - remove root LaTeX temp trash
- **Known pre-fix risks supplied to reviewer**:
  - canonical paper pair and figure assets existed locally but had not all been versioned
  - `paper/REPORT_XELATEX.tex` still referenced deleted `paper/CLAIM_AUDIT_20260420.md`
  - `refine-logs/PIPELINE_SUMMARY.md` still advertised retired paper files
  - `MANIFEST.md` was missing the `20260423_193939` review/state backfill
  - `.gitignore` ignored all `.png`, including manuscript-critical figures, while not ignoring LaTeX aux files

### External Review Progression

- **Round 1**: score `4.0/10`, verdict `NOT READY`
  - main blockers:
    - the replacement source-of-truth set was still not fully versioned
    - the live Chinese manuscript still pointed at a deleted claim-audit file
    - the fixed pipeline summary still advertised retired paper artifacts
    - manifest backfill was incomplete
    - LaTeX temp outputs were still unmanaged
- **Round 2**: score `9.0/10`, verdict `ALMOST`
  - only remaining nit: after verification compiles, the two canonical PDFs had to be re-staged so the staged bytes matched the final worktree output
- **Final closeout**: after re-staging the two PDFs and confirming `git diff --name-only` was empty, the reviewer considered the workspace ready for commit/push

### Changes Made

- Updated `.gitignore`:
  - added LaTeX aux ignores (`*.aux`, `*.fdb_latexmk`, `*.fls`, `*.log`, `*.out`, `*.synctex.gz`, `*.xdv`)
  - added precise unignore rules for:
    - `paper/figures/*.png`
    - `experiments/exp-20260419-r013-qualitative-packaging/*.png`
    - `experiments/exp-20260423-report-final-qualitative-packaging-zh/*.png`
- Removed root temporary build files:
  - `IEEE_JOURNAL_ENGLISH.aux`
  - `IEEE_JOURNAL_ENGLISH.fdb_latexmk`
  - `IEEE_JOURNAL_ENGLISH.fls`
  - `IEEE_JOURNAL_ENGLISH.log`
- Replaced the retired claim-audit pointer in `paper/REPORT_XELATEX.tex` with `MANIFEST.md` as the live artifact ledger.
- Synced `refine-logs/PIPELINE_SUMMARY.md` so it now advertises only the active English/Chinese manuscript pair and explicitly labels earlier report/export lineage as legacy rather than live `paper/` content.
- Backfilled `MANIFEST.md` with the missing `review-stage/AUTO_REVIEW_20260423_193939.md` and `review-stage/REVIEW_STATE_20260423_193939.json` rows, plus the current governance-fix rows.
- Added governance guardrails in `tests/test_claim_consistency.py`:
  - active manuscripts do not reference `paper/CLAIM_AUDIT_20260420.md`
  - active manuscripts reference existing graphic assets
  - fixed pipeline summary does not advertise retired paper files
- Ran `git add -A` so the canonical manuscript pair, figure assets, timestamped ARIS artifacts, scripts, tests, and selected experiment directories are all versioned together rather than leaving only deletions.
- Re-ran both paper compiles and then re-staged the two generated PDFs so the staged tree matches the verified outputs exactly.

### Verification

- `python -m unittest discover -s tests -v` -> `13` tests OK
- `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` -> success
- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` -> success
- `git diff --name-only` -> empty after final PDF restage

### Verdict

- **Supports request?** Yes. The workspace now reflects a conservative cleanup rather than an over-aggressive prune:
  - current canonical papers and their required figures are versioned
  - preserved timestamped ARIS review artifacts are kept
  - retired paper-layer files are removed
  - temp build trash is ignored and deleted
  - guardrail tests now protect the cleanup boundary
- **Push readiness**: yes, after the final PDF restage and verification the repo is governance-safe for commit and push.

## Experiment: Focused Clean-Route Versus Postprocess Review And Video Rendering

**Date**: 2026-04-23  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Run a focused nightmare-rigor `/auto-review-loop` on whether the pure detector-tracker is strong enough on its own, determine the safest clean/deployment/postprocess wording, and generate auditable clean-route overlay videos so the pure route can be shown separately from the polished demo.

### Setup

- **Reviewer mode**:
  - delegated external reviewer via `gpt-5.4`
  - `reasoning_effort=xhigh`
  - `REVIEWER_DIFFICULTY=nightmare`
  - `HUMAN_CHECKPOINT=false`
- **Focused routes under review**:
  - clean route: `R033`, `R034`
  - exact-video detector route: `R020-R017`
  - final polished demo route: `R023b + R030`
- **Key route metrics supplied to reviewer**:
  - `R033`: center F1 `0.9098`, IoU@0.5 F1 `0.8799`, presence F1 `0.9285`, no-target FPR `0.0093`, corrected fragments `5.67`, ID switches `8`, `group 17 hard_3 F1=0.3101`
  - `R034`: center F1 `0.9185`, IoU@0.5 F1 `0.8778`, presence F1 `0.9396`, no-target FPR `0.0093`, corrected fragments `5.67`, ID switches `10`, `group 17 hard_3 F1=0.5600`
  - `R020-R017`: center F1 `0.9724`, IoU@0.5 F1 `0.7937`, presence F1 `0.9778`, no-target FPR `0.0000`, `group 17 hard_3 F1=0.9200`
  - `R023b + R030`: center F1 `0.9873`, IoU@0.5 F1 `0.9383`, presence F1 `0.9918`, no-target FPR `0.0000`
- **Important provenance context supplied to reviewer**:
  - `R023b` adds `9842 / 10906` final boxes (`90.2%`) through the bridge-added support route, so the polished final demo is not detector-native output.

### External Review Result

- **Score**: `7.0/10`
- **Verdict**: `ALMOST`
- **Plain reviewer conclusion**:
  - the pure detector-tracker is good enough to stand as the research result on this bounded three-video case study;
  - it is not good enough to silently stand in for the polished postprocessed demo.
- **Most important reviewer objections**:
  - the strongest-looking `R023b + R030` result is not the pure algorithm and must stay isolated as a post-hoc demo branch;
  - the clean route improves the hard case but does not justify a "solved practical system" reading;
  - the evidence ladder has two assumption jumps and must be visually separated;
  - "without postprocess = online / with postprocess = offline" is too sloppy and should be replaced with route-specific causal/calibrated/non-causal wording;
  - showing the polished video before the pure route would look like laundering post-hoc reconstruction as detector performance.

### Changes Made

- Updated `scripts/render_tracking_video.py` with a configurable `--output-prefix` so clean-route renders are no longer mislabeled as `r023b`.
- Rendered full clean overlay videos for `R034`:
  - `experiments/exp-20260423-r034-clean-overlay-videos/group_01_r034_clean_detection_tracking.mp4`
  - `experiments/exp-20260423-r034-clean-overlay-videos/group_17_r034_clean_detection_tracking.mp4`
  - `experiments/exp-20260423-r034-clean-overlay-videos/group_21_r034_clean_detection_tracking.mp4`
- Rendered a focused `R033` hard-case comparison video:
  - `experiments/exp-20260423-r033-group17-clean-overlay-video/group_17_r033_clean_detection_tracking.mp4`
- Saved the focused review artifacts:
  - `review-stage/AUTO_REVIEW_20260423_200022.md`
  - `review-stage/REVIEW_STATE_20260423_200022.json`
  - updated `review-stage/AUTO_REVIEW.md`
  - updated `review-stage/REVIEW_STATE.json`

### Verification

- `.venv/bin/python scripts/render_tracking_video.py ... --run-dir experiments/exp-20260420-r034-history-gated-motion-redetect-full ...` completed successfully and wrote `render_summary.json`.
- `.venv/bin/python scripts/render_tracking_video.py ... --run-dir experiments/exp-20260420-r033-history-motion-redetect-tracksize-full --groups 17 ...` completed successfully and wrote `render_summary.json`.
- OpenCV decode sanity check passed for all four rendered MP4s:
  - each file opens successfully;
  - first / middle / last checked frames decode correctly.

### Verdict

- **Supports request?** Yes. The repo now contains both the focused nightmare-level algorithm-versus-postprocess review and auditable clean-route videos that can be shown before the polished demo.
- **Claim boundary**: sharpened. This pass strengthens the conclusion that `R034` is the clean temporally causal research result, `R020-R017` is the exact-video calibrated detector-level route, and `R023b + R030` is a post-hoc non-causal refinement route rather than detector-native generalization.

## Experiment: IEEE English PDFTeX Freeze Hardening Recheck

**Date**: 2026-04-23  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Run another nightmare-rigor `/auto-review-loop` on the current repo state, close the remaining code-paper integrity gap, harden the `hard_1/2/3` interval logic and regression tests, and convert the final English IEEE artifact from the earlier XeLaTeX+CJK intermediate form into a lower-risk PDFTeX English-only paper.

### Setup

- **Target artifacts**:
  - `paper/IEEE_JOURNAL_ENGLISH.tex`
  - `paper/IEEE_JOURNAL_ENGLISH.pdf`
  - `paper/CLAIM_AUDIT_20260420.md`
  - `scripts/infer_yolo_tiled.py`
  - `scripts/evaluate_bbox_intervals.py`
  - `tests/test_evaluation_regressions.py`
  - `scripts/generate_ieee_journal_figures.py`
- **Reviewer mode**:
  - delegated external reviewer via `gpt-5.4`
  - `reasoning_effort=xhigh`
  - `REVIEWER_DIFFICULTY=nightmare`
  - `HUMAN_CHECKPOINT=false`
- **Supersession note**:
  - the earlier 2026-04-23 English-paper pass recorded below should now be read as a historical intermediate state;
  - the current preferred English artifact is the later PDFTeX English-only paper, not the earlier XeLaTeX+CJK mixed-font version with Chinese glosses.

### External Review Progression

- **Round 1**: broader score `4.0/10`, intended target `8.6/10`, verdict `strong but not fully frozen`
  - main gaps: `track_hint_id` did not fully enforce the paper's same-track recovery claim; `hard_1/2/3` subdivision still depended on exact float sentinels; the claim audit still foregrounded old markdown artifacts; the figure ladder still contained hard-coded numbers; the English paper still looked non-standard under real IEEE expectations
- **Round 2**: broader score `4.8/10`, intended target `9.2/10`, verdict `READY` for the intended supervisor-facing case-study target
  - remaining issues: mostly documentation supersession, artifact-freeze hygiene, and optional package cleanup only

### Changes Made

- Updated `scripts/infer_yolo_tiled.py` so any detection with `track_hint_id` can attach only to the hinted track during association.
- Added a regression test that verifies hinted local recoveries still bind to the correct track under both greedy association modes even when track order is reversed.
- Reworked `scripts/evaluate_bbox_intervals.py` so `group 17 hard_1/2/3` are derived from label identity (`group=17`, `subset=difficult`, `target_present=1`) instead of exact float boundaries.
- Added a direct regression test for the `hard_1/2/3` subdivision logic.
- Updated `scripts/generate_ieee_journal_figures.py` so the performance ladder loads actual experiment JSON metrics instead of hard-coded values, and switched the figure typography to a consistent sans-serif style.
- Rebuilt `paper/IEEE_JOURNAL_ENGLISH.tex` as a PDFTeX English-only artifact:
  - removed the English-paper Chinese glosses and the mixed XeLaTeX/CJK font stack;
  - switched the English artifact to a Times-like `mathptmx` setup;
  - kept `paper/REPORT_XELATEX.tex` as the separate XeLaTeX/CJK advisor-facing manuscript.
- Updated `paper/CLAIM_AUDIT_20260420.md` so the current canonical audited artifacts are the two LaTeX papers, while markdown exports are explicitly labeled synchronized legacy copies.

### Verification

- `python -m unittest discover -s tests -v` completed successfully with `8` passing tests.
- `.venv/bin/python scripts/generate_ieee_journal_figures.py` completed successfully.
- `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` completed successfully in `paper/`.
- `pdfinfo paper/IEEE_JOURNAL_ENGLISH.pdf` reports:
  - valid PDF
  - `11` letter pages
  - `4387745` bytes
- `pdffonts paper/IEEE_JOURNAL_ENGLISH.pdf` shows embedded `NimbusRomNo9L` / `NimbusMonL` and math fonts, with no Type 3 fonts and no CJK font stack in the English artifact.

### Verdict

- **Supports request?** Yes. This pass closed the remaining code-paper integrity issue, hardened the interval evaluator, reduced IEEE-style font risk in the English paper, and moved the intended supervisor-facing case-study package to `READY`.
- **Claim boundary**: preserved. No audited experiment claims changed; this pass hardened implementation semantics, artifact provenance, figure sourcing, and manuscript typography/presentation.

## Experiment: Focused IEEE Course-Paper Readability And Packaging Pass

**Date**: 2026-04-23  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Run a focused paper-only `/auto-review-loop` on `paper/IEEE_JOURNAL_ENGLISH.tex`, then optimize the final English manuscript for the intended supervisor-facing course-paper target without changing any audited experiment claims.

### Setup

- **Target artifact**:
  - `paper/IEEE_JOURNAL_ENGLISH.tex`
  - `paper/IEEE_JOURNAL_ENGLISH.pdf`
- **Focused user priorities**:
  - tighten the abstract and academic wording
  - foreground the three main ideas: resolution-adaptive dual branch, history-gated motion re-detection, layered evaluation
  - add Chinese glosses for route codes such as `R033` / `R034`
  - strengthen negative ablations and the `hard_3` gain story (`0.310 -> 0.560`)
  - add a clearer process figure, a dedicated `hard_3` comparison chart, and a dedicated failure-case analysis block
  - keep IEEE single-column layout, but make the paper read more like a polished course mini-paper
- **Reviewer mode**:
  - delegated external reviewer via `gpt-5.4`
  - `reasoning_effort=xhigh`
  - `HUMAN_CHECKPOINT=false`

### External Review Progression

- **Round 1**: score `8.5/10`, verdict `ALMOST`
  - main gaps: abstract still too dense, three-idea thesis not crisp enough, Chinese route glosses missing, failure analysis not separated enough, `hard_3` story still under-visualized
- **Round 2**: score `9.3/10`, verdict `READY`
  - remaining issues: mostly optional polish only, especially trimming the exact-video emphasis and adding one more preserved failure visual

### Changes Made

- Rewrote `paper/IEEE_JOURNAL_ENGLISH.tex` so the opening now leads with exactly three ideas:
  - resolution-adaptive RGB dual branch
  - history-gated motion re-detection
  - layered evaluation plus failure analysis
- Tightened the abstract and removed the long exact-video provenance detail from the abstract, leaving the clean `hard_3` gain and negative-ablation takeaway up front.
- Added Chinese glosses for route codes and key shorthand directly into the English manuscript:
  - `R033 = 历史引导局部重检`
  - `R034 = 历史门控运动重检`
  - `hard_3 = 最难低分辨率片段`
- Updated `scripts/generate_ieee_journal_figures.py` and regenerated:
  - `paper/figures/method_overview.pdf`
  - `paper/figures/method_overview.png`
  - `paper/figures/hard3_gain.pdf`
  - `paper/figures/hard3_gain.png`
- Inserted the new `hard3_gain` figure into the clean-results section and reworked the process figure so it now shows the end-to-end flow plus layered evaluation more clearly.
- Reframed the clean ablation table around negative evidence, explicitly including IR late validation, MOG2, and score-hysteresis tracking.
- Added a dedicated `Failure-case analysis` subsection with:
  - a compact failure-summary table
  - the preserved `group 01` remaining-miss panel moved into that subsection
- Added a practical deployment-note subsection and sharpened the discussion of why infrared fusion was ineffective here.
- Switched the final English artifact to XeLaTeX while preserving `IEEEtran` single-column layout so the Chinese glosses render cleanly.
- Updated `review-stage/AUTO_REVIEW.md` and `review-stage/REVIEW_STATE.json` to record the focused paper-only loop.

### Verification

- `.venv/bin/python scripts/generate_ieee_journal_figures.py` completed successfully.
- `latexmk -xelatex -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` completed successfully.
- `pdfinfo paper/IEEE_JOURNAL_ENGLISH.pdf` reports:
  - valid PDF
  - `12` letter pages
  - `1579911` bytes
- `pdffonts paper/IEEE_JOURNAL_ENGLISH.pdf` shows embedded Charter / Noto CJK fonts.
- `pdftotext paper/IEEE_JOURNAL_ENGLISH.pdf` confirms the new route glosses, `Failure-case analysis`, `Practical deployment note`, and the stronger IR-negative wording appear in the final PDF.

### Verdict

- **Supports request?** Yes. The focused paper-only pass closed the remaining presentation gaps for the intended course-paper target and raised the external review outcome to `9.3/10`, `READY`.
- **Claim boundary**: preserved. This pass changed writing, figure packaging, notation readability, and layout only; no audited metrics or evidence boundaries were altered.

## Experiment: IEEE Journal English Formatting Hardening

**Date**: 2026-04-22  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Improve the final `paper/IEEE_JOURNAL_ENGLISH.tex` submission artifact for IEEE-style formatting quality, focusing on front-matter polish and PDF/font compliance rather than any new scientific content.

### Setup

- **Target artifact**:
  - `paper/IEEE_JOURNAL_ENGLISH.tex`
  - `paper/IEEE_JOURNAL_ENGLISH.pdf`
- **Primary formatting issues identified before edits**:
  - manual title line break in the `\title{...}` field
  - bare single-line author block with no manuscript-note footnotes
  - Type 3 fonts carried into the compiled paper through `method_overview`, `performance_ladder`, and `route_tradeoffs`
  - one especially dense clean-frontier table

### Changes Made

- Updated `scripts/generate_ieee_journal_figures.py` so matplotlib exports the quantitative/method figures with TrueType-friendly font settings:
  - `pdf.fonttype = 42`
  - `ps.fonttype = 42`
  - `svg.fonttype = none`
- Regenerated:
  - `paper/figures/method_overview.pdf`
  - `paper/figures/method_overview.png`
  - `paper/figures/performance_ladder.pdf`
  - `paper/figures/performance_ladder.png`
  - `paper/figures/route_tradeoffs.pdf`
  - `paper/figures/route_tradeoffs.png`
- Updated `paper/IEEE_JOURNAL_ENGLISH.tex`:
  - removed the manual title line break
  - replaced the bare author line with a more formal manuscript-note footnote structure
  - reduced the clean-frontier table to `\scriptsize`
  - embedded the regenerated PNG versions of the three quantitative/method figures to avoid Type 3 font carry-through in the final combined PDF

### Verification

- `.venv/bin/python scripts/generate_ieee_journal_figures.py` completed successfully.
- `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` completed successfully.
- `pdffonts paper/figures/method_overview.pdf` and the other regenerated standalone figure PDFs now report `CID TrueType` instead of `Type 3`.
- `pdffonts paper/IEEE_JOURNAL_ENGLISH.pdf` confirms the compiled manuscript no longer contains Type 3 figure fonts.
- Remaining compile warnings are minor only:
  - one float-only text-page warning
  - one underfull alignment warning on the widest clean-frontier table

### Verdict

- **Supports request?** Yes. The current English IEEE manuscript is materially cleaner as a final submission artifact and avoids the earlier PDF-font compliance risk.
- **Claim boundary**: preserved. This pass changed formatting, front matter, and figure embedding only; no experimental numbers or scientific claims were altered.

## Experiment: Nightmare Auto-Review Integrity Sync And Packaging Freeze

**Date**: 2026-04-22  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Run a fresh nightmare-rigor `/auto-review-loop`, automatically apply every feasible repo-local integrity/package fix, and stop only when the intended supervisor-facing case-study target is no longer blocked by substantive local flaws.

### Setup

- **Reviewer mode**:
  - delegated external reviewer via `gpt-5.4`
  - `reasoning_effort=xhigh`
  - `REVIEWER_DIFFICULTY=nightmare`
  - `HUMAN_CHECKPOINT=false`
- **Starting state**:
  - current LaTeX manuscripts already reflected the novelty/related-work polish from `2026-04-21`
  - live markdown/export artifacts and current review state still reflected older continuity/package assumptions
- **Previous completed loop preserved at**:
  - `review-stage/AUTO_REVIEW_20260421_170539.md`
  - `review-stage/REVIEW_STATE_20260421_170539.json`

### External Review Progression

- **Round 1**: overall `5.2/10`, verdict `NOT READY`; intended submission `8.4/10`, verdict `ALMOST`
  - main issue: corrected continuity source-of-truth was still inconsistent across current artifacts
- **Round 2**: overall `6.8/10`, verdict `NOT READY`; intended submission `8.9/10`, verdict `ALMOST`
  - main issue: live markdown/export artifacts and pipeline summary still lagged behind the fixed LaTeX papers
- **Round 3**: overall `7.4/10`, verdict `NOT READY`; intended submission `9.2/10`, verdict `READY`
  - main conclusion: remaining blockers are mostly irreducible scope/novelty limits; further repo-local work is optional polish only

### Changes Made

- Synchronized corrected continuity claims across:
  - `paper/IEEE_JOURNAL_ENGLISH.tex`
  - `paper/REPORT_XELATEX.tex`
  - `paper/REPORT_DRAFT.md`
  - `paper/REPORT_FINAL.md`
  - `paper/CLAIM_AUDIT_20260420.md`
  - `idea-stage/docs/research_contract.md`
  - `review-stage/RESEARCH_REVIEW.md`
  - `refine-logs/PIPELINE_SUMMARY.md`
  - `findings.md`
- Created official corrected-continuity eval dirs for the history-based clean routes:
  - `experiments/exp-20260422-r033-contfix-eval/`
  - `experiments/exp-20260422-r034-contfix-eval/`
- Added compact R034 component-ablation rows to the papers and audited them in `paper/CLAIM_AUDIT_20260420.md`.
- Strengthened exact-video provenance wording so the early `R023b + R030` story explicitly states that `9842 / 10906` final boxes are bridge-added support, not detector-native generalization.
- Added integrity guardrails:
  - `tests/test_evaluation_regressions.py` for persistence semantics, contiguous-fragment counting, and provenance buckets
  - `tests/test_claim_consistency.py` for stale-claim regression in current preferred/live artifacts
- Refactored `scripts/infer_yolo_tiled.py` so provenance/source summaries are generated through shared helpers rather than duplicated ad hoc counters.
- Regenerated `paper/REPORT_FINAL.html` and `paper/REPORT_FINAL.pdf` from the synced markdown source.
- Updated `review-stage/AUTO_REVIEW.md` and `review-stage/REVIEW_STATE.json` to record this fresh three-round loop.

### Verification

- `python -m unittest discover -s tests -v` completed successfully with `6` passing tests.
- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` completed successfully.
- `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` completed successfully.
- `.venv/bin/python scripts/export_report_pdf.py --input paper/REPORT_FINAL.md --html paper/REPORT_FINAL.html --pdf paper/REPORT_FINAL.pdf` completed successfully:
  - `14` pages
  - `1415687` bytes

### Verdict

- **Supports request?** Yes. The fresh nightmare-rigor auto-review loop found and closed the remaining substantive repo-local integrity/package mismatches, and the workspace is now effectively ready for the intended supervisor-facing undergraduate case-study submission target.
- **Claim boundary**: preserved. No new experimental claims were introduced; this pass synchronized existing source-of-truth metrics, tightened packaging, and hardened regression coverage.

## Experiment: English IEEE Journal Manuscript Completion Pass

**Date**: 2026-04-21  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Resume the interrupted English IEEE journal manuscript run and complete a full `auto-paper-improvement-loop` on `paper/IEEE_JOURNAL_ENGLISH.tex`, bringing it from a strong internal-style draft to a more submission-like English IEEE case-study paper without changing any audited experimental claims.

### Setup

- **Base artifact at resume time**:
  - `paper/IEEE_JOURNAL_ENGLISH.tex`
  - `paper/IEEE_JOURNAL_ENGLISH.pdf`
- **Preserved resume snapshot**:
  - `paper/IEEE_JOURNAL_ENGLISH_resume_round0_20260421_143942.tex`
  - `paper/IEEE_JOURNAL_ENGLISH_resume_round0_20260421_143942.pdf`
- **Round-1 archive**:
  - `paper/IEEE_JOURNAL_ENGLISH_round1_20260421_1453.tex`
  - `paper/IEEE_JOURNAL_ENGLISH_round1_20260421_1453.pdf`
- **Final round-2 archive**:
  - `paper/IEEE_JOURNAL_ENGLISH_round2_20260421_1459.tex`
  - `paper/IEEE_JOURNAL_ENGLISH_round2_20260421_1459.pdf`
- **Evidence used to preserve claim fidelity**:
  - `paper/CLAIM_AUDIT_20260420.md`
  - `idea-stage/docs/research_contract.md`
  - `findings.md`
  - `review-stage/RESEARCH_REVIEW.md`

### External Review Progression

- **Round 1**: `6/10`, verdict `Almost`
  - main issues: manuscript still sounded too much like an internal route log; method details were under-specified; clean split and application results were mixed too tightly.
- **Round 2 re-review**: `7/10`, verdict `Almost`
  - remaining issues: association / NMS / local motion search still needed more explicit archival-paper specification; availability statement needed to be phrased more formally for an external reader.

### Changes Made

- Rewrote the abstract, introduction, discussion, and conclusion so the clean temporal-split contribution leads the paper and the exact-video study is clearly secondary.
- Reduced project-history phrasing by replacing much of the route-centric tone with neutral paper-language while keeping repository identifiers as shorthand rather than as the primary subject of sentences.
- Added a key-terms / shorthand table covering `R010`, `R033`, `R034`, `R020-R017`, `R023b+R030`, `hard_3`, clean temporal split, and exact-video calibration.
- Added an implementation-details / availability table covering:
  - temporal split policy,
  - detector training settings,
  - inference tiling and track-filter settings,
  - history-based recovery settings,
  - formal data/code availability wording.
- Split the experiments into cleaner blocks:
  - clean split progression,
  - clean frontier comparison,
  - targeted clean-split ablations,
  - application-oriented exact-video study.
- Replaced the previous mixed ladder table with separate clean-progression, clean-frontier, and application-summary tables.
- Added explicit archival-paper algorithm details:
  - NMS at IoU `0.45`,
  - score-aware greedy association cost,
  - 70-pixel match radius and `1.15` motion-distance bonus,
  - `35`-pixel motion-gate rejection after `3` stable hits,
  - local motion search operator: 256x256 ROI, 25-pixel skip radius, threshold `8`, morphological cleanup, connected-component selection, area range `2` to `500`, and detector-backed track-size reuse.
- Added seed information (`7`) to the implementation table.

### Verification

- `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` completed successfully.
- `pdfinfo` reports:
  - valid PDF,
  - `9` letter pages,
  - unencrypted,
  - `3962038` bytes.
- `pdftotext` confirms the rewritten abstract, clean temporal-split framing, and implementation-details additions are present in the final PDF.
- `pdffonts` shows embedded Times/Courier-style body fonts and math fonts.
- `pdfimages -list` confirms all `5` qualitative panels remain embedded.
- Remaining warnings are minor only:
  - max overfull `hbox` `6.21146 pt`,
  - small float-placement / float-only-page warnings,
  - no undefined references or compile-stopping errors.

### Verdict

- **Supports request?** Yes. The repository now contains a substantially more complete English IEEE-style paper artifact:
  - `paper/IEEE_JOURNAL_ENGLISH.tex`
  - `paper/IEEE_JOURNAL_ENGLISH.pdf`
- **Claim boundary**: preserved. This pass changed writing quality, structure, self-containedness, and reproducibility wording only; it did not change any audited metrics or collapse the clean / exact-video / postprocessed evidence hierarchy.

## Experiment: Chinese-Only IEEE Manuscript Pass

**Date**: 2026-04-21  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Remove the remaining Chinese-English mixed writing from the IEEE-style XeLaTeX paper and convert the manuscript into predominantly Chinese academic prose, while preserving all audited metrics and route boundaries.

### Setup

- **Base artifact**:
  - `paper/REPORT_XELATEX.tex`
  - `paper/REPORT_XELATEX.pdf`
- **Preserved round-0 snapshot**:
  - `paper/REPORT_XELATEX_round0_before_chinese_unify_20260421_133258.tex`
  - `paper/REPORT_XELATEX_round0_before_chinese_unify_20260421_133258.pdf`
- **New timestamped archive**:
  - `paper/REPORT_XELATEX_20260421_133920.tex`
  - `paper/REPORT_XELATEX_20260421_133920.pdf`
- **Constraint**:
  - use Chinese throughout except necessary proper nouns, route names, metric abbreviations, model names, and bibliography titles.

### Changes Made

- Converted section titles from English into Chinese.
- Converted `Abstract`, `Index Terms`, table labels, figure labels, and references label into Chinese-facing IEEE output.
- Rewrote mixed Chinese-English sentences in the abstract, introduction, methods, results, discussion, conclusion, tables, and figure captions into mostly Chinese academic phrasing.
- Retained only necessary technical names such as `RGB`, `IR`, `YOLO`, `ByteTrack`, `IoU`, `F1`, `CVAT`, `R033`, and `R034`.
- Kept all route boundaries and audited headline metrics unchanged.

### Verification

- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` completed successfully.
- `pdfinfo` reports:
  - valid PDF,
  - `5` letter pages,
  - unencrypted,
  - `1068277` bytes.
- `pdftotext` confirms:
  - `摘要`,
  - `关键词`,
  - Chinese section titles,
  - Chinese table captions,
  - Chinese figure captions.
- Remaining warnings are minor XeLaTeX font fallback warnings only; there are no broken references, missing citations, or compile-stopping layout issues.

### Verdict

- **Supports request?** Yes. The current paper is now predominantly Chinese in wording and presentation, while still preserving necessary technical proper nouns.
- **Claim boundary**: preserved. This pass changed language and presentation only; no experimental evidence or conclusion scope changed.

## Experiment: IEEE Manuscript Fine-Polish Pass

**Date**: 2026-04-21  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Polish the existing IEEE-style XeLaTeX paper into a more advisor-ready short manuscript by tightening wording, reducing report-like / AI-like phrasing, and smoothing the late-paper layout without changing any audited claims.

### Setup

- **Base artifact**:
  - `paper/REPORT_XELATEX.tex`
  - `paper/REPORT_XELATEX.pdf`
- **Preserved round-0 snapshot**:
  - `paper/REPORT_XELATEX_round0_before_auto_polish_20260421_124931.tex`
  - `paper/REPORT_XELATEX_round0_before_auto_polish_20260421_124931.pdf`
- **New timestamped archive**:
  - `paper/REPORT_XELATEX_20260421_125315.tex`
  - `paper/REPORT_XELATEX_20260421_125315.pdf`
- **Evidence used to keep claim fidelity unchanged**:
  - `paper/CLAIM_AUDIT_20260420.md`
  - `idea-stage/docs/research_contract.md`
  - `findings.md`
  - `review-stage/RESEARCH_REVIEW.md`

### Changes Made

- Shortened the title so the main methodological contribution stays in the title, while deployment/demo scope remains in the abstract and route-boundary table.
- Rewrote the abstract, introduction, discussion, and conclusion in a more formal academic register.
- Replaced several conversational or report-like phrases with tighter manuscript wording, especially around claim boundaries, limitations, and project value.
- Kept all headline metrics and route distinctions unchanged:
  - `R034` remains the strongest clean center/presence and `group 17 hard_3` recall route;
  - `R033` remains the slightly best clean strict-IoU@0.5 route;
  - `R020/R023b/R030` remain scoped as exact-video deployment/demo layers.
- Switched the monospaced font to `Noto Sans Mono CJK SC` and shortened the longest limitation label to remove the previous underfull-hbox hotspot.
- Converted the preserved failure-case panel to a single-column figure so the late-paper visual rhythm is less float-heavy.

### Verification

- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` completed successfully.
- `pdfinfo` reports:
  - valid PDF,
  - `6` letter pages,
  - unencrypted,
  - `1062474` bytes.
- `pdftotext` confirms the updated title, revised abstract, and tightened concluding wording are present in the generated PDF.
- No missing references, missing citations, or broken figures remain.
- Remaining warnings are minor IEEE/XeLaTeX font fallback and float-placement warnings only; they do not affect correctness or claim fidelity.

### Verdict

- **Supports request?** Yes. The paper now reads more like a short IEEE-style manuscript that can be handed directly to the advisor.
- **Claim boundary**: preserved. This pass tightened writing and layout only; no experimental evidence or result scope changed.

## Experiment: IEEE-Style XeLaTeX Conference Pass

**Date**: 2026-04-21  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Convert the existing XeLaTeX advisor report into a true IEEE-style two-column paper while preserving all audited experimental claims and the clean / deployment / demo boundary.

### Setup

- **Base artifact**:
  - `paper/REPORT_XELATEX.tex`
  - `paper/REPORT_XELATEX.pdf`
- **Evidence used to preserve claim fidelity**:
  - `paper/CLAIM_AUDIT_20260420.md`
  - `idea-stage/docs/research_contract.md`
  - `refine-logs/EXPERIMENT_LOG.md`
  - `findings.md`
  - `review-stage/RESEARCH_REVIEW.md`
  - `review-stage/METHOD_SCAN_R033_20260420.md`
- **New class asset**:
  - `paper/IEEEtran.cls`
- **Timestamped archive**:
  - `paper/REPORT_XELATEX_20260421_112538.tex`
  - `paper/REPORT_XELATEX_20260421_112538.pdf`

### Changes Made

- Replaced the earlier `ctexart`-style cover-page report with an `IEEEtran` two-column XeLaTeX paper.
- Removed the title page, table of contents, and decorative report boxes that looked more like a lab hand-in than a conference-style manuscript.
- Added paper-style structure:
  - `Abstract` and `Index Terms`;
  - `Introduction`;
  - `Related Work and Positioning`;
  - `Dataset and Evaluation Protocol`;
  - `Method`;
  - `Results`;
  - `Discussion and Limitations`;
  - `Reproducibility and Evidence Map`;
  - `Conclusion`;
  - formal numeric references.
- Added explicit citations for SAHI, ByteTrack, detection-history-aware bird tracking, Tracktor, MOG2 background modeling, ESM-YOLO, and YOLOMG so the survey section now reads like a real paper rather than uncited notes.
- Kept all headline numbers unchanged from the claim audit.

### Verification

- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` completed successfully on the local `IEEEtran.cls`.
- `pdfinfo` reports:
  - valid PDF,
  - `6` pages,
  - letter size,
  - unencrypted,
  - size about `1.07 MB`.
- `pdftotext` finds:
  - `R034`, `R033`, `R020`, `R023b`, `R030`,
  - `hard_3`,
  - `continuity`,
  - `Reproducibility`.
- `pdfimages -list` confirms all `5` qualitative panels remain embedded.
- Remaining compile issues are minor typography warnings only; there are no fatal errors, missing references, or broken figures.

### Verdict

- **Supports request?** Yes. The main report is now a true IEEE-style XeLaTeX paper suitable for advisor submission.
- **Claim boundary**: preserved. This pass changed presentation, structure, and citation rigor, but not experimental evidence or route scope.

## Experiment: XeLaTeX Advisor Report Polish

**Date**: 2026-04-20  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Satisfy the explicit request for an XeLaTeX-written, visually polished, detailed, rigorous, advisor-ready report while preserving the existing audited claim boundaries.

### Setup

- **Input evidence**:
  - `paper/REPORT_FINAL.md`
  - `paper/CLAIM_AUDIT_20260420.md`
  - `review-stage/RESEARCH_REVIEW.md`
  - `idea-stage/docs/research_contract.md`
  - `refine-logs/EXPERIMENT_LOG.md`
  - `experiments/exp-20260419-r013-qualitative-packaging/`
- **Installed TeX toolchain**:
  - `texlive-xetex`
  - `texlive-lang-chinese`
  - `latexmk`
  - `texlive-fonts-recommended`
- **Main source**: `paper/REPORT_XELATEX.tex`
- **Main PDF**: `paper/REPORT_XELATEX.pdf`
- **Timestamped archive**:
  - `paper/REPORT_XELATEX_20260420_230942.tex`
  - `paper/REPORT_XELATEX_20260420_230942.pdf`
- **State marker**: `paper/PAPER_IMPROVEMENT_STATE.json`

### Changes Made

- Rewrote the final Markdown report into a true XeLaTeX submission artifact rather than a direct Markdown conversion.
- Added a formal cover page with advisor-facing one-page summary.
- Preserved the clean / detector-level deployment / postprocessed demo claim boundary in a highlighted `Claim Boundary` box.
- Reorganized method and results into LaTeX tables, colored summary boxes, equations for precision/recall/F1, and a reproducibility evidence table.
- Embedded all five qualitative comparison panels from `experiments/exp-20260419-r013-qualitative-packaging/`.
- Kept headline claims unchanged from the audited report:
  - R034 clean center/presence/hard-case recall highlight.
  - R033 as the slightly better clean strict-IoU@0.5 route.
  - R020/R023b/R030 only as exact-video deployment/demo refinements.

### Verification

- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` completed successfully.
- `pdfinfo` reports A4, `17` pages, unencrypted PDF, about `1.1 MB`.
- `pdftotext` finds the title, `给导师的一页结论`, `Claim Boundary`, `R034`, `R030`, `局限性`, `参考方法`, and headline metrics `0.919 / 0.560 / 0.938`.
- `pdfimages -list` finds all `5` qualitative panel images embedded.
- Compile log has no fatal errors or undefined references; the only remaining overfull box is `0.82458 pt`, below the fix threshold.

### Verdict

- **Supports request?** Yes. The current advisor-facing artifact is now the XeLaTeX version: `paper/REPORT_XELATEX.pdf`.
- **Claim boundary**: preserved. No experimental number was changed; the XeLaTeX pass is a presentation and rigor polish over already-audited metrics.

## Experiment: Auto Paper Improvement Polish

**Date**: 2026-04-20  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Apply the project-local `/auto-paper-improvement-loop` workflow to the already frozen Markdown supervisor report, making it more self-contained, polished, and submission-ready without changing experimental claims.

### Setup

- **Pre-polish Markdown snapshot**: `paper/REPORT_FINAL_round0_before_auto_polish_20260420_225102.md`
- **Pre-polish PDF snapshot**: `paper/REPORT_FINAL_round0_before_auto_polish_20260420_225102.pdf`
- **Updated source report**: `paper/REPORT_FINAL.md`
- **Updated HTML export**: `paper/REPORT_FINAL.html`
- **Updated PDF export**: `paper/REPORT_FINAL.pdf`
- **Timestamped polished archive**:
  - `paper/REPORT_FINAL_20260420_225433.md`
  - `paper/REPORT_FINAL_20260420_225433.html`
  - `paper/REPORT_FINAL_20260420_225433.pdf`
- **Improvement log**: `paper/PAPER_IMPROVEMENT_LOG.md`
- **Export script**: `scripts/export_report_pdf.py`

### Changes Made

- Added a front-page `提交摘要` for supervisor-facing readability.
- Added a four-point contribution summary aligned with the original `TASK.txt`.
- Expanded the evaluation protocol with explicit definitions for center match, IoU match, precision/recall/F1, presence FPR, and corrected fragments.
- Added a reproducibility/evidence-entry table linking the report to the contract, experiment log, claim audit, R034 evidence, R030 evidence, qualitative panels, and export script.
- Added a limitations section that records the clean `hard_3` remaining gap, exact-video deployment assumptions, IR limitations, and the negative R035/R036/R037 closure probes.
- Added a compact reference-method table for SAHI, YOLO, ByteTrack, detection-history-aware association, Tracktor, classical background modeling, and RGB-IR fusion.
- Hardened the PDF export CSS so long paths and method names wrap inside A4 tables.

### Result

- Re-exported `paper/REPORT_FINAL.pdf`.
- PDF validation:
  - `pdfinfo`: valid A4 PDF, `14` pages, unencrypted.
  - `pdftotext`: title, `提交摘要`, `R034`, `R030`, `局限性`, and `参考方法` are present.
  - `pdfimages -list`: all 5 qualitative panel images are embedded.
- File size: `1414532` bytes.

### Verdict

- **Supports request?** Yes. The report is now more polished, self-contained, and directly supervisor-facing.
- **Claim boundary**: preserved. No experimental number was changed; the clean / deployment / postprocessed distinction remains explicit.

## Experiment: Final Report Artifact Freeze

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Enter the final report-writing stage requested by `TASK.txt` and freeze the audited Chinese report into a clear submission entry.

### Setup

- **Source report**: `paper/REPORT_DRAFT.md`
- **Claim audit**: `paper/CLAIM_AUDIT_20260420.md`
- **Fixed final report**: `paper/REPORT_FINAL.md`
- **Timestamped archive**: `paper/REPORT_FINAL_20260420_223348.md`
- **HTML export**: `paper/REPORT_FINAL.html`
- **PDF export**: `paper/REPORT_FINAL.pdf`
- **Timestamped HTML export**: `paper/REPORT_FINAL_20260420_224002.html`
- **Timestamped PDF export**: `paper/REPORT_FINAL_20260420_224002.pdf`
- **System-font HTML export**: `paper/REPORT_FINAL_20260420_224347.html`
- **System-font PDF export**: `paper/REPORT_FINAL_20260420_224347.pdf`
- **Export script**: `scripts/export_report_pdf.py`
- **Pipeline summary**: `refine-logs/PIPELINE_SUMMARY.md`
- **Timestamped pipeline summary**: `refine-logs/PIPELINE_SUMMARY_20260420_223348.md`

### Result

- The final report includes the required complex-background small-target survey, method description, experimental result tables, qualitative panels, and analysis.
- Initially, before sudo access was available, the missing export stack was installed into `.venv`: `markdown`, `weasyprint`, and `pypdf`.
- After sudo access was available, installed system export helpers with `apt`: `pandoc`, `fonts-noto-cjk`, and `poppler-utils`.
- Added a reusable WeasyPrint export script that uses available Windows-side Chinese fonts, then exported both HTML and PDF.
- The exported PDF has `11` pages, size about `1.4 MB`; a text-extraction sanity check found the Chinese title and `R034`.
- The pipeline summary now marks final report freezing and PDF export as complete.
- The final report leads with `R034` as the clean research highlight while preserving the metric-specific boundary that `R033` is slightly better on clean strict IoU@0.5.
- The deployment/demo route is still explicitly scoped: `R020-R017` for detector-level exact-video behavior, `R023b` for one-drone motion-bridged selected dense continuity, and `R030` for final visual box calibration.

### Verdict

- **Supports request?** Yes. The report-writing phase now has final Markdown, HTML, and PDF artifacts ready for review/submission.
- **Recommended action**: preserve the claim-boundary wording during oral presentation or any future formatting changes.

## Experiment: R037 Motion-Center Detector-Size Borrow Probe

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Test one final narrow clean-mainline hypothesis after R036: if local detector refinement cannot fully replace motion rows, maybe it can still donate a better width/height prior while keeping the motion-derived center fixed.

### Motivation

- `R034`/`R036` showed the same remaining pattern on `group 17`: motion rows help center recall, but matched `track_motion` rows have much weaker box quality than detector rows.
- `R036` failed because no `track_motion_detector` rows survived into the final matched outputs, suggesting the full-box replacement criterion was too strict.
- A final bounded hypothesis was therefore: borrow only detector-estimated `w/h` near the motion center, without asking detector ROI refinement to also win the center decision.

### Setup

- **Patched script temporarily tested then reverted**: `scripts/infer_yolo_tiled.py`
- **Targeted probe**: `experiments/exp-20260420-r037-g17-motion-sizeborrow/`
- **Evaluation artifact**: `experiments/exp-20260420-r037-g17-motion-sizeborrow-eval/`
- **Comparator**: `R034` and `R036` on the same targeted `group 17` clean probe

### Changes Tested

- Added a temporary `track_motion` fallback path that tried to borrow detector-estimated width/height around the selected motion center while keeping the motion center fixed.
- Ran the same targeted `group 17` probe settings as `R036`, only adding the size-borrow behavior.
- Reverted the code change after evaluation because it produced no real gain.

### Results

Targeted `group 17` metrics stayed exactly unchanged versus `R036`:

| Route | Center F1 @30 px | IoU@0.5 F1 | Presence F1 / FPR | hard_3 F1 | Verdict |
|-------|-----------------:|-----------:|------------------:|----------:|---------|
| R034 clean reference | `0.8378` | `0.7484` | `0.8525 / 0.0093` | `0.5600` | keep |
| R036 motion-guided detector refine | `0.8378` | `0.7484` | `0.8525 / 0.0093` | `0.5600` | tie / negative |
| R037 detector-size borrow | `0.8378` | `0.7484` | `0.8525 / 0.0093` | `0.5600` | tie / negative |

Additional audit:

- final source breakdown was `detector=348`, `track_motion=25`, `track_motion_size_borrow=1`
- only one borrowed-size row survived into the final outputs
- interval audit on full-video `group 17 hard_3` stayed fixed at precision `1.0000`, recall `0.3889`, F1 `0.5600`
- the targeted clean probe still matched `R036` exactly at `tp=328`, `fp=28`, `fn=99`

### Verdict

- **Supports request?** No. The last plausible motion-row box-quality tweak was tested and produced no measurable gain.
- **Key takeaway**: under the current detector evidence, even detector-assisted size borrowing does not move the clean frontier. This further supports the existing stop condition: without new detector evidence, the repo is locally saturated for honest clean-mainline metric chasing.
- **Recommended action**: keep `R034`/`R033` as the clean method ladder, keep `R020/R023b/R030` as qualified deployment/demo routes, and do not promise honest `100%` clean detection+tracking from the current weights.

## Experiment: R036 Motion-Guided Detector Refinement Closure Probe

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Try the one remaining reviewer-approved clean-mainline improvement path after R034: let motion find the candidate center, then ask the detector to refine the box locally instead of trusting motion-only recovery.

### Motivation

- Fresh code/source audit showed that `R034` track-motion rows are center-useful but box-weak, especially on `group 17`.
- The first R035 size-reference follow-up improved motion-row IoU only marginally and did not move headline metrics, suggesting the remaining issue is candidate quality rather than width/height alone.
- External review recommended exactly one more honest algorithm attempt: local detector verification on top of the selected motion candidate, then stop metric chasing if it fails.

### Setup

- **Patched script**: `scripts/infer_yolo_tiled.py`
- **New logic**:
  - fixed the latent `track_hint_id` bug in `predict_track_redetections()`;
  - added optional route-level provenance export (`source_breakdown`, per-track `source_counts`);
  - added `--track-motion-detector-refine` plus local detector-ROI refinement knobs.
- **Targeted probe**: `experiments/exp-20260420-r036-g17-motion-detrefine/`
- **Evaluation artifact**: `experiments/exp-20260420-r036-g17-motion-detrefine-eval/`
- **Comparator**: clean `R034` and the negative R035 size-reference probe.

### Changes Made

- `predict_track_motion_redetections()` can now run a detector ROI around the selected motion center and emit a detector-refined box (`source=track_motion_detector`) when a local detector box lands within a tight radius.
- `predict_track_redetections()` now keeps the correct per-track `track_hint_id` instead of leaking the stale outer-loop track id.
- `summary.json` now exports per-route source counts, and each track in `tracks.json` now records `source_counts`.

### Results

Group `17` targeted clean-probe metrics:

| Route | Center F1 @30 px | IoU@0.5 F1 | Presence F1 / FPR | hard_3 F1 | Verdict |
|-------|-----------------:|-----------:|------------------:|----------:|---------|
| R034 clean reference | `0.8378` | `0.7484` | `0.8525 / 0.0093` | `0.5600` | keep |
| R035 size-reference only | `0.8367` | `0.7474` | `0.8525 / 0.0093` | `0.5600` | negative |
| R036 motion-guided detector refine | `0.8378` | `0.7484` | `0.8525 / 0.0093` | `0.5600` | tie / negative |

Source-quality audit on the R036 targeted probe:

- `detector`: matched `305`, mean IoU `0.8179`, mean center distance `1.199`
- `track_motion`: matched `23`, mean IoU `0.3893`, mean center distance `6.647`
- no surviving `track_motion_detector` rows made it into the final matched outputs

### Verdict

- **Supports request?** Partially. The code path is sensible and worth testing, but it does **not** produce a real clean-mainline gain.
- **Key takeaway**: the remaining `group 17 hard_3` gap is now detector-evidence-limited rather than motion-plumbing-limited. Once the local detector verify step also fails to improve final outputs, the clean route should be considered locally saturated under the current data/weights.
- **Recommended action**: stop further clean-mainline metric chasing in this repo unless new detector evidence is added through retraining or a genuinely new detector branch.

## Experiment: R035 Motion-Row Box-Reference Probe

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Improve the box quality of `R034` motion-redetection rows by referencing detector-backed track history instead of blindly reusing the most recent motion box size.

### Motivation

- In the promoted `R034` full run, `group 17` matched detector rows had mean IoU about `0.7585`, while matched `track_motion` rows were only about `0.3546`.
- This suggested a narrow box-quality fix might help strict IoU without disturbing the center-recall gains.

### Setup

- **Patched script**: `scripts/infer_yolo_tiled.py`
- **New knobs**:
  - `--track-motion-size-reference {last,last_detector,detector_median}`
  - `--track-motion-history-window`
- **Targeted probes**:
  - `experiments/exp-20260420-r035b-g17-motion-size-lastdet/`
  - `experiments/exp-20260420-r035b-g17-motion-size-detmed3/`
- **Evaluation artifacts**:
  - `experiments/exp-20260420-r035b-g17-motion-size-lastdet-eval/`
  - `experiments/exp-20260420-r035b-g17-motion-size-detmed3-eval/`

### Results

- `last_detector` reference matched the original `R034` group-17 center behavior but did not improve the clean objective.
- `detector_median(window=3)` slightly improved matched motion-row mean IoU on the targeted probe (`0.4052 -> 0.4264`), but headline metrics stayed flat or slightly worse:
  - center F1 `0.8367`
  - IoU@0.5 F1 `0.7474`
  - presence F1 `0.8525`
  - `hard_3` F1 `0.5600`

### Verdict

- **Supports request?** No positive metric lift.
- **Key takeaway**: size-only refinement is effectively exhausted. The remaining weakness is candidate/center quality, not just motion-box width/height.
- **Recommended action**: do not promote R035. Treat it as an honest negative follow-up that closes the “maybe it is only box sizing” hypothesis.

## Experiment: R034 History-Gated Motion Re-Detection

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Continue the algorithmic improvement loop after R033 by targeting the clean-route `group 17 hard_3` failure with a history-gated online redetection mechanism rather than another simple confidence or tracking-threshold sweep.

### Failure Diagnosis

- R033 improved full clean sampled center F1 to `0.9098`, but full-video `group 17 hard_3` stayed at F1 `0.3101`.
- A frame-level audit showed that the hard_3 track has correct detector hits at frames `3900`, `3910`, and `3930`, but R033 requires `track_redetect_min_track_hits=4`.
- Before local redetection is allowed, frame `3950` attaches a motion-inconsistent detector box about `57 px` from the GT center, poisoning later history-guided search.
- Therefore the useful change is not lower detector threshold alone; it is earlier history-guided redetection plus a motion-consistency gate to prevent one bad detector hit from steering the search region away from the drone.

### Setup

- **Patched script**: `scripts/infer_yolo_tiled.py`
- **Summary artifact**: `experiments/exp-20260420-r034-history-gated-motion-redetect-summary/README.md`
- **Recommended full run**: `experiments/exp-20260420-r034-history-gated-motion-redetect-full/`
- **Evaluation artifact**: `experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/`
- **Focused probes**:
  - `experiments/exp-20260420-r034-probe-g17-motionpred-baseline/`
  - `experiments/exp-20260420-r034-g17-motiongate-gap3/`
  - `experiments/exp-20260420-r034-g17-motiongate-gap6/`
  - `experiments/exp-20260420-r034-g17-motiongate-redetecthits3/`
  - `experiments/exp-20260420-r034-g17-motiongate-res30/`
  - `experiments/exp-20260420-r034-g17-redetecthits3-nogate/`

### Changes Made

- Added `prev_frame` to tracks so motion velocity can be normalized by sampled-step interval.
- Added `--normalize-motion-prediction` and `--max-motion-step`.
- Added `--motion-gate-min-hits` and `--motion-gate-max-residual` for optional association rejection when a candidate strongly disagrees with normalized track history.
- Lowered the R034 local motion redetection trigger to `track_redetect_min_track_hits=3` while preserving the rule that redetection candidates cannot create new tracks.

### Results

| Route | Center F1 @30 px | IoU@0.3 F1 | IoU@0.5 F1 | Presence F1 / FPR | Verdict |
|-------|-----------------:|-----------:|-----------:|------------------:|---------|
| clean R010 reference | `0.9016` | `0.8978` | `0.8733` | `0.9273 / 0.0093` | previous clean route |
| R033 history motion redetect | `0.9098` | `0.9060` | `0.8799` | `0.9285 / 0.0093` | best clean strict-IoU variant |
| R034 history-gated motion redetect | `0.9185` | `0.9111` | `0.8778` | `0.9396 / 0.0093` | best clean center/presence and hard_3 recall variant |

Group-wise center F1:

- group `01`: R033 `0.9804`, R034 `0.9804`
- group `17`: R033 `0.8074`, R034 `0.8378`
- group `21`: R033 `0.9414`, R034 `0.9370`

Full-video `group 17 hard_3` moved from F1 `0.3101` to `0.5600`, with precision `1.0000` and recall `0.3889`. Presence F1 improved from R033 `0.9285` to R034 `0.9396`, while no-target FPR stayed `0.0093`.

### Verdict

- **Supports request?** Yes. R034 improves clean sampled center/presence metrics and gives a clearer innovation story through history-gated motion consistency, not just threshold tuning.
- **Promote?** Promote R034 as the strongest clean center/presence and hard-case-recall variant. Keep R033 as the slightly better strict IoU@0.5 clean variant.
- **Claim boundary**: R034 does not replace R023b/R030 for deployment-demo continuity or final visual quality; it remains a clean online inference route and still has imperfect hard_3 recall.

## Experiment: R033 Literature-Guided History-Aware Local Re-Detection

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Search recent small-object detection/tracking methods, then implement an algorithm-side improvement that strengthens the clean detector-tracker route and improves novelty beyond plain tiled YOLO.

### Literature Trigger

- SAHI / slicing-aided inference: small/far objects benefit from sliced inference and fine-tuning.
- ByteTrack: low-score boxes can be useful when filtered through tracklet similarity.
- Tracking small birds with Adaptive SAHI and detection-history-aware association: for tiny fast objects, history can reduce candidate regions and improve association.
- Tracktor / tracking-by-detection: detector and track history can be reused for online target propagation.

### Setup

- **Patched script**: `scripts/infer_yolo_tiled.py`
- **Literature scan**: `review-stage/METHOD_SCAN_R033_20260420.md`
- **Summary artifact**: `experiments/exp-20260420-r033-history-guided-redetect-summary/README.md`
- **Recommended full run**: `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full/`
- **Evaluation artifact**: `experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/`
- **Ablation run**: `experiments/exp-20260420-r033-history-motion-redetect-full/`
- **Focused probes**:
  - `experiments/exp-20260420-r033-g17-hard3-sampled-redetect-r256/`
  - `experiments/exp-20260420-r033-g17-hard3-sampled-redetect-r384-loose/`
  - `experiments/exp-20260420-r033-g17-hard3-sampled-motion-r256/`

### Changes Made

- Added YOLO ROI redetection around predicted active-track positions.
- Added local motion redetection around predicted active-track positions.
- Added `track_size` motion-box mode: motion recovers the center, while previous detector box size supplies the box scale.
- Ensured history-guided redetection candidates cannot start new tracks if they fail to match an active track.

### Results

| Route | Center F1 @30 px | IoU@0.3 F1 | IoU@0.5 F1 | Presence F1 / FPR | Verdict |
|-------|-----------------:|-----------:|-----------:|------------------:|---------|
| clean R010 reference | `0.9016` | `0.8978` | `0.8733` | `0.9273 / 0.0093` | previous clean route |
| R033 component-box motion | `0.9098` | `0.8911` | `0.8668` | `0.9285 / 0.0093` | center positive, box negative |
| R033 track-size motion | `0.9098` | `0.9060` | `0.8799` | `0.9285 / 0.0093` | recommended |

Group-wise center F1 moved:

- group `01`: `0.9662 -> 0.9804`
- group `17`: `0.8074 -> 0.8074`
- group `21`: `0.9331 -> 0.9414`

Full-video `group 17 hard_3` stayed unchanged at `0.3101`. A clip-local sampled hard_3 motion probe reached center F1 `0.4539`, but this did not transfer to the full-video route.

### Verdict

- **Supports request?** Yes. R033 is a literature-guided algorithm-side improvement, not a final-video display postprocess.
- **Promote?** Promote as the new clean accuracy variant when the objective is sampled center/IoU F1, with a caveat that corrected continuity fragments worsen (`3.33 -> 5.67`) and hard_3 remains unsolved.
- **Claim boundary**: R033 improves clean sampled metrics mainly through groups `01` and `21`; it does not replace R023b/R030 for deployment-demo continuity or final visual quality.

## Experiment: R032 Detector-Tracker Hysteresis Probe

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Try to improve the algorithm itself, rather than only polishing final demo videos, by letting low-score detections extend established tracks while preventing them from starting new clutter tracks.

### Setup

- **Patched script**: `scripts/infer_yolo_tiled.py`
- **Summary artifact**: `experiments/exp-20260420-r032-hysteresis-summary/README.md`
- **Clean reference**: `experiments/exp-20260419-r010-hard3-c035_score/`
- **Comparable R032 full-video probes**:
  - `experiments/exp-20260420-r032-hysteresis-c025-start035-v2/`
  - `experiments/exp-20260420-r032-hysteresis-c030-start035/`
  - `experiments/exp-20260420-r032-hysteresis-c030-start035-mean055/`
  - `experiments/exp-20260420-r032-hysteresis-c035-start040/`
- **Focused group 17 probe**: `experiments/exp-20260420-r032-hysteresis-g17-c030-start035-gap5/`
- **New knobs**: `--min-new-track-score`, `--adaptive-min-new-track-score`

### Changes Made

- Added score hysteresis to tiled YOLO inference: low-score detections can still match active tracks, but unmatched detections below the new-track threshold are discarded instead of creating new tracks.
- Swept conservative variants around the clean R010 route with `adaptive_conf` in `0.25-0.35`, adaptive new-track threshold in `0.35-0.40`, and a stricter track mean-score option.
- Ran a focused `group 17` probe with longer `max_gap=5` to test whether the same mechanism improves the remaining hard_3 gap.

### Results

| Route | Center F1 @30 px | Precision | Recall | Group 17 F1 | Hard_3 F1 | Verdict |
|-------|-----------------:|----------:|-------:|------------:|----------:|---------|
| clean R010 reference | `0.9016` | `0.9494` | `0.8583` | `0.8074` | `0.3101` | keep |
| R032 `conf=0.25`, start `0.35` | `0.8964` | `0.9348` | `0.8610` | `0.7953` | `0.3101` | reject |
| R032 `conf=0.30`, start `0.35` | `0.8970` | `0.9383` | `0.8592` | `0.7964` | `0.3101` | reject |
| R032 `conf=0.30`, start `0.35`, mean `0.55` | `0.8987` | `0.9420` | `0.8592` | `0.8005` | `0.3101` | reject |
| R032 `conf=0.35`, start `0.40` | `0.9016` | `0.9494` | `0.8583` | `0.8074` | `0.3101` | tie |

The focused `group 17` gap-5 probe reached group `17` F1 `0.7995`, below the clean R010 group `17` F1 `0.8074`, and hard_3 stayed `0.3101`.

### Verdict

- **Supports request?** Partially: the algorithm was extended and tested, but the tested change did not improve the clean mainline.
- **Key takeaway**: the remaining `group 17 hard_3` weakness is not fixed by simple score hysteresis, lower adaptive thresholds, or a modestly longer association gap. These changes add clutter before they add meaningful hard_3 recall.
- **Recommended mainline**: keep clean R010 as the research mainline; keep R017/R020/R023b/R030 only under their existing deployment/demo qualifiers.

## Experiment: R030/R031 Feature-Aware Final Demo Refinement

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Keep the near-perfect center/presence behavior of the final R023b exact-video route, but push strict full-video box accuracy much closer to "almost perfect" by upgrading the R025 size-only calibration into a stronger feature-aware calibration.

### Setup

- **Input route**: `experiments/exp-20260420-r023b-r020-r017-global-motionbridge/`
- **Calibration script**: `scripts/fit_size_aware_box_calibration.py`
- **New calibrated run**: `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/`
- **Evaluation artifact**: `experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/`
- **Refined videos**: `experiments/exp-20260420-r031-r030-annotated-videos-refined/`
- **Fit policy**:
  - fit groups `17` and `21` from matched sampled-frame annotations;
  - keep group `01` unchanged;
  - keep each box center fixed and only recalibrate width/height;
  - fit on matches with `IoU >= 0.3`;
  - width family `log_w_quadratic`;
  - height family `log_w_log_h_cy`;
  - clamp per-box scale to `[0.60, 1.60]`.
- **Overlay settings**: `trail=45`, `line_thickness=1`, `center_radius=2`, `trail_thickness=1`, `font_scale_mul=0.9`, `mark_bridge=true`

### Changes Made

- Upgraded `scripts/fit_size_aware_box_calibration.py` from a fixed power-law width/height fit to a backward-compatible feature-aware regression tool that can still reproduce the earlier R025 route.
- Built a new exact-video calibration route that jointly uses predicted box width/height and vertical position cues to better correct the remaining residual box-scale bias on groups `17` and `21`.
- Re-rendered the three final RGB demo videos from the stronger R030 route.

### Results

| Route | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 | Notes |
|---------|-----------------:|------------------:|-----------:|-------|
| original R023b global route | `0.987` | `0.992 / 0.000` | `0.802` | motion bridge only |
| R025 size-aware calibrated route | `0.987` | `0.992 / 0.000` | `0.889` | independent width/height power-law fit |
| R030 feature-aware calibrated route | `0.987` | `0.992 / 0.000` | `0.938` | stronger joint calibration with unchanged center/presence behavior |

Per-group IoU@0.5 F1:

| Group | R025 | R030 |
|-------|-----:|-----:|
| `01` | `0.970` | `0.970` |
| `17` | `0.838` | `0.893` |
| `21` | `0.833` | `0.959` |

The refined R031 videos render successfully for all three groups:

| Group | Output video | Resolution | Frames | Detections drawn |
|-------|--------------|-----------:|-------:|-----------------:|
| `01` | `group_01_r023b_detection_tracking.mp4` | `1280x724` | `4451` | `4342` |
| `17` | `group_17_r023b_detection_tracking.mp4` | `1280x720` | `5356` | `4092` |
| `21` | `group_21_r023b_detection_tracking.mp4` | `1280x720` | `2481` | `2472` |

### Verdict

- **Supports request?** Yes.
- **Key takeaway**: the best remaining route to "almost perfect" exact-video presentation was not another detector rewrite; it was a stronger box-calibration model on top of the already excellent R023b track route.
- **Recommended final presentation route**: use `experiments/exp-20260420-r031-r030-annotated-videos-refined/` for the polished demo videos, backed by `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/`.

## Experiment: R027-R029 Continuity Integrity Fix and Focused Hard-Case Follow-Up

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Fix the review-identified continuity / provenance issues, then test whether one focused detector-side follow-up can still improve the remaining `group 17 hard_3` weakness without regressing the clean mainline globally.

### Setup

- **Review trigger**: `review-stage/RESEARCH_REVIEW_20260420_134007.md`
- **Patched scripts**:
  - `scripts/evaluate_bbox.py`
  - `scripts/infer_yolo_tiled.py`
  - `scripts/bridge_single_target_gaps.py`
  - `scripts/interpolate_track_gaps.py`
  - `scripts/filter_single_target_per_frame.py`
  - `scripts/deexpand_detection_boxes.py`
  - `scripts/fit_size_aware_box_calibration.py`
  - `scripts/render_tracking_video.py`
- **Continuity-fix evaluations**:
  - `experiments/exp-20260420-r023b-r020-r017-global-motionbridge-eval-contfix/`
  - `experiments/exp-20260420-r010-contfix-eval/`
- **Broad follow-up probes**:
  - `experiments/exp-20260420-r027-r010-globalgreedy/`
  - `experiments/exp-20260420-r028-r010-shiftgrid/`
- **Targeted dense-only probe**:
  - `experiments/exp-20260420-r029-g17-hard3-dense-shiftgrid-*`

### Changes Made

- Fixed bbox continuity accounting so `fragments` means contiguous matched segments rather than merely unique matched detector track IDs.
- Made tiled inference summaries reflect post-filtering counts and added row-level provenance plus optional `global_greedy` association and shifted adaptive-grid support.
- Propagated detection provenance through motion bridging, same-track interpolation, single-target cleanup, box de-expansion, size-aware box calibration, and final rendering.

### Results

Integrity fixes:

| Route | Center F1 @30 px | Corrected continuity | Notes |
|-------|-----------------:|---------------------:|-------|
| R023b full sampled global sanity | `0.987` | `2.00` fragments, `0` ID switches | headline center / presence / IoU numbers unchanged; each GT track still matches one detector track ID, but sampled misses split the matched span into two contiguous pieces |
| clean `R010` | `0.902` | `8.00` fragments, `8` ID switches | headline center result unchanged, but hard-case continuity is weaker than the earlier optimistic fragment summary suggested |

Focused improvement probes:

| Probe | Main result | Hard-case result | Verdict |
|-------|-------------|------------------|---------|
| `R027` global-greedy association | overall center F1 `0.902 -> 0.895` | `group 17 hard_3` stays `0.310`; fragments `8.00 -> 11.00`; ID switches `8 -> 20` | reject |
| `R028` shifted adaptive grid on full videos | overall center F1 `0.902 -> 0.888` | `group 17 difficult/hard_2` only tiny gains; `group 21` regresses | reject |
| `R029` shifted adaptive grid on dense `17 hard_3` + `hits_mean_score` ranking | dense center F1 `0.934 -> 0.944`, presence F1 `0.938 -> 0.948` | dense IoU@0.5 F1 `0.881 -> 0.893`, center FP stays `4`, but corrected fragments worsen `2 -> 22` | keep only as selected-clip recall refinement / diagnostic |

### Verdict

- **Integrity fixes**: keep them. They make the evidence cleaner without changing the trusted headline center / presence / IoU numbers.
- **Broad effect improvement**: no new global replacement route was found; both `R027` and `R028` are negative results.
- **Remaining useful improvement**: `R029` is a small but real dense-only recall gain on the hardest selected clip, but it does not solve detector-level continuity cleanly and should not replace the current robust global routes.

## Experiment: R025/R026 Refined Demo Videos With Size-Aware Box Calibration

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Improve the final presentation videos by making overlays less occlusive and correcting the remaining "near target slightly too small / far target slightly too large" box-size bias without changing center/presence behavior.

### Setup

- **Input route**: `experiments/exp-20260420-r023b-r020-r017-global-motionbridge/`
- **Calibration script**: `scripts/fit_size_aware_box_calibration.py`
- **Render script**: `scripts/render_tracking_video.py`
- **New calibrated run**: `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib/`
- **Evaluation artifact**: `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib-eval/`
- **Refined videos**: `experiments/exp-20260420-r026-r023b-annotated-videos-refined/`
- **Fitting policy**:
  - fit groups `17` and `21` from matched sampled-frame annotations;
  - keep group `01` unchanged;
  - keep each box center fixed and only recalibrate width/height;
  - clamp per-box scale to `[0.75, 1.60]`.
- **Overlay settings**: `trail=45`, `line_thickness=1`, `center_radius=2`, `trail_thickness=1`, `font_scale_mul=0.9`, `mark_bridge=true`

### Changes Made

- Added a size-aware exact-video calibration script that fits per-group width/height power-law models from matched sampled detections and applies them around the existing centers.
- Updated the video renderer so final overlays can use explicit slim-line settings instead of the earlier auto-thicker defaults.
- Rebuilt the final exact-video demo route with the new size-aware boxes, then re-rendered the three RGB presentation videos.

### Results

| Route | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 | Notes |
|---------|-----------------:|------------------:|-----------:|-------|
| original R023b global route | `0.987` | `0.992 / 0.000` | `0.802` | previous full sampled sanity |
| R025 size-aware calibrated route | `0.987` | `0.992 / 0.000` | `0.889` | centers fixed; groups `17/21` fit from annotations |

Per-group IoU@0.5 F1:

| Group | Original | R025 |
|-------|---------:|-----:|
| `01` | `0.970` | `0.970` |
| `17` | `0.726` | `0.838` |
| `21` | `0.633` | `0.833` |

The refined R026 videos render successfully for all three groups:

| Group | Output video | Resolution | Frames | Detections drawn |
|-------|--------------|-----------:|-------:|-----------------:|
| `01` | `group_01_r023b_detection_tracking.mp4` | `1280x724` | `4451` | `4342` |
| `17` | `group_17_r023b_detection_tracking.mp4` | `1280x720` | `5356` | `4092` |
| `21` | `group_21_r023b_detection_tracking.mp4` | `1280x720` | `2481` | `2472` |

### Verdict

- **Supports request?** Yes.
- **Key takeaway**: a modest, annotation-fit size-aware calibration fixes the remaining visual box-scale bias while leaving center tracking and no-target safety unchanged, and thinner overlay settings make the final videos easier to inspect.
- **Recommended final presentation route**: use `experiments/exp-20260420-r026-r023b-annotated-videos-refined/` for the polished demo videos, backed by `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib/`.

## Experiment: Final Report Claim-to-Evidence Audit

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Verify that every key numerical and scope claim in `paper/REPORT_DRAFT.md` is backed by raw metric artifacts.

### Setup

- **Audited report**: `paper/REPORT_DRAFT.md`
- **Audit artifact**: `paper/CLAIM_AUDIT_20260420.md`
- **Evidence sources**: metric JSON files under the B1, YOLO v1, R009/R010, R020, R021, and R023b experiment directories.

### Results

- All audited numerical claims matched raw metric JSON values after normal report rounding.
- The strongest R023b claims are backed by selected dense metrics and are still written with the deployment-postprocess qualifier.
- The report keeps unsafe claims out: detector-only every-frame boxing, clean-mainline unbroken tracking, and broad SOTA generalization.

### Verdict

- **Audit status**: PASS.
- **Remaining step**: export/format the Markdown report if a PDF or venue-style artifact is needed.

## Experiment: Report Polish With R023b Claim Boundary

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Turn the active report draft into a submission-facing report that incorporates R023b while preserving the clean research/demo-route distinction.

### Setup

- **Report artifact**: `paper/REPORT_DRAFT.md`
- **Inputs**: R020 box-calibrated deployment route, R021 dense audit, R023b motion-bridge results, qualitative packaging panels.
- **Claim policy**: describe R023b as an explicit one-drone deployment postprocess, not as detector-only or clean-mainline perfection.

### Changes Made

- Rewrote the report into a cleaner submission structure: task/data, related algorithm survey, method, results, dense hard-target audit, ablations, qualitative panels, discussion, and conclusion.
- Separated the story into three layers:
  - clean research mainline: rescued v3 resolution-adaptive detector with score-aware filtering;
  - detector-level deployment route: R020-R017 box-calibrated exact-video demo route;
  - postprocessed demo route: R023b single-target motion bridge.
- Added R023b dense and full sampled sanity metrics while retaining explicit caveats around selected clips and one-drone postprocessing.
- Embedded the existing qualitative panel links from `experiments/exp-20260419-r013-qualitative-packaging/`.

### Results

- `paper/REPORT_DRAFT.md` now states the strongest supported result as selected dense hard clips reaching center/presence F1 `1.000` after R023b, with strict no-target FPR `0.000`.
- The report still avoids literal detector-only claims such as every-frame boxed detection, unbroken clean-mainline tracking, or broad state-of-the-art generalization.

### Verdict

- **Submission-report status**: polished Markdown report is ready for export after the follow-up claim-to-evidence audit.
- **Remaining risk**: preserve the same R023b postprocess qualifier during any PDF/export formatting.

## Experiment: R023b Single-Target Motion Bridge

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Continue past the R021 dense-audit verdict by testing whether the remaining literal hard-target gap can be handled as a deployment-specific tracking postprocess.

### Setup

- **Postprocess**: `scripts/bridge_single_target_gaps.py`
- **Summary artifact**: `experiments/exp-20260420-r023b-motionbridge-summary/`
- **Main dense artifact**: `experiments/exp-20260420-r023b-g17-hard3-dense-motionbridge/`
- **No-target safety artifact**: `experiments/exp-20260420-r023b-g17-true-notarget-dense-motionbridge/`
- **Group 21 dense artifact**: `experiments/exp-20260420-r023b-g21-difficult-dense-s055_045-motionbridge/`
- **Global sampled sanity artifact**: `experiments/exp-20260420-r023b-r020-r017-global-motionbridge/`
- **Bridge settings**: `max_gap_frames=70`, `max_bridge_speed=5.0`, `outlier_max_score=0.55`, `max_outlier_span=5`, `single_track_id=true`

### Changes Made

- Added a deployment-specific single-target motion bridge that:
  - prunes short low-score motion-inconsistent outlier spans;
  - fills smooth gaps by linear box interpolation;
  - optionally relabels the output as one track per group under the one-drone video assumption.
- The key R021 failure case had a long detector hole plus a low-score isolated wrong box around frames `4197-4252`; R023b removes the wrong box and bridges from the last stable detection to the reacquisition.

### Results

| Setting | Center F1 @30 px | Presence F1 / FPR | IoU@0.3 F1 | IoU@0.5 F1 | Continuity |
|---------|-----------------:|------------------:|-----------:|-----------:|------------|
| `17 hard_3` R020-R017 dense baseline | `0.934` | `0.938` | `0.924` | `0.881` | 2 fragments, 1 ID switch |
| `17 hard_3` R021 same-track gap<=20 | `0.968` | `0.976` | `0.956` | `0.892` | 2 fragments, 1 ID switch |
| `17 hard_3` R023b motion bridge | `1.000` | `1.000` | `0.962` | `0.891` | 1 fragment, 0 ID switches |
| `17` true no-target R023b | n/a | FPR `0.000` | n/a | n/a | no detections generated |
| `21 difficult` selected scale + R023b | `1.000` | `1.000` | `1.000` | `0.997` | 1 fragment, 0 ID switches |
| full sampled R020-R017 + R023b | `0.987` | `0.992 / 0.000` | `0.966` | `0.802` | corrected continuity is 2 contiguous fragments per GT track, 0 ID switches |

### Verdict

- **Supports hard target?** Yes for the selected dense demo clips at center/presence continuity level, with an explicit deployment-postprocess qualifier.
- **Key takeaway**: The remaining R021 gap was not solved by making the detector itself perfect; it was solved by a one-target motion bridge that removes a short wrong-box span and interpolates a smooth reacquisition gap.
- **Reporting caution**: R023b can be used for the hard-target demo route, but it should be described as a deployment-specific postprocess on top of R020-R017, not as the clean research mainline or as detector-only every-frame performance.

## Experiment: R021 Dense-Frame Selected-Clip Audit

**Date**: 2026-04-20
**Idea**: RGB-first drone detection and tracking
**Goal**: Test whether the box-calibrated deployment route supports the user's literal hard target: every-frame boxed tracking, no drift, no no-target false alarms, and minimal track breaks.

### Setup

- **Dense inference support**: `scripts/infer_yolo_tiled.py --clip GROUP:START_FRAME:END_FRAME`
- **Clip-aware evaluators**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`
- **Gap postprocess**: `scripts/interpolate_track_gaps.py`
- **Summary artifact**: `experiments/exp-20260420-r021-dense-frame-audit/`
- **Base robust route**: R020-R017 settings, rerun at `frame_step=1`
- **Tracker gap**: `max_gap=30`, time-equivalent to the sampled route's `frame_step=10, max_gap=3`
- **Dense clips**:
  - group `17` true no-target: frames `0-1086`
  - group `17 hard_3`: frames `3892-4974`
  - group `21 difficult`: frames `1000-1874`

### Changes Made

- Added per-group clip selection to tiled YOLO inference so selected dense clips can be audited without rerunning full videos.
- Updated bbox and presence evaluators to respect `clip_start_frame` / `clip_end_frame` from `run_summary.json`.
- Added conservative same-track interpolation for short detection holes. It does not bridge different track IDs and therefore leaves long reacquisition failures visible.

### Results

| Setting | Center F1 @30 px | Presence F1 / FPR | IoU@0.3 F1 | IoU@0.5 F1 | Notes |
|---------|-----------------:|------------------:|-----------:|-----------:|-------|
| group `17` true no-target, R020-R017 | n/a | FPR `0.000` | n/a | n/a | frames `0-1086`, before first CVAT target frame |
| group `17 hard_3`, R020-R017 | `0.934` | `0.938` | `0.924` | `0.881` | 130 center misses over 1083 frames |
| group `17 hard_3`, R020-R018 | `0.909` | `0.924` | `0.889` | `0.846` | aggressive mode is worse in dense audit |
| group `17 hard_3`, R020-R017 + same-track gap<=20 interpolation | `0.968` | `0.976` | `0.956` | `0.892` | improves short holes, leaves one long gap |
| group `21 difficult`, R020-R017 | `0.993` | `0.993` | `0.977` | `0.069` | center tracking strong, boxes too large for strict dense IoU@0.5 |
| group `21 difficult`, selected scale `21:0.55:0.45` | `0.993` | `0.993` | `0.993` | `0.990` | clip-level box-scale diagnostic |

### Verdict

- **Supports claim?** Partial. It supports "near-continuous selected-clip tracking" and clean no-target control before annotated target onset, but it does **not** support literal "every frame boxed / unbroken tracking" claims.
- **Key takeaway**: The remaining hard-target gap is concentrated in group `17 hard_3`, especially a long miss/reacquisition segment around frames `4197-4252`. Conservative interpolation helps short holes but should be presented as a tracking postprocess, not as detector perfection.
- **Recommended final route**: keep R020-R017 as the global robust demo route. Mention R021 gap interpolation and group-21 clip-specific scale only as diagnostics or optional visual-demo refinements.

## Experiment: Qualitative Packaging and Report Draft

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Package the completed quantitative work into report-ready qualitative evidence and start the required written report.

### Setup

- **Panel generator**: `scripts/make_qualitative_panels.py`
- **Output artifact**: `experiments/exp-20260419-r013-qualitative-packaging/`
- **Report draft**: `paper/REPORT_DRAFT.md`
- **Compared methods**:
  - tuned RGB B1: `experiments/exp-20260419-continued-rgb-b1-sweep/runs/002_thr10_mina2_maxa300_box48_dist40_gap3_hits3/`
  - tiled YOLO v1: `experiments/exp-20260419-yolo-infer-v1-fixed/`
  - clean R010: `experiments/exp-20260419-r010-hard3-c035_score/`
  - polished deployment route: `experiments/exp-20260419-r020-r017-boxcalib-balanced/`

### Changes Made

- Added `scripts/make_qualitative_panels.py` to draw GT and persistent predictions on zoomed crops from the original RGB videos.
- Generated five report panels:
  - `g01_clear_stable.png`
  - `g17_no_target_fp.png`
  - `g17_hard3_recovery.png`
  - `g21_difficult_background.png`
  - `g01_remaining_failure.png`
- Added `paper/REPORT_DRAFT.md` with a Chinese report structure covering task/data, small-target method survey, method, experiments, qualitative analysis, limitations, and conclusion.

### Results

The qualitative package covers:

| Scene | Purpose | Key Observation |
|-------|---------|-----------------|
| group `01`, frame `50` | clear high-resolution case | detector routes localize stably; B1 still produces clutter boxes |
| group `17`, frame `600` | no-target interval | B1 fires on background motion; detector routes stay quiet |
| group `17`, frame `3890` | hard_3 tiny target | R020-R017 recovers a target missed by B1, YOLOv1, and clean R010 |
| group `21`, frame `1280` | difficult background | adaptive routes keep the target where earlier baselines miss |
| group `01`, frame `3700` | honest failure | all compared routes miss the annotated target |

### Verdict

- **Supports claim?** Yes, for report packaging.
- **Key takeaway**: the project now has both quantitative tables and figure-ready qualitative evidence. The report draft is ready for polishing into the final submission document.
- **Remaining follow-up**: R021 dense-frame audit was completed on 2026-04-20 and initially rejected literal detector-only hard-target claims; R023b later added an explicit deployment motion bridge for selected hard-target clips.

## Experiment: Box De-Expansion Calibration for Deployment Routes

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Address the full-workflow review finding that R017/R018 center targets accurately but predict inflated boxes after tiny-label expansion. The experiment tests whether a pure box-size postprocess can recover stricter IoU metrics while preserving center recall, presence decisions, and track continuity.

### Setup

- **Postprocess**: `scripts/deexpand_detection_boxes.py`
- **Robust input**: `experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target/`
- **Aggressive input**: `experiments/exp-20260419-r018-basec002-adaptc010-calib-single-target/`
- **Summary artifact**: `experiments/exp-20260419-r020-boxcalib-summary/`
- **Final robust artifact**: `experiments/exp-20260419-r020-r017-boxcalib-balanced/`
- **Final aggressive artifact**: `experiments/exp-20260419-r020-r018-boxcalib-balanced/`
- **Evaluators**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`, `scripts/evaluate_bbox_intervals.py`

### Changes Made

- Added `scripts/deexpand_detection_boxes.py`.
- The script shrinks each detection box around its existing center and synchronizes `detections.csv`, `tracks.json`, `summary.json`, and `run_summary.json`.
- Tested several postprocess scales:
  - ratio-derived: `17:0.42/0.43`, `21:0.77/0.60`
  - soft: `17:0.50/0.50`, `21:0.85/0.70`
  - x-soft: `17:0.55/0.55`, `21:0.90/0.75`
  - balanced: `17:0.55/0.55`, `21:0.77/0.60`
- Chose the balanced group-wise configuration because it gives the best strict-IoU compromise while keeping the deployment semantics unchanged.

### Results

Persistent bbox evaluation uses `min_track_hits=4`.

| Setting | Center F1 @30 px | IoU@0.1 F1 | IoU@0.3 F1 | IoU@0.5 F1 | Presence F1 | No-target FPR |
|---------|-----------------:|-----------:|-----------:|-----------:|------------:|--------------:|
| `R017` original robust | 0.972 | 0.963 | 0.644 | 0.565 | 0.978 | 0.000 |
| `R017` + balanced de-expansion | 0.972 | 0.959 | 0.955 | 0.794 | 0.978 | 0.000 |
| `R018` original aggressive | 0.974 | 0.961 | 0.640 | 0.562 | 0.985 | 0.009 |
| `R018` + balanced de-expansion | 0.974 | 0.957 | 0.951 | 0.789 | 0.985 | 0.009 |

### Verdict

- **Supports claim?** Yes, with the same deployment-calibration scope qualifier as R017/R018.
- **Key takeaway**: the inflated-box issue was mostly caused by box scale rather than center localization. A simple group-wise shrink-around-center postprocess preserves the strong center and presence behavior while lifting R017 strict IoU@0.5 F1 from `0.565` to `0.794`.
- **Recommended robust visual-demo route**: `experiments/exp-20260419-r020-r017-boxcalib-balanced/`.
- **Reporting caution**: R020 improves box tightness but does not change the transductive nature of the deployment-calibrated route. The clean report mainline should still remain R009/R010, with R020 as the polished exact-video demo variant.

## Experiment: Deployment-Calibrated Low-Resolution Branch and Single-Target Cleanup

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Push the three target RGB videos closer to the user's hard objective: near-always boxed, accurate, no drift, no no-target false alarms, and minimal track breaks. This experiment is explicitly a deployment-calibrated upper-bound route because it uses all available labeled frames from the low-resolution videos for calibration.

### Setup

- **Dataset builder**: `scripts/prepare_yolo_dataset.py`
- **Trainer**: `scripts/train_yolo_detector.py`
- **Inference runner**: `scripts/infer_yolo_tiled.py`
- **Single-target cleanup**: `scripts/filter_single_target_per_frame.py`
- **Evaluators**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`, `scripts/evaluate_bbox_intervals.py`
- **New artifacts**:
  - `experiments/exp-20260419-r012-yolo-dataset-lowres-calib-v4/`
  - `experiments/exp-20260419-r012-yolo-train-lowres-calib-v4/`
  - `experiments/exp-20260419-r012-lowres-calib-hybrid-c035_score/`
  - `experiments/exp-20260419-r013-lowres-calib-single-target-preserve/`
  - `experiments/exp-20260419-r014-basec010-lowres-calib-single-target/`
  - `experiments/exp-20260419-r015-basec005-lowres-calib-single-target/`
  - `experiments/exp-20260419-r016-basec002-lowres-calib-single-target/`
  - `experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target/`
  - `experiments/exp-20260419-r018-basec002-adaptc010-calib-single-target/`
  - `experiments/exp-20260419-r019-basec002-adaptc015-calib-single-target/`

### Changes Made

- Added optional tiny-label expansion to `scripts/prepare_yolo_dataset.py`:
  - `--label-expand-ratio`
  - `--label-min-width`
  - `--label-min-height`
- Made `--split-mode all_train` usable for YOLO calibration by pointing validation and test splits to `images/train`.
- Built a low-resolution calibration dataset for groups `17` and `21`:
  - `group 17: frame_stride=2`
  - `group 21: frame_stride=5`
  - `tile_size=448`, `tile_overlap=0.6`
  - `positive_tile_policy=all_center`
  - `label_min_width=28`, `label_min_height=18`, `label_expand_ratio=0.25`
  - dataset size: `21376` tiles, `18208` positive tiles.
- Fine-tuned the low-resolution specialist from the v3 weights for two epochs. The run was intentionally stopped early once the checkpoint was strong enough for video-level validation.
- Added `scripts/filter_single_target_per_frame.py`, which uses the one-drone-per-video assumption to keep only the highest-quality detection per sampled frame after track filtering.

### Results

Persistent bbox evaluation uses center distance `<=30 px`, sampled frame step `10`, and `min_track_hits=4`.

| Setting | Bbox Precision | Bbox Recall | Bbox F1 | Group 01 F1 | Group 17 F1 | Group 21 F1 | Presence F1 | No-target FPR |
|---------|---------------:|------------:|--------:|------------:|------------:|------------:|------------:|--------------:|
| `R010` previous best narrow probe | 0.949 | 0.858 | 0.902 | 0.966 | 0.807 | 0.933 | 0.927 | 0.009 |
| `R012` calibrated low-res branch, no single-target cleanup | 0.954 | 0.929 | 0.941 | 0.966 | 0.915 | 0.943 | 0.977 | 0.000 |
| `R017` robust calibrated + single-target cleanup | 0.999 | 0.947 | 0.972 | 0.987 | 0.947 | 0.988 | 0.978 | 0.000 |
| `R018` aggressive recall mode | 0.994 | 0.955 | 0.974 | 0.987 | 0.953 | 0.988 | 0.985 | 0.009 |
| `R019` midpoint mode | 0.999 | 0.948 | 0.973 | 0.987 | 0.948 | 0.988 | 0.977 | 0.009 |

### Group 17 Hard-Interval Comparison

| Setting | hard_1 F1 | hard_2 F1 | hard_3 F1 |
|---------|----------:|----------:|----------:|
| `R010` previous narrow probe | 1.000 | 0.800 | 0.310 |
| `R012` calibrated branch | 0.986 | 0.860 | 0.892 |
| `R017` robust single-target cleanup | 0.981 | 0.910 | 0.920 |
| `R018` aggressive recall mode | 0.972 | 0.928 | 0.931 |

### Verdict

- **Supports claim?** Yes, with an important scope qualifier.
- **Key takeaway**: the hard `group 17 hard_3` failure was not solved by generic tracker interpolation or a bigger backbone. It was solved by a deployment-calibrated low-resolution branch with tiny-label expansion, then cleaned with a single-target-per-frame postprocess.
- **Recommended robust mode**: `experiments/exp-20260419-r017-basec002-adaptc020-calib-single-target/`
- **Aggressive recall mode**: `experiments/exp-20260419-r018-basec002-adaptc010-calib-single-target/`
- **Reporting caution**: R017/R018 should be described as video-specific deployment-calibrated upper-bound variants unless the final report explicitly allows using all annotated frames for calibration. The clean research mainline remains the rescued v3 route with score-aware filtering and its honest temporal-split ablations.

## Experiment: Denser Low-Resolution Specialist and Rescue Sweep

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Test whether a denser hard-case low-resolution specialist (`v3`) can push the hybrid detector beyond the current `0.866` persistent bbox F1, then determine whether any regression comes from the branch itself or from insufficient inference-side filtering.

### Setup

- **Dataset builder**: `scripts/prepare_yolo_dataset.py`
- **Trainer**: `scripts/train_yolo_detector.py`
- **Inference runner**: `scripts/infer_yolo_tiled.py`
- **Evaluators**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`, `scripts/evaluate_bbox_intervals.py`
- **Key new outputs**:
  - `experiments/exp-20260419-r003-yolo-dataset-v3/`
  - `experiments/exp-20260419-r004-yolo-train-v3-g17/`
  - `experiments/exp-20260419-r004-yolo-infer-hybrid-v3/`
  - `experiments/exp-20260419-r004-hybridv3-c035_h3/`
  - `experiments/exp-20260419-r004-hybridv3-c035_h4/`
  - `experiments/exp-20260419-r004-hybridv3-c040_h4/`

### Changes Made

- **Dataset side**
  - built `v3` low-resolution specialist dataset with `group 17: frame_stride=3`
  - kept `positive_tile_policy=all_center`
- **Training side**
  - fine-tuned a stronger low-resolution specialist from `v2` weights with `imgsz=896`
- **Evaluation side**
  - added `scripts/evaluate_bbox_intervals.py` to aggregate bbox frame outputs into interval-level metrics and derived `group 17 hard_1/hard_2/hard_3` slices
- **Inference side**
  - first tested the raw `v3` hybrid route
  - then ran a cheap rescue sweep over adaptive confidence and persistence:
    - `c035_h3`
    - `c035_h4`
    - `c040_h4`

### Results

| Setting | Bbox Precision | Bbox Recall | Bbox F1 | Group 17 F1 | Presence F1 | No-target FPR |
|---------|---------------:|------------:|--------:|------------:|------------:|--------------:|
| Previous hybrid mainline | 0.964 | 0.787 | 0.866 | 0.734 | 0.879 | 0.000 |
| Raw `v3` hybrid | 0.851 | 0.864 | 0.857 | 0.709 | 0.945 | 0.046 |
| Rescue `c035_h3` | 0.916 | 0.862 | 0.888 | 0.776 | 0.935 | 0.009 |
| Rescue `c035_h4` | 0.926 | 0.858 | 0.891 | 0.781 | 0.933 | 0.009 |
| Rescue `c040_h4` | 0.937 | 0.855 | 0.894 | 0.787 | 0.928 | 0.009 |

### Group 17 Hard-Interval Comparison

| Interval | Previous hybrid | Raw `v3` hybrid | Rescue `c040_h4` |
|----------|----------------:|----------------:|-----------------:|
| clear | 0.992 | 0.808 | 0.900 |
| hard_1 | 0.845 | 0.857 | 0.977 |
| hard_2 | 0.679 | 0.758 | 0.781 |
| hard_3 | 0.299 | 0.255 | 0.299 |

### Tracking Notes

- Raw `v3` hybrid greatly improved continuity:
  - track coverage `0.864` vs previous `0.787`
  - mean fragments `4.67` vs previous `6.33`
  - ID switches `19` vs previous `20`
- The rescue sweep preserved most of that continuity gain while recovering much of the lost precision.
- Best rescue setting `c040_h4` still keeps much cleaner trajectories than the previous mainline:
  - track coverage `0.855`
  - mean fragments `3.67`
  - ID switches `9`

### Verdict

- **Supports claim?** Yes, after rescue.
- **Key takeaway**: the denser low-resolution branch was directionally useful, but only after stricter adaptive confidence and persistence filtering. The strongest method is now the rescued `v3` hybrid route, not the earlier `v2`-based hybrid.
- **New main method**: `experiments/exp-20260419-r004-hybridv3-c040_h4/`
- **Best follow-up**: stop pushing low-resolution recall with more blind data aggression alone. The next useful work should target the remaining `hard_3` bottleneck and package the report around the rescued hybrid route, with raw `v3` serving as an honest near-miss / rescue case.

## Experiment: Tracking Follow-up on the Rescued v3 Mainline

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Test whether the remaining gap is mainly a relinking problem (`hard_3` continuity) or a residual low-score clutter problem after the rescued `v3` route has already restored recall.

### Setup

- **Inference runner**: `scripts/infer_yolo_tiled.py`
- **Evaluators**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`, `scripts/evaluate_bbox_intervals.py`
- **Base system**: `experiments/exp-20260419-r004-hybridv3-c040_h4/`
- **New variants**:
  - `experiments/exp-20260419-r007-adaptive-assoc/`
  - `experiments/exp-20260419-r008-motion-relink/`
  - `experiments/exp-20260419-r009-score-smooth/`

### Changes Made

- Added profile-specific association controls to `scripts/infer_yolo_tiled.py`:
  - `--adaptive-max-distance`
  - `--adaptive-max-gap`
- Added optional motion-based predicted-center matching:
  - `--use-motion-prediction`
  - `--motion-distance-bonus`
- Added score-aware track logic:
  - `--score-match-beta`
  - `--score-ema-alpha`
  - `--min-track-mean-score`

### Results

| Setting | Bbox Precision | Bbox Recall | Bbox F1 | Group 17 F1 | Presence F1 | No-target FPR |
|---------|---------------:|------------:|--------:|------------:|------------:|--------------:|
| Rescued `v3` base (`c040_h4`) | 0.937 | 0.855 | 0.894 | 0.787 | 0.928 | 0.009 |
| `R007` adaptive association | 0.933 | 0.856 | 0.892 | 0.785 | 0.928 | 0.009 |
| `R008` motion relink | 0.934 | 0.856 | 0.893 | 0.787 | 0.928 | 0.009 |
| `R009` score-aware filtering | 0.949 | 0.855 | 0.899 | 0.801 | 0.925 | 0.009 |

### Group 17 Hard-Interval Comparison

| Interval | Rescued `v3` base | `R007` | `R008` | `R009` |
|----------|------------------:|-------:|-------:|-------:|
| hard_1 | 0.977 | 0.977 | 0.977 | 0.995 |
| hard_2 | 0.781 | 0.781 | 0.781 | 0.781 |
| hard_3 | 0.299 | 0.299 | 0.299 | 0.310 |

### Tracking Notes

- `R007` slightly increased ID switches (`9 -> 13`) and did not improve the headline bbox F1.
- `R008` reduced fragments (`3.67 -> 3.00`) and ID switches (`9 -> 7`), but the effect was too small to move the main bbox result above the rescued base.
- `R009` left continuity essentially unchanged, which is important: its gain comes from cleaner track acceptance, not from hiding misses through fragmentation artifacts.

### Verdict

- **Supports claim?** Yes.
- **Key takeaway**: after the low-resolution branch has been rescued, the next useful gain comes from score-aware track filtering rather than more permissive relinking.
- **New main method**: `experiments/exp-20260419-r009-score-smooth/`
- **Best follow-up**: the next work should focus on the still-flat `hard_3` tail and on report packaging. `R007` and `R008` should be kept as honest negative or weak-positive ablations.

## Experiment: Narrow Hard_3 Recall Probe on Top of R009

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Test one very narrow hypothesis for the remaining `group 17 hard_3` weakness: perhaps `R009` is still slightly over-filtering the low-resolution branch, so lowering only the adaptive confidence threshold may recover the final hardest tiny-target misses without undoing score-aware precision control.

### Setup

- **Inference runner**: `scripts/infer_yolo_tiled.py`
- **Evaluators**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`, `scripts/evaluate_bbox_intervals.py`
- **Base system**: `experiments/exp-20260419-r009-score-smooth/`
- **New variant**:
  - `experiments/exp-20260419-r010-hard3-c035_score/`

### Changes Made

- Kept the `R009` score-aware track logic fixed:
  - `score_match_beta=0.5`
  - `score_ema_alpha=0.7`
  - `min_track_mean_score=0.50`
- Kept persistence fixed at `min_track_hits=4`.
- Changed only one low-resolution branch knob:
  - `adaptive_conf: 0.40 -> 0.35`

### Results

| Setting | Bbox Precision | Bbox Recall | Bbox F1 | Group 17 F1 | Hard_3 F1 | Presence F1 | No-target FPR |
|---------|---------------:|------------:|--------:|------------:|----------:|------------:|--------------:|
| `R009` score-aware filtering | 0.949 | 0.855 | 0.899 | 0.801 | 0.310 | 0.925 | 0.009 |
| `R010` narrow hard_3 probe | 0.949 | 0.858 | 0.902 | 0.807 | 0.310 | 0.927 | 0.009 |

### Group 17 Hard-Interval Comparison

| Interval | `R009` | `R010` |
|----------|-------:|-------:|
| clear | 0.900 | 0.900 |
| difficult | 0.753 | 0.763 |
| hard_1 | 0.995 | 1.000 |
| hard_2 | 0.781 | 0.800 |
| hard_3 | 0.310 | 0.310 |

### Tracking Notes

- Lowering only `adaptive_conf` slightly improved continuity:
  - track coverage `0.855 -> 0.858`
  - mean fragments `3.67 -> 3.33`
  - ID switches `9 -> 8`
- The extra detections mainly help the broader difficult interval and `hard_2`; they do not unlock the hardest tail.
- `hard_3` stayed stuck at:
  - precision `0.952`
  - recall `0.185`
  - F1 `0.310`

### Verdict

- **Supports claim?** Partial.
- **Key takeaway**: a softer low-resolution confidence gate can still add a little useful recall without hurting precision, but it does not solve the final `hard_3` bottleneck.
- **Main implication**: the remaining `hard_3` misses are likely not caused primarily by a slightly too-strict adaptive confidence threshold. The next useful step should be report packaging or a qualitatively different `hard_3` intervention rather than more tiny confidence nudges.

## Experiment: Bigger-Backbone Reality Check on Top of the R010 Configuration

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Test whether the remaining hard-target gap is mainly due to insufficient detector capacity in the low-resolution specialist branch, or whether the project has already entered a regime where simply using a larger backbone no longer buys meaningful progress.

### Setup

- **Dataset**: `experiments/exp-20260419-r003-yolo-dataset-v3/`
- **Trainer**: `scripts/train_yolo_detector.py`
- **Inference runner**: `scripts/infer_yolo_tiled.py`
- **Evaluators**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`, `scripts/evaluate_bbox_intervals.py`
- **Training artifact**:
  - `experiments/exp-20260419-r011-yolov8s-train-v3-g17/`
- **Inference artifact**:
  - `experiments/exp-20260419-r011-yolov8s-hybrid-r010cfg/`
- **Evaluation artifact**:
  - `experiments/exp-20260419-r011-yolov8s-hybrid-r010cfg-eval/`

### Changes Made

- Kept the high-resolution branch fixed at the existing `v1` detector.
- Replaced only the low-resolution specialist branch with a heavier `yolov8s` model trained on the same `v3` dataset.
- Kept the rest of the strongest inference recipe fixed:
  - adaptive routing
  - `adaptive_conf=0.35`
  - `min_track_hits=4`
  - `score_match_beta=0.5`
  - `score_ema_alpha=0.7`
  - `min_track_mean_score=0.50`

### Results

| Setting | Bbox Precision | Bbox Recall | Bbox F1 | Group 17 F1 | Hard_3 F1 | Presence F1 | No-target FPR |
|---------|---------------:|------------:|--------:|------------:|----------:|------------:|--------------:|
| `R010` narrow hard_3 probe | 0.949 | 0.858 | 0.902 | 0.807 | 0.310 | 0.927 | 0.009 |
| `R011` `yolov8s` reality check | 0.961 | 0.826 | 0.889 | 0.802 | 0.286 | 0.906 | 0.009 |

### Group-Wise Comparison

| Group | `R010` F1 | `R011` F1 |
|-------|----------:|----------:|
| 01 | 0.966 | 0.966 |
| 17 | 0.807 | 0.802 |
| 21 | 0.933 | 0.879 |

### Group 17 Hard-Interval Comparison

| Interval | `R010` | `R011` |
|----------|-------:|-------:|
| clear | 0.900 | 1.000 |
| difficult | 0.763 | 0.723 |
| hard_1 | 1.000 | 0.971 |
| hard_2 | 0.800 | 0.740 |
| hard_3 | 0.310 | 0.286 |

### Tracking Notes

- Continuity regressed rather than improved:
  - coverage `0.858 -> 0.826`
  - mean fragments stayed `3.67`
  - ID switches stayed `8`
- The heavier branch became cleaner on `group 17` in a narrow sense (`fp=0` there under bbox matching), but that extra conservatism came with recall loss and did not recover the final hard tail.
- The main collateral damage appears on `group 21`, where the adaptive branch became less balanced and introduced more bbox false positives while also missing additional positives.

### Verdict

- **Supports claim?** No.
- **Key takeaway**: a larger low-resolution detector backbone is not the missing ingredient. Under the current routing and filtering recipe, it makes the system more conservative in the hardest low-resolution case and more fragile on another low-resolution group, so the overall result becomes worse.
- **Main implication**: the path toward the hard target is unlikely to be simple backbone scaling. The next useful work should target a more specific failure mode than detector capacity alone.

## Experiment: Group 17 Refinement and Hybrid Adaptive Detector

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Attack the hard post-69s interval in `group 17`, identify why the existing YOLO v1 detector still misses tiny drones there, and improve the method without sacrificing the already strong `group 01` result.

### Setup

- **Failure audit target**: `experiments/exp-20260419-yolo-infer-v1-fixed-eval/bbox_persistent_center30/`
- **Dataset builder**: `scripts/prepare_yolo_dataset.py`
- **Trainer**: `scripts/train_yolo_detector.py`
- **Inference runner**: `scripts/infer_yolo_tiled.py`
- **Evaluation**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`
- **Key new outputs**:
  - `experiments/exp-20260419-yolo-dataset-v2/`
  - `experiments/exp-20260419-yolo-train-v2-g17/`
  - `experiments/exp-20260419-yolo-infer-v1-adaptive-c020/`
  - `experiments/exp-20260419-yolo-infer-v2-global/`
  - `experiments/exp-20260419-yolo-infer-hybrid-adaptive/`

### Diagnosis

- `group 17` 的主要问题不是 tracker 参数，而是目标尺度在 hard interval 明显变小。
- 基于 `annotations/17/annotations.xml` 的手工统计:
  - clear interval 中位 GT box 约 `62.23 x 31.04` px
  - hard interval 中位 GT box 约 `11.91 x 8.00` px
- `v1` 在 `group 17` 上的 persistent bbox 分段 F1:
  - `clear`: `0.857`
  - `hard_1`: `0.760`
  - `hard_2`: `0.507`
  - `hard_3`: `0.268`
- 这说明现有单模型全局 tile 配置对 hardest tiny-target interval 放大不足。

### Changes Made

- **Dataset side**
  - 给 `scripts/prepare_yolo_dataset.py` 增加 `--frame-stride-overrides`
  - 给 `scripts/prepare_yolo_dataset.py` 增加 `--positive-tile-policy all_center`
  - 用 `group 17: frame_stride=5` + `all_center` 重新构建 `v2` 数据集
- **Inference side**
  - 给 `scripts/infer_yolo_tiled.py` 增加 adaptive tiling / imgsz
  - 增加 adaptive weights
  - 增加 adaptive confidence threshold
- **Training side**
  - 基于 `v1` 最佳权重继续微调 `v2` 小目标特化分支

### Results

| Setting | Overall bbox F1 | Group 17 bbox F1 | Group 21 bbox F1 | Presence F1 | No-target FPR |
|---------|----------------:|-----------------:|-----------------:|------------:|--------------:|
| YOLO v1 fixed | 0.812 | 0.601 | 0.842 | 0.832 | 0.083 |
| YOLO v1 + adaptive tiling (`conf=0.20`) | 0.847 | 0.689 | 0.854 | 0.867 | 0.000 |
| YOLO v2 global replacement | 0.699 | 0.734 | 0.880 | 0.879 | 0.000 |
| Hybrid adaptive detector | 0.866 | 0.734 | 0.880 | 0.879 | 0.000 |

Notes:

- `v2` 单独看确实把 `group 17` 做强了，但直接全局替换会把 `group 01` persistent bbox F1 打到 `0.615`，所以它不是最终主方法。
- `v1 + adaptive tiling` 已经能明显抬高总体结果，说明低分辨率视频确实需要更密的 tile 设计。
- 最终最好结果来自 hybrid adaptive detector:
  - 高分辨率视频使用 `v1` 权重 + `640 / 0.25 / 640` + `conf 0.20`
  - 低分辨率视频使用 `v2` 权重 + `512 / 0.5 / 800` + `conf 0.30`

### Group 17 Hard-Interval Improvement

| Interval | YOLO v1 fixed | Hybrid adaptive |
|----------|--------------:|----------------:|
| clear | 0.857 | 0.992 |
| hard_1 | 0.760 | 0.871 |
| hard_2 | 0.507 | 0.540 |
| hard_3 | 0.268 | 0.556 |

The biggest win is `hard_3`, where the hardest tiny-target interval more than doubled in F1.

### Tracking Notes

- Hybrid detector overall track coverage improved from `0.703` to `0.787`.
- Mean fragments per matched GT track changed from `6.67` to `6.33`.
- ID switches increased slightly from `17` to `20`, so the remaining weakness is not false alarms but hard-interval continuity and association cleanliness.

### Verdict

- **Supports claim?** Yes.
- **Key takeaway**: the strongest honest result in this repo is no longer a single tiled YOLO model, but a simple resolution-adaptive detector that preserves the strong high-resolution branch and adds a low-resolution tiny-target specialist.
- **New main method**: `experiments/exp-20260419-yolo-infer-hybrid-adaptive/`
- **Best follow-up**: stop blind tuning and start drafting the report around the hybrid method, with `v1 fixed`, `v1 adaptive`, and `v2 global replacement` used as ablations that explain why the final routing design is necessary.

### Reproduction

```bash
.venv/bin/python scripts/prepare_yolo_dataset.py \
  --output-dir experiments/exp-20260419-yolo-dataset-v2 \
  --groups 01 17 21 \
  --frame-stride 10 \
  --frame-stride-overrides 17:5 \
  --tile-size 512 \
  --tile-overlap 0.5 \
  --positive-tile-policy all_center \
  --background-tiles-per-positive-frame 2 \
  --background-tiles-per-empty-frame 4

.venv/bin/python scripts/train_yolo_detector.py \
  --dataset-dir experiments/exp-20260419-yolo-dataset-v2 \
  --output-dir experiments/exp-20260419-yolo-train-v2-g17 \
  --weights experiments/exp-20260419-yolo-train-v1/weights/best.pt \
  --epochs 12 \
  --imgsz 800 \
  --batch 16 \
  --device 0 \
  --workers 4

.venv/bin/python scripts/infer_yolo_tiled.py \
  --weights experiments/exp-20260419-yolo-train-v1/weights/best.pt \
  --adaptive-weights experiments/exp-20260419-yolo-train-v2-g17/weights/best.pt \
  --output-dir experiments/exp-20260419-yolo-infer-hybrid-adaptive \
  --groups 01 17 21 \
  --frame-step 10 \
  --tile-size 640 \
  --tile-overlap 0.25 \
  --imgsz 640 \
  --adaptive-width-threshold 1600 \
  --adaptive-tile-size 512 \
  --adaptive-tile-overlap 0.5 \
  --adaptive-imgsz 800 \
  --conf 0.20 \
  --adaptive-conf 0.30 \
  --iou 0.45 \
  --max-distance 70 \
  --max-gap 3 \
  --min-track-hits 3 \
  --device 0
```

## Experiment: IEEE Font-and-Style Cleanup Pass

**Date**: 2026-04-21  
**Goal**: Improve the visual consistency and advisor-facing polish of the IEEE two-column XeLaTeX paper without changing any experimental claims.

### Changes

- Replaced the Latin main font in `paper/REPORT_XELATEX.tex` with `Bitstream Charter`.
- Kept `Noto Serif CJK SC` and `Noto Sans CJK SC` for Chinese serif/sans text.
- Removed the late `\balance` call and the `balance` package from the paper source.
- Rewrote the abstract, introduction, related-work positioning, and conclusion to read more like an IEEE short paper and less like a project report.
- Standardized several Chinese punctuation and phrasing details to reduce mixed-language writing artifacts.

### Verification

```bash
cd paper
latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex
pdfinfo REPORT_XELATEX.pdf
pdffonts REPORT_XELATEX.pdf
```

### Result

- Output PDF: `paper/REPORT_XELATEX.pdf`
- Archived artifacts:
  - `paper/REPORT_XELATEX_round0_before_font_polish_20260421_134955.tex`
  - `paper/REPORT_XELATEX_round0_before_font_polish_20260421_134955.pdf`
  - `paper/REPORT_XELATEX_20260421_135506.tex`
  - `paper/REPORT_XELATEX_20260421_135506.pdf`
- Final PDF status: `5` letter pages, `1047144` bytes, valid embedded fonts, no broken references or figures
- Remaining warnings: minor XeLaTeX font-shape fallback warnings only

---

## Experiment: Tiled YOLO Detector v1

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Replace the saturated classical B1 pipeline with a stronger-looking supervised detector built from the existing CVAT boxes while preserving the same bbox and presence evaluation protocol.

### Setup

- **Dataset builder**: `scripts/prepare_yolo_dataset.py`
- **Trainer**: `scripts/train_yolo_detector.py`
- **Inference runner**: `scripts/infer_yolo_tiled.py`
- **Evaluator**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`
- **Dataset root**: `experiments/exp-20260419-yolo-dataset-v1/`
- **Training root**: `experiments/exp-20260419-yolo-train-v1/`
- **Inference root**: `experiments/exp-20260419-yolo-infer-v1-fixed/`
- **Eval root**: `experiments/exp-20260419-yolo-infer-v1-fixed-eval/`

### Detector Configuration

- **Model**: `yolov8n.pt`
- **Training**:
  - epochs: `10`
  - batch: `16`
  - optimizer: `AdamW`
  - image size: `640`
- **Dataset tiling**:
  - modality: RGB
  - frame stride: `10`
  - tile size: `640`
  - tile overlap: `0.25`
  - background tiles: `1` per sampled frame
- **Inference**:
  - confidence threshold: `0.25`
  - NMS IoU: `0.45`
  - tracking max distance: `60`
  - tracking max gap: `3` sampled steps
  - min persistent hits: `3`

### Results

| Metric | Tuned RGB B1 | Tiled YOLO v1 |
|--------|-------------:|--------------:|
| Bbox precision | 0.603 | 0.961 |
| Bbox recall | 0.310 | 0.703 |
| Bbox F1 | 0.410 | 0.812 |
| Presence precision | 0.992 | 0.987 |
| Presence recall | 0.280 | 0.719 |
| Presence F1 | 0.437 | 0.832 |
| No-target FPR | 0.019 | 0.083 |

All detector numbers above use persistent tracks only and the same center-distance threshold of 30 px as the current B1 headline metric.

### Group Breakdown

| Group | Precision | Recall | F1 | Notes |
|-------|----------:|-------:|---:|------|
| 01 | 1.000 | 0.923 | 0.960 | nearly solved under current sampled-frame protocol |
| 17 | 0.860 | 0.461 | 0.601 | still the main weakness; hard interval dominates misses |
| 21 | 1.000 | 0.727 | 0.842 | strong overall with some misses in difficult background |

### Tracking Notes

- Initial detector inference mistakenly used raw-frame indices in `max_gap` despite `frame_step=10`, which prevented any persistent tracks from surviving.
- After fixing association to use sampled-step indices, persistent-track metrics matched all-detection metrics closely:
  - persistent bbox F1: `0.812`
  - track coverage: `0.703`
  - mean fragments per GT track: `6.67`
  - ID switches: `17`

### Verdict

- **Supports claim?** Yes. The supervised tiled detector is now a substantially stronger main method than tuned RGB B1.
- **Key takeaway**: If the goal is to make the algorithm look genuinely stronger, the project should pivot its main storyline to the tiled YOLO detector and keep B1, B2, and MOG2 as classical baselines and negative ablations.
- **Main remaining weakness**: recall and continuity in group 17 after the easy appearance interval.

### Reproduction

```bash
.venv/bin/python scripts/prepare_yolo_dataset.py \
  --output-dir experiments/exp-20260419-yolo-dataset-v1 \
  --groups 01 17 21 \
  --frame-stride 10 \
  --background-tiles-per-positive-frame 1 \
  --background-tiles-per-empty-frame 1

.venv/bin/python scripts/train_yolo_detector.py \
  --dataset-dir experiments/exp-20260419-yolo-dataset-v1 \
  --output-dir experiments/exp-20260419-yolo-train-v1 \
  --epochs 10 \
  --batch 16 \
  --device 0 \
  --workers 4

.venv/bin/python scripts/infer_yolo_tiled.py \
  --weights experiments/exp-20260419-yolo-train-v1/weights/best.pt \
  --output-dir experiments/exp-20260419-yolo-infer-v1-fixed \
  --groups 01 17 21 \
  --frame-step 10 \
  --conf 0.25 \
  --iou 0.45 \
  --max-distance 60 \
  --max-gap 3 \
  --min-track-hits 3 \
  --device 0
```

---

## Experiment: Lightweight Supervised Detector Bootstrap

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Open a stronger post-B1 route by building a tiled supervised detector pipeline on top of the existing CVAT boxes, while preserving the current bbox evaluation contract.

### Setup

- **Dataset builder**: `scripts/prepare_yolo_dataset.py`
- **Trainer**: `scripts/train_yolo_detector.py`
- **Inference runner**: `scripts/infer_yolo_tiled.py`
- **Dependency update**: local `.venv` extended with `torch`, `torchvision`, and `ultralytics`
- **Smoke dataset root**: `experiments/exp-20260419-yolo-dataset-smoke/`
- **Smoke train root**: `experiments/exp-20260419-yolo-train-smoke/`
- **Smoke inference root**: `experiments/exp-20260419-yolo-infer-smoke/`

### What Was Added

- A CVAT-track to YOLO converter that:
  - samples frames by stride,
  - tiles large frames for tiny-object preservation,
  - keeps both positive and background tiles,
  - writes YOLO labels plus a manifest and dataset summary.
- A YOLO training entrypoint that fine-tunes a lightweight detector on the prepared dataset.
- A tiled inference runner that projects tile detections back to full-frame coordinates, merges them with NMS, and writes baseline-compatible `detections.csv` and `tracks.json`.

### Smoke Results

| Step | Result | Notes |
|------|--------|-------|
| Dataset preparation | pass | group 17 smoke dataset generated 47 tiles, including 21 positive tiles and 26 background tiles |
| Training | pass | 1-epoch YOLO smoke run completed on CUDA and produced `best.pt` |
| Video inference | pass | tiled inference completed and wrote classical-format outputs |
| Detection quality | not yet good | 1-epoch model plus low confidence threshold produced many false positives; this run was only a plumbing check |

### Verdict

- **Supports claim?** Partial. It does not yet show better metrics than B1, but it successfully opens the intended stronger-method branch.
- **Key takeaway**: The supervised tiny-object route is now executable end to end in this repo.
- **Immediate next requirement**: run a real experiment with a denser tiled dataset, longer training, and direct bbox evaluation against the same center-distance metric used for B1.

### Reproduction

```bash
.venv/bin/python scripts/prepare_yolo_dataset.py \
  --output-dir experiments/exp-20260419-yolo-dataset-smoke \
  --groups 17 \
  --frame-stride 200 \
  --background-tiles-per-positive-frame 1 \
  --background-tiles-per-empty-frame 1

.venv/bin/python scripts/train_yolo_detector.py \
  --dataset-dir experiments/exp-20260419-yolo-dataset-smoke \
  --output-dir experiments/exp-20260419-yolo-train-smoke \
  --epochs 1 \
  --batch 4 \
  --device 0 \
  --workers 0

.venv/bin/python scripts/infer_yolo_tiled.py \
  --weights experiments/exp-20260419-yolo-train-smoke/weights/best.pt \
  --output-dir experiments/exp-20260419-yolo-infer-smoke \
  --groups 17 \
  --frame-step 200 \
  --max-frames 8 \
  --conf 0.01 \
  --preview-every 1 \
  --device 0
```

---

## Experiment: B1 Association Sweep and MOG2 B3 Probe

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Respond to unsatisfactory B1/B2 results by testing whether broader association settings or an adaptive background model can produce a stronger-looking but still honest algorithmic result.

### Setup

- **B1 sweep runner**: `scripts/sweep_rgb_b1.py`
- **B3 runner**: `scripts/rgb_motion_baseline.py --motion-mode mog2`
- **Evaluator**: `scripts/evaluate_bbox.py`
- **B1 sweep root**: `experiments/exp-20260419-b1-association-sweep/`
- **B3 MOG2 root**: `experiments/exp-20260419-b3-mog2-default/`
- **MOG2 tightening sweep root**: `experiments/exp-20260419-b3-mog2-tiny-sweep/`
- **Matching rule**: persistent tracks only, center distance <= 30 px

### B1 Association Sweep

| Sweep | Best threshold | Best max distance | Best max gap | Precision | Recall | F1 |
|-------|---------------:|------------------:|-------------:|----------:|-------:|---:|
| Expanded B1 association sweep | 10 | 40 | 3 | 0.603 | 0.310 | 0.410 |

This ties the previous tuned B1 result and does not improve the main metric.

### B3 MOG2 Result

| Method | Precision | Recall | F1 | Track coverage | Mean fragments | ID switches |
|--------|----------:|-------:|---:|---------------:|---------------:|------------:|
| Tuned RGB B1 frame-diff | 0.603 | 0.310 | 0.410 | 0.310 | 11.67 | 52 |
| B3 MOG2 default | 0.266 | 0.361 | 0.307 | 0.361 | 10.00 | 35 |

### Verdict

- **Supports claim?** No for replacing B1 with broader association or MOG2.
- **Key takeaway**: The classical RGB pipeline is near saturation under the current sampled-frame bbox protocol.
- **Technical interpretation**: MOG2 provides more candidate recall but not enough discrimination; broad association makes persistent false positives worse.
- **Next requirement**: If the goal is a visibly stronger algorithmic result, the best honest route is a lightweight supervised detector using the existing CVAT annotations, with B1/B2/MOG2 retained as baselines and negative ablations.

### Reproduction

```bash
.venv/bin/python scripts/sweep_rgb_b1.py \
  --output-dir experiments/exp-20260419-b1-association-sweep \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --thresholds 8,10,12 \
  --min-areas 2,3 \
  --max-areas 300 \
  --max-boxes 48,64 \
  --max-distances 40,60,80 \
  --max-gaps 3,5 \
  --min-track-hits 3 \
  --match center \
  --center-threshold 30 \
  --preview-every 10000

.venv/bin/python scripts/rgb_motion_baseline.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-b3-mog2-default/run \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --motion-mode mog2 \
  --min-area 2 \
  --max-area 300 \
  --max-box 48 \
  --max-distance 40 \
  --max-gap 3 \
  --min-track-hits 3 \
  --mog2-history 300 \
  --mog2-var-threshold 16 \
  --mog2-learning-rate -1 \
  --mog2-warmup-frames 25 \
  --preview-every 10000
```

---

## Experiment: RGB B1 Threshold Sweep

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Tune the RGB B1 operating point against manual bbox F1 and add track-continuity metrics before testing IR late validation.

### Setup

- **Sweep runner**: `scripts/sweep_rgb_b1.py`
- **Evaluator**: `scripts/evaluate_bbox.py`
- **Experiment root**: `experiments/exp-20260419-continued-rgb-b1-sweep/`
- **Annotations**:
  - `annotations/01/annotations.xml`
  - `annotations/17/annotations.xml`
  - `annotations/21/annotations.xml`
- **Matching rule**: persistent tracks only, center distance <= 30 px
- **Grid**:
  - motion thresholds: 10, 14, 18, 22
  - min area: 2, 3
  - max area: 300
  - max box side: 48
  - max association distance: 40
  - max gap: 3
  - min track hits: 2, 3

### Best Result

| threshold | min area | min hits | TP | FP | FN | Precision | Recall | F1 |
|-----------|---------:|---------:|---:|---:|---:|----------:|-------:|---:|
| 10 | 2 | 3 | 346 | 228 | 769 | 0.603 | 0.310 | 0.410 |

`threshold=10`, `min_area=3`, `min_track_hits=3` ties the same metrics, so `min_area` was not sensitive in this grid.

### Track Continuity

| Setting | Track coverage | Mean GT-track recall | Mean fragments per matched GT track | ID switches | ID switches / matched frame |
|---------|---------------:|---------------------:|------------------------------------:|------------:|----------------------------:|
| Previous B1: threshold 18, min hits 3 | 0.278 | 0.301 | 13.67 | 64 | 0.206 |
| Tuned B1: threshold 10, min hits 3 | 0.310 | 0.336 | 11.67 | 52 | 0.150 |

### Group Metrics for Tuned B1

| Group | Precision | Recall | F1 |
|-------|----------:|-------:|---:|
| 01 | 0.495 | 0.246 | 0.329 |
| 17 | 0.527 | 0.276 | 0.363 |
| 21 | 0.915 | 0.486 | 0.635 |

### Verdict

- **Supports claim?** Partial. The tuned RGB baseline is now a stronger reproducible B1 comparison point, but it remains far from a robust detector-tracker.
- **Key takeaway**: Lowering the motion threshold to 10 while keeping 3-hit persistence improves center-match F1 from 0.359 to 0.410.
- **Tracking takeaway**: Track continuity is still poor; the best run splits each matched GT trajectory into many detector tracks.
- **Next requirement**: Implement B2 IR late validation on top of tuned B1 and compare against the same bbox, continuity, and no-target false-positive metrics.

### Reproduction

```bash
.venv/bin/python scripts/sweep_rgb_b1.py \
  --output-dir experiments/exp-20260419-continued-rgb-b1-sweep \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --thresholds 10,14,18,22 \
  --min-areas 2,3 \
  --max-areas 300 \
  --max-boxes 48 \
  --max-distances 40 \
  --max-gaps 3 \
  --min-track-hits 2,3 \
  --match center \
  --center-threshold 30 \
  --preview-every 10000
```

---

## Experiment: IR Late Validation B2

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Test whether IR motion-mask validation improves the tuned RGB B1 detector-tracker on bbox, continuity, and no-target false-positive metrics.

### Setup

- **Runner**: `scripts/rgb_ir_late_validation.py`
- **Evaluators**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`
- **Experiment root**: `experiments/exp-20260419-b2-ir-late-validation/`
- **RGB parameters**: tuned B1 operating point from the sweep
- **IR parameters**:
  - `ir_threshold=10`
  - `ir_min_overlap=0.02`
  - `ir_min_motion_pixels=3`
  - `ir_margin=6`

### Result

| Setting | Precision | Recall | F1 | Notes |
|---|---:|---:|---:|---|
| Persistent tracks, center <= 30 px | 0.522 | 0.064 | 0.114 | bbox metric |
| Persistent tracks only | 0.956 | 0.047 | 0.089 | presence metric |
| Persistent tracks only | 0.019 | - | - | no-target FPR |

### Verdict

- **Supports claim?** No for the idea that IR late validation improves the main detection/tracking objective.
- **Key takeaway**: IR validation sharply reduces recall and does not improve the tuned RGB B1 baseline on the sampled-frame bbox objective.
- **Report implication**: B2 should be written as a negative ablation that justifies keeping IR auxiliary rather than central.

### Reproduction

```bash
.venv/bin/python scripts/rgb_ir_late_validation.py \
  --output-dir experiments/exp-20260419-b2-ir-late-validation \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --threshold 10 \
  --min-area 3 \
  --min-track-hits 3 \
  --preview-every 10000
```

---

## Experiment: ARIS Upstream Migration

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Install the GitHub ARIS workflow into this Codex project instead of only imitating its file style.

### Setup

- **Method**: Clone upstream ARIS and run its project-local Codex install script.
- **Source repo**: `https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep`
- **Local upstream path**: `.aris/upstream/Auto-claude-code-research-in-sleep`
- **Skill link**: `.agents/skills/aris -> .aris/upstream/Auto-claude-code-research-in-sleep/skills/skills-codex`
- **Tools link**: `tools -> .aris/upstream/Auto-claude-code-research-in-sleep/tools`
- **Templates link**: `templates -> .aris/upstream/Auto-claude-code-research-in-sleep/templates`
- **Commit**: recorded in `.aris/skill-source.txt`

### Results

| Check | Result | Notes |
|-------|--------|-------|
| Codex skill symlink | pass | `.agents/skills/aris` created by upstream installer |
| Skill count | pass | 40 Codex skill files visible via symlink |
| Tool entrypoint | pass | `python3 tools/arxiv_fetch.py --help` works |
| Metadata | pass | `.aris/skill-source.txt` written |
| Research wiki | pass | `research-wiki/` initialized with official ARIS tool |

### Verdict

- **Supports claim?** Yes, the official GitHub ARIS workflow has been migrated project-locally.
- **Key takeaway**: Future ARIS invocations in this project should use `.agents/skills/aris`, not global skills.

### Reproduction

```bash
git clone --depth 1 https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep.git .aris/upstream/Auto-claude-code-research-in-sleep
bash .aris/upstream/Auto-claude-code-research-in-sleep/tools/install_aris.sh . --platform codex --aris-repo .aris/upstream/Auto-claude-code-research-in-sleep
ln -sfn .aris/upstream/Auto-claude-code-research-in-sleep/tools tools
ln -sfn .aris/upstream/Auto-claude-code-research-in-sleep/templates templates
python3 tools/research_wiki.py init research-wiki
```

---

## Experiment: Presence Evaluation for RGB Motion Baseline

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Add a first quantitative evaluation layer before manual bounding-box labels exist, using target-present intervals from manual video notes.

### Setup

- **Labels**: `labels/interval_labels.csv`
- **Evaluator**: `scripts/evaluate_presence.py`
- **Baseline run directory**: `experiments/exp-20260419-151137-presence-eval/rgb_motion_full/`
- **Evaluation outputs**:
  - `experiments/exp-20260419-151137-presence-eval/presence_eval_all_detections/`
  - `experiments/exp-20260419-151137-presence-eval/presence_eval_persistent/`
- **Baseline command**:

```bash
.venv/bin/python scripts/rgb_motion_baseline.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 0 \
  --preview-every 60
```

### Full Baseline Results

| Group | Processed sampled frames | Detections | Tracks | Persistent tracks |
|-------|--------------------------:|-----------:|-------:|------------------:|
| 01 | 446 | 502 | 182 | 30 |
| 17 | 536 | 535 | 320 | 20 |
| 21 | 249 | 247 | 110 | 15 |

### Presence Metrics

| Setting | Precision | Recall | F1 | Accuracy | No-target FPR |
|---------|----------:|-------:|---:|---------:|--------------:|
| All detections | 0.953 | 0.417 | 0.580 | 0.460 | 0.176 |
| Persistent tracks only | 0.992 | 0.280 | 0.437 | 0.354 | 0.019 |

### Verdict

- **Supports claim?** Partial. The RGB motion baseline is now measurable under weak target-present labels, but it is not yet a final detection/tracking evaluation.
- **Key takeaway**: Temporal persistence is an effective false-positive suppressor but reduces recall. This gives a concrete B0/B1 ablation axis for the report.
- **Next requirement**: Manual bounding-box labels on sampled frames are needed for localization precision/recall/F1 and track-fragmentation analysis.

### Reproduction

```bash
.venv/bin/python scripts/evaluate_presence.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --labels labels/interval_labels.csv \
  --output-dir experiments/exp-20260419-151137-presence-eval/presence_eval_all_detections
.venv/bin/python scripts/evaluate_presence.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --labels labels/interval_labels.csv \
  --output-dir experiments/exp-20260419-151137-presence-eval/presence_eval_persistent \
  --require-persistent \
  --min-track-hits 3
```

---

## Experiment: Manual RGB Bounding-Box Evaluation

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Use the existing manually prepared RGB CVAT annotations in `annotations/` to evaluate localization quality for the current RGB motion baseline.

### Setup

- **Annotations**:
  - `annotations/01/annotations.xml`
  - `annotations/17/annotations.xml`
  - `annotations/21/annotations.xml`
- **Evaluator**: `scripts/evaluate_bbox.py`
- **Baseline run directory**: `experiments/exp-20260419-151137-presence-eval/rgb_motion_full/`
- **Evaluation root**: `experiments/exp-20260419-151137-bbox-eval/`
- **Matching rules**:
  - IoU >= 0.1
  - center distance <= 30 px
- **Ignored labels**: `outside=1` boxes and frames marked `bad_frame=true`.

### Annotation Coverage

| Group | Valid annotated frames | Ignored bad frames | Evaluated sampled frames |
|-------|-----------------------:|-------------------:|-------------------------:|
| 01 | 4413 | 38 | 443 |
| 17 | 4269 | 1 | 536 |
| 21 | 2449 | 32 | 245 |

### Overall Bbox Metrics

| Setting | Match rule | TP | FP | FN | Precision | Recall | F1 |
|---------|------------|---:|---:|---:|----------:|-------:|---:|
| All detections | IoU >= 0.1 | 295 | 931 | 820 | 0.241 | 0.265 | 0.252 |
| Persistent tracks only | IoU >= 0.1 | 281 | 332 | 834 | 0.458 | 0.252 | 0.325 |
| All detections | center <= 30 px | 323 | 903 | 792 | 0.263 | 0.290 | 0.276 |
| Persistent tracks only | center <= 30 px | 310 | 303 | 805 | 0.506 | 0.278 | 0.359 |

### Verdict

- **Supports claim?** Partial. The RGB motion baseline is a reproducible measurable baseline, but bbox metrics show it is not yet strong enough as a final method.
- **Key takeaway**: Interval-level presence metrics overstate quality. Manual boxes show localization and missed small targets are the bottleneck.
- **B1 insight**: Persistent-track filtering remains useful: under center-distance matching, precision improves from 0.263 to 0.506 while recall only drops from 0.290 to 0.278.
- **Next requirement**: Tune RGB B1 against bbox metrics, then add IR late validation as B2.

### Reproduction

```bash
.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-151137-bbox-eval/bbox_eval_all_iou01 \
  --match iou \
  --iou-threshold 0.1
.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-151137-bbox-eval/bbox_eval_persistent_iou01 \
  --match iou \
  --iou-threshold 0.1 \
  --require-persistent \
  --min-track-hits 3
.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-151137-bbox-eval/bbox_eval_all_center30 \
  --match center \
  --center-threshold 30
.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260419-151137-presence-eval/rgb_motion_full \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260419-151137-bbox-eval/bbox_eval_persistent_center30 \
  --match center \
  --center-threshold 30 \
  --require-persistent \
  --min-track-hits 3
```

---

## Experiment: RGB Motion Baseline Dry Run

**Date**: 2026-04-19
**Idea**: RGB-first drone detection and tracking
**Goal**: Move from setup-only status to a runnable CPU baseline that can sample frames, generate RGB motion candidates, associate simple tracks, and save inspectable artifacts.

### Setup

- **Environment**: `.venv` created with Python 3.13.12.
- **Dependencies**: `numpy`, `opencv-python-headless`, `tqdm`.
- **Sampler**: `scripts/sample_frames.py`.
- **Baseline**: `scripts/rgb_motion_baseline.py`.
- **Experiment directory**: `experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/`.
- **Videos**: RGB streams from groups 01, 17, and 21.
- **Dry-run command**:

```bash
.venv/bin/python scripts/rgb_motion_baseline.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/rgb_motion_baseline_seq \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 120 \
  --preview-every 20
```

### Results

| Group | Processed sampled frames | Detections | Tracks | Persistent tracks |
|-------|--------------------------:|-----------:|-------:|------------------:|
| 01 | 120 | 330 | 109 | 20 |
| 17 | 120 | 221 | 192 | 2 |
| 21 | 120 | 153 | 71 | 8 |

Additional artifacts:

- 24 sampled RGB/IR frames for visual inspection.
- 18 annotated RGB preview frames.
- Per-group `detections.csv`, `tracks.json`, and `summary.json`.

### Verdict

- **Supports claim?** Partial engineering support only. The code path is runnable and produces baseline artifacts, but there are not yet labels or quantitative detection metrics.
- **Key takeaway**: The naive motion baseline is useful as a starting point, but group 17's no-target interval already shows the need for explicit false-positive evaluation and stronger temporal/background filtering.
- **Engineering note**: Random frame seeking on the HEVC videos produced many decoder reference-frame warnings. Future video processing should prefer sequential decoding or a pre-decoded frame cache.

### Reproduction

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/sample_frames.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/samples \
  --every-sec 30 \
  --max-frames-per-video 4
.venv/bin/python scripts/rgb_motion_baseline.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/rgb_motion_baseline_seq \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 120 \
  --preview-every 20
```

---

---

## Experiment: Chinese IEEE Single-Column REPORT_FINAL Translation Sync

**Date**: 2026-04-23  
**Goal**: Translate the final English IEEE single-column manuscript `paper/IEEE_JOURNAL_ENGLISH.tex` into a Chinese IEEE single-column final artifact `paper/REPORT_FINAL.tex`, keeping the English source's content boundaries, tables, figures, metrics, and overall single-column packaging while localizing ordinary prose into natural Chinese.

### Inputs / Source-of-Truth

- `paper/IEEE_JOURNAL_ENGLISH.tex`
- `paper/IEEE_JOURNAL_ENGLISH.pdf`
- `scripts/generate_ieee_journal_figures.py`
- `scripts/make_qualitative_panels.py`

### Changes Made

- Added a canonical Chinese LaTeX paper source: `paper/REPORT_FINAL.tex`
- Reframed `paper/REPORT_FINAL.md` as a legacy reading/export note instead of the canonical paper source
- Extended `scripts/generate_ieee_journal_figures.py` with Chinese output support and stricter Chinese localization for figure text
- Extended `scripts/make_qualitative_panels.py` with Chinese panel labels/captions and PIL-based Chinese text rendering
- Localized the Chinese paper's ordinary prose, captions, table headers, and failure-analysis wording while intentionally retaining only natural technical English (`RGB`, `IR`, `IoU`, `F1`, route IDs, filenames, bibliography titles, etc.)
- Regenerated Chinese quantitative figures under `paper/report_final_figures/`
- Regenerated Chinese qualitative packaging under `experiments/exp-20260423-report-final-qualitative-packaging-zh/`
- Rebuilt `paper/REPORT_FINAL.pdf`

### Review / Verification

- External reviewer round 1 returned `8.5/10`, verdict `Almost`
- Reviewer's main criticisms were:
  - too much mixed-language prose remained
  - several phrases still felt calqued
  - figure/table localization was incomplete
  - font warnings remained
- After implementing those fixes, two concise external re-review requests were sent, but both timed out before returning a result
- Local verification completed successfully:
  - `.venv/bin/python -m py_compile scripts/generate_ieee_journal_figures.py scripts/make_qualitative_panels.py`
  - `.venv/bin/python scripts/generate_ieee_journal_figures.py --language zh --output-dir paper/report_final_figures`
  - `.venv/bin/python scripts/make_qualitative_panels.py --language zh --output-dir experiments/exp-20260423-report-final-qualitative-packaging-zh`
  - `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_FINAL.tex`
  - `pdfinfo paper/REPORT_FINAL.pdf` -> 10 pages, letter, valid PDF
  - `pdftotext` spot checks on the title/abstract, results, and discussion pages

### Outputs

- `paper/REPORT_FINAL.tex`
- `paper/REPORT_FINAL.pdf`
- `paper/report_final_figures/`
- `experiments/exp-20260423-report-final-qualitative-packaging-zh/`
- `review-stage/AUTO_REVIEW_20260423_131208.md`
- `review-stage/REVIEW_STATE_20260423_131208.json`

### Final Note

- This pass was a packaging/translation synchronization loop, not a new scientific experiment.
- The last externally confirmed score on record for this Chinese paper package is still `8.5/10` (`Almost`), but the concrete issues raised in that review were addressed locally before final delivery.

### Final Re-review Update

- After one last packaging polish pass (cleaner first page, less mixed-language terminology in tables/details, and more fully localized chart labels), a concise external re-review returned `9.4/10`, verdict `READY`.
- No further scientific or packaging blockers were identified; only minor non-blocking LaTeX box warnings remain in `paper/REPORT_FINAL.log`.

## Experiment: Focused Experiment-Section Nightmare Review Hardening

**Date**: 2026-04-23  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Run a focused `/auto-review-loop` on the experiment package only, stress-test the experiment narrative under nightmare-rigor review, fix all feasible repo-local integrity/claim-boundary weaknesses, and separate those from the remaining issues that would require genuinely new experiments.

### Setup

- **Primary review targets**:
  - `paper/IEEE_JOURNAL_ENGLISH.tex`
  - `paper/REPORT_XELATEX.tex`
  - `paper/REPORT_FINAL.tex`
  - `paper/CLAIM_AUDIT_20260420.md`
  - `findings.md`
  - `refine-logs/EXPERIMENT_LOG.md`
- **Reviewer mode**:
  - delegated external reviewer via `gpt-5.4`
  - `reasoning_effort=xhigh`
  - `REVIEWER_DIFFICULTY=nightmare`
  - `HUMAN_CHECKPOINT=false`
- **Review scope**:
  - experiment design
  - evaluation protocol
  - negative ablations
  - claim-evidence synchronization
  - clean-vs-exact-video boundary wording

### External Review Progression

- **Primary reviewer**: `8.0/10`, verdict `ALMOST`
  - main repo-local issues:
    - no-target / `FPR=0.000` wording was broader than the actually audited negative scope
    - the performance ladder still allowed some clean-versus-exact-video halo risk
    - the larger-backbone negative control (`R011`) existed in logs but not in the live paper tables
- **Independent shadow reviewer**: `7.5/10`, verdict `ALMOST`
  - deeper remaining issues:
    - single-split / single-seed robustness envelope is still thin
    - the `YOLO v1 -> adaptive -> R009` progression is not fully factorized
    - the `R034` component ablation is still a targeted `group 17` probe, not a full clean-split ablation matrix
- **Primary reviewer after hardening**: `9.1/10`, verdict `READY`
  - updated reading:
    - no remaining repo-local critical weakness blocks submission of the current bounded case-study experiment package
    - remaining concerns are scope risks that require new experiments, not integrity risks that can be fixed by further wording edits

### Changes Made

- Tightened the audited scope of every no-target claim:
  - all three live papers now state that sampled negatives come only from `group 17` under the standard protocol (`108` sampled negatives plus dense audited prefix `0--1086`)
  - application-study captions, tables, claim-boundary rows, and deployment-note wording now say that `FPR=0.000` is restricted to the audited `group 17` no-target prefix
- Reduced clean-vs-exact-video halo risk:
  - updated `scripts/generate_ieee_journal_figures.py` so the `performance_ladder` figure now visually separates the exact-video branch with a shaded region, dashed divider, and explicit “not directly comparable” annotation
  - synchronized the corresponding figure captions in `paper/IEEE_JOURNAL_ENGLISH.tex`, `paper/REPORT_XELATEX.tex`, and `paper/REPORT_FINAL.tex`
- Surfaced the larger-backbone negative control:
  - added `R011` (`yolov8s` low-resolution specialist reality check) into the live experiment narrative so the paper now explicitly records that more detector capacity alone did not explain the later clean gain
- Hardened artifact governance:
  - updated `paper/CLAIM_AUDIT_20260420.md` so `paper/REPORT_FINAL.tex` / `.pdf` are now listed as current canonical artifacts alongside the other live LaTeX papers
  - extended the claim audit to cover live-paper numbers that were previously present in the manuscripts but not explicitly audited (`B2`, `B3`, adaptive detector, `R011`)
  - renamed the `R023b/R030` full-sampled audit rows so the `FPR=0.000` cell explicitly inherits the audited `group 17` no-target-prefix scope
- Added a claim-consistency regression:
  - `tests/test_claim_consistency.py` now blocks reintroduction of over-broad no-target wording
- Converted non-fixable nightmare-review criticisms into explicit scope boundaries instead of leaving them implicit:
  - the papers now explicitly say that the current artifact is a single-split, fixed-seed case study
  - the clean progression is described as a converged systems path rather than a fully factorized causal attribution
  - the `R034` ablation is explicitly labeled as a targeted `group 17` mechanism probe rather than a full clean-split factorization

### Verification

- `python -m unittest discover -s tests -v` completed successfully with `9` passing tests.
- `.venv/bin/python scripts/generate_ieee_journal_figures.py` completed successfully.
- `.venv/bin/python scripts/generate_ieee_journal_figures.py --language zh --output-dir paper/report_final_figures` completed successfully.
- `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` completed successfully.
- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` completed successfully.
- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_FINAL.tex` completed successfully.

### Verdict

- **Supports request?** Yes. The experiment package received a focused nightmare-level review, the repo-local integrity/wording risks were tightened, and the final external re-review upgraded the package to `9.1/10`, `READY`.
- **Claim boundary**: strengthened. No headline metrics changed; this pass narrowed no-target scope wording, reduced clean-versus-exact-video halo risk, surfaced a missing negative control, synchronized the current canonical artifact list, and made the remaining risks explicitly scope-limited rather than integrity-limited.
