#!/usr/bin/env python3
"""RGB motion baseline with IR late validation for tiny drone detection and tracking."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
from dataclasses import dataclass, field
from pathlib import Path

os.environ.setdefault("OPENCV_FFMPEG_LOGLEVEL", "quiet")

import cv2
import numpy as np


@dataclass
class Track:
    track_id: int
    last_center: tuple[float, float]
    last_frame: int
    hits: int = 1
    boxes: list[dict] = field(default_factory=list)


def list_video_pairs(videos_root: Path, groups: list[str] | None) -> list[tuple[str, Path, Path]]:
    wanted = set(groups) if groups else None
    pairs = []
    for group_dir in sorted(p for p in videos_root.iterdir() if p.is_dir()):
        group = group_dir.name
        if wanted and group not in wanted:
            continue
        rgb_candidates = sorted(group_dir.glob("*_01_*.mp4"))
        ir_candidates = sorted(group_dir.glob("*_02_*.mp4"))
        if not rgb_candidates or not ir_candidates:
            continue
        pairs.append((group, rgb_candidates[0], ir_candidates[0]))
    return pairs


def ensure_width(frame: np.ndarray, max_width: int) -> tuple[np.ndarray, float]:
    height, width = frame.shape[:2]
    if max_width <= 0 or width <= max_width:
        return frame, 1.0
    scale = max_width / float(width)
    resized = cv2.resize(frame, (max_width, int(round(height * scale))), interpolation=cv2.INTER_AREA)
    return resized, scale


def build_motion_mask(prev_gray: np.ndarray, gray: np.ndarray, threshold: int) -> np.ndarray:
    diff = cv2.absdiff(gray, prev_gray)
    _, mask = cv2.threshold(diff, threshold, 255, cv2.THRESH_BINARY)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.dilate(mask, kernel, iterations=1)
    return mask


def find_motion_candidates(
    prev_gray: np.ndarray,
    gray: np.ndarray,
    threshold: int,
    min_area: int,
    max_area: int,
    max_box: int,
) -> list[dict]:
    mask = build_motion_mask(prev_gray, gray, threshold)
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
    candidates = []
    for label in range(1, num_labels):
        x, y, w, h, area = stats[label].tolist()
        if area < min_area or area > max_area:
            continue
        if w > max_box or h > max_box:
            continue
        cx, cy = centroids[label].tolist()
        candidates.append(
            {
                "x": int(x),
                "y": int(y),
                "w": int(w),
                "h": int(h),
                "area": int(area),
                "cx": float(cx),
                "cy": float(cy),
                "score": float(area),
            }
        )
    return candidates


def assign_tracks(
    tracks: list[Track],
    detections: list[dict],
    frame_idx: int,
    next_id: int,
    max_distance: float,
    max_gap: int,
) -> tuple[list[Track], int]:
    active_tracks = [t for t in tracks if frame_idx - t.last_frame <= max_gap]
    unmatched = set(range(len(detections)))

    for track in active_tracks:
        best_det = None
        best_dist = float("inf")
        for det_idx in list(unmatched):
            det = detections[det_idx]
            dist = math.hypot(det["cx"] - track.last_center[0], det["cy"] - track.last_center[1])
            if dist < best_dist:
                best_dist = dist
                best_det = det_idx
        if best_det is None or best_dist > max_distance:
            continue
        det = detections[best_det]
        det["track_id"] = track.track_id
        track.last_center = (det["cx"], det["cy"])
        track.last_frame = frame_idx
        track.hits += 1
        track.boxes.append(det.copy())
        unmatched.remove(best_det)

    for det_idx in sorted(unmatched):
        det = detections[det_idx]
        det["track_id"] = next_id
        new_track = Track(
            track_id=next_id,
            last_center=(det["cx"], det["cy"]),
            last_frame=frame_idx,
            boxes=[det.copy()],
        )
        tracks.append(new_track)
        next_id += 1

    return tracks, next_id


def draw_detections(frame: np.ndarray, detections: list[dict], scale_back: float) -> np.ndarray:
    canvas = frame.copy()
    for det in detections:
        x = int(round(det["x"] * scale_back))
        y = int(round(det["y"] * scale_back))
        w = int(round(det["w"] * scale_back))
        h = int(round(det["h"] * scale_back))
        track_id = det.get("track_id", -1)
        cv2.rectangle(canvas, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(
            canvas,
            f"T{track_id}",
            (x, max(12, y - 4)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 255, 0),
            1,
            cv2.LINE_AA,
        )
    return canvas


def map_rgb_box_to_ir(
    box: dict,
    rgb_size: tuple[int, int],
    ir_size: tuple[int, int],
    rgb_scale: float,
    margin: int,
) -> tuple[int, int, int, int]:
    rgb_w, rgb_h = rgb_size
    ir_w, ir_h = ir_size
    if rgb_scale <= 0:
        rgb_scale = 1.0
    x1 = (box["x"] / rgb_scale) * ir_w / float(rgb_w)
    y1 = (box["y"] / rgb_scale) * ir_h / float(rgb_h)
    x2 = ((box["x"] + box["w"]) / rgb_scale) * ir_w / float(rgb_w)
    y2 = ((box["y"] + box["h"]) / rgb_scale) * ir_h / float(rgb_h)
    x1 -= margin
    y1 -= margin
    x2 += margin
    y2 += margin
    x1 = max(0, int(math.floor(x1)))
    y1 = max(0, int(math.floor(y1)))
    x2 = min(ir_w, int(math.ceil(x2)))
    y2 = min(ir_h, int(math.ceil(y2)))
    return x1, y1, x2, y2


def motion_overlap(
    mask: np.ndarray | None,
    box: dict,
    rgb_size: tuple[int, int],
    ir_size: tuple[int, int],
    rgb_scale: float,
    margin: int,
) -> tuple[float, int]:
    if mask is None:
        return 0.0, 0
    x1, y1, x2, y2 = map_rgb_box_to_ir(box, rgb_size, ir_size, rgb_scale, margin)
    if x2 <= x1 or y2 <= y1:
        return 0.0, 0
    roi = mask[y1:y2, x1:x2]
    if roi.size == 0:
        return 0.0, 0
    motion_pixels = int(np.count_nonzero(roi))
    overlap = motion_pixels / float(roi.shape[0] * roi.shape[1])
    return overlap, motion_pixels


def validate_with_ir(
    box: dict,
    rgb_size: tuple[int, int],
    ir_size: tuple[int, int],
    rgb_scale: float,
    current_mask: np.ndarray | None,
    previous_mask: np.ndarray | None,
    margin: int,
    min_overlap: float,
    min_motion_pixels: int,
) -> tuple[bool, dict]:
    current_overlap, current_motion_pixels = motion_overlap(
        current_mask, box, rgb_size, ir_size, rgb_scale, margin
    )
    previous_overlap, previous_motion_pixels = motion_overlap(
        previous_mask, box, rgb_size, ir_size, rgb_scale, margin
    )
    best_overlap = max(current_overlap, previous_overlap)
    best_motion_pixels = max(current_motion_pixels, previous_motion_pixels)
    accepted = best_overlap >= min_overlap and best_motion_pixels >= min_motion_pixels
    return accepted, {
        "ir_overlap_current": round(current_overlap, 6),
        "ir_overlap_previous": round(previous_overlap, 6),
        "ir_overlap_best": round(best_overlap, 6),
        "ir_motion_pixels_best": best_motion_pixels,
        "ir_validated": int(accepted),
    }


def process_video(group: str, rgb_path: Path, ir_path: Path, output_dir: Path, args: argparse.Namespace) -> dict:
    rgb_cap = cv2.VideoCapture(str(rgb_path))
    ir_cap = cv2.VideoCapture(str(ir_path))
    if not rgb_cap.isOpened():
        raise RuntimeError(f"Could not open RGB video: {rgb_path}")
    if not ir_cap.isOpened():
        raise RuntimeError(f"Could not open IR video: {ir_path}")

    rgb_fps = rgb_cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(rgb_cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    rgb_width = int(rgb_cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    rgb_height = int(rgb_cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    ir_width = int(ir_cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    ir_height = int(ir_cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)

    frame_step = max(1, int(args.frame_step))
    max_frames = args.max_frames if args.max_frames > 0 else total_frames

    video_out = output_dir / f"group_{group}"
    preview_dir = video_out / "preview_frames"
    preview_dir.mkdir(parents=True, exist_ok=True)

    candidates_csv = video_out / "candidates.csv"
    detections_csv = video_out / "detections.csv"
    tracks_json = video_out / "tracks.json"
    summary_json = video_out / "summary.json"

    candidates_rows = []
    detection_rows = []
    tracks: list[Track] = []
    next_id = 1
    prev_rgb_gray = None
    prev_ir_gray = None
    prev_ir_mask = None
    processed = 0
    frame_idx = 0
    preview_every = max(1, int(args.preview_every))
    raw_candidates = 0
    accepted_candidates = 0

    while processed < max_frames:
        ok_rgb, rgb_frame = rgb_cap.read()
        ok_ir, ir_frame = ir_cap.read()
        if not ok_rgb or not ok_ir:
            break
        should_process = frame_idx % frame_step == 0
        if not should_process:
            frame_idx += 1
            continue

        rgb_work, rgb_scale = ensure_width(rgb_frame, args.max_width)
        rgb_gray = cv2.cvtColor(rgb_work, cv2.COLOR_BGR2GRAY)
        rgb_gray = cv2.GaussianBlur(rgb_gray, (5, 5), 0)

        ir_gray = cv2.cvtColor(ir_frame, cv2.COLOR_BGR2GRAY)
        ir_gray = cv2.GaussianBlur(ir_gray, (5, 5), 0)
        current_ir_mask = None
        if prev_ir_gray is not None:
            current_ir_mask = build_motion_mask(prev_ir_gray, ir_gray, args.ir_threshold)

        validated_detections = []
        if prev_rgb_gray is not None:
            detections = find_motion_candidates(
                prev_rgb_gray,
                rgb_gray,
                threshold=args.threshold,
                min_area=args.min_area,
                max_area=args.max_area,
                max_box=args.max_box,
            )
            for det in detections:
                raw_candidates += 1
                accepted, ir_info = validate_with_ir(
                    det,
                    rgb_size=(rgb_width, rgb_height),
                    ir_size=(ir_width, ir_height),
                    rgb_scale=rgb_scale,
                    current_mask=current_ir_mask,
                    previous_mask=prev_ir_mask,
                    margin=args.ir_margin,
                    min_overlap=args.ir_min_overlap,
                    min_motion_pixels=args.ir_min_motion_pixels,
                )
                timestamp = frame_idx / rgb_fps
                candidate_row = {
                    "group": group,
                    "video_rgb": str(rgb_path),
                    "video_ir": str(ir_path),
                    "frame": frame_idx,
                    "time_sec": round(timestamp, 3),
                    "x": int(round(det["x"] / rgb_scale)),
                    "y": int(round(det["y"] / rgb_scale)),
                    "w": int(round(det["w"] / rgb_scale)),
                    "h": int(round(det["h"] / rgb_scale)),
                    "area": int(round(det["area"] / (rgb_scale * rgb_scale))),
                    "cx": round(det["cx"] / rgb_scale, 3),
                    "cy": round(det["cy"] / rgb_scale, 3),
                    "score": round(det["score"], 3),
                    **ir_info,
                    "accepted": int(accepted),
                }
                candidates_rows.append(candidate_row)
                if accepted:
                    accepted_candidates += 1
                    det["frame"] = frame_idx
                    det["time_sec"] = round(timestamp, 3)
                    det.update(ir_info)
                    validated_detections.append(det)

        tracks, next_id = assign_tracks(
            tracks,
            validated_detections,
            frame_idx,
            next_id,
            max_distance=args.max_distance,
            max_gap=args.max_gap * frame_step,
        )

        scale_back = 1.0 / rgb_scale
        for det in validated_detections:
            row = {
                "group": group,
                "video": str(rgb_path),
                "frame": frame_idx,
                "time_sec": round(frame_idx / rgb_fps, 3),
                "track_id": det.get("track_id", -1),
                "x": int(round(det["x"] * scale_back)),
                "y": int(round(det["y"] * scale_back)),
                "w": int(round(det["w"] * scale_back)),
                "h": int(round(det["h"] * scale_back)),
                "area": int(round(det["area"] * scale_back * scale_back)),
                "cx": round(det["cx"] * scale_back, 3),
                "cy": round(det["cy"] * scale_back, 3),
                "score": round(det["score"], 3),
                "ir_overlap_current": round(det.get("ir_overlap_current", 0.0), 6),
                "ir_overlap_previous": round(det.get("ir_overlap_previous", 0.0), 6),
                "ir_overlap_best": round(det.get("ir_overlap_best", 0.0), 6),
                "ir_motion_pixels_best": int(det.get("ir_motion_pixels_best", 0)),
                "ir_validated": int(det.get("ir_validated", 1)),
            }
            detection_rows.append(row)

        if processed % preview_every == 0:
            annotated = draw_detections(rgb_frame, validated_detections, scale_back)
            cv2.imwrite(str(preview_dir / f"frame_{frame_idx:06d}.jpg"), annotated)

        prev_rgb_gray = rgb_gray
        prev_ir_mask = current_ir_mask
        prev_ir_gray = ir_gray
        processed += 1
        frame_idx += 1

    rgb_cap.release()
    ir_cap.release()

    candidate_fieldnames = [
        "group",
        "video_rgb",
        "video_ir",
        "frame",
        "time_sec",
        "x",
        "y",
        "w",
        "h",
        "area",
        "cx",
        "cy",
        "score",
        "ir_overlap_current",
        "ir_overlap_previous",
        "ir_overlap_best",
        "ir_motion_pixels_best",
        "ir_validated",
        "accepted",
    ]
    detection_fieldnames = [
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
        "ir_overlap_current",
        "ir_overlap_previous",
        "ir_overlap_best",
        "ir_motion_pixels_best",
        "ir_validated",
    ]

    with candidates_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=candidate_fieldnames)
        writer.writeheader()
        if candidates_rows:
            writer.writerows(candidates_rows)

    with detections_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=detection_fieldnames)
        writer.writeheader()
        if detection_rows:
            writer.writerows(detection_rows)

    with tracks_json.open("w", encoding="utf-8") as f:
        json.dump([track.__dict__ for track in tracks], f, indent=2, ensure_ascii=False)

    summary = {
        "group": group,
        "video_rgb": str(rgb_path),
        "video_ir": str(ir_path),
        "fps": rgb_fps,
        "frame_step": frame_step,
        "max_frames": max_frames,
        "total_frames": total_frames,
        "rgb_width": rgb_width,
        "rgb_height": rgb_height,
        "ir_width": ir_width,
        "ir_height": ir_height,
        "processed_frames": processed,
        "raw_candidates": raw_candidates,
        "accepted_candidates": accepted_candidates,
        "tracks": len(tracks),
        "persistent_tracks": sum(1 for track in tracks if track.hits >= args.min_track_hits),
        "ir_threshold": args.ir_threshold,
        "ir_min_overlap": args.ir_min_overlap,
        "ir_min_motion_pixels": args.ir_min_motion_pixels,
        "ir_margin": args.ir_margin,
        "rgb_threshold": args.threshold,
        "min_area": args.min_area,
        "max_area": args.max_area,
        "max_box": args.max_box,
        "max_distance": args.max_distance,
        "max_gap": args.max_gap,
        "min_track_hits": args.min_track_hits,
    }
    with summary_json.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--videos-root", type=Path, default=Path("raw/videos"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--groups", nargs="*", default=None)
    parser.add_argument("--frame-step", type=int, default=10)
    parser.add_argument("--max-frames", type=int, default=0)
    parser.add_argument("--max-width", type=int, default=960)
    parser.add_argument("--threshold", type=int, default=10)
    parser.add_argument("--min-area", type=int, default=3)
    parser.add_argument("--max-area", type=int, default=300)
    parser.add_argument("--max-box", type=int, default=48)
    parser.add_argument("--max-distance", type=float, default=40.0)
    parser.add_argument("--max-gap", type=int, default=3)
    parser.add_argument("--min-track-hits", type=int, default=3)
    parser.add_argument("--preview-every", type=int, default=10_000)
    parser.add_argument("--ir-threshold", type=int, default=10)
    parser.add_argument("--ir-min-overlap", type=float, default=0.02)
    parser.add_argument("--ir-min-motion-pixels", type=int, default=3)
    parser.add_argument("--ir-margin", type=int, default=6)
    args = parser.parse_args()

    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    run_summaries = []
    for group, rgb_path, ir_path in list_video_pairs(args.videos_root, args.groups):
        print(f"processing group {group}: {rgb_path.name} + {ir_path.name}", flush=True)
        run_summaries.append(process_video(group, rgb_path, ir_path, output_dir, args))

    with (output_dir / "run_summary.json").open("w", encoding="utf-8") as f:
        json.dump(run_summaries, f, indent=2, ensure_ascii=False)

    print(json.dumps(run_summaries, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
