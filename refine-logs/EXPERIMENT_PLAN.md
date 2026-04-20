# Experiment Plan

**Problem**: 在本地复杂背景 RGB / RGB-IR 视频上，把当前 resolution-adaptive hybrid RGB detector 从“已经最强”继续推进到“更惊艳、短板更少”，但不破坏当前诚实、可解释、可写进报告的主线。  
**Method Thesis**: 不再盲目换大模型或重做多模态主链，而是围绕 hybrid adaptive detector 做针对性增强，优先解决 `group 17` 后半段 tiny-target recall 与 track continuity 的剩余短板，用最少新增复杂度换取最有说服力的增益。  
**Date**: 2026-04-19 19:59 CST

## Claim Map

| Claim | Why It Matters | Minimum Convincing Evidence | Linked Blocks |
|-------|-----------------|-----------------------------|---------------|
| C1: 当前 hybrid adaptive detector 还能通过面向 hard tiny-target interval 的轻量增强继续提升，并接近“几乎无短板”的结果。 | 这是“效果还要更强”的核心诉求，也是最值得追加实验的主线。 | persistent bbox F1 从 `0.866` 提升到 `>= 0.890`，且 `group 17` persistent bbox F1 从 `0.734` 提升到 `>= 0.780`，`group 01` 不低于 `0.955`，no-target FPR 维持 `<= 0.01`。 | B1, B2, B4 |
| C2: 最有效的提升来自针对性数据/推理/关联设计，而不是简单堆更大模型、盲目引入 IR、或把系统做得更复杂。 | 这决定报告是否显得有判断力，也直接回应 novelty 和 simplicity 风险。 | 一条轻量增强路线优于“大而泛”的替代路线；IR 或复杂扩展若未带来稳定收益，则以负结果支持“克制设计”叙事。 | B2, B3 |

## Paper Storyline

- Main paper must prove:
  - hybrid adaptive detector 已经是可信主线，并且还能通过少量针对性增强继续变强；
  - 关键增益来自 tiny-target hard interval 的诊断驱动优化，而不是堆料；
  - 复杂扩展若没有带来稳定收益，应被明确裁掉。
- Appendix can support:
  - 更细的 hard interval 分段分析；
  - 附加 tracker continuity 指标与可视化；
  - 轻量 IR rescue 或更大 YOLO 变体的负结果。
- Experiments intentionally cut:
  - 从头重做 RGB-IR 主链融合；
  - 大范围 classical baseline 继续扫参；
  - 没有明确 claim 支撑的盲目 backbone 大搜索。

## Experiment Blocks

### Block 1: Tiny-Target Hard-Interval Strengthening
- Claim tested: 针对 `group 17` hardest interval 的数据构造与推理尺度增强，能显著抬升主方法而不伤害其他组。
- Why this block exists: 当前最明显短板仍在 `group 17 hard_2/hard_3`，这里是“惊艳提升”最可能出现的地方。
- Dataset / split / task:
  - 现有 `01/17/21` 三组；
  - 保持现有 sampled-frame evaluation protocol；
  - 训练时仅强化低分辨率 / hardest interval 暴露，不改变最终测试协议。
- Compared systems:
  - current hybrid adaptive detector
  - H1-a: 更密 hard-case dataset v3
  - H1-b: 更小 tile / 更高 imgsz 的 low-res branch
  - H1-c: H1-a + H1-b 联合版
- Metrics:
  - 主指标: persistent bbox precision / recall / F1 @ center 30 px
  - 次指标: group-wise F1, `hard_1/hard_2/hard_3` 分段 F1, no-target FPR
  - 补充: track coverage, mean fragments, ID switches
- Setup details:
  - 以当前 `v2` specialist 为起点；
  - 重点试三种低分辨率增强:
    - 更密采样: `group 17` 再从 `frame_stride=5` 下探到 `3` 或对 hard interval 额外重复采样；
    - 更积极正样本保留: 保留 center-containing tiles 外，再允许少量 near-center context tiles；
    - 更强推理放大: low-res branch 试 `tile_size=384/448/512`、`overlap=0.5~0.6`、`imgsz=896/960`。
  - 训练预算先控制在每个变体 `8-12` epochs，优先 warm-start。
- Success criterion:
  - `group 17` persistent bbox F1 提升至少 `+0.04`；
  - overall persistent bbox F1 提升至少 `+0.02`；
  - `group 01` 不出现明显回退，no-target FPR 不恶化。
