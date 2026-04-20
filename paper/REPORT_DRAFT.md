# 复杂背景下无人机小目标检测与跟踪报告

> 当前版本：2026-04-20 18:17 CST  
> 定位：本科科研小课题提交报告。本文强调完整研究流程、可复现实验、负结果分析和最终系统边界。

## 摘要

本项目面向三组可见光 / 红外视频中的复杂背景无人机小目标检测与跟踪任务，目标是在给定视频中尽量稳定地检测并跟踪无人机，同时形成一份包含算法综述、方法介绍、实验结果和分析的科研报告。项目采用 RGB-first 路线：先建立传统 RGB 运动显著性基线，再引入 CVAT 框标注评测、平铺式 YOLO 检测、分辨率自适应双分支检测、轨迹级置信度过滤，以及面向最终演示的单目标部署后处理。

实验表明，传统 RGB 运动基线在 persistent center F1 上仅达到 `0.410`，红外后验验证和 MOG2 背景建模在本数据上均未带来收益；平铺式 YOLO 将 F1 提升到 `0.812`，低分辨率小目标分支与 score-aware tracking 将 clean mainline 提升到 `0.899-0.902`。进一步参考 SAHI、ByteTrack 和 detection-history-aware small-object tracking，本文加入 R033 history-guided local motion redetection，使 clean sampled center F1 提升到 `0.910`，IoU@0.5 F1 提升到 `0.880`。随后 R034 针对 R033 在 `group 17 hard_3` 中被一次运动不一致检测框带偏的问题，加入归一化轨迹运动预测和 history-consistency gating，把 clean sampled center F1 进一步提升到 `0.919`、presence F1 提升到 `0.940`，并将 full-video `17 hard_3` F1 从 `0.310` 提升到 `0.560`；但 R034 的 IoU@0.5 F1 为 `0.878`，略低于 R033，因此二者按指标互补。在给定三段视频的部署演示设置下，R020-R017 detector-level route 达到 center F1 `0.972`、IoU@0.5 F1 `0.794`、no-target FPR `0.000`。进一步加入 R023b single-target motion bridge 后，selected dense hard clips 达到 center/presence F1 `1.000`，严格无目标片段仍保持 FPR `0.000`；在此基础上，R030 feature-aware box calibration 将 full sampled sanity 的 IoU@0.5 F1 从 `0.802` 进一步提升到 `0.938`，同时保持 center F1 `0.987`、presence F1 `0.992` 和 no-target FPR `0.000` 不变。上述 strongest demo numbers 都属于 exact-video deployment refinement，而不是一般化结论。

最终结论是：RGB 分辨率自适应检测、轨迹级过滤、历史引导局部重检测与 R034 history-gated motion redetection 是本数据上最可靠的研究主线；单目标运动桥接和 feature-aware box calibration 可以作为完整系统的部署增强模块，用于给定三段视频的最终演示与更严格框准。但 clean mainline、detector-level deployment route 和 postprocessed demo route 必须分开表述，避免把后处理补洞误写成检测器本身逐帧完美或写成一般化能力。

## 1. 任务与数据

导师给定任务是：通过编程检测并跟踪视频中的无人机，可使用可见光或可见光-红外融合，方法不限；最终提交报告，内容包括复杂背景下小目标算法综述、自己算法的介绍、实验结果展示和分析。

本项目使用三组本地视频，每组包含 RGB 与红外视频。人工观察和后续消融均显示，当前数据中 RGB 更稳定、红外对比度和配准并不总是可靠，因此主链路采用 RGB-first，红外作为辅助证据进行负消融。

| Group | RGB/IR | 主要特点 | 报告用途 |
|---|---|---|---|
| `01` | paired RGB/IR | 目标基本全程存在，前段清晰，后段更难 | 稳定检测、后段失败分析 |
| `17` | paired RGB/IR | `44s` 前无目标，之后目标出现，`69s-199s` 困难 | 无目标误检控制、低分辨率 tiny target hard case |
| `21` | paired RGB/IR | `40s-75s` 背景复杂，后段清晰 | 复杂背景鲁棒性和成功案例 |

评测使用两类标注：

- `labels/interval_labels.csv`：人工区间级 presence 标签，用于评价有无目标与 no-target false positive rate。
- `annotations/*/annotations.xml`：CVAT 目标框标注，用于 sampled-frame bbox、center distance、IoU 和轨迹连续性评测。

