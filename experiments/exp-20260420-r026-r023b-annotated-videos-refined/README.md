# R026 Refined Annotated Videos

**Date**: 2026-04-20  
**Goal**: Re-render the final R023b demo videos with slimmer overlays and the R025 size-aware calibrated boxes so the target stays easier to inspect.

## Source

- Input detections/tracks: `experiments/exp-20260420-r025-r023b-sizeaware-boxcalib/`
- Original RGB videos: `raw/videos/*/*_01_*.mp4`
- Renderer: `scripts/render_tracking_video.py`

The overlay still keeps the explicit R023b framing (`det/bridge` marker on non-sampled frames), but uses thinner boxes, smaller center points, thinner trails, a slightly smaller font, and a shorter trail history.

## Render Settings

- `trail=45`
- `line_thickness=1`
- `center_radius=2`
- `trail_thickness=1`
- `font_scale_mul=0.9`
- `mark_bridge=true`

## Outputs

| Group | Output video | Resolution | FPS | Rendered frames | Detections drawn |
|---|---|---:|---:|---:|---:|
| `01` | `group_01_r023b_detection_tracking.mp4` | `1280x724` | `25` | `4451` | `4342` |
| `17` | `group_17_r023b_detection_tracking.mp4` | `1280x720` | `25` | `5356` | `4092` |
| `21` | `group_21_r023b_detection_tracking.mp4` | `1280x720` | `25` | `2481` | `2472` |

## Verification

All three output MP4 files open successfully with OpenCV. Sampled first/middle/last frames decode correctly and remain nonblank.

The source HEVC videos still emit the same reference-frame warnings seen earlier in the project. Rendering nevertheless completes and produces playable MP4 outputs.

## Reproduction

```bash
.venv/bin/python scripts/render_tracking_video.py \
  --run-dir experiments/exp-20260420-r025-r023b-sizeaware-boxcalib \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260420-r026-r023b-annotated-videos-refined \
  --groups 01 17 21 \
  --max-side 1280 \
  --trail 45 \
  --line-thickness 1 \
  --center-radius 2 \
  --trail-thickness 1 \
  --font-scale-mul 0.9 \
  --mark-bridge
```
