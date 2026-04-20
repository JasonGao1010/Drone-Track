#!/usr/bin/env python3
"""Shrink detector boxes around their centers after deployment calibration."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
from pathlib import Path


FIELDNAMES = [
    "group",
    "video",
    "frame",
    "time_sec",
    "track_id",
    "x",
    "y",
    "w",
    "h",
    "area",
    "cx",
    "cy",
    "score",
    "source",
]


def parse_group_scale(value: str) -> tuple[str, tuple[float, float]]:
    parts = value.split(":")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError(
            "group scale must use GROUP:WIDTH_SCALE:HEIGHT_SCALE, e.g. 17:0.42:0.43"
        )
    group, width_scale, height_scale = parts
    try:
        scales = (float(width_scale), float(height_scale))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid scale in {value!r}") from exc
    if scales[0] <= 0 or scales[1] <= 0:
        raise argparse.ArgumentTypeError("box scales must be positive")
    return group, scales


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--group-scale",
        action="append",
        type=parse_group_scale,
        default=[],
        help="Per-group box scale as GROUP:WIDTH_SCALE:HEIGHT_SCALE. Can be repeated.",
    )
    parser.add_argument("--default-width-scale", type=float, default=1.0)
    parser.add_argument("--default-height-scale", type=float, default=1.0)
    parser.add_argument(
        "--tag",
        default="box_deexpansion",
        help="Short label stored in summary metadata.",
    )
    return parser.parse_args()


def safe_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def format_float(value: float) -> str:
    return f"{value:.6f}".rstrip("0").rstrip(".")


def shrink_box(box: dict, width_scale: float, height_scale: float) -> dict:
    x = safe_float(box.get("x"))
    y = safe_float(box.get("y"))
    w = safe_float(box.get("w"))
    h = safe_float(box.get("h"))
    cx = safe_float(box.get("cx"), x + w / 2.0)
    cy = safe_float(box.get("cy"), y + h / 2.0)
    new_w = w * width_scale
    new_h = h * height_scale
    new_x = cx - new_w / 2.0
    new_y = cy - new_h / 2.0
    updated = dict(box)
    updated.update(
        {
            "x": new_x,
            "y": new_y,
            "w": new_w,
            "h": new_h,
            "area": new_w * new_h,
            "cx": cx,
            "cy": cy,
        }
    )
    return updated


def write_detection_row(writer: csv.DictWriter, row: dict) -> None:
    output = dict(row)
    for key in ("x", "y", "w", "h", "area", "cx", "cy"):
        output[key] = format_float(safe_float(output.get(key)))
    writer.writerow({key: output.get(key, "") for key in FIELDNAMES})


def shrink_group(group_dir: Path, output_group_dir: Path, args: argparse.Namespace, scales: dict[str, tuple[float, float]]) -> dict:
    output_group_dir.mkdir(parents=True, exist_ok=True)
    group = group_dir.name.replace("group_", "")
    width_scale, height_scale = scales.get(group, (args.default_width_scale, args.default_height_scale))

    with (group_dir / "detections.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with (output_group_dir / "detections.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for row in rows:
            write_detection_row(writer, shrink_box(row, width_scale, height_scale))

    tracks_path = group_dir / "tracks.json"
    if tracks_path.exists():
        tracks = json.loads(tracks_path.read_text(encoding="utf-8"))
        for track in tracks:
            track["boxes"] = [
                shrink_box(box, width_scale, height_scale)
                for box in track.get("boxes", [])
            ]
        (output_group_dir / "tracks.json").write_text(
            json.dumps(tracks, indent=2),
            encoding="utf-8",
        )

    summary = json.loads((group_dir / "summary.json").read_text(encoding="utf-8"))
    summary.update(
        {
            "box_deexpansion": True,
            "box_deexpansion_tag": args.tag,
            "box_width_scale": width_scale,
            "box_height_scale": height_scale,
        }
    )
    (output_group_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    args = parse_args()
    if args.default_width_scale <= 0 or args.default_height_scale <= 0:
        raise SystemExit("default scales must be positive")
    scales = dict(args.group_scale)

    if args.output_dir.exists():
        shutil.rmtree(args.output_dir)
    args.output_dir.mkdir(parents=True)

    summaries = []
    for group_dir in sorted(args.input_dir.glob("group_*")):
        if group_dir.is_dir():
            summaries.append(shrink_group(group_dir, args.output_dir / group_dir.name, args, scales))

    (args.output_dir / "run_summary.json").write_text(
        json.dumps(summaries, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
