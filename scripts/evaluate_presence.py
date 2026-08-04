#!/usr/bin/env python3
"""Evaluate frame-level target presence from baseline detections and interval labels."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from evaluate_bbox import resolve_evaluation_scope, temporal_split_for_frame


def load_labels(path: Path) -> list[dict]:
    labels = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            labels.append(
                {
                    "group": row["group"],
                    "start_sec": float(row["start_sec"]),
                    "end_sec": float(row["end_sec"]),
                    "target_present": row["target_present"].strip().lower(),
                    "subset": row.get("subset", ""),
                    "note": row.get("note", ""),
                }
            )
    return labels


def load_run_summary(run_dir: Path) -> dict[str, dict]:
    with (run_dir / "run_summary.json").open(encoding="utf-8") as f:
        summaries = json.load(f)
    return {item["group"]: item for item in summaries}


def load_persistent_track_ids(group_dir: Path, min_hits: int) -> set[int]:
    tracks_path = group_dir / "tracks.json"
    if not tracks_path.exists():
        return set()
    with tracks_path.open(encoding="utf-8") as f:
        tracks = json.load(f)
    persistent_ids = set()
    for track in tracks:
        effective_hits = int(track.get("pre_bridge_hits", track.get("hits", 0)))
        if effective_hits >= min_hits:
            persistent_ids.add(int(track["track_id"]))
    return persistent_ids


def load_predicted_frames(group_dir: Path, persistent_ids: set[int], require_persistent: bool) -> set[int]:
    detections_path = group_dir / "detections.csv"
    predicted = set()
    if not detections_path.exists():
        return predicted
    with detections_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            track_id = int(row["track_id"])
            if require_persistent and track_id not in persistent_ids:
                continue
            predicted.add(int(row["frame"]))
    return predicted


def safe_div(num: float, den: float) -> float:
    return num / den if den else 0.0


def metrics_from_counts(counts: dict[str, int]) -> dict:
    tp = counts["tp"]
    fp = counts["fp"]
    tn = counts["tn"]
    fn = counts["fn"]
    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)
    f1 = safe_div(2 * precision * recall, precision + recall)
    accuracy = safe_div(tp + tn, tp + fp + tn + fn)
    negative_frames = fp + tn
    false_positive_rate = fp / negative_frames if negative_frames else None
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": accuracy,
        "negative_frames": negative_frames,
        "false_positive_rate": false_positive_rate,
        "false_positive_rate_estimable": bool(negative_frames),
        "false_positive_rate_unavailable_reason": (
            None if negative_frames else "No negative ground-truth frames were evaluated."
        ),
    }


def frame_range_for_interval(
    start_sec: float,
    end_sec: float,
    fps: float,
    frame_step: int,
    total_frames: int,
    clip_start_frame: int = 0,
    clip_end_frame: int | None = None,
):
    start_frame = int(round(start_sec * fps))
    end_frame = int(round(end_sec * fps))
    upper = min(total_frames, clip_end_frame if clip_end_frame is not None else total_frames)
    frame = max(0, clip_start_frame)
    while frame < upper:
        if start_frame <= frame < end_frame:
            yield frame
        frame += frame_step


def evaluate(args: argparse.Namespace) -> dict:
    evaluation_scope, split_boundaries = resolve_evaluation_scope(args)
    labels = load_labels(args.labels)
    summaries = load_run_summary(args.run_dir)
    all_counts = defaultdict(int)
    group_counts = defaultdict(lambda: defaultdict(int))
    interval_rows = []

    for label in labels:
        target = label["target_present"]
        if target == "ignore":
            continue
        group = label["group"]
        if group not in summaries:
            continue
        summary = summaries[group]
        fps = float(summary["fps"])
        frame_step = int(summary["frame_step"])
        total_frames = int(summary["total_frames"])
        clip_start_frame = int(summary.get("clip_start_frame", 0))
        clip_end_frame = int(summary.get("clip_end_frame", total_frames))
        group_dir = args.run_dir / f"group_{group}"
        persistent_ids = load_persistent_track_ids(group_dir, args.min_track_hits)
        predicted_frames = load_predicted_frames(group_dir, persistent_ids, args.require_persistent)
        if split_boundaries is not None and group not in split_boundaries:
            raise ValueError(f"Group {group} is absent from the split manifest")

        interval_counts = defaultdict(int)
        for frame in frame_range_for_interval(
            label["start_sec"],
            label["end_sec"],
            fps,
            frame_step,
            total_frames,
            clip_start_frame,
            clip_end_frame,
        ):
            if (
                split_boundaries is not None
                and temporal_split_for_frame(frame, split_boundaries[group]) != args.split
            ):
                continue
            pred = frame in predicted_frames
            actual = target == "1"
            if actual and pred:
                key = "tp"
            elif actual and not pred:
                key = "fn"
            elif not actual and pred:
                key = "fp"
            else:
                key = "tn"
            interval_counts[key] += 1
            group_counts[group][key] += 1
            all_counts[key] += 1

        interval_metrics = metrics_from_counts(interval_counts)
        interval_rows.append(
            {
                "group": group,
                "start_sec": label["start_sec"],
                "end_sec": label["end_sec"],
                "target_present": target,
                "subset": label["subset"],
                **interval_metrics,
                "note": label["note"],
            }
        )

    group_metrics = {
        group: metrics_from_counts(counts)
        for group, counts in sorted(group_counts.items())
    }
    overall = metrics_from_counts(all_counts)
    return {
        "run_dir": str(args.run_dir),
        "labels": str(args.labels),
        "evaluation_scope": evaluation_scope,
        "require_persistent": args.require_persistent,
        "min_track_hits": args.min_track_hits,
        "overall": overall,
        "by_group": group_metrics,
        "by_interval": interval_rows,
    }


def write_outputs(result: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "presence_metrics.json").open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    rows = result["by_interval"]
    if rows:
        with (output_dir / "presence_by_interval.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--labels", type=Path, default=Path("labels/interval_labels.csv"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--min-track-hits", type=int, default=3)
    parser.add_argument(
        "--require-persistent",
        action="store_true",
        help="Only count detections from tracks with at least --min-track-hits hits.",
    )
    parser.add_argument(
        "--split-manifest",
        type=Path,
        help="Authoritative temporal tile_manifest.csv used to assign frames to a split.",
    )
    parser.add_argument("--split", choices=["train", "val", "test"])
    parser.add_argument(
        "--allow-full-video-diagnostic",
        action="store_true",
        help="Explicitly allow non-held-out full-video diagnostic aggregation.",
    )
    args = parser.parse_args()

    result = evaluate(args)
    write_outputs(result, args.output_dir)
    print(json.dumps(result["overall"], indent=2))


if __name__ == "__main__":
    main()
