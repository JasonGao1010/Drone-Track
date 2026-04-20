# R024 R023b Annotated Videos

**Date**: 2026-04-20  
**Goal**: Render the final full-system R023b outputs as RGB videos with detection boxes, track IDs, confidence scores, and trajectory trails.

## Source

- Input detections/tracks: `experiments/exp-20260420-r023b-r020-r017-global-motionbridge/`
- Original RGB videos: `raw/videos/*/*_01_*.mp4`
- Renderer: `scripts/render_tracking_video.py`

The overlay title explicitly says `R023b final system: detector + tracker + single-target motion bridge`. With `--mark-bridge`, labels on non-sampled frames include `bridge`, so the visualization remains honest that R023b includes postprocessed/interpolated tracking boxes rather than detector-only outputs.

## Outputs

| Group | Output video | Resolution | FPS | Rendered frames | Detections drawn |
|---|---|---:|---:|---:|---:|
| `01` | `group_01_r023b_detection_tracking.mp4` | `1280x724` | `25` | `4451` | `4342` |
| `17` | `group_17_r023b_detection_tracking.mp4` | `1280x720` | `25` | `5356` | `4092` |
| `21` | `group_21_r023b_detection_tracking.mp4` | `1280x720` | `25` | `2481` | `2472` |

## Verification

All three output MP4 files were opened with OpenCV after rendering. Sampled first/middle/last frames decoded successfully and had nonblank pixel statistics.

The original HEVC streams emit a few decoder reference-frame warnings during sequential decoding, consistent with earlier project notes. The renderer still produced playable videos; rendered frame counts are a few frames below source metadata for each video because decoding stops when OpenCV cannot read further.

## Reproduction

```bash
.venv/bin/python scripts/render_tracking_video.py \
  --run-dir experiments/exp-20260420-r023b-r020-r017-global-motionbridge \
  --videos-root raw/videos \
  --output-dir experiments/exp-20260420-r024-r023b-annotated-videos \
  --groups 01 17 21 \
  --max-side 1280 \
  --trail 75 \
  --mark-bridge
```
