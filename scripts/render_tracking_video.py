#!/usr/bin/env python3
"""Render RGB videos with detection boxes, track IDs, scores, and trajectory trails."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict, deque
from pathlib import Path

import cv2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--videos-root", type=Path, default=Path("raw/videos"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--groups", nargs="*", default=["01", "17", "21"])
    parser.add_argument("--max-side", type=int, default=1280)
    parser.add_argument("--codec", default="mp4v")
    parser.add_argument("--fps", type=float, default=0.0, help="Override output FPS; 0 keeps source FPS.")
    parser.add_argument("--trail", type=int, default=60, help="Number of recent centers to draw per track.")
    parser.add_argument(
        "--line-thickness",
        type=int,
        default=0,
        help="Overlay box thickness in pixels; 0 uses the auto-scaled default.",
    )
    parser.add_argument(
        "--center-radius",
        type=int,
        default=0,
        help="Center-point radius in pixels; 0 uses the auto-scaled default.",
    )
    parser.add_argument(
        "--trail-thickness",
        type=int,
        default=0,
        help="Trajectory-line thickness in pixels; 0 uses the auto-scaled default.",
    )
    parser.add_argument(
        "--font-scale-mul",
        type=float,
        default=1.0,
        help="Multiplier applied to the auto-scaled text size.",
    )
    parser.add_argument("--max-frames", type=int, default=0, help="Debug limit; 0 renders the full clip.")
    parser.add_argument(
        "--output-prefix",
        default="tracking_overlay",
        help="Filename prefix for rendered MP4 files.",
    )
    parser.add_argument(
        "--title",
        default="R023b final system: detector + tracker + single-target motion bridge",
    )
    parser.add_argument(
        "--mark-bridge",
        action="store_true",
        help="Mark boxes on non-sampled frames as bridge/interpolated when frame_step metadata is available.",
    )
    return parser.parse_args()


def find_rgb_video(videos_root: Path, group: str) -> Path:
    matches = sorted((videos_root / group).glob("*_01_*.mp4"))
    if not matches:
        raise FileNotFoundError(f"No RGB video for group {group} under {videos_root / group}")
    return matches[0]


def load_run_summary(run_dir: Path) -> dict[str, dict]:
    path = run_dir / "run_summary.json"
    if not path.exists():
        return {}
    return {str(item["group"]): item for item in json.loads(path.read_text(encoding="utf-8"))}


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


def load_detections(group_dir: Path) -> dict[int, list[dict]]:
    detections: dict[int, list[dict]] = defaultdict(list)
    with (group_dir / "detections.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            frame = safe_int(row["frame"])
            det = {
                "frame": frame,
                "track_id": safe_int(row["track_id"]),
                "x": safe_float(row["x"]),
                "y": safe_float(row["y"]),
                "w": safe_float(row["w"]),
                "h": safe_float(row["h"]),
                "cx": safe_float(row.get("cx"), safe_float(row["x"]) + safe_float(row["w"]) / 2.0),
                "cy": safe_float(row.get("cy"), safe_float(row["y"]) + safe_float(row["h"]) / 2.0),
                "score": safe_float(row.get("score")),
                "source": str(row.get("source", "")).strip().lower(),
            }
            detections[frame].append(det)
    return detections


def color_for_track(track_id: int) -> tuple[int, int, int]:
    palette = [
        (0, 255, 255),
        (0, 180, 255),
        (80, 220, 80),
        (255, 160, 60),
        (255, 80, 180),
        (180, 120, 255),
    ]
    return palette[(track_id - 1) % len(palette)]


def scaled_point(x: float, y: float, scale: float) -> tuple[int, int]:
    return int(round(x * scale)), int(round(y * scale))


def draw_label(
    frame,
    text: str,
    origin: tuple[int, int],
    color: tuple[int, int, int],
    font_scale: float,
    thickness: int,
) -> None:
    x, y = origin
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    y0 = max(0, y - th - baseline - 4)
    x1 = min(frame.shape[1] - 1, x + tw + 8)
    y1 = min(frame.shape[0] - 1, y0 + th + baseline + 6)
    cv2.rectangle(frame, (x, y0), (x1, y1), (0, 0, 0), -1)
    cv2.putText(frame, text, (x + 4, y1 - baseline - 3), font, font_scale, color, thickness, cv2.LINE_AA)


def draw_overlay(
    frame,
    group: str,
    frame_idx: int,
    fps: float,
    detections: list[dict],
    trails: dict[int, deque],
    scale: float,
    title: str,
    summary: dict,
    mark_bridge: bool,
    line_thickness_override: int,
    center_radius_override: int,
    trail_thickness_override: int,
    font_scale_mul: float,
) -> None:
    height, width = frame.shape[:2]
    auto_line_thickness = max(2, int(round(min(width, height) / 480)))
    line_thickness = line_thickness_override if line_thickness_override > 0 else auto_line_thickness
    center_radius = center_radius_override if center_radius_override > 0 else max(3, line_thickness + 1)
    trail_thickness = trail_thickness_override if trail_thickness_override > 0 else max(1, line_thickness - 1)
    font_scale = max(0.45, min(width, height) / 1100) * max(font_scale_mul, 1e-3)
    text_thickness = max(1, int(round(line_thickness / 2)))
    header = f"group {group} | frame {frame_idx} | time {frame_idx / max(fps, 1e-6):.2f}s"
    cv2.rectangle(frame, (0, 0), (width, 54), (0, 0, 0), -1)
    cv2.putText(frame, title, (12, 21), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), text_thickness, cv2.LINE_AA)
    cv2.putText(frame, header, (12, 47), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (180, 220, 255), text_thickness, cv2.LINE_AA)

    frame_step = safe_int(summary.get("frame_step"), 1)
    clip_start = safe_int(summary.get("clip_start_frame"), 0)
    for det in detections:
        track_id = int(det["track_id"])
        color = color_for_track(track_id)
        x1, y1 = scaled_point(det["x"], det["y"], scale)
        x2, y2 = scaled_point(det["x"] + det["w"], det["y"] + det["h"], scale)
        cx, cy = scaled_point(det["cx"], det["cy"], scale)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, line_thickness)
        cv2.circle(frame, (cx, cy), center_radius, color, -1)
        label = f"T{track_id} {det['score']:.2f}"
        if mark_bridge:
            source_value = det.get("source", "")
            if source_value == "bridge":
                label += " bridge"
            elif source_value == "interpolate":
                label += " interp"
            else:
                sampled = ((frame_idx - clip_start) % max(frame_step, 1)) == 0
                label += " det" if sampled else "bridge"
        draw_label(frame, label, (x1, max(0, y1 - 3)), color, font_scale, text_thickness)

        trail = trails[track_id]
        if len(trail) >= 2:
            points = list(trail)
            for p1, p2 in zip(points, points[1:]):
                cv2.line(frame, p1, p2, color, trail_thickness, cv2.LINE_AA)


def render_group(group: str, args: argparse.Namespace, summaries: dict[str, dict]) -> dict:
    group_dir = args.run_dir / f"group_{group}"
    if not group_dir.exists():
        raise FileNotFoundError(f"Missing group output: {group_dir}")
    detections_by_frame = load_detections(group_dir)
    video_path = find_rgb_video(args.videos_root, group)
    summary = summaries.get(group, {})

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    fps = args.fps if args.fps > 0 else src_fps
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    max_side = max(1, args.max_side)
    scale = min(1.0, max_side / max(src_w, src_h)) if max_side > 0 else 1.0
    out_w = max(2, int(round(src_w * scale)))
    out_h = max(2, int(round(src_h * scale)))
    if out_w % 2:
        out_w -= 1
    if out_h % 2:
        out_h -= 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_path = args.output_dir / f"group_{group}_{args.output_prefix}.mp4"
    writer = cv2.VideoWriter(str(output_path), cv2.VideoWriter_fourcc(*args.codec), fps, (out_w, out_h))
    if not writer.isOpened():
        raise RuntimeError(f"Could not open VideoWriter for {output_path}")

    trails: dict[int, deque] = defaultdict(lambda: deque(maxlen=max(1, args.trail)))
    frame_idx = 0
    rendered = 0
    detections_drawn = 0
    while frame_idx < total_frames:
        ok, frame = cap.read()
        if not ok:
            break
        if scale != 1.0:
            frame = cv2.resize(frame, (out_w, out_h), interpolation=cv2.INTER_AREA)

        dets = detections_by_frame.get(frame_idx, [])
        for det in dets:
            trails[int(det["track_id"])].append(scaled_point(det["cx"], det["cy"], scale))
        draw_overlay(
            frame,
            group=group,
            frame_idx=frame_idx,
            fps=src_fps,
            detections=dets,
            trails=trails,
            scale=scale,
            title=args.title,
            summary=summary,
            mark_bridge=args.mark_bridge,
            line_thickness_override=args.line_thickness,
            center_radius_override=args.center_radius,
            trail_thickness_override=args.trail_thickness,
            font_scale_mul=args.font_scale_mul,
        )
        writer.write(frame)
        rendered += 1
        detections_drawn += len(dets)
        frame_idx += 1
        if args.max_frames > 0 and rendered >= args.max_frames:
            break

    cap.release()
    writer.release()
    return {
        "group": group,
        "video": str(video_path),
        "output": str(output_path),
        "source_width": src_w,
        "source_height": src_h,
        "output_width": out_w,
        "output_height": out_h,
        "fps": fps,
        "rendered_frames": rendered,
        "detections_drawn": detections_drawn,
    }


def main() -> None:
    args = parse_args()
    summaries = load_run_summary(args.run_dir)
    results = [render_group(group, args, summaries) for group in args.groups]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "render_summary.json").write_text(
        json.dumps(
            {
                "run_dir": str(args.run_dir),
                "title": args.title,
                "mark_bridge": args.mark_bridge,
                "groups": results,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
