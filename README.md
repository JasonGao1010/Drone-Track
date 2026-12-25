# Drone-Track

Tiny drones can disappear into the background for several frames. Drone-Track runs YOLOv8n on overlapping RGB tiles, links detections by position and confidence, and searches near a track’s predicted position when the detector misses a target.

**Partial implementation.** The release includes tiled detection, tracking, CVAT annotations and a replay of the recorded predictions. Source videos and trained weights are stored separately.

[Tracking method](theory.md) · [Evaluation](results.md) · [Inference code](scripts/infer_yolo_tiled.py)

![Two annotated drone boxes in solid black and corresponding detections in dashed blue at a common scale.](assets/boxes.svg)

The two detections miss the annotated center by about **1.62 pixels** each. The larger drone on the left scores 0.784 IoU. The smaller one on the right scores 0.487, just below the 0.50 cutoff. Solid outlines show the annotations and dashed outlines show the predictions.

## Replay the stored detections

The R034 run, CVAT boxes, interval labels and tile manifest are in the repository. These checks use Python 3.10+ and the standard library.

```bash
run=experiments/exp-20260420-r034-history-gated-motion-redetect-full
manifest=experiments/exp-20260419-r003-yolo-dataset-v3/tile_manifest.csv

for match in center iou; do
  python scripts/evaluate_bbox.py --run-dir "$run" --annotations-dir annotations \
    --output-dir "out/$match" --match "$match" --center-threshold 30 --iou-threshold 0.5 \
    --require-persistent --min-track-hits 4 --split-manifest "$manifest" --split test
done

python scripts/evaluate_presence.py --run-dir "$run" --labels labels/interval_labels.csv \
  --output-dir out/presence --require-persistent --min-track-hits 4 \
  --split-manifest "$manifest" --split test

python scripts/compare_boxes.py
python -m unittest discover -s tests
```

[Frame and track metrics](results.md) cover the final temporal region of each of three development videos. The replay uses the saved tracker state.

## Train on video

With access to the source videos, place them under `raw/videos/` and pair each group with its CVAT annotations. The following commands train a single tiled detector. The archived run used separate base and adaptive checkpoints.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/prepare_yolo_dataset.py --split-mode temporal --output-dir out/tiles
python scripts/train_yolo_detector.py --dataset-dir out/tiles --output-dir out/train
```

[RGB motion](scripts/rgb_motion_baseline.py) and [RGB–IR validation](scripts/rgb_ir_late_validation.py) provide comparison methods.

<details>
<summary>Historical evaluation correction</summary>

The [original manuscripts](paper/) pooled frames across the three development videos. Their tables are exploratory records, not reportable held-out test results. The previous claim that R034 is the strongest clean route is withdrawn. The selected temporal regions have no negative presence labels, so the false-positive rate is unavailable rather than zero.

</details>

## License and citation

[MIT](LICENSE) covers the original code in this release. Recordings, annotations, model weights and third-party software retain their own terms. See the [Ultralytics license](https://github.com/ultralytics/ultralytics/blob/main/LICENSE) for the YOLO dependency. See [CITATION.cff](CITATION.cff) to cite the software.
