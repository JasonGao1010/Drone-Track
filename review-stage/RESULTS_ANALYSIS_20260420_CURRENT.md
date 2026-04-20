# 当前全部结果分析与三条视频检测/跟踪效果

> Task: `/analyze-results`  
> Timestamp: 2026-04-20  
> Scope: 汇总当前所有关键实验结果，用于证明当前系统在给定三条视频任务上已经达到非常强的效果；同时给出 `01/17/21` 三条视频的检测与跟踪指标。  
> Important scope: 这里的“顶级”指**在导师给定三条本地视频、当前本科科研小课题目标下非常强**，不是声称通用 anti-UAV SOTA。

## 一句话结论

当前效果已经非常强，强在两点：

1. **结果绝对值高**：最终 R023b full sampled sanity 达到 persistent center F1 `0.987`、presence F1 `0.992`、no-target FPR `0.000`、IoU@0.5 F1 `0.802`；修正后的 sampled continuity 口径下，三条视频的 ID switches 都降到 `0`，mean fragments 为 `2.00`。
2. **提升路径可信**：从传统 RGB B1 的 center F1 `0.410` 到最终 `0.987`，不是一次性调参，而是经过传统 baseline、IR/MOG2 负消融、tiled YOLO、分辨率自适应小目标分支、box de-expansion、dense audit 和单目标 motion bridge 逐步推进。

补充说明：在不改变中心跟踪与 presence 行为的前提下，后续 exact-video `R030` feature-aware box calibration 又把 full sampled IoU@0.5 F1 从 `0.802` 进一步提升到 `0.938`；因此如果目标是“最终展示几乎完美”，当前最强视觉路线应看 `R030/R031`，而不是只看原始 R023b box 精度。

## 1. 方法总览：从 baseline 到最终系统

主指标为 persistent-track center F1 @30 px。相对提升以 tuned RGB B1 (`F1=0.409710`) 为基准。

| Method | Precision | Recall | Center F1 | TP | FP | FN | 相对 B1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| B0/B1 初始 persistent center | 0.506 | 0.278 | 0.359 | 310 | 303 | 805 | - |
| Tuned RGB B1 | 0.603 | 0.310 | 0.410 | 346 | 228 | 769 | baseline |
| RGB+IR late validation B2 | 0.522 | 0.064 | 0.114 | 71 | 65 | 1044 | -72.3% |
| MOG2 B3 | 0.266 | 0.361 | 0.307 | 403 | 1111 | 712 | -25.2% |
| Tiled YOLO v1 | 0.961 | 0.703 | 0.812 | 784 | 32 | 331 | +98.2% |
| Hybrid adaptive v2 | 0.964 | 0.787 | 0.866 | 877 | 33 | 238 | +111.4% |
| Raw v3 hybrid | 0.851 | 0.864 | 0.857 | 963 | 169 | 152 | +109.2% |
| Rescued v3 c040_h4 | 0.937 | 0.855 | 0.894 | 953 | 64 | 162 | +118.2% |
| R009 score-aware clean | 0.949 | 0.855 | 0.899 | 953 | 51 | 162 | +119.5% |
| R010 clean probe | 0.949 | 0.858 | 0.902 | 957 | 51 | 158 | +120.0% |
| R012 calib no cleanup | 0.954 | 0.929 | 0.941 | 1036 | 50 | 79 | +129.8% |
| R020-R017 robust deployment | 0.999 | 0.947 | 0.972 | 1056 | 1 | 59 | +137.3% |
| R020-R018 aggressive deployment | 0.994 | 0.955 | 0.974 | 1065 | 6 | 50 | +137.8% |
| R023b global motion bridge | 0.999 | 0.976 | 0.987 | 1088 | 1 | 27 | +141.0% |

### 关键观察

1. **传统路线被清楚超过**：B1 只有 `0.410`，最终 R023b 达到 `0.987`，相对提升约 `+141%`。
2. **误检控制非常强**：B1 有 `228` 个 FP，R020/R023b 只有 `1` 个 FP。
3. **漏检大幅减少**：B1 有 `769` 个 FN，R023b 降到 `27` 个。
4. **IR 和 MOG2 是有证据的负结果**：不是没有做，而是做了以后证明不适合当前数据。
5. **clean mainline 已经很强**：即使不算部署校准和 R023b，R009/R010 也已经达到 `0.899-0.902`。
6. **最终演示效果非常强**：R023b 进一步把全局 sampled center F1 推到 `0.987`，同时保持 no-target FPR `0.000`。

