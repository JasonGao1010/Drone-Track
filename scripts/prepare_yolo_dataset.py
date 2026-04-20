#!/usr/bin/env python3
"""Convert CVAT drone tracks into a tiled YOLO detection dataset."""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import cv2


VIDEO_PATTERNS = {
    "rgb": "*_01_*.mp4",
    "ir": "*_02_*.mp4",
}


@dataclass(frozen=True)
class Box:
    frame: int
    xtl: float
    ytl: float
    xbr: float
    ybr: float
    track_id: int

    @property
    def width(self) -> float:
        return max(0.0, self.xbr - self.xtl)

    @property
    def height(self) -> float:
        return max(0.0, self.ybr - self.ytl)

    @property
    def center(self) -> tuple[float, float]:
        return ((self.xtl + self.xbr) / 2.0, (self.ytl + self.ybr) / 2.0)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--videos-root", type=Path, default=Path("raw/videos"))
    parser.add_argument("--annotations-dir", type=Path, default=Path("annotations"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--groups", nargs="*", default=["01", "17", "21"])
    parser.add_argument("--modality", choices=sorted(VIDEO_PATTERNS), default="rgb")
    parser.add_argument("--frame-stride", type=int, default=10)
    parser.add_argument(
        "--frame-stride-overrides",
        default="",
        help="Optional comma-separated per-group stride overrides, e.g. '17:5,21:8'",
    )
    parser.add_argument("--tile-size", type=int, default=640)
    parser.add_argument("--tile-overlap", type=float, default=0.25)
    parser.add_argument(
        "--positive-tile-policy",
        choices=["best", "all_center"],
        default="best",
        help="How many overlapping positive tiles to keep for each GT box",
    )
    parser.add_argument(
        "--label-expand-ratio",
        type=float,
        default=0.0,
        help="Optional fractional expansion applied to training labels before clipping to tiles.",
    )
    parser.add_argument(
        "--label-min-width",
        type=float,
        default=0.0,
        help="Optional minimum training-label width in source pixels; 0 keeps original boxes.",
    )
    parser.add_argument(
        "--label-min-height",
        type=float,
        default=0.0,
        help="Optional minimum training-label height in source pixels; 0 keeps original boxes.",
    )
    parser.add_argument("--background-tiles-per-positive-frame", type=int, default=1)
    parser.add_argument("--background-tiles-per-empty-frame", type=int, default=2)
    parser.add_argument("--split-mode", choices=["temporal", "all_train"], default="temporal")
    parser.add_argument("--train-ratio", type=float, default=0.7)
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--jpeg-quality", type=int, default=95)
    return parser.parse_args()


def has_bad_frame_attr(box_el: ET.Element) -> bool:
    for attr in box_el.findall("attribute"):
        if attr.attrib.get("name") == "bad_frame" and (attr.text or "").strip().lower() == "true":
            return True
    return False


def parse_annotations(xml_path: Path) -> tuple[dict[int, list[Box]], set[int], dict]:
    root = ET.parse(xml_path).getroot()
    task = root.find("./meta/task")
    meta = {
        "width": int(task.findtext("./original_size/width", "0")) if task is not None else 0,
        "height": int(task.findtext("./original_size/height", "0")) if task is not None else 0,
        "size": int(task.findtext("size", "0")) if task is not None else 0,
        "source": task.findtext("source", "") if task is not None else "",
    }
    by_frame: dict[int, list[Box]] = defaultdict(list)
    ignored_frames: set[int] = set()
    for track in root.findall("track"):
        if track.attrib.get("label") != "drone":
            continue
        track_id = int(track.attrib.get("id", "-1"))
        for box_el in track.findall("box"):
            frame = int(box_el.attrib["frame"])
            if has_bad_frame_attr(box_el):
                ignored_frames.add(frame)
                continue
            if box_el.attrib.get("outside") == "1":
                continue
            by_frame[frame].append(
                Box(
                    frame=frame,
                    xtl=float(box_el.attrib["xtl"]),
                    ytl=float(box_el.attrib["ytl"]),
                    xbr=float(box_el.attrib["xbr"]),
                    ybr=float(box_el.attrib["ybr"]),
                    track_id=track_id,
                )
            )
    return dict(by_frame), ignored_frames, meta


def find_video(videos_root: Path, group: str, modality: str) -> Path:
    matches = sorted((videos_root / group).glob(VIDEO_PATTERNS[modality]))
    if not matches:
        raise FileNotFoundError(f"No {modality} video found for group {group} under {videos_root / group}")
    return matches[0]


def parse_stride_overrides(spec: str) -> dict[str, int]:
    overrides: dict[str, int] = {}
    spec = spec.strip()
    if not spec:
        return overrides
    for item in spec.split(","):
        item = item.strip()
        if not item:
            continue
        if ":" not in item:
            raise ValueError(f"Invalid frame-stride override '{item}', expected GROUP:STRIDE")
        group, stride_text = item.split(":", 1)
        stride = int(stride_text)
        if stride <= 0:
            raise ValueError(f"Stride override for group {group} must be > 0")
        overrides[group.strip()] = stride
    return overrides


def build_positions(length: int, tile_size: int, stride: int) -> list[int]:
    if length <= tile_size:
        return [0]
    positions = list(range(0, max(1, length - tile_size + 1), stride))
    last = length - tile_size
    if positions[-1] != last:
        positions.append(last)
    return positions


def build_tile_grid(width: int, height: int, tile_size: int, overlap: float) -> list[tuple[int, int, int, int]]:
    stride = max(1, int(round(tile_size * (1.0 - overlap))))
    xs = build_positions(width, tile_size, stride)
    ys = build_positions(height, tile_size, stride)
    return [(x, y, min(tile_size, width), min(tile_size, height)) for y in ys for x in xs]


def expand_label_box(
    box: Box,
    image_width: int,
    image_height: int,
    min_width: float,
    min_height: float,
    expand_ratio: float,
) -> Box:
    """Make tiny-target training labels easier for YOLO without moving the center."""
    if min_width <= 0 and min_height <= 0 and expand_ratio <= 0:
        return box
    cx, cy = box.center
    target_w = max(box.width * (1.0 + max(0.0, expand_ratio)), min_width, box.width)
    target_h = max(box.height * (1.0 + max(0.0, expand_ratio)), min_height, box.height)
    xtl = max(0.0, cx - target_w / 2.0)
    ytl = max(0.0, cy - target_h / 2.0)
    xbr = min(float(image_width), cx + target_w / 2.0)
    ybr = min(float(image_height), cy + target_h / 2.0)
    return Box(frame=box.frame, xtl=xtl, ytl=ytl, xbr=xbr, ybr=ybr, track_id=box.track_id)


def clip_box_to_tile(box: Box, tile: tuple[int, int, int, int]) -> tuple[float, float, float, float] | None:
    x0, y0, w, h = tile
    x1 = x0 + w
    y1 = y0 + h
    ix0 = max(box.xtl, x0)
    iy0 = max(box.ytl, y0)
    ix1 = min(box.xbr, x1)
    iy1 = min(box.ybr, y1)
    if ix1 <= ix0 or iy1 <= iy0:
        return None
    return ix0 - x0, iy0 - y0, ix1 - x0, iy1 - y0


def choose_positive_tiles(
    boxes: list[Box],
    grid: list[tuple[int, int, int, int]],
    policy: str,
    image_width: int,
    image_height: int,
    label_min_width: float,
    label_min_height: float,
    label_expand_ratio: float,
) -> tuple[set[int], dict[int, list[tuple[float, float, float, float]]]]:
    chosen: set[int] = set()
    labels: dict[int, list[tuple[float, float, float, float]]] = defaultdict(list)
    for raw_box in boxes:
        box = expand_label_box(
            raw_box,
            image_width=image_width,
            image_height=image_height,
            min_width=label_min_width,
            min_height=label_min_height,
            expand_ratio=label_expand_ratio,
        )
        cx, cy = box.center
        best_idx = None
        best_area = -1.0
        center_tiles: list[tuple[int, tuple[float, float, float, float]]] = []
        for idx, tile in enumerate(grid):
            x0, y0, w, h = tile
            if not (x0 <= cx < x0 + w and y0 <= cy < y0 + h):
                continue
            clipped = clip_box_to_tile(box, tile)
            if clipped is None:
                continue
            area = max(0.0, clipped[2] - clipped[0]) * max(0.0, clipped[3] - clipped[1])
            center_tiles.append((idx, clipped))
            if area > best_area:
                best_area = area
                best_idx = idx
        if not center_tiles:
            continue
        if policy == "all_center":
            selected = center_tiles
        elif policy == "best":
            selected = [(best_idx, clipped) for idx, clipped in center_tiles if idx == best_idx]
        else:
            raise ValueError(f"Unknown positive tile policy: {policy}")
        for idx, clipped in selected:
            chosen.add(idx)
            labels[idx].append(clipped)
    return chosen, labels


def choose_background_tiles(
    grid: list[tuple[int, int, int, int]],
    positive_tiles: set[int],
    boxes: list[Box],
    count: int,
    rng: random.Random,
) -> list[int]:
    if count <= 0:
        return []
    candidates = []
    for idx, tile in enumerate(grid):
        if idx in positive_tiles:
            continue
        if any(clip_box_to_tile(box, tile) is not None for box in boxes):
            continue
        candidates.append(idx)
    rng.shuffle(candidates)
    return candidates[:count]


def yolo_line(box: tuple[float, float, float, float], tile_w: int, tile_h: int) -> str:
    x0, y0, x1, y1 = box
    cx = ((x0 + x1) / 2.0) / tile_w
    cy = ((y0 + y1) / 2.0) / tile_h
    w = (x1 - x0) / tile_w
    h = (y1 - y0) / tile_h
    return f"0 {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}"


def split_name(frame_idx: int, selected_frames: list[int], args: argparse.Namespace) -> str:
    if args.split_mode == "all_train":
        return "train"
    n = len(selected_frames)
    pos = selected_frames.index(frame_idx)
    train_cut = int(math.floor(n * args.train_ratio))
    val_cut = int(math.floor(n * (args.train_ratio + args.val_ratio)))
    if pos < train_cut:
        return "train"
    if pos < val_cut:
        return "val"
    return "test"


def ensure_dirs(root: Path) -> None:
    for split in ["train", "val", "test"]:
        (root / "images" / split).mkdir(parents=True, exist_ok=True)
        (root / "labels" / split).mkdir(parents=True, exist_ok=True)


def write_dataset_yaml(output_dir: Path, split_mode: str) -> None:
    val_split = "images/train" if split_mode == "all_train" else "images/val"
    test_split = "images/train" if split_mode == "all_train" else "images/test"
    yaml_path = output_dir / "dataset.yaml"
    yaml_path.write_text(
        "\n".join(
            [
                f"path: {output_dir.resolve()}",
                "train: images/train",
                f"val: {val_split}",
                f"test: {test_split}",
                "names:",
                "  0: drone",
                "",
            ]
        ),
        encoding="utf-8",
    )


def process_group(
    group: str,
    video_path: Path,
    boxes_by_frame: dict[int, list[Box]],
    ignored_frames: set[int],
    output_dir: Path,
    args: argparse.Namespace,
    rng: random.Random,
) -> list[dict]:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video {video_path}")
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    grid = build_tile_grid(width, height, args.tile_size, args.tile_overlap)

    group_frame_stride = args.frame_stride_overrides_map.get(group, args.frame_stride)
    selected_frames = [
        frame
        for frame in range(0, total_frames, max(1, group_frame_stride))
        if frame not in ignored_frames
    ]
    split_lookup = {frame: split_name(frame, selected_frames, args) for frame in selected_frames}

    rows: list[dict] = []
    frame_idx = 0
    jpeg_params = [int(cv2.IMWRITE_JPEG_QUALITY), int(args.jpeg_quality)]
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if frame_idx not in split_lookup:
            frame_idx += 1
            continue

        split = split_lookup[frame_idx]
        boxes = boxes_by_frame.get(frame_idx, [])
        positive_tiles, positive_labels = choose_positive_tiles(
            boxes,
            grid,
            args.positive_tile_policy,
            image_width=width,
            image_height=height,
            label_min_width=args.label_min_width,
            label_min_height=args.label_min_height,
            label_expand_ratio=args.label_expand_ratio,
        )
        bg_count = (
            args.background_tiles_per_positive_frame if positive_tiles else args.background_tiles_per_empty_frame
        )
        selected_tiles = sorted(positive_tiles)
        selected_tiles.extend(choose_background_tiles(grid, positive_tiles, boxes, bg_count, rng))

        for tile_idx in selected_tiles:
            x0, y0, tile_w, tile_h = grid[tile_idx]
            crop = frame[y0 : y0 + tile_h, x0 : x0 + tile_w]
            stem = f"{group}_f{frame_idx:06d}_t{tile_idx:03d}"
            image_rel = Path("images") / split / f"{stem}.jpg"
            label_rel = Path("labels") / split / f"{stem}.txt"
            image_path = output_dir / image_rel
            label_path = output_dir / label_rel
            cv2.imwrite(str(image_path), crop, jpeg_params)

            lines = []
            for clipped in positive_labels.get(tile_idx, []):
                if clipped is None:
                    continue
                lines.append(yolo_line(clipped, tile_w, tile_h))
            label_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

            rows.append(
                {
                    "group": group,
                    "frame": frame_idx,
                    "split": split,
                    "tile_index": tile_idx,
                    "x0": x0,
                    "y0": y0,
                    "tile_w": tile_w,
                    "tile_h": tile_h,
                    "boxes": len(lines),
                    "image": str(image_rel),
                    "label": str(label_rel),
                }
            )
        frame_idx += 1

    cap.release()
    return rows


def main() -> None:
    args = parse_args()
    if args.train_ratio + args.val_ratio > 1.0:
        raise ValueError("train_ratio + val_ratio must be <= 1.0")
    args.frame_stride_overrides_map = parse_stride_overrides(args.frame_stride_overrides)
    output_dir = args.output_dir
    ensure_dirs(output_dir)
    write_dataset_yaml(output_dir, args.split_mode)
    rng = random.Random(args.seed)

    all_rows: list[dict] = []
    summary = {
        "groups": args.groups,
        "modality": args.modality,
        "frame_stride": args.frame_stride,
        "frame_stride_overrides": args.frame_stride_overrides_map,
        "tile_size": args.tile_size,
        "tile_overlap": args.tile_overlap,
        "positive_tile_policy": args.positive_tile_policy,
        "split_mode": args.split_mode,
        "label_expand_ratio": args.label_expand_ratio,
        "label_min_width": args.label_min_width,
        "label_min_height": args.label_min_height,
    }

    for group in args.groups:
        boxes_by_frame, ignored_frames, meta = parse_annotations(args.annotations_dir / group / "annotations.xml")
        video_path = find_video(args.videos_root, group, args.modality)
        rows = process_group(group, video_path, boxes_by_frame, ignored_frames, output_dir, args, rng)
        all_rows.extend(rows)
        summary[group] = {
            "video": str(video_path),
            "frame_stride": args.frame_stride_overrides_map.get(group, args.frame_stride),
            "annotated_frames": len(boxes_by_frame),
            "ignored_frames": len(ignored_frames),
            "generated_tiles": len(rows),
            "positive_tiles": sum(1 for row in rows if int(row["boxes"]) > 0),
            "background_tiles": sum(1 for row in rows if int(row["boxes"]) == 0),
            "image_width": meta["width"],
            "image_height": meta["height"],
        }

    manifest_path = output_dir / "tile_manifest.csv"
    with manifest_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "group",
                "frame",
                "split",
                "tile_index",
                "x0",
                "y0",
                "tile_w",
                "tile_h",
                "boxes",
                "image",
                "label",
            ],
        )
        writer.writeheader()
        writer.writerows(all_rows)

    split_counts = defaultdict(int)
    split_positive = defaultdict(int)
    for row in all_rows:
        split_counts[row["split"]] += 1
        if int(row["boxes"]) > 0:
            split_positive[row["split"]] += 1
    summary["splits"] = {
        split: {"tiles": split_counts[split], "positive_tiles": split_positive[split]}
        for split in ["train", "val", "test"]
    }
    (output_dir / "dataset_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
