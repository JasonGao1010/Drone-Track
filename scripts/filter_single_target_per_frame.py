#!/usr/bin/env python3
"""Apply a single-target-per-frame cleanup to detector-tracker outputs."""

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
        "--rank-key",
        choices=["score", "mean_score", "hits_mean_score"],
        default="mean_score",
        help="Criterion used when multiple detections survive on the same sampled frame.",
    )
    parser.add_argument("--score-ema-alpha", type=float, default=0.7)
    parser.add_argument("--min-track-hits", type=int, default=4)
    parser.add_argument(
        "--preserve-confirmation-hits",
        action="store_true",
        help="Keep pre-cleanup track hit counts for persistence decisions after removing duplicate boxes.",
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


def load_tracks(path: Path) -> dict[int, dict]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        return {int(track["track_id"]): track for track in json.load(f)}


def row_rank(row: dict, track: dict, rank_key: str) -> tuple[float, float, float]:
    score = safe_float(row.get("score"))
    hits = safe_float(track.get("hits"))
    mean_score = safe_float(track.get("mean_score"))
    if rank_key == "score":
        return score, mean_score, hits
    if rank_key == "hits_mean_score":
        return hits * mean_score, score, hits
    return mean_score, score, hits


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


def recompute_tracks(
    rows: list[dict],
    original_tracks: dict[int, dict],
    alpha: float,
    preserve_confirmation_hits: bool,
) -> list[dict]:
    boxes_by_track: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        boxes_by_track[safe_int(row["track_id"])].append(row_to_box(row))

    tracks = []
    for track_id, boxes in sorted(boxes_by_track.items()):
        boxes.sort(key=lambda box: int(box["frame"]))
        original_hits = safe_int(original_tracks.get(track_id, {}).get("hits"))
        hits = max(len(boxes), original_hits) if preserve_confirmation_hits else len(boxes)
        score_ema = 0.0
        for box in boxes:
            score = safe_float(box["score"])
            score_ema = score if score_ema <= 0 else alpha * score + (1.0 - alpha) * score_ema
        mean_score = sum(safe_float(box["score"]) for box in boxes) / len(boxes)
        tracks.append(
            {
                "track_id": track_id,
                "hits": hits,
                "post_filter_boxes": len(boxes),
                "first_frame": int(boxes[0]["frame"]),
                "last_frame": int(boxes[-1]["frame"]),
                "last_center": [safe_float(boxes[-1]["cx"]), safe_float(boxes[-1]["cy"])],
                "score_ema": score_ema,
                "mean_score": mean_score,
                "boxes": boxes,
            }
        )
    return tracks


def filter_group(group_dir: Path, output_group_dir: Path, args: argparse.Namespace) -> dict:
    output_group_dir.mkdir(parents=True, exist_ok=True)
    tracks = load_tracks(group_dir / "tracks.json")
    rows = []
    with (group_dir / "detections.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row.setdefault("source", "detector")
            rows.append(row)

    best_by_frame: dict[int, tuple[tuple[float, float, float], dict]] = {}
    for row in rows:
        track = tracks.get(safe_int(row["track_id"]), {})
        rank = row_rank(row, track, args.rank_key)
        frame = safe_int(row["frame"])
        if frame not in best_by_frame or rank > best_by_frame[frame][0]:
            best_by_frame[frame] = (rank, row)

    kept_rows = [row for _, row in sorted(best_by_frame.values(), key=lambda item: safe_int(item[1]["frame"]))]
    with (output_group_dir / "detections.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(kept_rows)

    filtered_tracks = recompute_tracks(
        kept_rows,
        original_tracks=tracks,
        alpha=args.score_ema_alpha,
        preserve_confirmation_hits=args.preserve_confirmation_hits,
    )
    (output_group_dir / "tracks.json").write_text(
        json.dumps(filtered_tracks, indent=2),
        encoding="utf-8",
    )

    summary = json.loads((group_dir / "summary.json").read_text(encoding="utf-8"))
    summary.update(
        {
            "detections": len(kept_rows),
            "tracks": len(filtered_tracks),
            "persistent_tracks": sum(
                1 for track in filtered_tracks if int(track.get("hits", 0)) >= args.min_track_hits
            ),
            "single_target_per_frame": True,
            "single_target_rank_key": args.rank_key,
            "preserve_confirmation_hits": args.preserve_confirmation_hits,
        }
    )
    (output_group_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    args = parse_args()
    if args.output_dir.exists():
        shutil.rmtree(args.output_dir)
    args.output_dir.mkdir(parents=True)

    summaries = []
    for group_dir in sorted(args.input_dir.glob("group_*")):
        if not group_dir.is_dir():
            continue
        summaries.append(filter_group(group_dir, args.output_dir / group_dir.name, args))

    (args.output_dir / "run_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