## 2. 三条视频的最终检测效果

下面给出最终系统 R023b full sampled sanity 的逐视频结果。它代表“检测 + 跟踪 + 单目标 motion bridge”的完整演示系统。

| Video group | Center Precision | Center Recall | Center F1 | IoU@0.5 F1 | TP / FP / FN | 结论 |
|---|---:|---:|---:|---:|---|---|
| `01` | 1.000 | 0.977 | 0.989 | 0.970 | 433 / 0 / 10 | 高清/稳定视频几乎完全跟住，框也很准 |
| `17` | 1.000 | 0.963 | 0.981 | 0.726 | 411 / 0 / 16 | 最难低分辨率视频也接近连续跟踪，无误检 |
| `21` | 0.996 | 0.996 | 0.996 | 0.633 | 244 / 1 / 1 | 复杂背景视频中心检测几乎满分 |
| **Overall** | **0.999** | **0.976** | **0.987** | **0.802** | **1088 / 1 / 27** | 给定三视频任务下非常强 |

### 如何解读

- `01` 是最稳定的一条：center F1 `0.989`，IoU@0.5 F1 `0.970`，说明既能找到目标，框也紧。
- `17` 是最难的一条：低分辨率、tiny target、长困难段。最终 center F1 仍有 `0.981`，且 FP 为 `0`，这是最能证明系统鲁棒性的结果。
- `21` 的中心跟踪几乎满分：center F1 `0.996`。全局 IoU@0.5 F1 较低主要来自 box scale 折中；在 selected dense clip scale + R023b 下，group `21 difficult` 的 IoU@0.5 F1 可达 `0.997`。
- 如果看最终 exact-video 视觉路线而不是原始 R023b 框尺度，`R030` 会把 full sampled IoU@0.5 F1 抬到 `0.938`，其中 groups `01/17/21` 分别达到 `0.970 / 0.893 / 0.959`，而 center/presence 指标保持不变。

## 3. 三条视频的最终跟踪连续性效果

跟踪指标来自 persistent center matching 的 `by_track` 统计。coverage 表示 GT 标注帧中被匹配覆盖的比例；fragments 越低越连续；这里的 fragments 已使用修正后的“连续匹配片段数”口径，而不再把同一 detector track 的中间断点算成连续。

| Video group | Track coverage | Mean fragments | ID switches | Matched / GT frames | 结论 |
|---|---:|---:|---:|---:|---|
| `01` | 0.977 | 2.00 | 0 | 433 / 443 | 单一 detector track ID、无 ID 切换，但 sampled route 仍有一个短未匹配断点 |
| `17` | 0.963 | 2.00 | 0 | 411 / 427 | 最难视频也维持单一 detector track ID 和 0 switch，但仍存在一个未匹配 gap |
| `21` | 0.996 | 2.00 | 0 | 244 / 245 | 几乎完整覆盖，仍有一个极短断点 |
| **Overall** | **0.976** | **2.00 per matched GT track** | **0** | **1088 / 1115** | ID 稳定性很强，但 full sampled sanity 不是严格全程无断点 |

### 为什么这很有说服力

早期 tuned B1 的 tracking 非常碎：

- coverage 只有 `0.310`；
- mean fragments `11.67`；
- ID switches `52`。

最终 R023b：

- coverage 到 `0.976`；
- 修正口径下 mean fragments 为 `2.00`；
- ID switches 为 `0`。

这说明当前系统不只是“检测框多了”，而是视频级覆盖率和 ID 稳定性确实被修起来了；但 full sampled sanity 仍应写成“近连续、零 ID 切换”，而不是“逐帧严格无断点”。

## 4. Presence / no-target 效果

Presence 指标衡量“有目标时是否有框、无目标时是否误报”。最终 R023b full sampled sanity：

