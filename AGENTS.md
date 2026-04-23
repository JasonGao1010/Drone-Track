# Project Instructions

This repository is an ARIS-Codex workspace for a small research project:
detect and track drones in complex-background RGB / RGB-IR videos.

## Pipeline Status

- Stage: clean research mainline now includes the rescued v3 resolution-adaptive hybrid RGB detector with score-aware track filtering, R033 history-guided local motion redetection as the slightly best clean strict-IoU variant, and R034 history-gated motion redetection as the strongest clean center/presence and `group 17 hard_3` recall variant; a separate deployment-calibrated upper-bound route reaches near-hard-target performance on videos 01/17/21, with R020 box de-expansion correcting inflated boxes, R021 dense audit exposing the remaining long-gap failure, R023b single-target motion bridging reaching literal selected-clip center/presence continuity under a deployment-postprocess qualifier, a later continuity audit fixing the global sampled-route fragment metric, R030 feature-aware box calibration lifting the full sampled strict-IoU route to near-perfect visual quality, and R032 score-hysteresis tracking tested as a negative algorithm-side follow-up.
- Active contract: `idea-stage/docs/research_contract.md`.
- Next action: update/export `paper/IEEE_JOURNAL_ENGLISH.tex` and `paper/REPORT_XELATEX.tex` as needed to keep the English IEEE manuscript and its Chinese translation aligned around R034 and the current clean-versus-deployment claim boundary; if further algorithm improvement is requested, target box quality for R034 motion-redetection rows or detector-side `hard_3` recall beyond `0.560`, not another simple threshold sweep.
- ARIS upstream: `.aris/upstream/Auto-claude-code-research-in-sleep`.
- Project-local ARIS skills: `.agents/skills/aris`.
- Research wiki: `research-wiki/`.

Before making research or code changes, read:

1. `TASK.txt`
2. `idea-stage/docs/research_contract.md`
3. `findings.md`
4. `refine-logs/EXPERIMENT_LOG.md`
5. `raw/videos/README.md`

The ARIS source-of-truth files are `AGENTS.md`, `MANIFEST.md`, `findings.md`, `idea-stage/`, `refine-logs/`, `review-stage/`, `paper/`, and `research-wiki/` if initialized.

Current strategy:

- Use the rescued v3 resolution-adaptive tiled RGB detector with score-aware track filtering as the main method.
- Use R034 history-gated local motion redetection as the strongest clean center/presence and hard-case recall variant (`center F1=0.919`, `presence F1=0.940`, `group 17 hard_3 F1=0.560`), while noting that R033 remains slightly better for clean strict IoU@0.5 (`0.880` vs R034 `0.878`).
- Keep R017 (`base_conf=0.02`, `adaptive_conf=0.20`, single-target cleanup) as the robust deployment-calibrated operating point for the user's hard-target demo; keep R018 (`adaptive_conf=0.10`) as the aggressive high-recall variant with a small no-target-FP trade-off.
- For detector-level demo figures, prefer the R020 box-deexpanded versions of R017/R018 because they preserve center/presence metrics while improving strict IoU.
- R021 dense audit says R020-R017 is still the global robust demo route; R023b single-target motion bridge can be used for selected hard-target demo clips, but only as an explicit one-drone deployment postprocess, not as detector perfection.
- For final whole-system visual demos, prefer R030 feature-aware calibrated R023b outputs because they keep center/presence metrics unchanged while lifting full sampled IoU@0.5 to `0.938`.
- When citing continuity, use the patched fragment metric: selected dense R023b clips remain literal 1-fragment continuity, but full sampled R023b global sanity is `2` contiguous matched fragments per GT track with `0` ID switches.
- Treat `global_greedy` association and full-video shifted adaptive tiling as negative follow-ups; keep dense-only shifted-grid `R029` as an optional `group 17 hard_3` selected-clip refinement rather than a new mainline.
- Treat R032 score-hysteresis tracking as a useful negative algorithmic follow-up; it is available as tooling but should not replace clean R010.
- Keep tiled YOLO v1 as the clean single-model detector baseline.
- Keep the tuned RGB B1 pipeline as the main classical baseline.
- Treat IR as auxiliary evidence until ablation proves benefit.
- Treat MOG2/background-model results as a negative candidate-generator ablation unless later evidence changes this.
- Treat the unfiltered v3 branch as a useful negative result showing that stronger low-res recall must be paired with stricter persistence / confidence filtering.
- Keep every experiment tied to report claims.
- Register experiments and artifacts in `refine-logs/EXPERIMENT_LOG.md`, `MANIFEST.md`, and `findings.md`.
- Qualitative panels for the final paper pair are under `experiments/exp-20260419-r013-qualitative-packaging/`; the current canonical paper sources are `paper/IEEE_JOURNAL_ENGLISH.tex` and `paper/REPORT_XELATEX.tex`.


<!-- ARIS:BEGIN -->
## ARIS Skill Scope
For ARIS workflows in this project, use only the project-local ARIS skills under `.agents/skills/aris`.
Do not use global skills or non-ARIS project skills unless the user explicitly asks to mix them.
<!-- ARIS:END -->