- Failure interpretation:
  - 若 recall 提升但 precision 明显掉，说明 tiny-target branch 已接近 clutter 上限，需要转向更好的关联或后处理；
  - 若 group 17 仍无提升，说明当前瓶颈不只是尺度，而是跨帧稳定性。
- Table / figure target:
  - 主文 Table 1 主结果增强行；
  - Figure 3: `group 17` hard interval 前后对比帧。
- Priority: MUST-RUN

### Block 2: Continuity and Association Cleanup
- Claim tested: 当前剩余短板更多是 continuity / association cleanliness，而不是纯 detector score；轻量 tracking cleanup 能把 detector gain 转成更稳定的最终 F1。
- Why this block exists: hybrid 已经把 false alarm 压得很低，下一步最值得拿的是 continuity。
- Dataset / split / task:
  - 使用 Block 1 中最强 detector 候选；
  - 在固定检测结果上做 tracking / persistence 层 ablation。
- Compared systems:
  - current tracker setting
  - H2-a: 自适应 `max_distance / max_gap`
  - H2-b: 速度先验或线性运动外推
  - H2-c: track score smoothing / delayed confirmation
- Metrics:
  - 主指标: persistent bbox F1
  - 次指标: track coverage, mean fragments per GT track, ID switches
  - 守门指标: no-target FPR, precision 不得显著掉点
- Setup details:
  - 只改 `scripts/infer_yolo_tiled.py` 中关联与持久化逻辑；
  - 优先尝试:
    - 按视频分辨率自适应关联距离；
    - 短时丢失后的运动外推重连；
    - 对低置信但连续一致的 detections 进行 track-level 累积确认。
- Success criterion:
  - 在不降低 overall precision 超过 `0.01` 的前提下，coverage 提升到 `>= 0.82` 或 overall F1 再增 `>= 0.01`。
- Failure interpretation:
  - 若 continuity 指标好转但 F1 不变，说明 evaluator 对关联收益不敏感，可把 continuity 结果降到 appendix；
  - 若 precision 被拖垮，说明当前系统已不适合继续放松 persistence。
- Table / figure target:
  - 主文 ablation table 一行；
  - Appendix continuity table。
- Priority: MUST-RUN

### Block 3: Simplicity Defense Against Bigger / Heavier Alternatives
- Claim tested: 真正有效的是诊断驱动轻量增强，而不是简单换更大模型。
- Why this block exists: 你希望“非常惊艳”，但报告需要证明不是靠 brute force。
- Dataset / split / task:
  - 同样三组；
  - 只比较一到两个更重替代项，避免无穷搜索。
- Compared systems:
  - strongest lightweight hybrid
  - H3-a: 更大 detector backbone 一档，例如 `yolov8s`
  - H3-b: 单模型高放大高成本配置
- Metrics:
  - 主指标: persistent bbox F1
  - 次指标: 推理成本、训练时长、是否破坏 no-target FPR
- Setup details:
  - 限制为最多两个 heavier baselines；
  - 可直接复用最优 dataset；
  - 记录 GPU 时间与推理速度即可，不必做完整系统 profiling。
- Success criterion:
  - 若轻量增强已经接近或优于 heavier baseline，则主文可明确宣称“更复杂并非必要”；
  - 若 heavier baseline 明显更强，则重新评估主线，但要求提升足够大才值得换故事。
- Failure interpretation:
  - 若更大模型只是小幅好但明显更慢，应作为 appendix 说明“性价比不高”；
  - 若更大模型碾压当前方法，说明当前“几乎无短板”目标需要接受更高复杂度。
- Table / figure target:
  - 主文或 appendix 的 simplicity defense table。
- Priority: MUST-RUN

### Block 4: Optional IR Rescue Probe
- Claim tested: IR 在当前项目里最多是局部补救信号，而不是应被提升为主链。
- Why this block exists: 这是为了避免后面继续被“要不要再上 IR”反复打扰；把它一次性判清。
- Dataset / split / task:
  - 只在 low-res / hard interval 上试；
  - 不重做多模态训练。
- Compared systems:
  - strongest RGB-only hybrid
  - H4-a: IR 仅用于低置信 track rescue
  - H4-b: IR 仅用于 hard interval secondary vote
- Metrics:
  - 主指标: `group 17 hard_2/hard_3` persistent bbox F1
  - 守门指标: overall F1, no-target FPR
- Setup details:
  - IR 只做 conditional rescue，不做全局 gating；
  - 必须保证实现量很小，否则直接 cut。
- Success criterion:
  - 仅当 `group 17` hard interval 有明确净增且 overall 不退化，才保留为 appendix positive result。