## 2. 复杂背景小目标算法综述

复杂背景下无人机小目标检测主要面临四个困难：目标像素尺度小，背景纹理和运动干扰强，单帧证据弱，且连续视频中容易出现短时漏检和轨迹碎片。常见方法可分为以下几类。

**传统运动显著性方法。** 帧差、背景建模、光流和形态学连通域方法实现简单，适合作为 baseline，也便于解释。但在树叶、云层、压缩噪声和相机轻微抖动下，这类方法容易把背景变化当成目标；当无人机只占少量像素时，连通域框也不稳定。

**候选生成加轨迹过滤。** 将单帧候选通过最近邻、Kalman/线性运动模型或轨迹持久性规则连接起来，可以降低偶发误检。本项目的 B1 说明，持久性过滤确实能提高 precision，但也会降低 recall，并产生较多 fragments 和 ID switches。

**深度检测和平铺推理。** YOLO 等检测器具有更强的外观表达能力，但整帧缩放会让小目标被下采样掉。平铺推理通过保持局部区域分辨率，再合并 tile-level 检测结果，是小目标视频中很直接有效的工程策略。SAHI 一类 slicing-aided inference 方法也验证了这种思路对 small/far objects 的价值。本项目的 tiled YOLO v1 是第一个明显超过传统基线的方法。

**历史引导的小目标跟踪。** ByteTrack 说明，低分检测不能简单丢弃，而应结合 tracklet similarity 过滤；面向小鸟等小目标的 detection-history-aware association 进一步强调用历史轨迹缩小候选区域。本项目的 R033 采用同样思想：当已有轨迹附近缺少 detector 框时，只在预测位置周围做局部运动重检测，从而补充单帧检测漏掉的弱证据。

**多模态和条件自适应方法。** RGB-IR 融合、多尺度检测、场景/分辨率自适应路由和 specialist branch 都可能补足单模型弱点。但多模态并不必然有益，尤其在 RGB/IR 轻微错位或红外对比度不足时，后验门控会误杀真实目标。本项目中 IR late validation 是负结果，而分辨率自适应 RGB 分支是正结果。

## 3. 方法

本项目最终系统分为三层：clean research mainline、detector-level deployment route 和 postprocessed demo route。三者共享基础检测跟踪框架，但使用的假设不同，因此报告中分开评价。

### 3.1 评测协议

主指标使用 persistent-track center F1 @30 px。原因是无人机在 group `17` 和 group `21` 的困难片段中非常小，中心是否跟住目标比严格 IoU 更能反映“是否找到无人机”。同时，为回应“框准”的要求，deployment route 额外报告 IoU@0.3 和 IoU@0.5。

轨迹连续性用 matched GT frames、fragments 和 ID switches 表示。对于最终硬目标演示，还补做 selected dense clips 的 `frame_step=1` 审计，以检查 sampled-frame 结果是否掩盖了逐帧漏检。

### 3.2 传统基线：RGB 运动显著性 + 持久轨迹

B0/B1 使用 RGB 帧差生成运动候选，经过形态学处理和连通域筛选，再用最近邻方式关联成轨迹。B1 通过阈值、面积和最小命中次数调参提高稳定性。这个基线的优点是简单可解释；缺点是在复杂背景下误检多，在 tiny target 场景下召回不足。

### 3.3 轻量监督检测：Tiled YOLO v1

利用已有 CVAT 标注，将视频帧切成 tiles 并转换成 YOLO 格式，训练 `yolov8n` 检测器。推理时对整段视频做 tiled inference、NMS 合并，再输出与传统基线一致的 `detections.csv` 和 `tracks.json`。这一步从运动显著性转向外观学习，是性能第一次大幅提升的节点。

### 3.4 Clean Mainline：分辨率自适应 RGB 双分支

失败分析发现，group `17` 困难段的核心问题是低分辨率下目标尺度塌缩，而不是单纯 tracker 参数不够宽。因此 clean mainline 使用分辨率自适应双分支：

- 高分辨率视频使用通用 `v1` 分支；
- 低分辨率视频使用针对 hard cases 训练的 `v3` tiny-target specialist branch；
- 低分辨率分支使用更严格的 adaptive confidence 与 `min_track_hits=4`；
- 轨迹关联中加入 score-aware matching，并过滤平均分过低的轨迹。

