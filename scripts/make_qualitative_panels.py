#!/usr/bin/env python3
"""Create qualitative comparison panels from detector outputs."""

from __future__ import annotations

import argparse
import csv
import json
import math
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np


METHODS = [
    (
        "B1 RGB motion",
        Path("experiments/exp-20260419-continued-rgb-b1-sweep/runs/002_thr10_mina2_maxa300_box48_dist40_gap3_hits3"),
        3,
    ),
    (
        "YOLOv1 tiled",
        Path("experiments/exp-20260419-yolo-infer-v1-fixed"),
        3,
    ),
    (
        "Clean R010",
        Path("experiments/exp-20260419-r010-hard3-c035_score"),
        4,
    ),
    (
        "R020-R017 demo",
        Path("experiments/exp-20260419-r020-r017-boxcalib-balanced"),
        4,
    ),
]

SCENES = [
    {
        "slug": "g01_clear_stable",
        "group": "01",
        "frame": 50,
        "title": "Group 01 clear segment",
        "caption": "Clear high-resolution case: tiled detector routes are stable; B1 still produces clutter boxes.",
    },
    {
        "slug": "g17_no_target_fp",
        "group": "17",
        "frame": 600,
        "title": "Group 17 no-target interval",
        "caption": "No-target interval: the classical motion baseline fires on background motion, while detector routes stay quiet.",
    },
    {
        "slug": "g17_hard3_recovery",
        "group": "17",
        "frame": 3890,
        "title": "Group 17 hard_3 tiny target",
        "caption": "Hardest low-resolution slice: R020-R017 recovers the tiny target missed by the clean temporal-split routes.",
    },
    {
        "slug": "g21_difficult_background",
        "group": "21",
        "frame": 1280,
        "title": "Group 21 difficult background",
        "caption": "Complex background interval: the adaptive/deployment route keeps the target localized where earlier baselines miss.",
    },
    {
        "slug": "g01_remaining_failure",
        "group": "01",
        "frame": 3700,
        "title": "Remaining miss case",
        "caption": "Honest failure: a late high-resolution frame where all compared routes miss the annotated target.",
    },
]

GT_COLOR = (60, 220, 60)
PRED_COLOR = (20, 210, 255)
TEXT_COLOR = (245, 245, 245)
BG_COLOR = (24, 24, 24)
MISS_COLOR = (60, 80, 255)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotations-dir", type=Path, default=Path("annotations"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--crop-size", type=int, default=360)
    parser.add_argument("--cell-width", type=int, default=420)
    parser.add_argument("--cell-height", type=int, default=360)
    return parser.parse_args()


def has_bad_frame_attr(box_el: ET.Element) -> bool:
    for attr in box_el.findall("attribute"):
        if attr.attrib.get("name") == "bad_frame" and (attr.text or "").strip().lower() == "true":
            return True
    return False


def load_annotations(annotations_dir: Path) -> dict[str, dict[int, list[dict]]]:
    annotations: dict[str, dict[int, list[dict]]] = {}
    for xml_path in sorted(annotations_dir.glob("*/annotations.xml")):
        group = xml_path.parent.name
        boxes_by_frame: dict[int, list[dict]] = defaultdict(list)
        root = ET.parse(xml_path).getroot()
        for track in root.findall("track"):
            if track.attrib.get("label") != "drone":
                continue
            track_id = int(track.attrib.get("id", -1))
            for box_el in track.findall("box"):
                frame = int(box_el.attrib["frame"])
                if box_el.attrib.get("outside") == "1" or has_bad_frame_attr(box_el):
                    continue
                boxes_by_frame[frame].append(
                    {
                        "track_id": track_id,
                        "x": float(box_el.attrib["xtl"]),
                        "y": float(box_el.attrib["ytl"]),
                        "w": float(box_el.attrib["xbr"]) - float(box_el.attrib["xtl"]),
                        "h": float(box_el.attrib["ybr"]) - float(box_el.attrib["ytl"]),
                    }
                )
        annotations[group] = dict(boxes_by_frame)
    return annotations


