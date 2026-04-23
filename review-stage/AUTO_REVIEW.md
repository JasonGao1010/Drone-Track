# Auto Review Loop

> 任务：只对“实验部分”做 nightmare 级严格检查，而不是整篇论文语言润色。
> 模式：委托 reviewer（`gpt-5.4`，`reasoning_effort: xhigh`），`REVIEWER_DIFFICULTY=nightmare`，`HUMAN_CHECKPOINT=false`
> 时间：2026-04-23 19:39 CST
> 当前循环说明：本轮是 focused experiment-only review。上一份当前 `AUTO_REVIEW.md` 已先归档到 `review-stage/AUTO_REVIEW_20260423_193939.md`；对应旧 state 已归档到 `review-stage/REVIEW_STATE_20260423_193939.json`。

## Round 1 (2026-04-23, 实验部分 nightmare 复核)

### Assessment (Summary)

- Primary reviewer score: `8.0 / 10`
- Primary reviewer verdict: `ALMOST`
- Independent shadow reviewer score: `7.5 / 10`
- Independent shadow reviewer verdict: `ALMOST`

### Key Criticisms (Merged)

- `zero FPR` 的证据范围过窄，容易被误读得比实际更宽：当前标准协议里的 sampled negatives 只来自 `group 17`，而不是多组场景。
- clean 主线与 exact-video / postprocessed 分支虽已文字分层，但原图和“final system”式表述仍有 halo risk，容易让 hostile reviewer 做 apples-to-apples 比较。
- 一个很重要的公平性负对照已经存在于仓库里，但正文没有显式摆出来：更大 low-res backbone (`R011`) 并没有解释最终收益。
- 当前制品仍然是 single-split / fixed-seed / three-video case study；对 nightmare reviewer 来说，这天然留下 split robustness、factorized control、full clean-split component ablation 的残余问题。
- `CLAIM_AUDIT_20260420.md` 的 canonical artifact 口径一度落后于 `REPORT_FINAL.tex` 的新增状态，存在轻微 artifact governance sync risk。

### Reviewer Raw Response

<details>
<summary>Primary reviewer raw response</summary>

**1. Experimental Package Score**

`8.0 / 10`

**2. Verdict**

`ALMOST`

这套实验包对“有边界的三视频 case study”已经很强，但对 nightmare reviewer 还差最后一层“防误读 / 防质疑”加固，不是结果不真，而是还有几个点会被抓住放大。

**3. Top 3 Weaknesses + Minimum Repo-Local Fixes**

1. **无目标 / 误警证据比文字观感更窄，`zero FPR` 很容易被读得过宽。**
证据里其实只有 `group 17` 有负样本前缀；数据表明确写了 `01/21` 的 sampled neg. 都是 `0`，只有 `17` 是 `108`。但应用表又写了 `R020-R017` 的 `FPR=0.000` 和“零无目标误报”的强措辞。
**Minimum fix:** 把所有这类表述改成“在已审计的 `group 17` 无目标前缀上为 `0.000`”，并在协议表或 caption 里直接补一句“negative evidence = 108 sampled negative frames + dense clip `0-1086` only”。

2. **`clean` 主线和 `exact-video / postprocessed` 分支虽然文字上分开了，但图和结果排布仍有 halo risk。**
尤其是“performance ladder / final system”这类图文，会让 hostile reviewer 下意识把 `R030` 看成和 `R034` 同一证据层级上的最终改进，而不是不同 regime 的工程分支。
**Minimum fix:** 在图本体里加硬分隔和醒目标注，例如 `Not directly comparable: exact-video calibrated/postprocessed branch`；更稳的做法是把 `R030` 从主 performance ladder 拿掉，只留在 application-oriented 小节。

3. **一个很关键的公平性对照已经在仓库里做了，但主文没有把它摆上台面：更大 backbone 负结果。**
仓库里其实已经有 `R011 yolov8s` reality check，明确说明更大低分辨率 backbone 并没有解释最终收益，反而把 clean F1 从 `0.902` 打到 `0.889`、`hard_3` 从 `0.310` 打到 `0.286`。
**Minimum fix:** 在负消融表里加一行 `larger low-res backbone (yolov8s)`，或者至少在负消融段落补一句这组数字，堵住“是不是只是模型更大”的 reviewer 质疑。

