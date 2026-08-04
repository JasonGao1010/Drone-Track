#!/usr/bin/env python3
"""Evaluate RGB motion detections against CVAT XML bounding-box annotations."""

from __future__ import annotations

import argparse
import csv
import json
import math
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path


def box_area(box: dict) -> float:
    return max(0.0, box["xbr"] - box["xtl"]) * max(0.0, box["ybr"] - box["ytl"])


def iou(a: dict, b: dict) -> float:
    ix1 = max(a["xtl"], b["xtl"])
    iy1 = max(a["ytl"], b["ytl"])
    ix2 = min(a["xbr"], b["xbr"])
    iy2 = min(a["ybr"], b["ybr"])
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    union = box_area(a) + box_area(b) - inter
    return inter / union if union else 0.0


def center(box: dict) -> tuple[float, float]:
    return ((box["xtl"] + box["xbr"]) / 2.0, (box["ytl"] + box["ybr"]) / 2.0)


def center_distance(a: dict, b: dict) -> float:
    ax, ay = center(a)
    bx, by = center(b)
    return math.hypot(ax - bx, ay - by)


def has_bad_frame_attr(box_el: ET.Element) -> bool:
    for attr in box_el.findall("attribute"):
        if attr.attrib.get("name") == "bad_frame" and (attr.text or "").strip().lower() == "true":
            return True
    return False


def parse_cvat_xml(path: Path) -> tuple[str, dict[int, list[dict]], set[int], dict]:
    group = path.parent.name
    root = ET.parse(path).getroot()
    task = root.find("./meta/task")
    meta = {
        "task_name": task.findtext("name") if task is not None else "",
        "source": task.findtext("source") if task is not None else "",
        "size": int(task.findtext("size", "0")) if task is not None else 0,
        "width": int(task.findtext("./original_size/width", "0")) if task is not None else 0,
        "height": int(task.findtext("./original_size/height", "0")) if task is not None else 0,
    }
    boxes_by_frame: dict[int, list[dict]] = defaultdict(list)
    ignored_frames: set[int] = set()

    for track in root.findall("track"):
        label = track.attrib.get("label", "")
        if label != "drone":
            continue
        track_id = int(track.attrib.get("id", -1))
        for box_el in track.findall("box"):
            frame = int(box_el.attrib["frame"])
            bad_frame = has_bad_frame_attr(box_el)
            if bad_frame:
                ignored_frames.add(frame)
                continue
            if box_el.attrib.get("outside") == "1":
                continue
            box = {
                "group": group,
                "frame": frame,
                "track_id": track_id,
                "xtl": float(box_el.attrib["xtl"]),
                "ytl": float(box_el.attrib["ytl"]),
                "xbr": float(box_el.attrib["xbr"]),
                "ybr": float(box_el.attrib["ybr"]),
                "occluded": int(box_el.attrib.get("occluded", 0)),
            }
            boxes_by_frame[frame].append(box)
    return group, dict(boxes_by_frame), ignored_frames, meta


def load_annotations(annotations_dir: Path) -> tuple[dict[str, dict[int, list[dict]]], dict[str, set[int]], dict]:
    annotations = {}
    ignored = {}
    metas = {}
    for xml_path in sorted(annotations_dir.glob("*/annotations.xml")):
        group, boxes, ignored_frames, meta = parse_cvat_xml(xml_path)
        annotations[group] = boxes
        ignored[group] = ignored_frames
        metas[group] = meta
    return annotations, ignored, metas


def load_run_summary(run_dir: Path) -> dict[str, dict]:
    with (run_dir / "run_summary.json").open(encoding="utf-8") as f:
        summaries = json.load(f)
    return {item["group"]: item for item in summaries}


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
            raise ValueError(f"Group {group} does not have an ordered train/val/test split")
        boundaries[group] = {"first_val_frame": first_val, "first_test_frame": first_test}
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


def load_detections(group_dir: Path, require_persistent: bool, min_hits: int) -> dict[int, list[dict]]:
    persistent_ids = load_persistent_ids(group_dir, min_hits) if require_persistent else set()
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


