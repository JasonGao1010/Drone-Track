#!/usr/bin/env python3
"""Sweep RGB motion-baseline parameters and evaluate bbox F1."""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import subprocess
import sys
from pathlib import Path


def parse_int_list(value: str) -> list[int]:
    return [int(item.strip()) for item in value.split(",") if item.strip()]


def parse_float_list(value: str) -> list[float]:
    return [float(item.strip()) for item in value.split(",") if item.strip()]


def config_name(config: dict) -> str:
    parts = [
        f"thr{config['threshold']}",
        f"mina{config['min_area']}",
        f"maxa{config['max_area']}",
        f"box{config['max_box']}",
        f"dist{int(config['max_distance'])}",
        f"gap{config['max_gap']}",
        f"hits{config['min_track_hits']}",
    ]
    return "_".join(parts)


def run_command(command: list[str], dry_run: bool) -> None:
    print(" ".join(command), flush=True)
    if dry_run:
        return
    subprocess.run(command, check=True)


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def flatten_result(config: dict, run_dir: Path, eval_dir: Path) -> dict:
    metrics = load_json(eval_dir / "bbox_metrics.json")
    overall = metrics["overall"]
    continuity = metrics.get("track_continuity", {})
    row = {
        **config,
        "run_dir": str(run_dir),
        "eval_dir": str(eval_dir),
        "tp": overall["tp"],
        "fp": overall["fp"],
        "fn": overall["fn"],
        "precision": overall["precision"],
        "recall": overall["recall"],
        "f1": overall["f1"],
        "track_coverage": continuity.get("track_coverage", 0.0),
        "mean_gt_track_recall": continuity.get("mean_gt_track_recall", 0.0),
        "mean_fragments_per_matched_gt_track": continuity.get("mean_fragments_per_matched_gt_track", 0.0),
        "id_switches": continuity.get("id_switches", 0),
        "id_switches_per_matched_frame": continuity.get("id_switches_per_matched_frame", 0.0),
    }
    for group, group_metrics in sorted(metrics.get("by_group", {}).items()):
        row[f"group_{group}_f1"] = group_metrics["f1"]
        row[f"group_{group}_precision"] = group_metrics["precision"]
        row[f"group_{group}_recall"] = group_metrics["recall"]
    return row


def write_summary(rows: list[dict], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = sorted(rows, key=lambda row: row["f1"], reverse=True)
    with (output_dir / "sweep_summary.json").open("w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    for row in rows[1:]:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)
    with (output_dir / "sweep_summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--videos-root", type=Path, default=Path("raw/videos"))
    parser.add_argument("--annotations-dir", type=Path, default=Path("annotations"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--groups", nargs="*", default=["01", "17", "21"])
    parser.add_argument("--frame-step", type=int, default=10)
    parser.add_argument("--max-frames", type=int, default=0)
    parser.add_argument("--max-width", type=int, default=960)
    parser.add_argument("--thresholds", default="14,18,22")
    parser.add_argument("--min-areas", default="2,3")
    parser.add_argument("--max-areas", default="300")
    parser.add_argument("--max-boxes", default="48")
    parser.add_argument("--max-distances", default="40")
    parser.add_argument("--max-gaps", default="3")
    parser.add_argument("--min-track-hits", default="2,3,4")
    parser.add_argument("--match", choices=["iou", "center"], default="center")
    parser.add_argument("--iou-threshold", type=float, default=0.1)
    parser.add_argument("--center-threshold", type=float, default=30.0)
    parser.add_argument("--preview-every", type=int, default=10_000)
    parser.add_argument("--limit", type=int, default=0, help="Only run the first N configs after grid expansion.")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    configs = [
        {
            "threshold": threshold,
            "min_area": min_area,
            "max_area": max_area,
            "max_box": max_box,
            "max_distance": max_distance,
            "max_gap": max_gap,
            "min_track_hits": min_hits,
        }
        for threshold, min_area, max_area, max_box, max_distance, max_gap, min_hits in itertools.product(
            parse_int_list(args.thresholds),
            parse_int_list(args.min_areas),
            parse_int_list(args.max_areas),
            parse_int_list(args.max_boxes),
            parse_float_list(args.max_distances),
            parse_int_list(args.max_gaps),
            parse_int_list(args.min_track_hits),
        )
    ]
    if args.limit > 0:
        configs = configs[: args.limit]

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for index, config in enumerate(configs, start=1):
        name = f"{index:03d}_{config_name(config)}"
        run_dir = args.output_dir / "runs" / name
        eval_dir = args.output_dir / "evals" / name
        baseline_cmd = [
            sys.executable,
            "scripts/rgb_motion_baseline.py",
            "--videos-root",
            str(args.videos_root),
            "--output-dir",
            str(run_dir),
            "--groups",
            *args.groups,
            "--frame-step",
            str(args.frame_step),
            "--max-frames",
            str(args.max_frames),
            "--max-width",
            str(args.max_width),
            "--threshold",
            str(config["threshold"]),
            "--min-area",
            str(config["min_area"]),
            "--max-area",
            str(config["max_area"]),
            "--max-box",
            str(config["max_box"]),
            "--max-distance",
            str(config["max_distance"]),
            "--max-gap",
            str(config["max_gap"]),
            "--min-track-hits",
            str(config["min_track_hits"]),
            "--preview-every",
            str(args.preview_every),
        ]
        eval_cmd = [
            sys.executable,
            "scripts/evaluate_bbox.py",
            "--run-dir",
            str(run_dir),
            "--annotations-dir",
            str(args.annotations_dir),
            "--output-dir",
            str(eval_dir),
            "--match",
            args.match,
            "--iou-threshold",
            str(args.iou_threshold),
            "--center-threshold",
            str(args.center_threshold),
            "--require-persistent",
            "--min-track-hits",
            str(config["min_track_hits"]),
        ]
        print(f"\n[{index}/{len(configs)}] {name}", flush=True)
        run_command(baseline_cmd, args.dry_run)
        run_command(eval_cmd, args.dry_run)
        if not args.dry_run:
            rows.append(flatten_result(config, run_dir, eval_dir))
            write_summary(rows, args.output_dir)

    if not args.dry_run:
        write_summary(rows, args.output_dir)
        if rows:
            best = max(rows, key=lambda row: row["f1"])
            print(json.dumps(best, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