**4. Claim-Evidence Mismatch / Integrity Risk**

**硬性 claim-evidence mismatch：我目前没看到。**
当前 live paper 里的关键 headline 数字，和 `paper/CLAIM_AUDIT_20260420.md` 的主行对得上。

**但有 experiment-integrity / reviewer-perception risk，而且是真风险：**
- `zero FPR` 的证据面太窄，容易被读成比实际更广的 robustness。
- `R023b/R030` 虽然被标成工程分支，但图和“final system”叙事仍可能让 reviewer 自动做 apples-to-apples 比较。
- 连续性指标有过 late patch 历史；当前 source-of-truth 已同步，但旧 artifact 一旦混入引用会造成信任风险。

</details>

<details>
<summary>Independent shadow reviewer raw response</summary>

1. Score: `7.5/10`
2. Verdict: `ALMOST`

3. Top 3 weaknesses with minimum repo-local fix

1. Robustness envelope is still too thin for nightmare review: the whole clean story rests on only three local video groups, one time-ordered `70/15/15` split, sparse default evaluation (`frame_step=10`), and effectively one seed.
Minimum fix: add one small robustness table for `R010/R033/R034` with either 2 extra temporal cuts or leave-one-group-out style re-eval, and report mean/std or at least split-to-split spread.

2. The clean progression does not fully disentangle method gain from training-data/protocol gain: the low-resolution `v3` branch is not just a routing change, it also gets denser hard-case mining, larger input size, `all_center` tiles, and `group 17: frame_stride=3`.
Minimum fix: add one factorized control table isolating `routing vs denser tiles vs higher imgsz vs score filtering`, even if only for the key `YOLO v1 -> adaptive -> R009` chain.

3. The `R034` mechanism story is plausible, but the component ablation is still too local: it is only a targeted `group 17` probe, not a full clean-split ablation across overall center/IoU/presence/FPR/continuity.
Minimum fix: run the 3 ablated variants on the full clean split and add one compact table with `center / IoU@0.5 / presence / FPR / hard_3 / fragments / ID switches`.

4. Claim-evidence mismatch / integrity risk: `YES`

数字本身没有明显造假或互相打架；真正的风险是 artifact governance 轻微失同步。`CLAIM_AUDIT_20260420.md` 一度没有把 `REPORT_FINAL.tex` 纳入 current canonical artifacts，而实验日志后来已将其写成 canonical Chinese LaTeX paper source。

</details>

### Actions Taken

- 收紧 no-target / FPR 的证据边界：
  - 在 `paper/IEEE_JOURNAL_ENGLISH.tex`、`paper/REPORT_XELATEX.tex`、`paper/REPORT_FINAL.tex` 的协议段里明确写明 sampled negatives 只来自 `group 17`（`108` sampled negatives + dense audited prefix `0--1086`）。
  - 应用研究相关表格、caption、claim-boundary 行、部署建议等全部改成“仅限 audited group-17 prefix”，移除了容易过宽解读的 `zero no-target false alarms` / `零无目标误报` 表述。
- 降低 clean vs exact-video 的 halo risk：
  - 修改 `scripts/generate_ieee_journal_figures.py`，在 `performance_ladder` 图中加入 shaded exact-video branch、虚线分界，以及 `Not directly comparable to the clean split` / 中文对应提示。
  - 同步修改 `paper/IEEE_JOURNAL_ENGLISH.tex`、`paper/REPORT_FINAL.tex`、`paper/REPORT_XELATEX.tex` 的 figure caption，明确橙/红分支只是单独工程证据层。
- 补上更大 backbone 负对照：
  - 在 `paper/IEEE_JOURNAL_ENGLISH.tex` 与 `paper/REPORT_FINAL.tex` 的负消融表加入 `R011`。
  - 在 `paper/REPORT_XELATEX.tex` 的性能阶梯表补入 `R011` 负结果。
  - 在 `paper/CLAIM_AUDIT_20260420.md` 中新增 `R011` 审计行。