def match_frame(gt_boxes: list[dict], det_boxes: list[dict], mode: str, iou_threshold: float, center_threshold: float):
    if mode == "iou":
        pairs = [
            (iou(gt, det), gi, di)
            for gi, gt in enumerate(gt_boxes)
            for di, det in enumerate(det_boxes)
        ]
        pairs.sort(reverse=True)
        threshold = iou_threshold
    elif mode == "center":
        pairs = [
            (-center_distance(gt, det), gi, di)
            for gi, gt in enumerate(gt_boxes)
            for di, det in enumerate(det_boxes)
        ]
        pairs.sort(reverse=True)
        threshold = -center_threshold
    else:
        raise ValueError(f"Unknown match mode: {mode}")

    matched_gt = set()
    matched_det = set()
    matches = []
    for score, gi, di in pairs:
        if gi in matched_gt or di in matched_det:
            continue
        if score < threshold:
            continue
        matched_gt.add(gi)
        matched_det.add(di)
        gt = gt_boxes[gi]
        det = det_boxes[di]
        matches.append(
            {
                "gt_index": gi,
                "det_index": di,
                "gt_track_id": gt["track_id"],
                "iou": iou(gt, det),
                "center_distance": center_distance(gt, det),
                "det_track_id": det["track_id"],
            }
        )
    return matches


def safe_div(num: float, den: float) -> float:
    return num / den if den else 0.0


def metrics(counts: dict[str, int]) -> dict[str, float]:
    tp = counts["tp"]
    fp = counts["fp"]
    fn = counts["fn"]
    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)
    f1 = safe_div(2 * precision * recall, precision + recall)
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def summarize_track_continuity(track_rows: list[dict]) -> dict:
    """Summarize how consistently GT tracks are covered by detector track IDs."""
    if not track_rows:
        return {
            "gt_tracks": 0,
            "gt_track_frames": 0,
            "matched_track_frames": 0,
            "track_coverage": 0.0,
            "mean_gt_track_recall": 0.0,
            "mean_fragments_per_matched_gt_track": 0.0,
            "id_switches": 0,
            "id_switches_per_matched_frame": 0.0,
        }

    total_gt_frames = sum(int(row["gt_frames"]) for row in track_rows)
    total_matched_frames = sum(int(row["matched_frames"]) for row in track_rows)
    matched_tracks = [row for row in track_rows if int(row["matched_frames"]) > 0]
    id_switches = sum(int(row["id_switches"]) for row in track_rows)
    return {
        "gt_tracks": len(track_rows),
        "gt_track_frames": total_gt_frames,
        "matched_track_frames": total_matched_frames,
        "track_coverage": safe_div(total_matched_frames, total_gt_frames),
        "mean_gt_track_recall": safe_div(
            sum(float(row["track_recall"]) for row in track_rows),
            len(track_rows),
        ),
        "mean_fragments_per_matched_gt_track": safe_div(
            sum(int(row["det_track_fragments"]) for row in matched_tracks),
            len(matched_tracks),
        ),
        "id_switches": id_switches,
        "id_switches_per_matched_frame": safe_div(id_switches, total_matched_frames),
    }


