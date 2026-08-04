# Tiny-Drone Detection and Tracking Case Study

This repository is an undergraduate course-project case study on detecting and tracking tiny drones in complex RGB and RGB-IR videos. The implementation explores a resolution-adaptive tiled YOLOv8n detector, score-aware association, and history-gated local motion re-detection. It also contains CVAT-to-YOLO preprocessing and separate evaluators for localization, target presence, and track continuity.

## Evidence status

The archived papers and experiment folders are **historical exploratory artifacts**, not a validated benchmark result. Their headline tables aggregate sampled frames from the same three video identities used during model development. The original evaluators did not filter their outputs by the dataset manifest, so terms such as “clean temporal split,” “best R034,” and the reported test-like performance must not be interpreted as held-out evidence.

The corrected evaluators now require one of two explicit scopes:

- a manifest-defined temporal region, labelled in the output as a retrospective diagnostic; or
- `--allow-full-video-diagnostic`, labelled as a full-video diagnostic.

Neither mode establishes independent-video generalization because all three video identities were available during development, and stored tracker state may cross a temporal boundary. In addition, the manifest-defined test regions contain no labelled no-target frames, so test false-positive rate is unavailable rather than zero. The previous claim that R034 is the strongest clean route is withdrawn pending a prospective evaluation on independent videos with a frozen protocol.

## Main components

- `scripts/prepare_yolo_dataset.py`: converts CVAT boxes into tiled YOLO datasets with temporal split manifests.
- `scripts/train_yolo_detector.py`: trains the lightweight detector.
- `scripts/infer_yolo_tiled.py`: runs resolution-adaptive tiled inference, association, and optional local recovery.
- `scripts/evaluate_bbox.py`: evaluates center or IoU matching and track continuity with an explicit scope.
- `scripts/evaluate_presence.py`: evaluates frame-level target presence and marks false-positive rate unavailable when no negative frames exist.
- `scripts/rgb_motion_baseline.py` and `scripts/rgb_ir_late_validation.py`: classical and RGB-IR comparison routes.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The dependency list records minimum versions, not a fully locked environment. Ultralytics software and model assets have their own licensing terms; review them before redistribution or commercial use.

## Re-auditing the stored R034 outputs

The following commands filter stored detections to the temporal test region defined by the authoritative v3 manifest. Their outputs remain retrospective diagnostics, not reportable held-out test results.

```bash
python scripts/evaluate_bbox.py \
  --run-dir experiments/exp-20260420-r034-history-gated-motion-redetect-full \
  --annotations-dir annotations \
  --output-dir /tmp/drone-r034-test-center \
  --match center --center-threshold 30 \
  --require-persistent --min-track-hits 4 \
  --split-manifest experiments/exp-20260419-r003-yolo-dataset-v3/tile_manifest.csv \
  --split test

python scripts/evaluate_presence.py \
  --run-dir experiments/exp-20260420-r034-history-gated-motion-redetect-full \
  --labels labels/interval_labels.csv \
  --output-dir /tmp/drone-r034-test-presence \
  --require-persistent --min-track-hits 4 \
  --split-manifest experiments/exp-20260419-r003-yolo-dataset-v3/tile_manifest.csv \
  --split test
```

Run the regression tests with:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```

## Reproducibility and release limits

The supervisor-provided raw videos and trained custom weights are not included, so the repository cannot reproduce training and inference from scratch. The current history also contains CVAT owner metadata, local paths, private capture identifiers, derived labels, cached dataset indexes, and qualitative frames whose redistribution permission has not been established. A public release therefore requires a fresh sanitized export or a verified history rewrite, explicit data permission, and a deliberate project-license decision. Deleting these files only in a new commit would not remove them from earlier Git history.

This project was independently implemented by Jinze Gao under a
supervisor-assigned undergraduate task. The repository also retains AI-assisted
research-orchestration and review logs; they are process records and do not
independently validate scientific claims.

## Historical manuscripts

`paper/IEEE_JOURNAL_ENGLISH.tex` and `paper/REPORT_XELATEX.tex` preserve the original project narrative for provenance. Both are explicitly marked as historical exploratory documents. Their tables and figures must not be cited as current held-out performance evidence.