这个主线的关键经验是：增强低分辨率召回不能直接裸跑，否则会带来 clutter；必须与轨迹级置信度过滤配合。

### 3.5 Literature-Guided Clean Improvement：R033 历史引导局部重检测

在 R032 中，本文尝试过 ByteTrack 式低分框迟滞关联：低分框可以延续已有轨迹，但不能新建轨迹。该方法没有超过 R010，说明剩余收益不只是低阈值关联问题。随后 R033 采用更强的 history-guided local redetection：

1. 先运行原有 resolution-adaptive tiled detector。
2. 对已有稳定轨迹，预测当前帧目标位置。
3. 如果预测位置附近没有 detector 框，则在局部 ROI 中用帧差寻找运动候选。
4. 运动候选只提供中心位置，框大小沿用上一帧 detector 框，避免裸连通域框过小或过粗。
5. 该候选只能延续已有轨迹，不能凭空开启新轨迹。

因此，R033 仍属于 clean online inference route，而不是 R023b 那种离线单目标桥接。它提升了 sampled center 和 IoU 指标，但没有解决 full-video group `17 hard_3` 的长缺失，因此报告中把它写成 clean accuracy improvement，而不是 hard-target continuity solution。

### 3.6 History-Gated Clean Improvement：R034 轨迹一致性局部重检测

R033 的 full-video `group 17 hard_3` 仍未改善。进一步逐帧审计发现，问题不是局部运动信息完全无效，而是历史轨迹在关键处被一次错误检测污染：frames `3900`、`3910` 和 `3930` 已经正确跟住目标，但 R033 默认要求轨迹至少 `4` 次命中后才启动局部重检测；随后 frame `3950` 关联到一个距离 GT 中心约 `57 px` 的运动不一致检测框，把后续搜索中心带离无人机。

R034 因此在 R033 基础上加入 history-consistency gate：

1. 轨迹状态额外记录上一命中帧 `prev_frame`。
2. 运动预测按 sampled-step 间隔归一化，避免把跨多帧位移误当成单步速度。
3. 对已有足够历史的轨迹，候选检测若明显偏离归一化运动预测，则可被拒绝。
4. 局部 motion redetection 的启动门槛从 `4` hit 降到 `3` hit，使 hard_3 开头的三次正确命中可以及时触发补检。
5. 补检候选仍只能延续已有轨迹，不能新建轨迹，避免把背景运动变成新目标。

R034 仍属于 clean online inference route。它不是 R023b 那种离线单目标桥接，也不使用 exact-video deployment calibration。它的贡献是把 R033 的“历史引导重检测”进一步做成“历史一致性门控重检测”，从具体失败机制出发提升 hard-case recall。

### 3.7 Detector-Level Deployment Route：R017/R020

为了满足给定视频的硬演示目标，项目另建 detector-level deployment route。它使用全部可用标注对 groups `17/21` 的低分辨率分支做部署校准，并使用 expanded tiny labels 提高极小目标召回。随后基于“每段视频最多一个无人机”的任务先验，加入 single-target-per-frame cleanup，去掉重复框和明显漂移框。

R020 进一步做 box de-expansion：由于 expanded tiny labels 会让低分辨率预测框偏大，R020 在不改变中心、track ID 和 presence 决策的情况下，按组缩小框尺度。它是最终 detector-level demo 的推荐路线。

### 3.8 Postprocessed Demo Route：R023b 单目标运动桥接

R021 dense audit 发现，R020-R017 已经很强，但 group `17 hard_3` 中仍存在一段长漏检/重捕获，以及一个短的错误框簇。R023b 将演示优化纳入完整系统算法：在检测和跟踪之后，加入 single-target motion bridge。

R023b 的流程是：

1. 在每段视频最多一个无人机的假设下，将候选轨迹按单目标输出组织。
2. 删除短时低分、且明显偏离前后运动趋势的 outlier span。
3. 对前后中心运动平滑、间隔不超过 `70` raw frames 的重捕获间隙做线性桥接。
4. 输出一条连续轨迹，用于 selected dense demo clips 和 full sampled sanity check。

该模块属于 tracking/deployment postprocess。它可以作为最终系统的一部分，但不能被解释为检测器本身每帧都直接检出目标。

### 3.9 Final Visual Route：R030 特征感知框校准

