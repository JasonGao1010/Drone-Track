# R032 Detector-Tracker Hysteresis Probe

**Date**: 2026-04-20

## Goal

Test whether the clean detector-tracker mainline can be improved without using video-specific display postprocessing. The hypothesis was that low-score detections may be useful for extending an already established drone track, but too risky for starting new tracks in clutter.

## Code Change

`scripts/infer_yolo_tiled.py` now supports:

- `--min-new-track-score`
- `--adaptive-min-new-track-score`

Detections below the new-track threshold can still match an active track, but unmatched detections below the threshold are discarded instead of spawning a new track.

## Comparable Runs

All comparable runs used the clean R010-style route:

- base weights: `experiments/exp-20260419-yolo-train-v1/weights/best.pt`
- adaptive weights: `experiments/exp-20260419-r004-yolo-train-v3-g17/weights/best.pt`
- adaptive width threshold: `1400`
- adaptive tile config: `448 / 0.6 / 896`
- `frame_step=10`, `max_distance=70`, `min_track_hits=4`, `score_match_beta=0.5`

Two earlier smoke outputs under `exp-20260420-r032-hysteresis-c025-start035` and `exp-20260420-r032-hysteresis-c025-start050` used an adaptive width threshold that was too low and therefore accidentally ran the base detector on groups `17/21`; they are not comparable to R010.

## Results

| Route | Center F1 @30 px | Precision | Recall | FP | Group 17 F1 | Hard_3 F1 | Presence F1 / FPR | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R010 clean reference | `0.9016` | `0.9494` | `0.8583` | `51` | `0.8074` | `0.3101` | `0.9273 / 0.0093` | keep |
| R032 `conf=0.25`, start `0.35` | `0.8964` | `0.9348` | `0.8610` | `67` | `0.7953` | `0.3101` | `0.9279 / 0.0093` | reject |
| R032 `conf=0.30`, start `0.35` | `0.8970` | `0.9383` | `0.8592` | `63` | `0.7964` | `0.3101` | `0.9279 / 0.0093` | reject |
| R032 `conf=0.30`, start `0.35`, mean `0.55` | `0.8987` | `0.9420` | `0.8592` | `59` | `0.8005` | `0.3101` | `0.9279 / 0.0093` | reject |
| R032 `conf=0.35`, start `0.40` | `0.9016` | `0.9494` | `0.8583` | `51` | `0.8074` | `0.3101` | `0.9273 / 0.0093` | tie with R010 |

Focused group `17` probe with `conf=0.30`, start `0.35`, mean `0.55`, and `max_gap=5` produced group `17` F1 `0.7995` and hard_3 F1 `0.3101`, also below R010.

## Verdict

R032 is a useful algorithmic option but not a new mainline. Low-score extension slightly raises recall in some full-video settings, but it does not touch the hard_3 tail and admits enough clutter to lower F1. The clean research mainline remains R010, and the remaining hard_3 gap likely needs detector-side evidence that is not recovered by simple score hysteresis or longer association gaps.

