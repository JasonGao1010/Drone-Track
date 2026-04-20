#!/usr/bin/env python3
"""Fill short within-track detection gaps by linear box interpolation."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
from collections import defaultdict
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--max-gap-frames",
        type=int,
        default=30,
        help="Fill only gaps with this many missing raw frames or fewer.",
    )
    parser.add_argument(
        "--tag",
        default="short_gap_interpolation",
        help="Short label stored in summary metadata.",
    )
    parser.add_argument("--min-track-hits", type=int, default=4)
    return parser.parse_args()


def safe_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def safe_int(value: object, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def format_float(value: float) -> str:
    return f"{value:.6f}".rstrip("0").rstrip(".")


def interpolate_value(a: float, b: float, alpha: float) -> float:
    return (1.0 - alpha) * a + alpha * b


def interpolate_row(left: dict, right: dict, frame: int) -> dict:
    left_frame = safe_int(left["frame"])
    right_frame = safe_int(right["frame"])
    alpha = (frame - left_frame) / max(1, right_frame - left_frame)
    output = dict(left)
    output["frame"] = str(frame)
    for key in ("time_sec", "x", "y", "w", "h", "cx", "cy", "score"):
        output[key] = format_float(
            interpolate_value(safe_float(left[key]), safe_float(right[key]), alpha)
        )
    output["area"] = format_float(safe_float(output["w"]) * safe_float(output["h"]))
    output["source"] = "interpolate"
    return output


def row_to_box(row: dict) -> dict:
    x = safe_float(row["x"])
    y = safe_float(row["y"])
    w = safe_float(row["w"])
    h = safe_float(row["h"])
    return {
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "area": safe_float(row.get("area"), w * h),
        "cx": safe_float(row.get("cx"), x + w / 2.0),
        "cy": safe_float(row.get("cy"), y + h / 2.0),
        "score": safe_float(row.get("score")),
        "frame": safe_int(row["frame"]),
        "time_sec": safe_float(row.get("time_sec")),
        "track_id": safe_int(row["track_id"]),
        "interpolated": row.get("interpolated", "0") == "1",
    }


def rebuild_tracks(rows: list[dict], original_tracks: dict[int, dict]) -> list[dict]:
    by_track: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        by_track[safe_int(row["track_id"])].append(row)

    tracks = []
    for track_id, track_rows in sorted(by_track.items()):
        track_rows.sort(key=lambda row: safe_int(row["frame"]))
        boxes = [row_to_box(row) for row in track_rows]
        mean_score = sum(float(box["score"]) for box in boxes) / len(boxes)
        original = original_tracks.get(track_id, {})
        tracks.append(
            {
                "track_id": track_id,
                "hits": len(boxes),
                "pre_interpolation_hits": safe_int(original.get("hits"), len(boxes)),
                "first_frame": int(boxes[0]["frame"]),
                "last_frame": int(boxes[-1]["frame"]),
                "last_center": [safe_float(boxes[-1]["cx"]), safe_float(boxes[-1]["cy"])],
                "score_ema": safe_float(original.get("score_ema"), safe_float(boxes[-1]["score"])),
                "mean_score": mean_score,
                "boxes": boxes,
            }
        )
    return tracks


def fill_group(group_dir: Path, output_group_dir: Path, args: argparse.Namespace) -> dict:
    output_group_dir.mkdir(parents=True, exist_ok=True)
    with (group_dir / "detections.csv").open(newline="", encoding="utf-8") as f:
        original_rows = list(csv.DictReader(f))
    for row in original_rows:
        row.setdefault("source", "detector")
    original_tracks = {}
    tracks_path = group_dir / "tracks.json"
    if tracks_path.exists():
        original_tracks = {
            int(track["track_id"]): track
            for track in json.loads(tracks_path.read_text(encoding="utf-8"))
        }

    by_track: dict[int, list[dict]] = defaultdict(list)
    for row in original_rows:
        by_track[safe_int(row["track_id"])].append(row)

    output_rows = list(original_rows)
    interpolated_count = 0
    for track_rows in by_track.values():
        track_rows.sort(key=lambda row: safe_int(row["frame"]))
        for left, right in zip(track_rows, track_rows[1:]):
            left_frame = safe_int(left["frame"])
            right_frame = safe_int(right["frame"])
            gap = right_frame - left_frame - 1
            if gap <= 0 or gap > args.max_gap_frames:
                continue
            for frame in range(left_frame + 1, right_frame):
                row = interpolate_row(left, right, frame)
                row["interpolated"] = "1"
                output_rows.append(row)
                interpolated_count += 1

    output_rows.sort(key=lambda row: (row["group"], safe_int(row["frame"]), safe_int(row["track_id"])))
    with (output_group_dir / "detections.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(output_rows)

    tracks = rebuild_tracks(output_rows, original_tracks)
    (output_group_dir / "tracks.json").write_text(json.dumps(tracks, indent=2), encoding="utf-8")

    summary = json.loads((group_dir / "summary.json").read_text(encoding="utf-8"))
    summary.update(
        {
            "detections": len(output_rows),
            "tracks": len(tracks),
            "persistent_tracks": sum(1 for track in tracks if int(track.get("hits", 0)) >= args.min_track_hits),
            "track_gap_interpolation": True,
            "track_gap_interpolation_tag": args.tag,
            "max_interpolated_gap_frames": args.max_gap_frames,
            "interpolated_detections": interpolated_count,
            "track_gap_min_track_hits": args.min_track_hits,
        }
    )
    (output_group_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    args = parse_args()
    if args.max_gap_frames < 1:
        raise SystemExit("--max-gap-frames must be >= 1")
    if args.output_dir.exists():
        shutil.rmtree(args.output_dir)
    args.output_dir.mkdir(parents=True)

    summaries = []
    for group_dir in sorted(args.input_dir.glob("group_*")):
        if group_dir.is_dir():
            summaries.append(fill_group(group_dir, args.output_dir / group_dir.name, args))
    (args.output_dir / "run_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