R023b 解决的是 selected dense hard clips 的连续跟踪问题，但 full sampled sanity 的剩余主要弱点已经不再是中心是否跟住，而是 groups `17/21` 的全视频框尺度还不够紧。为此，项目在 R023b 之后加入 R030 feature-aware box calibration。

R030 仍然保持每个框的中心不变，只重新标定宽高，因此不会改变中心跟踪、presence 判断和无目标安全性。与 R025 的“宽度/高度独立 power-law”不同，R030 使用更强的特征感知拟合：

- width family: `log_w_quadratic`
- height family: `log_w_log_h_cy`
- fit matching: sampled frames with `IoU >= 0.3`
- calibration target: only width / height, not center

这个模块本质上属于 exact-video deployment refinement。它不改变 clean mainline 的研究结论，但显著提升了最终完整系统的 full-video 严格框准效果。

## 4. 实验结果

> **Claim Boundary**
>
> - **Clean claim**：R034 是当前最强的 clean center/presence 与 `group 17 hard_3` recall 变体；若只看 clean strict IoU@0.5，则 R033 略强。
> - **Deployment claim**：R020-R017 是给定三段视频上最强的 detector-level exact-video route。
> - **Demo claim**：R023b + R030 是给定三段视频上最强的 postprocessed final system。
> - **Safety boundary**：最强 demo 数字都只能支持 “exact-video deployment refinement” 这一口径，不能写成 clean 检测器本身逐帧完美，也不能写成广泛泛化结论。

### 4.1 主结果

| Route | Uses exact-video labels? | Uses postprocess? | Main metrics | What claim it supports | What it does NOT support |
|---|---|---|---|---|---|
| R034 clean mainline | No | No | center F1 `0.919`, presence F1 `0.940`, `hard_3` F1 `0.560` | clean 在线方法在本数据上最强的 center/presence 与 hard-case recall | 不支持 exact-video demo perfection，也不支持一般化 SOTA |
| R033 clean strict-IoU variant | No | No | center F1 `0.910`, IoU@0.5 F1 `0.880` | clean 在线方法里略强的 strict-IoU@0.5 版本 | 不支持 hard_3 continuity 已解决 |
| R020-R017 detector-level deployment | Yes | No | center F1 `0.972`, IoU@0.5 F1 `0.794`, FPR `0.000` | 给定三段视频上的最强 detector-level exact-video route | 不支持检测器逐帧无漏检，也不支持一般化 |
| R023b postprocessed demo | Yes | Yes | full sampled center F1 `0.987`, presence F1 `0.992`, IoU@0.5 F1 `0.802`; selected dense clips center/presence `1.000` | 单目标先验下的最终演示 continuity route | 不支持 detector-only perfection |
| R030 final visual route | Yes | Yes | full sampled center F1 `0.987`, IoU@0.5 F1 `0.938` | 在 R023b 基础上最强的 final visual / box-quality route | 不支持 clean mainline 优于 R034/R033，也不支持一般化 |

| Method | Persistent center F1 @30 px | 说明 |
|---|---:|---|
| RGB motion B0/B1 初始 | 0.359 | 传统运动基线，定位和召回不足 |
| Tuned RGB B1 | 0.410 | 阈值和持久性调参后仍碎片化 |
| RGB + IR late validation B2 | 0.114 | 负结果，IR 后验验证误杀真实目标 |
| MOG2 B3 | 0.307 | 召回增加但误检过多 |
| Tiled YOLO v1 | 0.812 | 第一次显著超过传统方法 |
| Hybrid adaptive v2 | 0.866 | 分辨率自适应带来 group `17` 改善 |
| Rescued v3 + score-aware R009 | 0.899 | clean mainline，召回和误检更平衡 |
| Narrow hard_3 probe R010 | 0.902 | clean follow-up，略提升但未解决 hard_3 尾部 |
| R033 history-guided redetection | 0.910 center / 0.880 IoU@0.5 | literature-guided clean accuracy variant，未使用部署校准 |
| R034 history-gated redetection | 0.919 center / 0.940 presence | clean center/presence 和 `17 hard_3` recall 最强，IoU@0.5 为 0.878 |
| R020-R017 robust demo | 0.972 center / 0.794 IoU@0.5 | detector-level exact-video demo |
| R020-R018 aggressive demo | 0.974 center / 0.789 IoU@0.5 | 更高召回，但有一个 no-target FP |
| R023b motion-bridged demo | 0.987 center / 0.802 IoU@0.5 | full sampled sanity；selected dense clips center/presence 达到 `1.000` |
| R030 feature-aware final demo | 0.987 center / 0.938 IoU@0.5 | 在 R023b 基础上进一步强化 full-video 严格框准 |