def load_run_summary(run_dir: Path) -> dict[str, dict]:
    with (run_dir / "run_summary.json").open(encoding="utf-8") as f:
        return {item["group"]: item for item in json.load(f)}


def persistent_track_ids(group_dir: Path, min_hits: int) -> set[int]:
    with (group_dir / "tracks.json").open(encoding="utf-8") as f:
        return {
            int(track["track_id"])
            for track in json.load(f)
            if int(track.get("hits", 0)) >= min_hits
        }


def load_detections(run_dir: Path, min_hits: int) -> dict[str, dict[int, list[dict]]]:
    by_group: dict[str, dict[int, list[dict]]] = {}
    for group_dir in sorted(run_dir.glob("group_*")):
        group = group_dir.name.replace("group_", "")
        keep_ids = persistent_track_ids(group_dir, min_hits)
        by_frame: dict[int, list[dict]] = defaultdict(list)
        with (group_dir / "detections.csv").open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                track_id = int(row["track_id"])
                if track_id not in keep_ids:
                    continue
                by_frame[int(row["frame"])].append(
                    {
                        "track_id": track_id,
                        "x": float(row["x"]),
                        "y": float(row["y"]),
                        "w": float(row["w"]),
                        "h": float(row["h"]),
                        "score": float(row.get("score", 0.0)),
                    }
                )
        by_group[group] = dict(by_frame)
    return by_group


def read_frame(video_path: Path, frame_index: int) -> np.ndarray:
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise RuntimeError(f"Could not open {video_path}")
    capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
    ok, frame = capture.read()
    capture.release()
    if not ok:
        raise RuntimeError(f"Could not read frame {frame_index} from {video_path}")
    return frame


def box_center(box: dict) -> tuple[float, float]:
    return box["x"] + box["w"] / 2.0, box["y"] + box["h"] / 2.0


def choose_crop(frame: np.ndarray, boxes: list[dict], crop_size: int) -> tuple[int, int, int, int]:
    height, width = frame.shape[:2]
    if boxes:
        centers = [box_center(box) for box in boxes]
        cx = sum(point[0] for point in centers) / len(centers)
        cy = sum(point[1] for point in centers) / len(centers)
        max_extent = max(
            max(box["w"], box["h"]) for box in boxes
        )
        size = max(crop_size, int(math.ceil(max_extent * 5)))
    else:
        cx, cy = width / 2.0, height / 2.0
        size = crop_size
    size = min(size, max(width, height))
    x1 = int(round(cx - size / 2))
    y1 = int(round(cy - size / 2))
    x1 = max(0, min(x1, max(0, width - size)))
    y1 = max(0, min(y1, max(0, height - size)))
    x2 = min(width, x1 + size)
    y2 = min(height, y1 + size)
    return x1, y1, x2, y2


