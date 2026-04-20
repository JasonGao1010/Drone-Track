# R030 R023b Feature-Aware Box Calibration

**Date**: 2026-04-20  
**Goal**: Improve the final exact-video demo route by tightening full-video boxes much more aggressively than R025 while keeping the already-saturated center tracking and no-target behavior unchanged.

## Source

- Input route: `experiments/exp-20260420-r023b-r020-r017-global-motionbridge/`
- Annotations: `annotations/`
- Calibration script: `scripts/fit_size_aware_box_calibration.py`
- Evaluation scripts:
  - `scripts/evaluate_bbox.py`
  - `scripts/evaluate_presence.py`

## Method

R025 used one independent power-law fit per dimension:

- `new_w = exp(a_w) * w ^ b_w`
- `new_h = exp(a_h) * h ^ b_h`

R030 keeps the same "center fixed, width/height only" constraint but upgrades the fit to a more expressive feature-aware regression on groups `17` and `21`:

- width family: `log_w_quadratic`
- height family: `log_w_log_h_cy`
- fit matching: IoU with threshold `0.3`
- clamp: `[0.60, 1.60]`

Group `01` is left unchanged.

## Outputs

- Calibrated run: `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/`
- Evaluation: `experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/`
- Fitted models: `size_calibration_models.json`

## Results

### Full sampled sanity

| Route | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 |
|---|---:|---:|---:|
| R023b original global route | `0.987` | `0.992 / 0.000` | `0.802` |
| R025 size-aware calibrated route | `0.987` | `0.992 / 0.000` | `0.889` |
| R030 feature-aware calibrated route | `0.987` | `0.992 / 0.000` | `0.938` |

### Per-group IoU@0.5 F1

| Group | R025 | R030 |
|---|---:|---:|
| `01` | `0.970` | `0.970` |
| `17` | `0.838` | `0.893` |
| `21` | `0.833` | `0.959` |

## Reproduction

```bash
.venv/bin/python scripts/fit_size_aware_box_calibration.py \
  --input-dir experiments/exp-20260420-r023b-r020-r017-global-motionbridge \
  --output-dir experiments/exp-20260420-r030-r023b-featureaware-boxcalib \
  --annotations-dir annotations \
  --groups 01 17 21 \
  --fit-groups 17 21 \
  --match iou \
  --iou-threshold 0.3 \
  --require-persistent \
  --min-track-hits 4 \
  --min-scale 0.60 \
  --max-scale 1.60 \
  --width-feature-family log_w_quadratic \
  --height-feature-family log_w_log_h_cy \
  --tag r030_featureaware_demo

.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260420-r030-r023b-featureaware-boxcalib \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/bbox_persistent_center30 \
  --match center \
  --center-threshold 30 \
  --require-persistent \
  --min-track-hits 4

.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260420-r030-r023b-featureaware-boxcalib \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/bbox_persistent_iou05 \
  --match iou \
  --iou-threshold 0.5 \
  --require-persistent \
  --min-track-hits 4

.venv/bin/python scripts/evaluate_presence.py \
  --run-dir experiments/exp-20260420-r030-r023b-featureaware-boxcalib \
  --labels labels/interval_labels.csv \
  --output-dir experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/presence_persistent \
  --require-persistent \
  --min-track-hits 4
```
