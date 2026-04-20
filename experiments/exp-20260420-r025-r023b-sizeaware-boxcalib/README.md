# R025 R023b Size-Aware Box Calibration

**Date**: 2026-04-20  
**Goal**: Tighten the final R023b demo boxes without changing center tracking or no-target behavior, especially for the remaining "near target slightly too small / far target slightly too large" bias in groups `17` and `21`.

## Source

- Input detections/tracks: `experiments/exp-20260420-r023b-r020-r017-global-motionbridge/`
- Calibration annotations: `annotations/`
- Fitting/apply script: `scripts/fit_size_aware_box_calibration.py`
- Evaluation scripts:
  - `scripts/evaluate_bbox.py`
  - `scripts/evaluate_presence.py`

The calibration keeps each box center fixed and only changes width/height. Group `01` is left unchanged. Groups `17` and `21` are fit from matched sampled-frame annotations using a per-dimension power-law model:

- `new_w = exp(a_w) * w ^ b_w`
- `new_h = exp(a_h) * h ^ b_h`

The resulting per-box scale is clamped to `[0.75, 1.60]`.

## Outputs

- Calibrated run: `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib/`
- Evaluation: `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib-eval/`
- Fitted models: `size_calibration_models.json`

## Results

### Full sampled sanity

| Route | Center F1 @30 px | Presence F1 / FPR | IoU@0.5 F1 |
|---|---:|---:|---:|
| original R023b global route | `0.987` | `0.992 / 0.000` | `0.802` |
| R025 size-aware calibrated route | `0.987` | `0.992 / 0.000` | `0.889` |

### Per-group IoU@0.5 F1

| Group | Original | R025 |
|---|---:|---:|
| `01` | `0.970` | `0.970` |
| `17` | `0.726` | `0.838` |
| `21` | `0.633` | `0.833` |

## Reproduction

```bash
.venv/bin/python scripts/fit_size_aware_box_calibration.py \
  --input-dir experiments/exp-20260420-r023b-r020-r017-global-motionbridge \
  --output-dir experiments/exp-20260420-r025-r023b-sizeaware-boxcalib \
  --annotations-dir annotations \
  --groups 01 17 21 \
  --fit-groups 17 21 \
  --match center \
  --center-threshold 30 \
  --require-persistent \
  --min-track-hits 4 \
  --min-scale 0.75 \
  --max-scale 1.60 \
  --tag r025_sizeaware_demo

.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260420-r025-r023b-sizeaware-boxcalib \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260420-r025-r023b-sizeaware-boxcalib-eval/bbox_persistent_center30 \
  --match center \
  --center-threshold 30 \
  --require-persistent \
  --min-track-hits 4

.venv/bin/python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260420-r025-r023b-sizeaware-boxcalib \
  --annotations-dir annotations \
  --output-dir experiments/exp-20260420-r025-r023b-sizeaware-boxcalib-eval/bbox_persistent_iou05 \
  --match iou \
  --iou-threshold 0.5 \
  --require-persistent \
  --min-track-hits 4

.venv/bin/python scripts/evaluate_presence.py \
  --run-dir experiments/exp-20260420-r025-r023b-sizeaware-boxcalib \
  --labels labels/interval_labels.csv \
  --output-dir experiments/exp-20260420-r025-r023b-sizeaware-boxcalib-eval/presence_persistent \
  --require-persistent \
  --min-track-hits 4
```