- 把无法在本轮通过 repo-local 修补真正消掉的 reviewer 追问，改成显式边界而非隐含前提：
  - 三份论文里都补了“single-split / fixed-seed case study”的明确说明；
  - clean progression 段落补了“这是 converged systems path，不是 fully factorized causal attribution”的文字边界；
  - `R034` 机制消融段落补了“这是 targeted `group 17` mechanism probe，不是 full clean-split factorization”。
- 修复 artifact governance：
  - `paper/CLAIM_AUDIT_20260420.md` 已把 `paper/REPORT_FINAL.tex` / `.pdf` 纳入 current canonical artifacts；
  - 同时补入 `B2/B3`、adaptive detector、`R011` 等 live paper 中已出现但先前未审到的关键实验数字。
- 新增轻量 claim-consistency guardrail：
  - `tests/test_claim_consistency.py` 新增 `test_current_artifacts_do_not_overstate_no_target_scope`，防止后续再把 no-target scope 写得过宽。

### Results / Verification

- `python -m unittest discover -s tests -v` -> `9` tests OK
- `.venv/bin/python scripts/generate_ieee_journal_figures.py` -> success
- `.venv/bin/python scripts/generate_ieee_journal_figures.py --language zh --output-dir paper/report_final_figures` -> success
- `latexmk -pdf -interaction=nonstopmode -halt-on-error IEEE_JOURNAL_ENGLISH.tex` -> success
- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_XELATEX.tex` -> success
- `latexmk -xelatex -interaction=nonstopmode -halt-on-error REPORT_FINAL.tex` -> success
- 编译后仍有少量非阻塞 warning：
  - `IEEE_JOURNAL_ENGLISH.tex`: 一个 underfull alignment warning 和一个轻微 overfull hbox warning
  - `REPORT_XELATEX.tex`: 既有 font-shape / float-only page 类 warning 仍在，但未被本轮实验文字硬化进一步放大
  - `REPORT_FINAL.tex`: 一个 underfull alignment warning 和一个轻微 overfull hbox warning

### Status

- 本轮 repo-local experiment-package hardening 已完成。
- 初始 reviewer-perception / claim-boundary 风险已经被显式收紧，并且修补后的复核已返回正向结论。
- 当前剩余问题已主要转化为**需要新实验才能真正消掉**的范围性残余，而不是继续改文案就能解决的问题：
  - multi-split / split-spread robustness
  - `YOLO v1 -> adaptive -> R009` 的更完全因子化对照
  - `R034` 组件在 full clean split 上的完整消融表

### Post-fix Re-review (2026-04-23, 修补后复核)

- Primary reviewer rescored the experiment package at `9.1 / 10`
- Updated verdict: `READY`
- Updated interpretation:
  - 当前 live artifacts 已不再存在会把 verdict 卡在 `ALMOST` 的 repo-local critical weakness
  - 剩余风险主要是 scope risk，而不是 claim-evidence integrity risk
  - 如果未来要把这套工作包装成更宽泛的 generalization / benchmark paper，则需要补新实验；仅靠 repo-local 改字已无决定性收益
- Reviewer 提到一个非阻塞 nit：`CLAIM_AUDIT` 中 `R023b/R030` 的 full-sampled FPR 行名还可以更偏执地写成 audited `group 17` no-target-prefix scope。本轮已一并改名加固。

### Reviewer Raw Response (Post-fix Re-review)

<details>
<summary>Primary reviewer post-fix raw response</summary>

1. **Score**

`9.1 / 10`

这是按“当前论文实际声明的有边界 case study 实验包”来打分，不是按“公开 benchmark 泛化论文”来打分。

2. **Verdict**

`READY`

当前 repo 里的三份 live paper、claim audit 和回归测试，已经把我上一轮最担心的三个问题基本补平了：
- no-target / FPR 的证据范围现在被明确收紧到 `group 17` 已审计前缀，[paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:125) [paper/REPORT_FINAL.tex](/home/jasongao/Study/drone_detect_v3/paper/REPORT_FINAL.tex:135)
- clean frontier 和 exact-video branch 现在被明确写成不可直接比较的不同证据层，[paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:296) [paper/REPORT_FINAL.tex](/home/jasongao/Study/drone_detect_v3/paper/REPORT_FINAL.tex:306) [paper/REPORT_XELATEX.tex](/home/jasongao/Study/drone_detect_v3/paper/REPORT_XELATEX.tex:212)
- `R011` 更大 backbone 负对照已经正式进主文和 audit，不再留“是不是只是模型更大”的口子，[paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:386) [paper/REPORT_FINAL.tex](/home/jasongao/Study/drone_detect_v3/paper/REPORT_FINAL.tex:396) [paper/CLAIM_AUDIT_20260420.md](/home/jasongao/Study/drone_detect_v3/paper/CLAIM_AUDIT_20260420.md:47)

3. **Remaining Critical Weaknesses Only**

没有还会把 verdict 卡在 `ALMOST` 的 repo-local critical weakness 了。

剩下的是 **residual risks**，而且主要都不是再靠 repo-local 改字就能真正消掉的：

- **需要新实验才能解决**：外部有效性仍然很窄。当前主文已明确承认它是 single-split、fixed-seed、three-video 本地 case study，[paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:262) [paper/REPORT_FINAL.tex](/home/jasongao/Study/drone_detect_v3/paper/REPORT_FINAL.tex:272)。如果 reviewer 想要 split-averaged、seed-averaged 或公开 benchmark 级证据，这只能靠新实验。
- **需要新实验才能解决**：`R034` 机制消融现在已诚实写成 `group 17` targeted probe，而不是全局 factorization，[paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:362) [paper/REPORT_FINAL.tex](/home/jasongao/Study/drone_detect_v3/paper/REPORT_FINAL.tex:372)。这已经是正确边界，但如果 reviewer 要“全 clean-split 因子化消融”，仍然需要补实验。
- **需要新实验才能解决**：exact-video branch 依旧高度依赖后处理和 selected clips。现在这已经不是 integrity 问题，而是范围本身就窄；主文也明确写了 `90.2%` bridge-added 和 selected-clip qualifier，[paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:435) [paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:454) [paper/REPORT_FINAL.tex](/home/jasongao/Study/drone_detect_v3/paper/REPORT_FINAL.tex:445) [paper/REPORT_FINAL.tex](/home/jasongao/Study/drone_detect_v3/paper/REPORT_FINAL.tex:464)。

如果硬要再找一个 **repo-local 还能继续硬化但不影响 READY** 的点，我只会给一个很小的 optional nit：
- `CLAIM_AUDIT` 里 `R023b/R030` 的 full-sampled rows 仍把 `FPR 0.000` 放在组合指标里写，[paper/CLAIM_AUDIT_20260420.md](/home/jasongao/Study/drone_detect_v3/paper/CLAIM_AUDIT_20260420.md:72) [paper/CLAIM_AUDIT_20260420.md](/home/jasongao/Study/drone_detect_v3/paper/CLAIM_AUDIT_20260420.md:75)。虽然 scope-check 已经把范围钉住了，[paper/CLAIM_AUDIT_20260420.md](/home/jasongao/Study/drone_detect_v3/paper/CLAIM_AUDIT_20260420.md:78)，但如果想再偏执一点，可以把这两行名字也直接改成 `audited group-17 no-target-prefix FPR`。这是加固，不是阻塞。

4. **Whether Any Claim-Evidence Mismatch / Integrity Risk Remains**

**我这轮没有发现实质性的 claim-evidence mismatch。**

当前 live artifacts 的数字、范围和边界是同步的：
- canonical artifact 治理已经修好，[paper/CLAIM_AUDIT_20260420.md](/home/jasongao/Study/drone_detect_v3/paper/CLAIM_AUDIT_20260420.md:4)
- no-target scope 已进入 scope check，[paper/CLAIM_AUDIT_20260420.md](/home/jasongao/Study/drone_detect_v3/paper/CLAIM_AUDIT_20260420.md:80)
- 回归测试已经专门防止过宽 no-target 表述回流，[tests/test_claim_consistency.py](/home/jasongao/Study/drone_detect_v3/tests/test_claim_consistency.py:39)

所以我的更新结论是：

- **实验包现在是 `READY` 的**
- **剩余风险主要是 scope risk，不是 integrity risk**
- **如果未来想把它卖成更宽泛的 detector/generalization paper，而不是当前这种审计清楚的 case study，才会重新掉回 `ALMOST`，而那时需要的是新实验，不是再修文字。**

</details>

## Final Summary

这次 focused `/auto-review-loop` 的结论不是“实验数字有错”，而是“实验包在 nightmare reviewer 面前有没有会被放大成 claim-integrity 问题的薄弱处”。这些 repo-local 可修补的问题已经全部收紧完毕，并且修补后的外部复核给出了 `9.1 / 10`、`READY`：FPR scope 已明确限定到 audited `group 17` prefix，clean 与 exact-video 的图示边界已经加粗，`R011` 更大 backbone 负结果也已正式进入 live papers 和 claim audit。

当前剩余的硬问题更像 case-study 本身的天然天花板：单次 split、单个 seed、三视频私有数据、以及还没跑出的全 clean-split factorized controls。换句话说，当前实验部分已经达到“边界明确、证据同步、scope 风险被诚实标出”的 `READY`；如果要再往更宽泛的泛化论文方向推进，需要的是新实验，而不是继续做 repo-local 文案修补。

## Method Description

当前方法主线是一个 RGB-first、分辨率自适应的双分支 detector-tracker。高分辨率视频使用通用 `v1` 检测分支，低分辨率视频使用 tiny-target specialist `v3` 分支；两者的切片检测结果通过 NMS 合并后，统一送入同一条分数感知贪心关联与轨迹过滤流水线。研究主线的核心不是“更大模型”，而是让低分辨率目标在检测器输入里保留更多信息，同时用 persistence / score filtering 把新增召回约束成可用的持续轨迹。

在此基础上，`R033` 与 `R034` 把轨迹历史转化为局部恢复能力：当稳定轨迹暂时失去检测框时，仅在预测位置附近做局部运动重检测；`R034` 进一步加入归一化运动预测、历史一致性门控和更早激活条件，专门修复 `group 17 hard_3` 中已诊断的 history-poisoning failure。全文再用分层评测把 center、IoU、presence、no-target FPR 和 continuity 分开审计，并把 clean route 与 exact-video engineering branch 明确分层。

## Focused Clean-Vs-Postprocess Review (2026-04-23 20:00 CST)

> Full timestamped artifact: `review-stage/AUTO_REVIEW_20260423_200022.md`

### Assessment

- Score: `7.0 / 10`
- Verdict: `ALMOST`
- Focused conclusion:
  - the pure `R033/R034` route is good enough to stand as the research result;
  - it is not good enough to silently stand in for the polished postprocessed demo;
  - the safe evidence hierarchy is `R033/R034` clean route -> `R020-R017` exact-video calibrated detector route -> `R023b + R030` post-hoc demo refinement.

### Reviewer Raw Response

<details>
<summary>Click to expand full reviewer response</summary>

Score: `7.0/10`  
Verdict: `ALMOST`

The pure detector+tracker is good enough for a bounded, honest research claim on these 3 video groups, but not good enough to carry the polished demo by itself. The safest evidence hierarchy is: `R033/R034` = clean algorithm evidence, `R020-R017` = exact-video calibrated detector-level upper bound, `R023b+R030` = post-hoc demo refinement only.

**Top 5 Objections**
1. The best-looking result is not the pure algorithm. `R023b+R030` is an exact-video, single-target, post-hoc refinement route, and `90.2%` of final boxes are bridge-added support boxes, so a nightmare reviewer will say the polished route is mostly reconstructed continuity rather than native detector+tracker output. [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:149) [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:198) [paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:462) Minimum fix: never present `R023b+R030` as the main algorithm result; isolate it as a separately labeled demo branch.

2. The clean algorithm is real, but still not strong enough to support a “solved practical system” reading. `R034` improves `hard_3` from `0.310` to `0.560`, but that is still improvement-not-solution; continuity is mixed, and ID switches rise to `10`. `R033` and `R034` also split the clean frontier instead of one route clearly winning everything. [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:146) [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:175) Minimum fix: claim “meaningful clean algorithmic improvement” rather than “strong enough on its own for the final demo standard.”

3. The evidence ladder has two assumption jumps, not one: clean split to exact-video calibration, then exact-video detector route to post-hoc single-target refinement. If those jumps are not visually separated, a hostile reviewer will do apples-to-apples comparisons that your own text says are invalid. [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:48) [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:144) [paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:423) Minimum fix: use three boxes/tables/figures, not one blended performance ladder.

4. “Without postprocess = online, with postprocess = offline” is too sloppy and technically unsafe. It confuses temporal causality with calibration scope. `R020-R017` is exact-video calibrated but still detector-level inference; `R023b` is post-hoc gap-bridging that is genuinely non-causal. [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:85) [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:99) [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:118) Minimum fix: replace the wording with the precise route names below.

5. If you show the polished postprocessed video before the pure route, I will assume you are laundering a post-hoc reconstruction as detector performance. The objection will be: “You showed me the answer key first and only later admitted the algorithm itself is weaker.” [paper/IEEE_JOURNAL_ENGLISH.tex](/home/jasongao/Study/drone_detect_v3/paper/IEEE_JOURNAL_ENGLISH.tex:488) [paper/REPORT_DRAFT.md](/home/jasongao/Study/drone_detect_v3/paper/REPORT_DRAFT.md:198) Minimum fix: show `R034` first, then `R020-R017`, then `R023b+R030`, with persistent on-screen labels.

**Online vs Offline Wording**
Too sloppy.

Recommended phrasing:
- `R033/R034`: `clean, temporally causal detector-tracker route`
- `R020-R017`: `exact-video-calibrated detector-level route`
- `R023b+R030`: `exact-video, post-hoc non-causal single-target refinement route`

Precise replacement sentence:
`R034` is our clean temporally causal detector-tracker result. `R020-R017` is an exact-video-calibrated detector-level operating point. `R023b+R030` adds post-hoc single-target gap bridging and box calibration for a polished exact-video demo, and is not directly comparable to the clean route.

**Minimum Honest Claim Set**
- On these 3 local video groups, the RGB-first tiled detector+tracker clearly outperforms the classical RGB baseline, while IR late validation and MOG2 are negative or non-helpful controls.
- `R033` and `R034` are genuine clean, temporally causal algorithmic improvements, not just demo-side polishing.
- `R034` is the strongest clean route for center localization, presence, and `group 17 hard_3` recall; `R033` remains slightly better on clean IoU@0.5.
- The clean hard case is improved, not solved: `group 17 hard_3` rises from `0.310` to `0.560`, but clean continuity is still imperfect.
- `R020-R017` is a strong exact-video calibrated detector-level operating point for videos `01/17/21`, but it is not directly comparable to the clean split.
- `R023b+R030` gives the strongest final visual demo under a one-target prior and post-hoc refinement, but it does not measure detector-native framewise output or broad generalization.

The plain answer is: yes, the pure route is good enough to be the research result, but no, it is not good enough to silently stand in for the polished video. Show the clean route separately and first; then show the exact-video detector route; only then show the polished postprocessed video as a clearly labeled upper-bound demo.

</details>

### Actions Taken

- updated `scripts/render_tracking_video.py` so clean-route overlay exports no longer inherit a misleading hard-coded `r023b` filename;
- rendered full `R034` clean overlay videos for groups `01`, `17`, and `21`;
- rendered a focused `group 17` `R033` clean overlay video as the most useful strict-IoU comparison against `R034`.

### Results

- new clean-video artifacts now exist under:
  - `experiments/exp-20260423-r034-clean-overlay-videos/`
  - `experiments/exp-20260423-r033-group17-clean-overlay-video/`
- all four MP4 outputs open successfully and decode first/middle/last checked frames correctly;
- the repo now contains a clean-route visual package that can be shown before any calibrated or postprocessed demo.

### Status

- Loop stopped after round 1 because the user asked for a focused algorithm-versus-postprocess assessment rather than another hardening cycle.
- The next recommended presentation order is:
  - `R034` clean route first;
  - `R020-R017` exact-video detector route second;
  - `R023b + R030` polished post-hoc demo last.
