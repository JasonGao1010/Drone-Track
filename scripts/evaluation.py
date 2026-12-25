"""Inputs and metrics shared by the box, interval and presence evaluators."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def load_run_summary(run_dir: Path) -> dict[str, dict]:
    with (run_dir / "run_summary.json").open(encoding="utf-8") as f:
        summaries = json.load(f)
    by_group = {}
    for item in summaries:
        group = str(item["group"])
        if group in by_group:
            raise ValueError(
                f"Duplicate group {group} in {run_dir / 'run_summary.json'}"
            )
        by_group[group] = item
    return by_group


def load_temporal_split_boundaries(manifest_path: Path) -> dict[str, dict[str, int]]:
    """Load half-open temporal split boundaries from a tiled-dataset manifest."""
    frame_splits: dict[str, dict[int, str]] = defaultdict(dict)
    with manifest_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"group", "frame", "split"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(
                f"Split manifest must contain {sorted(required)} columns: {manifest_path}"
            )
        for row in reader:
            group = row["group"]
            frame = int(row["frame"])
            split = row["split"].strip().lower()
            if split not in {"train", "val", "test"}:
                raise ValueError(f"Unsupported split {split!r} in {manifest_path}")
            previous = frame_splits[group].get(frame)
            if previous is not None and previous != split:
                raise ValueError(
                    f"Group {group} frame {frame} occurs in both {previous} and {split}"
                )
            frame_splits[group][frame] = split

    boundaries = {}
    for group, mapping in sorted(frame_splits.items()):
        frames_by_split = {
            split: sorted(frame for frame, value in mapping.items() if value == split)
            for split in ("train", "val", "test")
        }
        missing = [split for split, frames in frames_by_split.items() if not frames]
        if missing:
            raise ValueError(
                f"Group {group} lacks {', '.join(missing)} frames in the temporal "
                "split manifest. This may be an --split-mode all_train manifest, "
                "which cannot define a held-out region. Rebuild it with --split-mode "
                "temporal, or omit both --split-manifest and --split and explicitly "
                "use --allow-full-video-diagnostic."
            )
        first_val = frames_by_split["val"][0]
        first_test = frames_by_split["test"][0]
        if not (
            frames_by_split["train"][-1] < first_val
            and frames_by_split["val"][-1] < first_test
        ):
            raise ValueError(
                f"Group {group} does not have an ordered train/val/test split"
            )
        boundaries[group] = {
            "first_val_frame": first_val,
            "first_test_frame": first_test,
        }
    if not boundaries:
        raise ValueError(f"Split manifest contains no frame rows: {manifest_path}")
    return boundaries


def temporal_split_for_frame(frame: int, boundaries: dict[str, int]) -> str:
    if frame < boundaries["first_val_frame"]:
        return "train"
    if frame < boundaries["first_test_frame"]:
        return "val"
    return "test"


def resolve_evaluation_scope(
    args: argparse.Namespace,
) -> tuple[dict, dict[str, dict[str, int]] | None]:
    manifest_path = getattr(args, "split_manifest", None)
    selected_split = getattr(args, "split", None)
    allow_full_video = bool(getattr(args, "allow_full_video_diagnostic", False))
    if bool(manifest_path) != bool(selected_split):
        raise ValueError("--split-manifest and --split must be provided together")
    if selected_split is not None and selected_split not in {"train", "val", "test"}:
        raise ValueError(f"Unsupported evaluation split: {selected_split}")
    if manifest_path and allow_full_video:
        raise ValueError(
            "Select either a temporal split or --allow-full-video-diagnostic"
        )
    if manifest_path:
        boundaries = load_temporal_split_boundaries(Path(manifest_path))
        return (
            {
                "mode": "retrospective_temporal_frame_split_diagnostic",
                "split": selected_split,
                "split_manifest": str(manifest_path),
                "boundaries_by_group": boundaries,
                "reportable_as_strict_test": False,
                "warnings": [
                    "Frames are filtered by manifest boundaries, but stored tracks may carry state from earlier frames.",
                    "Video identities and evaluation intervals were available during development; this is not an independent-video test.",
                ],
            },
            boundaries,
        )
    if not allow_full_video:
        raise ValueError(
            "Evaluation scope is required. Provide --split-manifest and --split, "
            "or explicitly opt into --allow-full-video-diagnostic."
        )
    return (
        {
            "mode": "full_video_diagnostic",
            "split": None,
            "split_manifest": None,
            "reportable_as_strict_test": False,
            "warnings": [
                "This output aggregates the full evaluated video interval and must not be presented as held-out test performance."
            ],
        },
        None,
    )


def load_persistent_ids(group_dir: Path, min_hits: int) -> set[int]:
    with (group_dir / "tracks.json").open(encoding="utf-8") as f:
        tracks = json.load(f)
    persistent_ids = set()
    for track in tracks:
        effective_hits = int(track.get("pre_bridge_hits", track.get("hits", 0)))
        if effective_hits >= min_hits:
            persistent_ids.add(int(track["track_id"]))
    return persistent_ids


def load_detections(
    group_dir: Path, require_persistent: bool, min_hits: int
) -> dict[int, list[dict]]:
    persistent_ids = (
        load_persistent_ids(group_dir, min_hits) if require_persistent else set()
    )
    detections: dict[int, list[dict]] = defaultdict(list)
    with (group_dir / "detections.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            track_id = int(row["track_id"])
            if require_persistent and track_id not in persistent_ids:
                continue
            frame = int(row["frame"])
            x = float(row["x"])
            y = float(row["y"])
            w = float(row["w"])
            h = float(row["h"])
            detections[frame].append(
                {
                    "frame": frame,
                    "track_id": track_id,
                    "xtl": x,
                    "ytl": y,
                    "xbr": x + w,
                    "ybr": y + h,
                    "score": float(row.get("score", 0.0)),
                    "source": row.get("source", "detector"),
                }
            )
    return dict(detections)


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


def safe_div(num: float, den: float) -> float:
    return num / den if den else 0.0


def box_metrics(counts: dict[str, int]) -> dict[str, float]:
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
