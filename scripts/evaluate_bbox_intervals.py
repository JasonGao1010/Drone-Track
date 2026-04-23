#!/usr/bin/env python3
"""Aggregate bbox-by-frame outputs into interval-level metrics."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


DERIVED_INTERVAL_SPECS = {
    ("17", "difficult", "1"): {
        "parts": 3,
        "name_prefix": "hard",
        "note": "subdivided from difficult interval",
    }
}


def safe_div(num: float, den: float) -> float:
    return num / den if den else 0.0


def metrics_from_counts(counts: dict[str, int]) -> dict[str, float]:
    tp = counts["tp"]
    fp = counts["fp"]
    fn = counts["fn"]
    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)
    f1 = safe_div(2 * precision * recall, precision + recall)
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def load_run_summary(run_dir: Path) -> dict[str, dict]:
    with (run_dir / "run_summary.json").open(encoding="utf-8") as f:
        summaries = json.load(f)
    return {item["group"]: item for item in summaries}


def load_interval_labels(path: Path) -> list[dict]:
    rows = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(
                {
                    "group": row["group"],
                    "start_sec": float(row["start_sec"]),
                    "end_sec": float(row["end_sec"]),
                    "target_present": row["target_present"].strip().lower(),
                    "subset": row.get("subset", ""),
                    "note": row.get("note", ""),
                }
            )
    return rows


def load_bbox_by_frame(path: Path) -> list[dict]:
    rows = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(
                {
                    "group": row["group"],
                    "frame": int(row["frame"]),
                    "tp": int(row["tp"]),
                    "fp": int(row["fp"]),
                    "fn": int(row["fn"]),
                }
            )
    return rows


def build_intervals(
    labels: list[dict],
    subdivide_group17_hard: bool,
) -> list[dict]:
    intervals = []
    for row in labels:
        if row["target_present"] == "ignore":
            continue
        intervals.append(
            {
                "group": row["group"],
                "name": row["subset"] or "interval",
                "start_sec": row["start_sec"],
                "end_sec": row["end_sec"],
                "target_present": row["target_present"],
                "note": row["note"],
                "source": "labels",
            }
        )
        derive_spec = DERIVED_INTERVAL_SPECS.get(
            (row["group"], row["subset"], row["target_present"])
        )
        if subdivide_group17_hard and derive_spec:
            start = row["start_sec"]
            end = row["end_sec"]
            span = (end - start) / derive_spec["parts"]
            for idx in range(derive_spec["parts"]):
                sub_start = start + idx * span
                sub_end = (
                    end
                    if idx == derive_spec["parts"] - 1
                    else start + (idx + 1) * span
                )
                intervals.append(
                    {
                        "group": row["group"],
                        "name": f"{derive_spec['name_prefix']}_{idx + 1}",
                        "start_sec": sub_start,
                        "end_sec": sub_end,
                        "target_present": "1",
                        "note": derive_spec["note"],
                        "source": "derived",
                    }
                )
    return intervals


def evaluate_intervals(
    bbox_rows: list[dict],
    intervals: list[dict],
    run_summary: dict[str, dict],
) -> dict:
    grouped_rows: dict[str, list[dict]] = defaultdict(list)
    for row in bbox_rows:
        grouped_rows[row["group"]].append(row)

    results = []
    overall_counts = defaultdict(int)
    by_group_counts = defaultdict(lambda: defaultdict(int))

    for interval in intervals:
        if interval["target_present"] != "1":
            continue
        group = interval["group"]
        if group not in run_summary:
            continue
        fps = float(run_summary[group]["fps"])
        start_sec = interval["start_sec"]
        end_sec = interval["end_sec"]
        counts = defaultdict(int)
        frame_count = 0
        for row in grouped_rows.get(group, []):
            sec = row["frame"] / fps
            if not (start_sec <= sec < end_sec):
                continue
            frame_count += 1
            counts["tp"] += row["tp"]
            counts["fp"] += row["fp"]
            counts["fn"] += row["fn"]
        metrics = metrics_from_counts(counts)
        results.append(
            {
                "group": group,
                "interval": interval["name"],
                "start_sec": start_sec,
                "end_sec": end_sec,
                "frames": frame_count,
                "source": interval["source"],
                "note": interval["note"],
                **metrics,
            }
        )
        for key in ("tp", "fp", "fn"):
            overall_counts[key] += counts[key]
            by_group_counts[group][key] += counts[key]

    return {
        "overall": metrics_from_counts(overall_counts),
        "by_group": {group: metrics_from_counts(counts) for group, counts in sorted(by_group_counts.items())},
        "by_interval": results,
    }


def write_outputs(result: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "bbox_interval_metrics.json").open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    rows = result["by_interval"]
    if rows:
        with (output_dir / "bbox_by_interval.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--bbox-by-frame", type=Path, required=True)
    parser.add_argument("--labels", type=Path, default=Path("labels/interval_labels.csv"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--subdivide-group17-hard", action="store_true")
    args = parser.parse_args()

    run_summary = load_run_summary(args.run_dir)
    labels = load_interval_labels(args.labels)
    bbox_rows = load_bbox_by_frame(args.bbox_by_frame)
    intervals = build_intervals(labels, subdivide_group17_hard=args.subdivide_group17_hard)
    result = evaluate_intervals(bbox_rows, intervals, run_summary)
    result.update(
        {
            "run_dir": str(args.run_dir),
            "bbox_by_frame": str(args.bbox_by_frame),
            "labels": str(args.labels),
            "subdivide_group17_hard": args.subdivide_group17_hard,
        }
    )
    write_outputs(result, args.output_dir)
    print(json.dumps(result["overall"], indent=2))


if __name__ == "__main__":
    main()