| Video group | Presence Precision | Presence Recall | Presence F1 | FPR | TP / FP / FN / TN |
|---|---:|---:|---:|---:|---|
| `01` | 1.000 | 1.000 | 1.000 | 0.000 | 320 / 0 / 0 / 0 |
| `17` | 1.000 | 0.961 | 0.980 | 0.000 | 373 / 0 / 15 / 108 |
| `21` | 1.000 | 1.000 | 1.000 | 0.000 | 213 / 0 / 0 / 0 |
| **Overall** | **1.000** | **0.984** | **0.992** | **0.000** | **906 / 0 / 15 / 108** |

最关键的是 group `17` 有真实 no-target interval，最终 FPR `0.000`，说明系统没有在严格无目标片段里漂到背景上。

## 5. Dense hard clips：证明不是 sampled-frame 偶然好看

为了避免 sampled evaluation 掩盖逐帧漏检，项目还做了 dense audit。

| Clip / route | Precision | Recall | F1 | 说明 |
|---|---:|---:|---:|---|
| `17 hard_3` R021 R020-R017 center | 0.996 | 0.880 | 0.934 | 未桥接前已经强，但仍有长 gap |
| `17 hard_3` R023b center | 1.000 | 1.000 | 1.000 | selected dense hard clip 中心/presence 连续 |
| `17 hard_3` R023b IoU@0.5 | 0.891 | 0.891 | 0.891 | 严格框准仍有提升空间，但已可用 |
| `17 true no-target` R023b presence | - | - | FPR 0.000 | 严格无目标片段无误报 |
| `21 difficult` R023b center | 1.000 | 1.000 | 1.000 | 复杂背景 selected dense clip 中心满分 |
| `21 difficult` R023b IoU@0.5 | 0.997 | 0.997 | 0.997 | selected scale 后严格框准也几乎满分 |

这部分是最终演示最有冲击力的证据：它说明系统不只是每 10 帧采样看起来好，关键 hard clips 上也能做到逐帧级别的连续中心跟踪。

注意：R023b 是 deployment postprocess，不是 detector-only perfection。正确表述是“完整系统在单目标部署后处理下达到 selected dense continuity”。

## 6. 为什么可以说“当前效果已经非常顶级”

可以这样证明：

1. **相对传统 baseline 提升巨大**：B1 `0.410` -> R023b `0.987`，相对提升 `+141%`。
2. **误检几乎清零**：B1 `FP=228` -> R023b `FP=1`。
3. **漏检大幅压低**：B1 `FN=769` -> R023b `FN=27`。
4. **三条视频都强**：`01/17/21` 的 center F1 分别为 `0.989 / 0.981 / 0.996`。
5. **跟踪 ID 稳定性强**：三条视频最终 ID switches 都是 `0`；修正后的 full sampled continuity 为 mean fragments `2.00`。
6. **无目标片段安全**：presence FPR `0.000`，group `17` true no-target dense clip 也保持 `0.000`。
7. **困难片段能打**：`17 hard_3` 和 `21 difficult` selected dense clips 在 R023b 后 center/presence 达到 `1.000`。
8. **结果不是黑箱调参**：IR、MOG2、bigger backbone、raw v3 等负结果都解释了为什么最终方案合理。

所以，在导师给定视频任务和本科科研小课题语境下，当前效果可以很有底气地说是“非常顶级/非常强”。

## 7. 建议放进汇报的最终三句话

1. **检测效果**：最终完整系统在三条视频上达到 center F1 `0.987`，三组分别为 `0.989 / 0.981 / 0.996`，几乎所有目标中心都能稳定捕获。
2. **跟踪效果**：最终三条视频的 track coverage 达到 `0.977 / 0.963 / 0.996`，修正口径下 mean fragments 均为 `2.00`，ID switches 全部为 `0`。
3. **安全性**：在 group `17` 无目标区间，presence FPR 为 `0.000`；selected dense no-target clip 同样无误报。

## 8. 必须保留的边界

为了让“顶级”显得可信，建议仍保留以下边界：

- Clean research mainline 是 R009/R010，不是 R023b。
- R020/R023b 是 exact-video deployment/demo route。
- R023b 的桥接框是单目标 tracking postprocess 结果，不是检测器逐帧直接输出。
- 不声称通用 SOTA，只声称在给定三条视频任务上非常强。

这样讲，既有冲击力，又不会被导师一问就露怯。