def draw_box(image: np.ndarray, box: dict, offset: tuple[int, int], color: tuple[int, int, int], label: str) -> None:
    ox, oy = offset
    x1 = int(round(box["x"] - ox))
    y1 = int(round(box["y"] - oy))
    x2 = int(round(box["x"] + box["w"] - ox))
    y2 = int(round(box["y"] + box["h"] - oy))
    cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
    cv2.putText(
        image,
        label,
        (max(2, x1), max(16, y1 - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        color,
        1,
        cv2.LINE_AA,
    )


def make_cell(
    frame: np.ndarray,
    crop: tuple[int, int, int, int],
    gt_boxes: list[dict],
    pred_boxes: list[dict],
    method_name: str,
    scene: dict,
    args: argparse.Namespace,
) -> np.ndarray:
    x1, y1, x2, y2 = crop
    tile = frame[y1:y2, x1:x2].copy()
    for gt in gt_boxes:
        draw_box(tile, gt, (x1, y1), GT_COLOR, "GT")
    for pred in pred_boxes:
        draw_box(tile, pred, (x1, y1), PRED_COLOR, f"T{pred['track_id']}")
    if gt_boxes and not pred_boxes:
        cv2.putText(tile, "MISS", (10, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, MISS_COLOR, 2, cv2.LINE_AA)
    if not gt_boxes and pred_boxes:
        cv2.putText(tile, "FP", (10, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, MISS_COLOR, 2, cv2.LINE_AA)
    tile = cv2.resize(tile, (args.cell_width, args.cell_height), interpolation=cv2.INTER_CUBIC)
    header = np.full((42, args.cell_width, 3), BG_COLOR, dtype=np.uint8)
    cv2.putText(header, method_name, (12, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.65, TEXT_COLOR, 2, cv2.LINE_AA)
    return np.vstack([header, tile])


def make_panel(
    scene: dict,
    annotations: dict[str, dict[int, list[dict]]],
    method_detections: list[tuple[str, dict[str, dict[int, list[dict]]]]],
    run_summaries: dict[str, dict[str, dict]],
    args: argparse.Namespace,
) -> dict:
    group = scene["group"]
    frame_index = int(scene["frame"])
    video_path = Path(next(iter(run_summaries.values()))[group]["video"])
    frame = read_frame(video_path, frame_index)
    gt_boxes = annotations.get(group, {}).get(frame_index, [])
    all_boxes = list(gt_boxes)
    for _, detections in method_detections:
        all_boxes.extend(detections.get(group, {}).get(frame_index, []))
    crop = choose_crop(frame, all_boxes, args.crop_size)

    cells = [
        make_cell(
            frame,
            crop,
            gt_boxes,
            detections.get(group, {}).get(frame_index, []),
            method_name,
            scene,
            args,
        )
        for method_name, detections in method_detections
    ]
    panel = np.hstack(cells)
    title_height = 70
    title = np.full((title_height, panel.shape[1], 3), BG_COLOR, dtype=np.uint8)
    cv2.putText(
        title,
        f"{scene['title']} | group {group}, frame {frame_index}, t={frame_index / float(run_summaries['B1 RGB motion'][group]['fps']):.1f}s",
        (16, 29),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        TEXT_COLOR,
        2,
        cv2.LINE_AA,
    )
    cv2.putText(title, "green=GT, yellow=prediction", (16, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.55, TEXT_COLOR, 1, cv2.LINE_AA)
    panel = np.vstack([title, panel])

    output_path = args.output_dir / f"{scene['slug']}.png"
    cv2.imwrite(str(output_path), panel)
    return {
        "slug": scene["slug"],
        "group": group,
        "frame": frame_index,
        "time_sec": frame_index / float(run_summaries["B1 RGB motion"][group]["fps"]),
        "title": scene["title"],
        "caption": scene["caption"],
        "output": str(output_path),
        "gt_boxes": len(gt_boxes),
        "crop": list(crop),
        "detections": {
            method_name: len(detections.get(group, {}).get(frame_index, []))
            for method_name, detections in method_detections
        },
    }


def write_markdown(summary: list[dict], output_dir: Path) -> None:
    lines = [
        "# Qualitative Panels",
        "",
        "Generated comparison panels for report packaging.",
        "",
        "Legend: green boxes are CVAT annotations; yellow boxes are persistent method predictions.",
        "",
    ]
    for item in summary:
        rel = Path(item["output"]).name
        lines.extend(
            [
                f"## {item['title']}",
                "",
                f"- Group/frame/time: `{item['group']}` / `{item['frame']}` / `{item['time_sec']:.1f}s`",
                f"- Caption: {item['caption']}",
                f"- Detections: {item['detections']}",
                "",
                f"![{item['slug']}]({rel})",
                "",
            ]
        )
    (output_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    annotations = load_annotations(args.annotations_dir)
    method_detections = []
    run_summaries = {}
    for name, run_dir, min_hits in METHODS:
        method_detections.append((name, load_detections(run_dir, min_hits)))
        run_summaries[name] = load_run_summary(run_dir)

    summary = [
        make_panel(scene, annotations, method_detections, run_summaries, args)
        for scene in SCENES
    ]
    (args.output_dir / "qualitative_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    write_markdown(summary, args.output_dir)


if __name__ == "__main__":
    main()
