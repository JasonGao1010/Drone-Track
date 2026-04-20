# Research Pipeline Summary

**Direction**: 复杂背景下无人机小目标检测与跟踪，可见光-红外融合，anti-UAV tiny drone detection tracking  
**Date**: 2026-04-19 15:03 CST  
**Skill**: `/research-pipeline`  
**Status**: Stage 1 gate already satisfied by existing research contract; Stage 2 baseline implementation started and dry-run completed.

## Gate 1: Idea Selection

The repository already contains an active research contract:

- `idea-stage/docs/research_contract.md`
- selected idea: RGB-first drone detection and tracking
- strategy: RGB motion saliency plus temporal tracking, then ablate IR late validation

Therefore this pipeline run did not restart idea discovery. It treated the existing contract as the chosen idea and moved to implementation.

## Implemented Artifacts

- `requirements.txt`: minimal CPU dependencies.
- `scripts/sample_frames.py`: sequential RGB/IR frame sampler.
- `scripts/rgb_motion_baseline.py`: RGB frame-difference motion saliency, connected components filtering, and nearest-neighbor temporal association.
- `experiments/exp-20260419-150324-research-pipeline-rgb-motion-baseline/README.md`: reproducibility notes and dry-run summary.

## Dry-Run Results

The dry run processed 120 sampled RGB frames per group with `frame_step=10`.

| Group | Detections | Tracks | Persistent tracks |
|---|---:|---:|---:|
| 01 | 330 | 109 | 20 |
| 17 | 221 | 192 | 2 |
| 21 | 153 | 71 | 8 |

The run also sampled 24 RGB/IR frames for visual inspection and produced 18 annotated RGB preview frames.

## Key Finding

The baseline is runnable but not yet reliable. Group 17 is known to have no target before about 44s, yet the dry-run interval still produced motion candidates. This is expected for a naive frame-difference method in complex backgrounds and becomes the first concrete failure case to fix and report.

## Engineering Note

OpenCV can read the videos, but HEVC random seeking produced many decoder reference-frame warnings. The baseline was changed to sequential decoding, which completed cleanly and should be the default for future video processing.

## Next Action

Create a small annotation/evaluation loop:

1. Label a sampled subset from clear, difficult, and no-target intervals.
2. Add evaluation script for frame-level precision, recall, F1, false positives, and track fragmentation.
3. Tune RGB B0/B1 before any IR fusion.
4. Add IR late validation as B2 and compare against RGB-only.
