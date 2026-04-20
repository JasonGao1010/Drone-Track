#!/usr/bin/env python3
"""RGB motion-saliency baseline for tiny drone detection and tracking."""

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


def list_rgb_videos(videos_root: Path, groups: list[str] | None) -> list[tuple[str, Path]]:
    wanted = set(groups) if groups else None
    videos = []
    for path in sorted(videos_root.glob("*/*_01_*.mp4")):
        group = path.parent.name
        if wanted and group not in wanted:
            continue
        videos.append((group, path))
    return videos


def ensure_width(frame: np.ndarray, max_width: int) -> tuple[np.ndarray, float]:
    height, width = frame.shape[:2]
    if max_width <= 0 or width <= max_width:
        return frame, 1.0
    scale = max_width / float(width)
    resized = cv2.resize(frame, (max_width, int(round(height * scale))), interpolation=cv2.INTER_AREA)
    return resized, scale


def connected_components_from_mask(
    mask: np.ndarray,
    min_area: int,
    max_area: int,
    max_box: int,
) -> list[dict]:
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.dilate(mask, kernel, iterations=1)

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


def find_frame_diff_candidates(
    prev_gray: np.ndarray,
    gray: np.ndarray,
    threshold: int,
    min_area: int,
    max_area: int,
    max_box: int,
) -> list[dict]:
    diff = cv2.absdiff(gray, prev_gray)
    _, mask = cv2.threshold(diff, threshold, 255, cv2.THRESH_BINARY)
    return connected_components_from_mask(mask, min_area, max_area, max_box)


def find_mog2_candidates(
    bg_subtractor: cv2.BackgroundSubtractorMOG2,
    gray: np.ndarray,
    min_area: int,
    max_area: int,
    max_box: int,
    learning_rate: float,
) -> list[dict]:
    fg_mask = bg_subtractor.apply(gray, learningRate=learning_rate)
    _, mask = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)
    return connected_components_from_mask(mask, min_area, max_area, max_box)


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
        cv2.rectangle(canvas, (x, y), (x + w, y + h), (0, 255, 255), 2)
        cv2.putText(
            canvas,
            f"T{track_id}",
            (x, max(12, y - 4)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 255, 255),
            1,
            cv2.LINE_AA,
        )
    return canvas