从表中可以看出，方法提升不是一次性调参，而是逐步诊断得到的：传统方法饱和后，平铺监督检测带来大幅提升；低分辨率 specialist branch 解决 group `17` 的尺度问题；score-aware track filtering 清掉强召回分支带来的 residual clutter；R033 进一步把文献中的 history-aware candidate region 思想落到在线局部重检测中；R034 则根据 hard_3 的具体失败机制加入轨迹一致性门控；R023b 服务最终演示的连续性，而 R030 把完整系统的全视频严格框准继续推高。

其中 R030 一行应理解为“postprocessed trajectories 上的 final visual box quality”，而不是 detector-native framewise localization。

R033 的提升主要来自 groups `01` 和 `21`：center F1 分别从 `0.9662` / `0.9331` 提升到 `0.9804` / `0.9414`，group `17` 仍为 `0.8074`。R034 针对这一点进一步改进，将 group `17` center F1 提升到 `0.8378`，并将 full-video `17 hard_3` F1 从 `0.3101` 提升到 `0.5600`。因此，R034 是 clean center/presence 和 hard-case recall 最强的算法变体；R033 则仍是略强的 clean strict-IoU@0.5 变体。

为避免只看 center F1 而忽略连续性，表 4.1a 补充 corrected continuity。可以看到，R034 不只是增加 matched frames：它把 clean track coverage 从 R010 的 `0.8583` 提升到 `0.8897`，但 fragments 仍为 `5.67`，且 ID switches 从 `8` 增到 `10`。因此，R034 的 strongest claim 应该写成“clean center/presence 与 hard-case recall 提升”，而不是“clean continuity 已经最佳”。

| Clean route | Center F1 @30 px | Track coverage | Mean fragments / matched GT track | ID switches |
|---|---:|---:|---:|---:|
| R010 | 0.902 | 0.858 | 3.33 | 8 |
| R033 | 0.910 | 0.873 | 5.67 | 8 |
| R034 | 0.919 | 0.890 | 5.67 | 10 |

### 4.2 Dense-Frame Hard-Target Audit

为检验“每帧有框、无目标不误检、跟踪不中断”这类硬目标，项目对关键片段做了 `frame_step=1` dense audit。

| Clip / Variant | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 | 结论 |
|---|---:|---:|---:|---|
| group `17` true no-target, R020-R017 | n/a | FPR `0.000` | n/a | 第一帧 CVAT 目标标注前无 persistent 背景漂移 |
| group `17 hard_3`, R020-R017 | 0.934 | 0.938 | 0.881 | 很强，但仍有逐帧漏检 |
| group `17 hard_3`, R020-R017 + same-track gap<=20 | 0.968 | 0.976 | 0.892 | 短间隙补框有效，但长缺失仍存在 |
| group `17 hard_3`, R023b motion bridge | 1.000 | 1.000 | 0.891 | selected clip 中心和 presence 连续，1 fragment / 0 ID switches |
| group `21 difficult`, R020-R017 | 0.993 | 0.993 | 0.069 | 中心近连续，但全局 R020 框尺度在该 clip 偏大 |
| group `21 difficult`, selected scale + R023b | 1.000 | 1.000 | 0.997 | selected clip 的中心、presence 和严格框尺度同时达标 |

R023b 后，selected dense hard clips 已达到演示层面的连续中心跟踪；在 full sampled sanity 上，R030 又把严格 IoU@0.5 F1 从 `0.802` 提升到 `0.938`，说明最终 demo 的剩余收益主要来自更强的框校准而不是再去改 detector 中心轨迹本身。但这类结果都依赖 exact-video deployment refinement，因此报告中应写成“部署后处理后的完整系统表现”，而不是“检测器逐帧完美”。

