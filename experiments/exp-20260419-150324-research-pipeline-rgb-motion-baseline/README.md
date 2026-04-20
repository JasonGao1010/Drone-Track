# Research Pipeline Dry Run: RGB Motion Baseline

**Date**: 2026-04-19 15:03 CST  
**Skill**: `/research-pipeline`  
**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking

## Purpose

This dry run advances the project from setup-only status to a runnable RGB-first baseline. It follows the active research contract: RGB motion saliency first, IR only as later auxiliary evidence after ablation.

## Environment

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Installed core packages:

- `numpy`
- `opencv-python-headless`
- `tqdm`

## Commands

Sample RGB/IR frames:

```bash
.venv/bin/python scripts/sample_frames.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/samples \
  --every-sec 30 \
  --max-frames-per-video 4
```

Run RGB motion baseline:

```bash
.venv/bin/python scripts/rgb_motion_baseline.py \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/rgb_motion_baseline_seq \
  --groups 01 17 21 \
  --frame-step 10 \
  --max-frames 120 \
  --preview-every 20
```

## Outputs

- `samples/sample_manifest.json`
- `rgb_motion_baseline_seq/run_summary.json`
- `rgb_motion_baseline_seq/group_*/detections.csv`
- `rgb_motion_baseline_seq/group_*/tracks.json`
- `rgb_motion_baseline_seq/group_*/summary.json`
- `rgb_motion_baseline_seq/group_*/preview_frames/*.jpg`

An earlier random-seek run was interrupted because HEVC decoding produced many reference-frame warnings and poor throughput. The usable run is `rgb_motion_baseline_seq`, which reads video sequentially.

## Dry-Run Summary

| Group | Processed sampled frames | Detections | Tracks | Persistent tracks |
|---|---:|---:|---:|---:|
| 01 | 120 | 330 | 109 | 20 |
| 17 | 120 | 221 | 192 | 2 |
| 21 | 120 | 153 | 71 | 8 |

## Interpretation

This is not yet a validated detector because no manual frame labels have been added. The result is useful as a first engineering baseline: it confirms that the environment, video loading, frame sampling, candidate generation, simple tracking, and artifact logging all work.

The group 17 result is important: the first part of group 17 is known to be no-target, but the motion baseline still emits candidates. This supports the next refinement step: add no-target false-positive metrics, persistence filtering, and stronger background/noise suppression before claiming detection performance.

## Next Steps

1. Manually label a small sampled-frame set for groups 01, 17, and 21.
2. Add evaluation against labels: precision, recall, F1, no-target false positives.
3. Tune B0/B1 parameters on labeled frames.
4. Add IR late-validation only after RGB-only behavior is measured.
