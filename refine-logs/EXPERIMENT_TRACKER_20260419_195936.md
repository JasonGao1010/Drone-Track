# Experiment Tracker

| Run ID | Milestone | Purpose | System / Variant | Split | Metrics | Priority | Status | Notes |
|--------|-----------|---------|------------------|-------|---------|----------|--------|-------|
| R001 | M0 | Reproduce current best hybrid metrics | current hybrid adaptive detector + current eval | groups `01/17/21` | overall/group-wise persistent bbox F1, presence F1, no-target FPR | MUST | DONE | 已复现 `bbox F1=0.86617`, `group17 F1=0.73429`, `presence F1=0.87888`, `FPR=0.0` |
| R002 | M0 | Generate hard-interval breakdown | current hybrid + interval slicing | `group 17` | `clear/hard_1/hard_2/hard_3` persistent bbox F1 | MUST | DONE | 已新增 `scripts/evaluate_bbox_intervals.py`，并复现 `v1`/`hybrid` 的 `hard_1/2/3` 趋势 |
| R003 | M1 | Data-centric hard-case strengthening | dataset v3 with denser hard-case oversampling | groups `01/17/21` | overall F1, `group 17` F1, no-target FPR | MUST | DONE | 已生成 `exp-20260419-r003-yolo-dataset-v3`，`group 17` positive tiles 提升到 `5566` |
| R004 | M1 | Inference-scale strengthening | low-res branch with smaller tiles / larger imgsz | groups `01/17/21` | overall F1, `group 17` F1, hard-interval F1 | MUST | DONE | 训练与视频级评估已完成；v3 提升 recall/coverage，但 bbox precision 明显下滑，当前总 F1 `0.857` 低于主方法 `0.866` |
| R005 | M1 | R004 inference-side rescue sweep | `adaptive_conf` / `min_track_hits` rescue for hybrid v3 | groups `01/17/21` | overall F1, `group 17` F1, hard_2/hard_3 F1, no-target FPR | MUST | DONE | 救援成功；最佳 `c040_h4` 达到 `bbox F1=0.894`, `group17 F1=0.787`, `FPR=0.009` |
| R006 | M1 | Combined strengthening verdict | R003 + R004 + stricter filtering | groups `01/17/21` | overall F1, group-wise F1, coverage | MUST | DONE | strongest current method is rescued `v3` hybrid route `exp-20260419-r004-hybridv3-c040_h4` |
| R007 | M2 | Association cleanup | adaptive `max_distance / max_gap` | groups `01/17/21` | persistent bbox F1, coverage, fragments, ID switches | MUST | DONE | 负结果；bbox F1 `0.892`，未超过 base `0.894`，且 ID switches 变多 |
| R008 | M2 | Motion-assisted relinking | linear motion extrapolation reconnect | groups `01/17/21` | persistent bbox F1, coverage, precision | MUST | DONE | 弱正结果；continuity 更干净，但 bbox F1 `0.893` 仍未超过 base |
| R009 | M2 | Track-score smoothing | delayed confirmation / track-level accumulation | groups `01/17/21` | persistent bbox F1, no-target FPR | MUST | DONE | 正结果；bbox F1 提到 `0.899`, `group17 F1=0.801`, `hard_3 F1=0.310`，已成为最强当前方法 |
| R010 | M3 | Bigger-backbone reality check | `yolov8s` or one-level larger detector | groups `01/17/21` | F1 + cost | MUST | TODO | 用来证明是否真的需要更大模型 |
| R011 | M3 | Heavy single-model check | single-model high-zoom heavy setup | groups `01/17/21` | F1 + cost + no-target FPR | MUST | TODO | 若收益不大则作为 complexity negative result |
| R012 | M4 | Optional IR rescue | low-confidence IR rescue only | `group 17` focus + full set sanity | hard-interval F1, overall F1, no-target FPR | NICE | TODO | 只有轻量实现才值得做 |
| R013 | M5 | Qualitative packaging | strongest final variant vs B1/v1/hybrid | selected intervals | qualitative panel + per-interval captions | MUST | TODO | 面向新的最强 `r009-score-smooth` 主方法整理图表 |