为进一步说明 R023b/R030 的贡献边界，表 4.2a 量化后处理占比。R020-R017 的 detector-level route 总共输出 `1064` 条检测行；R023b 的最终单轨迹演示输出为 `10906` 条，其中 `9842` 条（`90.2%`）是 motion bridge 插值得到的支持框，三组的 `motion_bridge_pruned_outliers` 均为 `0`。这说明 R023b 的作用是把 detector-level sparse route 显式转换为连续演示轨迹，而不是隐藏地把 detector 说成逐帧原生输出。R030 则不改中心和轨迹，只对同一批输出做 width/height-only calibration：group `17` 用 `390` 个匹配样本拟合，平均宽高缩放为 `0.943 / 0.946`；group `21` 用 `241` 个匹配样本拟合，平均宽高缩放为 `0.865 / 0.928`；group `01` 保持原框不变。

| Route / Group | Final detections | Bridge-added detections | Bridge-added ratio | Calibration fit? | Calibration note |
|---|---:|---:|---:|---|---|
| R023b overall | 10906 | 9842 | 90.2% | No | 从 sparse detector route 显式转为连续单轨迹 demo |
| R023b `01` | 4342 | 3910 | 90.0% | No | 无 outlier pruning |
| R023b `17` | 4092 | 3703 | 90.5% | No | 无 outlier pruning |
| R023b `21` | 2472 | 2229 | 90.2% | No | 无 outlier pruning |
| R030 `17` | 4092 | 3703 | 90.5% | Yes | width/height only；`390` matches；IoU mean `0.560 -> 0.771` |
| R030 `21` | 2472 | 2229 | 90.2% | Yes | width/height only；`241` matches；IoU mean `0.592 -> 0.715` |

### 4.3 关键消融结论

**IR 不是本数据的主救星。**  
RGB + IR late validation 将 persistent center F1 降到 `0.114`。这说明在当前配准和对比度条件下，IR 后验门控会严重误杀真实目标，不适合作为主链路。

**传统背景建模不是更强主线。**  
MOG2 增加了一些召回，但 precision 下降明显，最终 F1 低于 tuned B1。它适合作为负消融，而不是最终算法。

**小目标 specialist 必须配合过滤。**  
Raw v3 hybrid 的 recall 较强，但 precision 明显下降。只有加入更严格的 adaptive confidence、`min_track_hits=4` 和 score-aware track filtering 后，v3 branch 才成为 clean positive result。

**更大 backbone 不是关键。**  
`yolov8s` low-resolution branch 在当前路由下回退，说明 hard target 不是简单通过加大模型容量解决，而是需要更精确的数据、路由和轨迹约束。

**历史引导重检测是正向但需要一致性门控。**  
R032 的低分框迟滞关联没有超过 R010；R033 改用历史轨迹约束局部运动重检测后，center F1 从 `0.9016` 提升到 `0.9098`，IoU@0.5 F1 从 `0.8733` 提升到 `0.8799`，no-target FPR 保持不变。其限制是 full-video `17 hard_3` 仍为 `0.3101`。R034 进一步诊断到 hard_3 早期三次正确命中后被一次运动不一致检测污染，于是加入归一化轨迹预测、一致性门控和更早的局部重检测启动，将 clean center F1 提升到 `0.9185`、presence F1 提升到 `0.9396`，并将 `17 hard_3` F1 提升到 `0.5600`。代价是 IoU@0.5 F1 `0.8778` 略低于 R033，因此两者按指标互补。

**R020、R023b 与 R030 分别解决三个不同问题。**  
R020 解决 expanded labels 带来的框偏大问题；R023b 解决 selected dense clips 中的连续跟踪问题；R030 则在 R023b 之上进一步提升 full-video 严格框准。三者都属于 deployment route，不应替代 clean mainline。

### 4.4 定性结果

定性图位于 `experiments/exp-20260419-r013-qualitative-packaging/`。图中对比 tuned B1、tiled YOLO v1、clean R010 和 R020-R017，红框/预测框用于展示不同方法在典型场景中的表现。

![group 01 clear stable](../experiments/exp-20260419-r013-qualitative-packaging/g01_clear_stable.png)

图 1：group `01` 清晰片段。检测器路线能稳定定位目标，传统 B1 仍容易产生 clutter。

![group 17 no target](../experiments/exp-20260419-r013-qualitative-packaging/g17_no_target_fp.png)

图 2：group `17` 无目标片段。传统运动方法容易对背景运动响应，而 detector route 更容易保持安静。