def evaluate(args: argparse.Namespace) -> dict:
    evaluation_scope, split_boundaries = resolve_evaluation_scope(args)
    annotations, ignored_frames, metas = load_annotations(args.annotations_dir)
    run_summary = load_run_summary(args.run_dir)
    all_counts = defaultdict(int)
    by_group_counts = defaultdict(lambda: defaultdict(int))
    source_match_stats = defaultdict(
        lambda: {"matched": 0, "iou_sum": 0.0, "center_distance_sum": 0.0}
    )
    frame_rows = []
    track_state = defaultdict(
        lambda: {
            "gt_frames": 0,
            "matched_frames": 0,
            "det_track_ids": set(),
            "det_track_fragments": 0,
            "in_fragment": False,
            "id_switches": 0,
            "last_det_track_id": None,
            "last_matched_frame": None,
        }
    )
    annotation_summary = {}

    for group, summary in sorted(run_summary.items()):
        group_dir = args.run_dir / f"group_{group}"
        detections = load_detections(group_dir, args.require_persistent, args.min_track_hits)
        gt_by_frame = annotations.get(group, {})
        ignored = ignored_frames.get(group, set())
        frame_step = int(summary["frame_step"])
        total_frames = int(summary["total_frames"])
        clip_start_frame = int(summary.get("clip_start_frame", 0))
        clip_end_frame = int(summary.get("clip_end_frame", total_frames))
        sampled_frames = list(range(clip_start_frame, clip_end_frame, frame_step))
        valid_frames = [frame for frame in sampled_frames if frame not in ignored]
        if split_boundaries is not None:
            if group not in split_boundaries:
                raise ValueError(f"Group {group} is absent from the split manifest")
            valid_frames = [
                frame
                for frame in valid_frames
                if temporal_split_for_frame(frame, split_boundaries[group]) == args.split
            ]

        annotation_summary[group] = {
            **metas.get(group, {}),
            "annotated_frames": len(gt_by_frame),
            "ignored_frames": len(ignored),
            "clip_start_frame": clip_start_frame,
            "clip_end_frame": clip_end_frame,
            "evaluated_sampled_frames": len(valid_frames),
        }

        for frame in valid_frames:
            gt_boxes = gt_by_frame.get(frame, [])
            det_boxes = detections.get(frame, [])
            matches = match_frame(
                gt_boxes,
                det_boxes,
                mode=args.match,
                iou_threshold=args.iou_threshold,
                center_threshold=args.center_threshold,
            )
            tp = len(matches)
            fp = max(0, len(det_boxes) - tp)
            fn = max(0, len(gt_boxes) - tp)
            for key, value in {"tp": tp, "fp": fp, "fn": fn}.items():
                all_counts[key] += value
                by_group_counts[group][key] += value
            for match in matches:
                det = det_boxes[int(match["det_index"])]
                source = str(det.get("source", "detector"))
                source_match_stats[source]["matched"] += 1
                source_match_stats[source]["iou_sum"] += float(match["iou"])
                source_match_stats[source]["center_distance_sum"] += float(match["center_distance"])

            match_by_gt = {int(match["gt_track_id"]): int(match["det_track_id"]) for match in matches}
            for gt in gt_boxes:
                state = track_state[(group, int(gt["track_id"]))]
                state["gt_frames"] += 1
                det_track_id = match_by_gt.get(int(gt["track_id"]))
                if det_track_id is None:
                    state["in_fragment"] = False
                    continue
                state["matched_frames"] += 1
                state["det_track_ids"].add(det_track_id)
                if not state["in_fragment"]:
                    state["det_track_fragments"] += 1
                    if (
                        state["last_det_track_id"] is not None
                        and state["last_det_track_id"] != det_track_id
                    ):
                        state["id_switches"] += 1
                    state["in_fragment"] = True
                elif state["last_det_track_id"] != det_track_id:
                    state["det_track_fragments"] += 1
                    state["id_switches"] += 1
                state["last_det_track_id"] = det_track_id
                state["last_matched_frame"] = frame

            frame_rows.append(
                {
                    "group": group,
                    "frame": frame,
                    "gt_count": len(gt_boxes),
                    "det_count": len(det_boxes),
                    "tp": tp,
                    "fp": fp,
                    "fn": fn,
                    "best_iou": max((m["iou"] for m in matches), default=0.0),
                    "best_center_distance": min((m["center_distance"] for m in matches), default=""),
                }
            )

    track_rows = []
    for (group, gt_track_id), state in sorted(track_state.items()):
        gt_frames = int(state["gt_frames"])
        matched_frames = int(state["matched_frames"])
        fragments = len(state["det_track_ids"])
        track_rows.append(
            {
                "group": group,
                "gt_track_id": gt_track_id,
                "gt_frames": gt_frames,
                "matched_frames": matched_frames,
                "track_recall": safe_div(matched_frames, gt_frames),
                "det_track_fragments": int(state["det_track_fragments"]),
                "matched_detector_track_ids": fragments,
                "id_switches": int(state["id_switches"]),
                "det_track_ids": " ".join(str(track_id) for track_id in sorted(state["det_track_ids"])),
            }
        )

    return {
        "run_dir": str(args.run_dir),
        "annotations_dir": str(args.annotations_dir),
        "evaluation_scope": evaluation_scope,
        "match": args.match,
        "iou_threshold": args.iou_threshold,
        "center_threshold": args.center_threshold,
        "require_persistent": args.require_persistent,
        "min_track_hits": args.min_track_hits,
        "annotation_summary": annotation_summary,
        "overall": metrics(all_counts),
        "by_group": {group: metrics(counts) for group, counts in sorted(by_group_counts.items())},
        "by_source_match_quality": {
            source: {
                "matched": int(stats["matched"]),
                "mean_iou": safe_div(stats["iou_sum"], stats["matched"]),
                "mean_center_distance": safe_div(stats["center_distance_sum"], stats["matched"]),
            }
            for source, stats in sorted(source_match_stats.items())
        },
        "track_continuity": summarize_track_continuity(track_rows),
        "by_frame": frame_rows,
        "by_track": track_rows,
    }


def write_outputs(result: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "bbox_metrics.json").open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    rows = result["by_frame"]
    if rows:
        with (output_dir / "bbox_by_frame.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    track_rows = result["by_track"]
    if track_rows:
        with (output_dir / "bbox_by_track.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(track_rows[0].keys()))
            writer.writeheader()
            writer.writerows(track_rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--annotations-dir", type=Path, default=Path("annotations"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--match", choices=["iou", "center"], default="iou")
    parser.add_argument("--iou-threshold", type=float, default=0.1)
    parser.add_argument("--center-threshold", type=float, default=30.0)
    parser.add_argument("--require-persistent", action="store_true")
    parser.add_argument("--min-track-hits", type=int, default=3)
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
