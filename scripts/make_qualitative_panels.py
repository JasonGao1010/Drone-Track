#!/usr/bin/env python3
"""Create qualitative comparison panels from detector outputs."""

from __future__ import annotations

import argparse
import csv
import json
import math
import xml.etree.ElementTree as ET
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


METHODS = [
    {
        "label_en": "B1 RGB motion",
        "label_zh": "B1 RGB 运动",
        "path": Path("experiments/exp-20260419-continued-rgb-b1-sweep/runs/002_thr10_mina2_maxa300_box48_dist40_gap3_hits3"),
        "min_hits": 3,
    },
    {
        "label_en": "YOLOv1 tiled",
        "label_zh": "YOLOv1 切片",
        "path": Path("experiments/exp-20260419-yolo-infer-v1-fixed"),
        "min_hits": 3,
    },
    {
        "label_en": "Clean R010",
        "label_zh": "研究主线 R010",
        "path": Path("experiments/exp-20260419-r010-hard3-c035_score"),
        "min_hits": 4,
    },
    {
        "label_en": "R020-R017 demo",
        "label_zh": "R020-R017 演示",
        "path": Path("experiments/exp-20260419-r020-r017-boxcalib-balanced"),
        "min_hits": 4,
    },
]

SCENES = [
    {
        "slug": "g01_clear_stable",
        "group": "01",
        "frame": 50,
        "title_en": "Group 01 clear segment",
        "title_zh": "组 01 清晰片段",
        "caption_en": "Clear high-resolution case: tiled detector routes are stable; B1 still produces clutter boxes.",
        "caption_zh": "清晰高分辨率场景：切片检测路线较稳定，而 B1 仍会产生杂波框。",
    },
    {
        "slug": "g17_no_target_fp",
        "group": "17",
        "frame": 600,
        "title_en": "Group 17 no-target interval",
        "title_zh": "组 17 无目标区间",
        "caption_en": "No-target interval: the classical motion baseline fires on background motion, while detector routes stay quiet.",
        "caption_zh": "无目标区间：传统运动基线会对背景运动触发误检，而检测器路线保持安静。",
    },
    {
        "slug": "g17_hard3_recovery",
        "group": "17",
        "frame": 3890,
        "title_en": "Group 17 hard_3 tiny target",
        "title_zh": "组 17 hard_3 极小目标",
        "caption_en": "Hardest low-resolution slice: R020-R017 recovers the tiny target missed by the clean temporal-split routes.",
        "caption_zh": "最困难的低分辨率片段：R020-R017 恢复了时间切分研究路线漏掉的极小目标。",
    },
    {
        "slug": "g21_difficult_background",
        "group": "21",
        "frame": 1280,
        "title_en": "Group 21 difficult background",
        "title_zh": "组 21 困难背景",
        "caption_en": "Complex background interval: the adaptive/deployment route keeps the target localized where earlier baselines miss.",
        "caption_zh": "复杂背景区间：自适应/部署路线在早期基线失效时仍能保持目标定位。",
    },
    {
        "slug": "g01_remaining_failure",
        "group": "01",
        "frame": 3700,
        "title_en": "Remaining miss case",
        "title_zh": "残余失败案例",
        "caption_en": "Honest failure: a late high-resolution frame where all compared routes miss the annotated target.",
        "caption_zh": "保留的真实失败：在一个后段高分辨率帧上，所有比较路线都漏掉了标注目标。",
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
    parser.add_argument("--language", choices=["en", "zh"], default="en")
    return parser.parse_args()


@lru_cache(maxsize=None)
def font_path() -> str:
    return "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


@lru_cache(maxsize=None)
def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(font_path(), size=size)


def localize_text(item: dict, key: str, language: str) -> str:
    return item[f"{key}_{language}"]


def bgr_to_rgb(color: tuple[int, int, int]) -> tuple[int, int, int]:
    return color[2], color[1], color[0]


def draw_text_pil(
    image: np.ndarray,
    text: str,
    xy: tuple[int, int],
    color: tuple[int, int, int],
    size: int,
    stroke_width: int = 0,
) -> np.ndarray:
    pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_image)
    draw.text(
        xy,
        text,
        font=load_font(size),
        fill=bgr_to_rgb(color),
        stroke_width=stroke_width,
        stroke_fill=(0, 0, 0),
    )
    return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)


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