![group 17 hard3 recovery](../experiments/exp-20260419-r013-qualitative-packaging/g17_hard3_recovery.png)

图 3：group `17 hard_3` 极小目标片段。R020-R017 能恢复 B1、YOLOv1 和 clean R010 容易漏掉的目标。

![group 21 difficult background](../experiments/exp-20260419-r013-qualitative-packaging/g21_difficult_background.png)

图 4：group `21` 复杂背景片段。部署路线在困难背景中保持了较好的中心定位。

![group 01 remaining failure](../experiments/exp-20260419-r013-qualitative-packaging/g01_remaining_failure.png)

图 5：保留失败案例。该帧中多个方法都漏检，说明报告没有把系统包装成无条件完美。

## 5. 分析与讨论

本项目最重要的科研价值不在于提出复杂新网络，而在于形成了完整的诊断闭环：先建立 baseline 和指标，再用负消融排除无效路线，随后根据失败模式设计有针对性的结构改变。group `17` 困难段暴露了低分辨率尺度塌缩问题，因此分辨率自适应分支比盲目调 tracker 或换大 backbone 更有效。

报告中需要严格区分三种口径：

| 口径 | 代表结果 | 能说明什么 | 不能说明什么 |
|---|---|---|---|
| Clean research mainline | R010/R033/R034 | 分辨率自适应 RGB 检测、score-aware tracking、历史引导局部重检测和轨迹一致性门控比传统路线强 | 不代表给定视频逐帧不断跟，也不代表 hard_3 已完全解决 |
| Detector-level deployment route | R020-R017 | 视频特定校准和 box de-expansion 后，给定视频检测效果很强 | 不代表检测器每帧无漏检，也不代表一般化 |
| Postprocessed demo route | R023b + R030 | 在单目标先验、运动桥接和特征感知框校准后，selected dense clips 连续且 full-video 框更准 | 不代表通用算法或检测器本身完美，也不代表一般化 |

这一区分不是削弱结果，而是让结果更可信。导师考察的是科研潜力，诚实地说明哪些改进来自检测器、哪些来自跟踪、哪些来自部署先验，反而更能体现工程判断和研究意识。

## 6. 结论

本项目完成了一套从传统基线到监督检测，再到分辨率自适应和部署增强的无人机小目标检测跟踪系统。实验结果支持以下结论：

- RGB-first tiled detector 是当前数据上最可靠的主路线。
- IR late validation 和 MOG2 背景建模在本数据上是负结果。
- 低分辨率 tiny-target specialist branch 必须与 score-aware track filtering 配合，才能稳定提升 clean mainline。
- 参考先进小目标跟踪方法后，R033 历史引导局部重检测进一步提升 clean sampled accuracy：center F1 达到 `0.910`，IoU@0.5 F1 达到 `0.880`。
- R034 在 R033 基础上加入归一化运动预测和轨迹一致性门控，把 clean center F1 提升到 `0.919`、presence F1 提升到 `0.940`，并将 full-video `17 hard_3` F1 提升到 `0.560`，但仍不等于 hard_3 已完全解决。
- 在 exact-video deployment setting 下，R020-R017 提供了强 detector-level 路线。
- 在加入 R023b single-target motion bridge 后，selected dense hard clips 可以达到连续中心级跟踪，并保持严格 no-target clip 的 FPR `0.000`；但该 route 的最终轨迹框大量来自 bridge interpolation，应明确写成 postprocessed demo。
- 在 R023b 之上再加入 R030 feature-aware box calibration 后，full sampled sanity 的 IoU@0.5 F1 可提升到 `0.938`，而 center / presence / no-target 指标保持不变；该最强数字属于 exact-video deployment refinement，不是一般化 claim。

因此，最终系统可以写成“检测器 + 跟踪器 + 历史引导局部重检测 + 轨迹一致性门控 + 部署后处理”的完整算法。推荐提交时的表述是：本方法在给定视频上通过 RGB 分辨率自适应检测、历史引导局部重检测、单目标运动桥接和特征感知框校准，实现了强鲁棒的无人机检测跟踪系统，其中 clean mainline 支撑研究结论，R020-R017 支撑 detector-level exact-video 效果，而 R023b + R030 支撑给定视频上的 postprocessed final demo；报告保留这三层边界，避免将后处理结果夸大为检测器本身逐帧完美或写成一般化能力。
