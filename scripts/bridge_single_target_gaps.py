#!/usr/bin/env python3
"""Bridge smooth single-target gaps and reject isolated motion outliers."""

from __future__ import annotations

import argparse
import csv
import json
import math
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
        default=70,
        help="Maximum number of missing raw frames to bridge.",
    )
    parser.add_argument(
        "--max-bridge-speed",
        type=float,
        default=4.0,
        help="Maximum center displacement per raw frame for a bridge.",
    )
    parser.add_argument(
        "--outlier-max-score",
        type=float,
        default=0.30,
        help="Only detections at or below this score can be pruned as motion outliers.",
    )
    parser.add_argument(
        "--outlier-distance-ratio",
        type=float,
        default=3.0,
        help="Prune an outlier when the path through it is this much longer than the direct path.",
    )
    parser.add_argument(
        "--outlier-min-deviation",
        type=float,
        default=30.0,
        help="Minimum pixel distance from the direct bridge line before pruning an outlier.",
    )
    parser.add_argument(
        "--max-outlier-span",
        type=int,
        default=1,
        help="Maximum consecutive low-score detections to prune as one motion-inconsistent span.",
    )
    parser.add_argument(
        "--single-track-id",
        action="store_true",
        help="Relabel bridged output as one track per group for single-drone deployment demos.",
    )
    parser.add_argument("--min-track-hits", type=int, default=4)
    parser.add_argument(
        "--tag",
        default="single_target_motion_bridge",
        help="Short label stored in summary metadata.",
    )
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


def center_distance(a: dict, b: dict) -> float:
    return math.hypot(safe_float(a["cx"]) - safe_float(b["cx"]), safe_float(a["cy"]) - safe_float(b["cy"]))


def interpolated_center_distance(left: dict, right: dict, row: dict) -> float:
    left_frame = safe_int(left["frame"])
    right_frame = safe_int(right["frame"])
    frame = safe_int(row["frame"])
    alpha = (frame - left_frame) / max(1, right_frame - left_frame)
    cx = (1.0 - alpha) * safe_float(left["cx"]) + alpha * safe_float(right["cx"])
    cy = (1.0 - alpha) * safe_float(left["cy"]) + alpha * safe_float(right["cy"])
    return math.hypot(safe_float(row["cx"]) - cx, safe_float(row["cy"]) - cy)


def bridge_is_plausible(left: dict, right: dict, max_gap_frames: int, max_bridge_speed: float) -> bool:
    frame_delta = safe_int(right["frame"]) - safe_int(left["frame"])
    if frame_delta <= 0:
        return False
    missing = frame_delta - 1
    if missing > max_gap_frames:
        return False
    return center_distance(left, right) / frame_delta <= max_bridge_speed


def prune_motion_outliers(rows: list[dict], args: argparse.Namespace) -> tuple[list[dict], int]:
    rows = sorted(rows, key=lambda row: safe_int(row["frame"]))
    removed = 0
    changed = True
    while changed and len(rows) >= 3:
        changed = False
        kept = []
        i = 0
        while i < len(rows):
            if i == 0 or i == len(rows) - 1:
                kept.append(rows[i])
                i += 1
                continue

            span_end = None
            max_end = min(len(rows) - 1, i + max(1, args.max_outlier_span))
            for end in range(max_end, i - 1, -1):
                left = rows[i - 1]
                right = rows[end + 1] if end + 1 < len(rows) else None
                if right is None:
                    continue
                span = rows[i : end + 1]
                direct_ok = bridge_is_plausible(
                    left,
                    right,
                    max_gap_frames=args.max_gap_frames,
                    max_bridge_speed=args.max_bridge_speed,
                )
                if not direct_ok:
                    continue
                direct_dist = center_distance(left, right)
                path = [left, *span, right]
                via_dist = sum(center_distance(a, b) for a, b in zip(path, path[1:]))
                low_score = all(safe_float(row.get("score")) <= args.outlier_max_score for row in span)
                path_is_bad = via_dist >= max(1.0, direct_dist) * args.outlier_distance_ratio
                far_from_line = all(
                    interpolated_center_distance(left, right, row) >= args.outlier_min_deviation
                    for row in span
                )
                if direct_ok and low_score and path_is_bad and far_from_line:
                    span_end = end
                    break

            if span_end is not None:
                removed += span_end - i + 1
                changed = True
                i = span_end + 1
                continue
            kept.append(rows[i])
            i += 1
        rows = kept
    return rows, removed


