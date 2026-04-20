# Experiment: IR Late Validation B2

**Date**: 2026-04-19  
**Idea**: RGB-first drone detection and tracking  
**Goal**: Test whether IR can act as a late validation signal on top of tuned RGB B1.

## Setup

- **Runner**: `scripts/rgb_ir_late_validation.py`
- **Evaluator**: `scripts/evaluate_bbox.py`, `scripts/evaluate_presence.py`
- **Run root**: `experiments/exp-20260419-b2-ir-late-validation/`
- **RGB params**: `threshold=10`, `min_area=3`, `max_area=300`, `max_box=48`, `max_distance=40`, `max_gap=3`, `min_track_hits=3`
- **IR params**: `ir_threshold=10`, `ir_min_overlap=0.02`, `ir_min_motion_pixels=3`, `ir_margin=6`

## Command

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

## Results

### Bbox Evaluation

Persistent-track center-distance matching on sampled frames:

| Setting | Precision | Recall | F1 |
|---|---:|---:|---:|
| All detections | 0.159 | 0.065 | 0.093 |
| Persistent tracks only | 0.522 | 0.064 | 0.114 |

### Presence Evaluation

Frame-level target-present evaluation from interval labels:

| Setting | Precision | Recall | F1 | No-target FPR |
|---|---:|---:|---:|---:|
| All detections | 0.883 | 0.156 | 0.266 | 0.176 |
| Persistent tracks only | 0.956 | 0.047 | 0.089 | 0.019 |

## Interpretation

IR late validation is not a helpful generic B2 gate in this dataset. It suppresses many RGB candidates, but the surviving detections are still weakly aligned with the manual boxes and the recall loss is severe.

The strongest honest conclusion is that IR should remain auxiliary evidence, not the main validation path.
