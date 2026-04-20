#!/usr/bin/env python3
"""Train a lightweight YOLO detector on the prepared drone dataset."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--weights", default="yolov8n.pt")
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", default="0")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--patience", type=int, default=15)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--optimizer", default="AdamW")
    parser.add_argument("--lr0", type=float, default=0.001)
    parser.add_argument("--close-mosaic", type=int, default=10)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    from ultralytics import YOLO

    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    model = YOLO(args.weights)
    results = model.train(
        data=str((args.dataset_dir / "dataset.yaml").resolve()),
        project=str(output_dir.parent.resolve()),
        name=output_dir.name,
        exist_ok=True,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=args.workers,
        patience=args.patience,
        seed=args.seed,
        optimizer=args.optimizer,
        lr0=args.lr0,
        close_mosaic=args.close_mosaic,
        pretrained=True,
        verbose=True,
    )

    summary = {
        "dataset_dir": str(args.dataset_dir.resolve()),
        "weights": args.weights,
        "epochs": args.epochs,
        "imgsz": args.imgsz,
        "batch": args.batch,
        "device": args.device,
        "best": str((output_dir / "weights" / "best.pt").resolve()),
        "last": str((output_dir / "weights" / "last.pt").resolve()),
        "results": str(results.save_dir),
    }
    (output_dir / "train_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