def interpolate_value(a: float, b: float, alpha: float) -> float:
    return (1.0 - alpha) * a + alpha * b


def interpolate_row(left: dict, right: dict, frame: int, track_id: int) -> dict:
    left_frame = safe_int(left["frame"])
    right_frame = safe_int(right["frame"])
    alpha = (frame - left_frame) / max(1, right_frame - left_frame)
    output = dict(left)
    output["frame"] = str(frame)
    output["track_id"] = str(track_id)
    for key in ("time_sec", "x", "y", "w", "h", "cx", "cy", "score"):
        output[key] = format_float(
            interpolate_value(safe_float(left[key]), safe_float(right[key]), alpha)
        )
    output["area"] = format_float(safe_float(output["w"]) * safe_float(output["h"]))
    output["source"] = "bridge"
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
                "pre_bridge_hits": safe_int(original.get("hits"), len(boxes)),
                "first_frame": int(boxes[0]["frame"]),
                "last_frame": int(boxes[-1]["frame"]),
                "last_center": [safe_float(boxes[-1]["cx"]), safe_float(boxes[-1]["cy"])],
                "score_ema": safe_float(original.get("score_ema"), safe_float(boxes[-1]["score"])),
                "mean_score": mean_score,
                "boxes": boxes,
            }
        )
    return tracks


def bridge_rows(rows: list[dict], args: argparse.Namespace) -> tuple[list[dict], int]:
    if not rows:
        return [], 0
    rows = sorted(rows, key=lambda row: safe_int(row["frame"]))
    if args.single_track_id:
        bridge_track_id = safe_int(rows[0]["track_id"])
        for row in rows:
            row["track_id"] = str(bridge_track_id)

    output_rows = []
    interpolated = 0
    for index, row in enumerate(rows):
        if index == 0:
            output_rows.append(row)
            continue
        left = output_rows[-1]
        right = row
        if args.single_track_id:
            right["track_id"] = left["track_id"]
        if bridge_is_plausible(left, right, args.max_gap_frames, args.max_bridge_speed):
            left_frame = safe_int(left["frame"])
            right_frame = safe_int(right["frame"])
            track_id = safe_int(left["track_id"])
            for frame in range(left_frame + 1, right_frame):
                output_rows.append(interpolate_row(left, right, frame, track_id))
                interpolated += 1
        output_rows.append(right)
    output_rows.sort(key=lambda row: (row["group"], safe_int(row["frame"]), safe_int(row["track_id"])))
    return output_rows, interpolated


def process_group(group_dir: Path, output_group_dir: Path, args: argparse.Namespace) -> dict:
    output_group_dir.mkdir(parents=True, exist_ok=True)
    with (group_dir / "detections.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row.setdefault("source", "detector")

    original_tracks = {}
    tracks_path = group_dir / "tracks.json"
    if tracks_path.exists():
        original_tracks = {
            int(track["track_id"]): track
            for track in json.loads(tracks_path.read_text(encoding="utf-8"))
        }

    pruned_rows, pruned_count = prune_motion_outliers(rows, args)
    output_rows, interpolated_count = bridge_rows(pruned_rows, args)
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
            "single_target_motion_bridge": True,
            "single_target_motion_bridge_tag": args.tag,
            "max_motion_bridge_gap_frames": args.max_gap_frames,
            "max_motion_bridge_speed": args.max_bridge_speed,
            "motion_bridge_pruned_outliers": pruned_count,
            "motion_bridge_interpolated_detections": interpolated_count,
            "single_track_id": bool(args.single_track_id),
            "motion_bridge_min_track_hits": args.min_track_hits,
        }
    )
    (output_group_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    args = parse_args()
    if args.max_gap_frames < 1:
        raise SystemExit("--max-gap-frames must be >= 1")
    if args.max_bridge_speed <= 0:
        raise SystemExit("--max-bridge-speed must be positive")
    if args.output_dir.exists():
        shutil.rmtree(args.output_dir)
    args.output_dir.mkdir(parents=True)

    summaries = []
    for group_dir in sorted(args.input_dir.glob("group_*")):
        if group_dir.is_dir():
            summaries.append(process_group(group_dir, args.output_dir / group_dir.name, args))
    (args.output_dir / "run_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
