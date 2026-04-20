# R031 Refined Demo Videos From R030

**Date**: 2026-04-20  
**Goal**: Re-render the final demo videos from the stronger R030 feature-aware box-calibrated route so the visual overlays match the improved full-video box accuracy.

## Source

- Input route: `experiments/exp-20260420-r030-r023b-featureaware-boxcalib/`
- Renderer: `scripts/render_tracking_video.py`
- Videos: `raw/videos/01/`, `raw/videos/17/`, `raw/videos/21/`

## Overlay Settings

- `trail=45`
- `line_thickness=1`
- `center_radius=2`
- `trail_thickness=1`
- `font_scale_mul=0.9`
- `mark_bridge=true`

## Outputs

- `group_01_r023b_detection_tracking.mp4`
- `group_17_r023b_detection_tracking.mp4`
- `group_21_r023b_detection_tracking.mp4`

## Verification

All three MP4 files:

- open successfully with OpenCV;
- decode first / middle / last checked frames correctly;
- remain nonblank in all checked frames.

## Reproduction

```bash
.venv/bin/python scripts/render_tracking_video.py \
  --run-dir experiments/exp-20260420-r030-r023b-featureaware-boxcalib \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260420-r031-r030-annotated-videos-refined \
  --groups 01 17 21 \
  --max-side 1280 \
  --trail 45 \
  --line-thickness 1 \
  --center-radius 2 \
  --trail-thickness 1 \
  --font-scale-mul 0.9 \
  --title "R030 final system: detector + tracker + motion bridge + feature-aware box calibration" \
  --mark-bridge
```