def process_video(group: str, video_path: Path, output_dir: Path, args: argparse.Namespace) -> dict:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    frame_step = max(1, int(args.frame_step))
    max_frames = args.max_frames if args.max_frames > 0 else total_frames

    video_out = output_dir / f"group_{group}"
    preview_dir = video_out / "preview_frames"
    preview_dir.mkdir(parents=True, exist_ok=True)

    detections_csv = video_out / "detections.csv"
    tracks_json = video_out / "tracks.json"
    summary_json = video_out / "summary.json"

    rows = []
    tracks: list[Track] = []
    next_id = 1
    prev_gray = None
    bg_subtractor = None
    if args.motion_mode == "mog2":
        bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=args.mog2_history,
            varThreshold=args.mog2_var_threshold,
            detectShadows=False,
        )
    processed = 0
    frame_idx = 0
    preview_every = max(1, int(args.preview_every))

    with detections_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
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
            ],
        )
        writer.writeheader()

        while processed < max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            work_frame, scale = ensure_width(frame, args.max_width)
            gray = cv2.cvtColor(work_frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (5, 5), 0)

            should_process = frame_idx % frame_step == 0
            if not should_process:
                if bg_subtractor is not None:
                    bg_subtractor.apply(gray, learningRate=args.mog2_learning_rate)
                frame_idx += 1
                continue

            detections = []
            if args.motion_mode == "frame-diff" and prev_gray is not None:
                detections = find_frame_diff_candidates(
                    prev_gray,
                    gray,
                    threshold=args.threshold,
                    min_area=args.min_area,
                    max_area=args.max_area,
                    max_box=args.max_box,
                )
            elif args.motion_mode == "mog2" and bg_subtractor is not None:
                if frame_idx >= args.mog2_warmup_frames:
                    detections = find_mog2_candidates(
                        bg_subtractor,
                        gray,
                        min_area=args.min_area,
                        max_area=args.max_area,
                        max_box=args.max_box,
                        learning_rate=args.mog2_learning_rate,
                    )
                else:
                    bg_subtractor.apply(gray, learningRate=args.mog2_learning_rate)

            if detections:
                for det in detections:
                    det["frame"] = frame_idx
                    det["time_sec"] = round(frame_idx / fps, 3)
                tracks, next_id = assign_tracks(
                    tracks,
                    detections,
                    frame_idx,
                    next_id,
                    max_distance=args.max_distance,
                    max_gap=args.max_gap * frame_step,
                )

            timestamp = frame_idx / fps
            scale_back = 1.0 / scale
            for det in detections:
                row = {
                    "group": group,
                    "video": str(video_path),
                    "frame": frame_idx,
                    "time_sec": round(timestamp, 3),
                    "track_id": det.get("track_id", -1),
                    "x": int(round(det["x"] * scale_back)),
                    "y": int(round(det["y"] * scale_back)),
                    "w": int(round(det["w"] * scale_back)),
                    "h": int(round(det["h"] * scale_back)),
                    "area": int(round(det["area"] * scale_back * scale_back)),
                    "cx": round(det["cx"] * scale_back, 3),
                    "cy": round(det["cy"] * scale_back, 3),
                    "score": round(det["score"], 3),
                }
                writer.writerow(row)
                rows.append(row)

            if processed % preview_every == 0:
                annotated = draw_detections(frame, detections, scale_back)
                cv2.imwrite(str(preview_dir / f"frame_{frame_idx:06d}.jpg"), annotated)

            prev_gray = gray
            processed += 1
            frame_idx += 1

    cap.release()

    track_payload = [
        {
            "track_id": track.track_id,
            "hits": track.hits,
            "first_frame": track.boxes[0]["frame"] if track.boxes else None,
            "last_frame": track.last_frame,
            "last_center": list(track.last_center),
            "boxes": track.boxes,
        }
        for track in tracks
    ]

    persistent_track_count = sum(1 for track in tracks if track.hits >= args.min_track_hits)
    summary = {
        "group": group,
        "video": str(video_path),
        "fps": fps,
        "total_frames": total_frames,
        "processed_frames": processed,
        "frame_step": frame_step,
        "detections": len(rows),
        "tracks": len(tracks),
        "persistent_tracks": persistent_track_count,
        "min_track_hits": args.min_track_hits,
        "motion_mode": args.motion_mode,
        "mog2": {
            "history": args.mog2_history,
            "var_threshold": args.mog2_var_threshold,
            "learning_rate": args.mog2_learning_rate,
            "warmup_frames": args.mog2_warmup_frames,
        }
        if args.motion_mode == "mog2"
        else None,
        "outputs": {
            "detections_csv": str(detections_csv),
            "tracks_json": str(tracks_json),
            "summary_json": str(summary_json),
            "preview_dir": str(preview_dir),
        },
    }

    with tracks_json.open("w", encoding="utf-8") as f:
        json.dump(track_payload, f, indent=2)
    with summary_json.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--videos-root", type=Path, default=Path("raw/videos"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--groups", nargs="*", default=None)
    parser.add_argument("--frame-step", type=int, default=5)
    parser.add_argument("--max-frames", type=int, default=500)
    parser.add_argument("--max-width", type=int, default=960)
    parser.add_argument("--threshold", type=int, default=18)
    parser.add_argument("--min-area", type=int, default=3)
    parser.add_argument("--max-area", type=int, default=300)
    parser.add_argument("--max-box", type=int, default=48)
    parser.add_argument("--max-distance", type=float, default=40.0)
    parser.add_argument("--max-gap", type=int, default=3)
    parser.add_argument("--min-track-hits", type=int, default=3)
    parser.add_argument("--motion-mode", choices=["frame-diff", "mog2"], default="frame-diff")
    parser.add_argument("--mog2-history", type=int, default=300)
    parser.add_argument("--mog2-var-threshold", type=float, default=16.0)
    parser.add_argument("--mog2-learning-rate", type=float, default=-1.0)
    parser.add_argument("--mog2-warmup-frames", type=int, default=25)
    parser.add_argument("--preview-every", type=int, default=25)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    summaries = []
    for group, video_path in list_rgb_videos(args.videos_root, args.groups):
        summaries.append(process_video(group, video_path, args.output_dir, args))

    with (args.output_dir / "run_summary.json").open("w", encoding="utf-8") as f:
        json.dump(summaries, f, indent=2)

    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