- Failure interpretation:
  - 若继续无收益，就更强地支持“RGB-first, IR-auxiliary”结论。
- Table / figure target:
  - Appendix one-row probe 或负结果说明。
- Priority: NICE-TO-HAVE

### Block 5: Qualitative Failure and Near-Solution Audit
- Claim tested: 即使还没完全无短板，也能清楚说明剩余失败模式已经很窄、很具体。
- Why this block exists: “惊艳”不只看数字，也看 qualitative story 是否干净。
- Dataset / split / task:
  - 汇总 `group 17 hard_3`、`group 21 hard interval`、`group 01` 稳定段。
- Compared systems:
  - tuned RGB B1
  - YOLO v1 fixed
  - current hybrid
  - strongest post-plan variant
- Metrics:
  - 定性成功/失败帧；
  - 可辅以每段 F1 与 track continuity 标注。
- Setup details:
  - 每组挑 2-3 个最能说明问题的 clip/frame；
  - 显示“为什么现在更接近无短板”。
- Success criterion:
  - 能形成一页非常直观的 before/after 证据。
- Failure interpretation:
  - 若 qualitative 仍显混乱，说明数值增益不够“惊艳”，需要谨慎包装。
- Table / figure target:
  - 主文 qualitative figure。
- Priority: MUST-RUN

## Run Order and Milestones

| Milestone | Goal | Runs | Decision Gate | Cost | Risk |
|-----------|------|------|---------------|------|------|
| M0 | 校验当前 best run 与 evaluator 完整复现 | 复跑 current hybrid eval + 生成 hard interval breakdown | 指标与已记录 `0.866 / 0.734 / 0.879` 基本一致再继续 | 低 | 若复现不稳，后续所有改进都不可信 |
| M1 | 做 tiny-target strengthening 小规模筛选 | `dataset v3` + `low-res branch` 3 个候选 | 至少 1 个候选在 `group 17` 提升 `>= +0.04` 才进入下一阶段 | 中 | 可能只抬 recall 不抬最终 F1 |
| M2 | 在最强 detector 候选上做 continuity cleanup | 2-3 个 tracking 变体 | 若 F1 或 coverage 明显提升且 precision 守住，则固化到主方法 | 低到中 | tracker 放松可能引入 clutter |
| M3 | 做 complexity reality check | 1 个 bigger backbone + 1 个 heavier single-model setup | 若重模型没有明显碾压，就锁定轻量主线 | 中到高 | GPU 成本较高，且可能诱发换故事冲动 |
| M4 | 只在需要时做 IR rescue probe | 1-2 个 conditional IR 变体 | 只有 hard interval 明显净增才保留，否则 cut | 低 | 很可能再次得到负结果 |
| M5 | 产出最终图表与失败分析 | 表格、分段图、qualitative figure | 结果足够稳定即可转报告写作 | 低 | 若缺可视化，故事感染力不足 |

## Compute and Data Budget

- Total estimated GPU-hours:
  - M0: `< 0.5`
  - M1: `6-12`
  - M2: `< 1`
  - M3: `4-8`
  - M4: `< 1`
  - 合计 must-run 约 `10-20 GPU-hours`
- Data preparation needs:
  - `group 17` hard interval 更密采样或过采样；
  - 可能需要给 dataset builder 增加 hard-interval 定向重复采样开关。
- Human evaluation needs:
  - 只需人工挑选 qualitative cases，不需要新增标注。
- Biggest bottleneck:
  - low-res hardest interval 的 recall 与 continuity 能否同时提升，而不是一升一降。

## Risks and Mitigations

- Risk: hard-case 数据增强把 `group 17` 做强了，却伤到 `group 01`。
- Mitigation: 保持高分辨率 branch 完全独立，只允许 low-res branch 与 routing 变化。

- Risk: detector recall 提升无法转化为 persistent F1。
- Mitigation: 把 tracking cleanup 单独设成 Block 2，而不是把 detector 和 tracker 混在一起解释。

- Risk: 为了追求“惊艳”而开始无边界堆复杂度。
- Mitigation: 只允许一个 heavier backbone baseline 和一个 heavy single-model baseline，超出即 cut。

- Risk: IR 再次分散注意力。
- Mitigation: IR 仅允许作为 optional rescue probe，并且只能放在 low-confidence / hard interval 条件触发。

## Final Checklist

- [ ] Main paper tables are covered
- [ ] Novelty is isolated
- [x] Simplicity is defended
- [x] Frontier contribution is explicitly not claimed
- [x] Nice-to-have runs are separated from must-run runs