def draw_box(
    image: np.ndarray,
    box: dict,
    offset: tuple[int, int],
    color: tuple[int, int, int],
    label: str,
    language: str,
) -> np.ndarray:
    ox, oy = offset
    x1 = int(round(box["x"] - ox))
    y1 = int(round(box["y"] - oy))
    x2 = int(round(box["x"] + box["w"] - ox))
    y2 = int(round(box["y"] + box["h"] - oy))
    cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
    if language == "zh":
        image = draw_text_pil(image, label, (max(2, x1), max(2, y1 - 20)), color, 17)
    else:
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
    return image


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
        tile = draw_box(tile, gt, (x1, y1), GT_COLOR, "真值" if args.language == "zh" else "GT", args.language)
    for pred in pred_boxes:
        pred_label = f"轨{pred['track_id']}" if args.language == "zh" else f"T{pred['track_id']}"
        tile = draw_box(tile, pred, (x1, y1), PRED_COLOR, pred_label, args.language)
    if gt_boxes and not pred_boxes:
        if args.language == "zh":
            tile = draw_text_pil(tile, "漏检", (10, 10), MISS_COLOR, 26, stroke_width=1)
        else:
            cv2.putText(tile, "MISS", (10, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, MISS_COLOR, 2, cv2.LINE_AA)
    if not gt_boxes and pred_boxes:
        if args.language == "zh":
            tile = draw_text_pil(tile, "误检", (10, 10), MISS_COLOR, 26, stroke_width=1)
        else:
            cv2.putText(tile, "FP", (10, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, MISS_COLOR, 2, cv2.LINE_AA)
    tile = cv2.resize(tile, (args.cell_width, args.cell_height), interpolation=cv2.INTER_CUBIC)
    header = np.full((42, args.cell_width, 3), BG_COLOR, dtype=np.uint8)
    if args.language == "zh":
        header = draw_text_pil(header, method_name, (12, 7), TEXT_COLOR, 23, stroke_width=1)
    else:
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
    if args.language == "zh":
        title = draw_text_pil(title, localize_text(scene, "title", args.language), (16, 8), TEXT_COLOR, 28, stroke_width=1)
        subtitle = f"组 {group}，帧 {frame_index}，t={frame_index / float(run_summaries['B1 RGB motion'][group]['fps']):.1f}s；绿色=真值，黄色=预测"
        title = draw_text_pil(title, subtitle, (16, 38), TEXT_COLOR, 20)
    else:
        subtitle = (
            f"group {group}, frame {frame_index}, "
            f"t={frame_index / float(run_summaries['B1 RGB motion'][group]['fps']):.1f}s | "
            "green=GT, yellow=prediction"
        )
        cv2.putText(title, scene["title_en"], (16, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.75, TEXT_COLOR, 2, cv2.LINE_AA)
        cv2.putText(title, subtitle, (16, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.55, TEXT_COLOR, 1, cv2.LINE_AA)
    panel = np.vstack([title, panel])

    output_path = args.output_dir / f"{scene['slug']}.png"
    cv2.imwrite(str(output_path), panel)
    return {
        "slug": scene["slug"],
        "group": group,
        "frame": frame_index,
        "time_sec": frame_index / float(run_summaries["B1 RGB motion"][group]["fps"]),
        "title": localize_text(scene, "title", args.language),
        "caption": localize_text(scene, "caption", args.language),
        "output": str(output_path),
        "gt_boxes": len(gt_boxes),
        "crop": list(crop),
        "detections": {
            method_name: len(detections.get(group, {}).get(frame_index, []))
            for method_name, detections in method_detections
        },
    }


def write_markdown(summary: list[dict], output_dir: Path, language: str) -> None:
    if language == "zh":
        lines = [
            "# 定性对比面板",
            "",
            "用于论文排版的中文版定性对比拼图。",
            "",
            "图例：绿色框表示 CVAT 真值标注；黄色框表示持续轨迹方法预测。",
            "",
        ]
    else:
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
        if language == "zh":
            lines.extend(
                [
                    f"## {item['title']}",
                    "",
                    f"- 组别/帧号/时间：`{item['group']}` / `{item['frame']}` / `{item['time_sec']:.1f}s`",
                    f"- 图注：{item['caption']}",
                    f"- 检测数：{item['detections']}",
                    "",
                    f"![{item['slug']}]({rel})",
                    "",
                ]
            )
        else:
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
    for method in METHODS:
        name = method[f"label_{args.language}"]
        reference_name = method["label_en"]
        run_dir = method["path"]
        min_hits = method["min_hits"]
        method_detections.append((name, load_detections(run_dir, min_hits)))
        run_summaries[reference_name] = load_run_summary(run_dir)

    summary = [
        make_panel(scene, annotations, method_detections, run_summaries, args)
        for scene in SCENES
    ]
    (args.output_dir / "qualitative_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    write_markdown(summary, args.output_dir, args.language)


if __name__ == "__main__":
    main()
