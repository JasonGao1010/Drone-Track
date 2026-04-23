#!/usr/bin/env python3
"""Run tiled YOLO inference on RGB videos and emit baseline-compatible outputs."""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import cv2


DETECTION_FIELDNAMES = [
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
    "source",
]


def summarize_track_sources(boxes: list[dict]) -> dict[str, int]:
    return dict(
        sorted(Counter(str(box.get("source", "detector")) for box in boxes).items())
    )


def summarize_detection_sources(rows: list[dict]) -> dict[str, int]:
    return dict(
        sorted(Counter(str(row.get("source", "detector")) for row in rows).items())
    )


@dataclass
class Track:
    track_id: int
    last_center: tuple[float, float]
    last_frame: int
    hits: int = 1
    prev_center: tuple[float, float] | None = None
    prev_frame: int | None = None
    score_ema: float = 0.0
    boxes: list[dict] = field(default_factory=list)


def parse_clip(value: str) -> tuple[str, tuple[int, int]]:
    parts = value.split(":")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError(
            "clip must use GROUP:START_FRAME:END_FRAME, e.g. 17:3892:4975"
        )
    group, start_raw, end_raw = parts
    try:
        start_frame = int(start_raw)
        end_frame = int(end_raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid frame index in clip {value!r}") from exc
    if start_frame < 0 or end_frame <= start_frame:
        raise argparse.ArgumentTypeError("clip requires 0 <= START_FRAME < END_FRAME")
    return group, (start_frame, end_frame)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--videos-root", type=Path, default=Path("raw/videos"))
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--adaptive-weights", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--groups", nargs="*", default=["01", "17", "21"])
    parser.add_argument("--frame-step", type=int, default=10)
    parser.add_argument("--max-frames", type=int, default=0)
    parser.add_argument(
        "--clip",
        action="append",
        type=parse_clip,
        default=[],
        help="Optional per-group frame clip as GROUP:START_FRAME:END_FRAME. Can be repeated.",
    )
    parser.add_argument("--tile-size", type=int, default=640)
    parser.add_argument("--tile-overlap", type=float, default=0.25)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--adaptive-width-threshold", type=int, default=0)
    parser.add_argument("--adaptive-tile-size", type=int, default=512)
    parser.add_argument("--adaptive-tile-overlap", type=float, default=0.5)
    parser.add_argument("--adaptive-imgsz", type=int, default=800)
    parser.add_argument(
        "--adaptive-extra-grid-shift",
        type=float,
        default=0.0,
        help="Optional second adaptive grid shifted by this fraction of the tile stride in both x/y, e.g. 0.5.",
    )
    parser.add_argument("--conf", type=float, default=0.10)
    parser.add_argument("--adaptive-conf", type=float, default=-1.0)
    parser.add_argument("--iou", type=float, default=0.45)
    parser.add_argument("--device", default="0")
    parser.add_argument("--max-det", type=int, default=100)
    parser.add_argument("--max-distance", type=float, default=50.0)
    parser.add_argument("--max-gap", type=int, default=3)
    parser.add_argument("--adaptive-max-distance", type=float, default=-1.0)
    parser.add_argument("--adaptive-max-gap", type=int, default=-1)
    parser.add_argument("--use-motion-prediction", action="store_true")
    parser.add_argument("--motion-distance-bonus", type=float, default=1.15)
    parser.add_argument(
        "--normalize-motion-prediction",
        action="store_true",
        help="Estimate velocity per sampled step instead of per last detection update.",
    )
    parser.add_argument(
        "--max-motion-step",
        type=float,
        default=0.0,
        help="Optional cap on predicted per-step motion magnitude after normalization.",
    )
    parser.add_argument(
        "--motion-gate-min-hits",
        type=int,
        default=0,
        help="Enable motion-consistency gating for tracks with at least this many hits; 0 disables it.",
    )
    parser.add_argument(
        "--motion-gate-max-residual",
        type=float,
        default=0.0,
        help="Reject candidate associations farther than this from the normalized motion prediction; 0 disables it.",
    )
    parser.add_argument("--score-match-beta", type=float, default=0.0)
    parser.add_argument("--score-ema-alpha", type=float, default=0.6)
    parser.add_argument("--min-track-mean-score", type=float, default=0.0)
    parser.add_argument(
        "--min-new-track-score",
        type=float,
        default=0.0,
        help="Minimum detection score allowed to start a new track. Lower-scored detections may still extend existing tracks.",
    )
    parser.add_argument(
        "--adaptive-min-new-track-score",
        type=float,
        default=-1.0,
        help="Adaptive-profile override for --min-new-track-score.",
    )
    parser.add_argument("--min-track-hits", type=int, default=3)
    parser.add_argument(
        "--track-redetect",
        action="store_true",
        help="Run history-guided local re-detection around predicted active-track positions.",
    )
    parser.add_argument("--track-redetect-roi-size", type=int, default=256)
    parser.add_argument("--track-redetect-imgsz", type=int, default=896)
    parser.add_argument("--track-redetect-conf", type=float, default=0.10)
    parser.add_argument("--track-redetect-max-det", type=int, default=5)
    parser.add_argument("--track-redetect-max-gap", type=int, default=3)
    parser.add_argument("--track-redetect-min-track-hits", type=int, default=4)
    parser.add_argument("--track-redetect-max-distance", type=float, default=60.0)
    parser.add_argument("--track-redetect-skip-distance", type=float, default=30.0)
    parser.add_argument("--track-redetect-use-motion", action="store_true")
    parser.add_argument(
        "--track-motion-redetect",
        action="store_true",
        help="Use local frame differencing around predicted active tracks as an online motion redetection cue.",
    )
    parser.add_argument("--track-motion-threshold", type=int, default=12)
    parser.add_argument("--track-motion-min-area", type=int, default=2)
    parser.add_argument("--track-motion-max-area", type=int, default=500)
    parser.add_argument("--track-motion-box-pad", type=int, default=4)
    parser.add_argument(
        "--track-motion-box-mode",
        choices=["component", "track_size"],
        default="component",
        help="Use raw motion component boxes or center motion boxes with the last track box size.",
    )
    parser.add_argument(
        "--track-motion-size-reference",
        choices=["last", "last_detector", "detector_median"],
        default="last",
        help="Reference box source used when --track-motion-box-mode=track_size.",
    )
    parser.add_argument(
        "--track-motion-history-window",
        type=int,
        default=3,
        help="How many recent detector-backed boxes to use for detector_median track-motion sizing.",
    )
    parser.add_argument("--track-motion-size-scale", type=float, default=1.0)
    parser.add_argument("--track-motion-score", type=float, default=0.60)
    parser.add_argument(
        "--track-motion-detector-refine",
        action="store_true",
        help="After selecting a motion candidate, verify/refine it with a detector ROI around the motion center.",
    )
    parser.add_argument("--track-motion-detector-roi-size", type=int, default=160)
    parser.add_argument("--track-motion-detector-imgsz", type=int, default=896)
    parser.add_argument("--track-motion-detector-conf", type=float, default=0.10)
    parser.add_argument("--track-motion-detector-max-det", type=int, default=5)
    parser.add_argument(
        "--track-motion-detector-max-distance",
        type=float,
        default=18.0,
        help="Maximum distance from the motion center for accepting a detector refinement box.",
    )
    parser.add_argument(
        "--association-mode",
        choices=["track_greedy", "global_greedy"],
        default="track_greedy",
        help="Track assignment policy. global_greedy reduces order sensitivity by ranking all feasible pairs globally.",
    )
    parser.add_argument("--preview-every", type=int, default=250)
    args = parser.parse_args()
    clips_by_group: dict[str, tuple[int, int]] = {}
    for group, frame_range in args.clip:
        if group in clips_by_group:
            raise SystemExit(f"duplicate --clip for group {group}")
        clips_by_group[group] = frame_range
    args.clips_by_group = clips_by_group
    return args


def safe_div(num: float, den: float) -> float:
    return num / den if den else 0.0


def list_rgb_videos(videos_root: Path, groups: list[str]) -> list[tuple[str, Path]]:
    wanted = set(groups)
    videos = []
    for path in sorted(videos_root.glob("*/*_01_*.mp4")):
        group = path.parent.name
        if group in wanted:
            videos.append((group, path))
    return videos


def build_positions(length: int, tile_size: int, stride: int, offset: int = 0) -> list[int]:
    if length <= tile_size:
        return [0]
    last = length - tile_size
    start = max(0, min(int(offset), last))
    positions = list(range(start, max(1, last + 1), stride))
    if positions[-1] != last:
        positions.append(last)
    return positions


def build_tile_grid(
    width: int,
    height: int,
    tile_size: int,
    overlap: float,
    extra_shift_fraction: float = 0.0,
) -> list[tuple[int, int, int, int]]:
    stride = max(1, int(round(tile_size * (1.0 - overlap))))
    shifts = [(0, 0)]
    if extra_shift_fraction > 0 and stride > 1:
        shift_px = int(round(stride * extra_shift_fraction))
        shift_px = max(1, min(shift_px, stride - 1))
        shifts.append((shift_px, shift_px))
    grid = []
    seen = set()
    tile_w = min(tile_size, width)
    tile_h = min(tile_size, height)
    for shift_x, shift_y in shifts:
        xs = build_positions(width, tile_size, stride, shift_x)
        ys = build_positions(height, tile_size, stride, shift_y)
        for y in ys:
            for x in xs:
                tile = (x, y, tile_w, tile_h)
                if tile in seen:
                    continue
                seen.add(tile)
                grid.append(tile)
    return grid


def resolve_inference_profile(
    width: int,
    height: int,
    args: argparse.Namespace,
) -> tuple[list[tuple[int, int, int, int]], int, float, int, str]:
    tile_size = args.tile_size
    tile_overlap = args.tile_overlap
    imgsz = args.imgsz
    extra_grid_shift = 0.0
    profile = "base"
    if args.adaptive_width_threshold > 0 and width <= args.adaptive_width_threshold:
        tile_size = args.adaptive_tile_size
        tile_overlap = args.adaptive_tile_overlap
        imgsz = args.adaptive_imgsz
        extra_grid_shift = args.adaptive_extra_grid_shift
        if args.adaptive_weights is not None:
            profile = "adaptive"
    grid = build_tile_grid(width, height, tile_size, tile_overlap, extra_shift_fraction=extra_grid_shift)
    return grid, tile_size, tile_overlap, imgsz, profile


def nms_detections(detections: list[dict], iou_threshold: float) -> list[dict]:
    if not detections:
        return []
    boxes = [[int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"])] for d in detections]
    scores = [float(d["score"]) for d in detections]
    keep = cv2.dnn.NMSBoxes(boxes, scores, score_threshold=0.0, nms_threshold=iou_threshold)
    if len(keep) == 0:
        return []
    indices = [int(idx[0] if isinstance(idx, (list, tuple)) else idx) for idx in keep]
    return [detections[idx] for idx in indices]


def predict_track_center(
    track: Track,
    sample_idx: int,
    use_motion: bool,
    normalize_motion: bool = False,
    max_motion_step: float = 0.0,
) -> tuple[float, float]:
    predicted_center = track.last_center
    if use_motion and track.prev_center is not None:
        prev_gap = 1
        if normalize_motion and track.prev_frame is not None:
            prev_gap = max(1, track.last_frame - track.prev_frame)
        dx = (track.last_center[0] - track.prev_center[0]) / prev_gap
        dy = (track.last_center[1] - track.prev_center[1]) / prev_gap
        if max_motion_step > 0:
            speed = math.hypot(dx, dy)
            if speed > max_motion_step:
                scale = max_motion_step / max(1e-6, speed)
                dx *= scale
                dy *= scale
        gap = max(1, sample_idx - track.last_frame)
        predicted_center = (
            track.last_center[0] + dx * gap,
            track.last_center[1] + dy * gap,
        )
    return predicted_center


def assign_tracks(
    tracks: list[Track],
    detections: list[dict],
    sample_idx: int,
    next_id: int,
    max_distance: float,
    max_gap: int,
    use_motion_prediction: bool,
    motion_distance_bonus: float,
    normalize_motion_prediction: bool,
    max_motion_step: float,
    motion_gate_min_hits: int,
    motion_gate_max_residual: float,
    score_match_beta: float,
    score_ema_alpha: float,
    min_new_track_score: float,
    association_mode: str,
) -> tuple[list[Track], int]:
    def predict_track_state(track: Track) -> tuple[tuple[float, float], float]:
        predicted_center = predict_track_center(
            track,
            sample_idx,
            use_motion_prediction,
            normalize_motion=normalize_motion_prediction,
            max_motion_step=max_motion_step,
        )
        allowed_distance = max_distance
        if use_motion_prediction and track.prev_center is not None:
            allowed_distance *= motion_distance_bonus
        return predicted_center, allowed_distance

    def passes_motion_gate(track: Track, det: dict) -> bool:
        if motion_gate_min_hits <= 0 or motion_gate_max_residual <= 0:
            return True
        if track.hits < motion_gate_min_hits or track.prev_center is None:
            return True
        motion_center = predict_track_center(
            track,
            sample_idx,
            True,
            normalize_motion=normalize_motion_prediction,
            max_motion_step=max_motion_step,
        )
        residual = math.hypot(det["cx"] - motion_center[0], det["cy"] - motion_center[1])
        return residual <= motion_gate_max_residual

    def assignment_cost(predicted_center: tuple[float, float], det: dict) -> float:
        dist = math.hypot(det["cx"] - predicted_center[0], det["cy"] - predicted_center[1])
        if score_match_beta > 0:
            return dist / max(1e-6, float(det["score"]) ** score_match_beta)
        return dist

    def attach_detection(track: Track, det: dict) -> None:
        det["track_id"] = track.track_id
        track.prev_center = track.last_center
        track.prev_frame = track.last_frame
        track.last_center = (det["cx"], det["cy"])
        track.last_frame = sample_idx
        track.hits += 1
        if track.score_ema <= 0:
            track.score_ema = float(det["score"])
        else:
            track.score_ema = score_ema_alpha * float(det["score"]) + (1.0 - score_ema_alpha) * track.score_ema
        track.boxes.append(det.copy())

    def passes_track_hint(track: Track, det: dict) -> bool:
        track_hint_id = det.get("track_hint_id")
        return track_hint_id is None or int(track_hint_id) == track.track_id

    active_tracks = [t for t in tracks if sample_idx - t.last_frame <= max_gap]
    unmatched = set(range(len(detections)))
    if association_mode == "global_greedy":
        candidate_pairs = []
        for active_idx, track in enumerate(active_tracks):
            predicted_center, allowed_distance = predict_track_state(track)
            for det_idx, det in enumerate(detections):
                if not passes_track_hint(track, det):
                    continue
                dist = math.hypot(det["cx"] - predicted_center[0], det["cy"] - predicted_center[1])
                if dist > allowed_distance:
                    continue
                if not passes_motion_gate(track, det):
                    continue
                candidate_pairs.append((assignment_cost(predicted_center, det), active_idx, det_idx))
        used_tracks = set()
        used_dets = set()
        for _, active_idx, det_idx in sorted(candidate_pairs, key=lambda item: item[0]):
            if active_idx in used_tracks or det_idx in used_dets:
                continue
            track = active_tracks[active_idx]
            det = detections[det_idx]
            attach_detection(track, det)
            unmatched.discard(det_idx)
            used_tracks.add(active_idx)
            used_dets.add(det_idx)
    else:
        for track in active_tracks:
            predicted_center, allowed_distance = predict_track_state(track)
            best_det = None
            best_cost = float("inf")
            for det_idx in list(unmatched):
                det = detections[det_idx]
                if not passes_track_hint(track, det):
                    continue
                dist_to_prediction = math.hypot(det["cx"] - predicted_center[0], det["cy"] - predicted_center[1])
                if dist_to_prediction > allowed_distance:
                    continue
                if not passes_motion_gate(track, det):
                    continue
                cost = assignment_cost(predicted_center, det)
                if cost < best_cost:
                    best_cost = cost
                    best_det = det_idx
            if best_det is None:
                continue
            det = detections[best_det]
            attach_detection(track, det)
            unmatched.remove(best_det)

    for det_idx in sorted(unmatched):
        det = detections[det_idx]
        if det.get("track_hint_id") is not None:
            continue
        if float(det["score"]) < min_new_track_score:
            continue
        det["track_id"] = next_id
        tracks.append(
            Track(
                track_id=next_id,
                last_center=(det["cx"], det["cy"]),
                last_frame=sample_idx,
                score_ema=float(det["score"]),
                boxes=[det.copy()],
            )
        )
        next_id += 1
    return tracks, next_id


def build_centered_roi(
    center_xy: tuple[float, float],
    roi_size: int,
    frame_width: int,
    frame_height: int,
) -> tuple[int, int, int, int]:
    roi_size = max(16, int(roi_size))
    roi_w = min(roi_size, frame_width)
    roi_h = min(roi_size, frame_height)
    cx, cy = center_xy
    x = int(round(cx - roi_w / 2.0))
    y = int(round(cy - roi_h / 2.0))
    x = max(0, min(x, frame_width - roi_w))
    y = max(0, min(y, frame_height - roi_h))
    return x, y, roi_w, roi_h


def resolve_track_motion_reference_size(track: Track, args: argparse.Namespace) -> tuple[float, float] | None:
    if not track.boxes:
        return None

    if args.track_motion_size_reference == "last":
        ref_box = track.boxes[-1]
        return float(ref_box["w"]), float(ref_box["h"])

    detector_backed = [
        box
        for box in track.boxes
        if str(box.get("source", "detector")) != "track_motion"
    ]
    if not detector_backed:
        ref_box = track.boxes[-1]
        return float(ref_box["w"]), float(ref_box["h"])

    if args.track_motion_size_reference == "last_detector":
        ref_box = detector_backed[-1]
        return float(ref_box["w"]), float(ref_box["h"])

    window = max(1, int(args.track_motion_history_window))
    recent = detector_backed[-window:]
    widths = [float(box["w"]) for box in recent]
    heights = [float(box["h"]) for box in recent]
    return float(statistics.median(widths)), float(statistics.median(heights))


def predict_track_redetections(
    model,
    frame,
    tracks: list[Track],
    existing_detections: list[dict],
    sample_idx: int,
    frame_width: int,
    frame_height: int,
    args: argparse.Namespace,
) -> list[dict]:
    roi_specs = []
    for track in tracks:
        gap = sample_idx - track.last_frame
        if gap <= 0 or gap > args.track_redetect_max_gap:
            continue
        if track.hits < args.track_redetect_min_track_hits:
            continue
        predicted_center = predict_track_center(
            track,
            sample_idx,
            use_motion=args.track_redetect_use_motion,
            normalize_motion=args.normalize_motion_prediction,
            max_motion_step=args.max_motion_step,
        )
        if any(
            math.hypot(det["cx"] - predicted_center[0], det["cy"] - predicted_center[1])
            <= args.track_redetect_skip_distance
            for det in existing_detections
        ):
            continue
        roi = build_centered_roi(
            predicted_center,
            args.track_redetect_roi_size,
            frame_width,
            frame_height,
        )
        roi_specs.append((track.track_id, predicted_center, roi))

    if not roi_specs:
        return []

    crops = [frame[y : y + h, x : x + w] for _, _, (x, y, w, h) in roi_specs]
    results = model.predict(
        source=crops,
        imgsz=args.track_redetect_imgsz,
        conf=args.track_redetect_conf,
        iou=args.iou,
        device=args.device,
        max_det=args.track_redetect_max_det,
        verbose=False,
    )

    detections = []
    for (track_id, predicted_center, (x0, y0, _, _)), result in zip(roi_specs, results):
        if result.boxes is None:
            continue
        xyxy = result.boxes.xyxy.cpu().numpy()
        confs = result.boxes.conf.cpu().numpy()
        for (x1, y1, x2, y2), score in zip(xyxy, confs):
            x = max(0.0, x0 + float(x1))
            y = max(0.0, y0 + float(y1))
            xbr = min(float(frame_width), x0 + float(x2))
            ybr = min(float(frame_height), y0 + float(y2))
            cx = (x + xbr) / 2.0
            cy = (y + ybr) / 2.0
            if math.hypot(cx - predicted_center[0], cy - predicted_center[1]) > args.track_redetect_max_distance:
                continue
            detections.append(
                {
                    "x": x,
                    "y": y,
                    "w": max(0.0, xbr - x),
                    "h": max(0.0, ybr - y),
                    "area": max(0.0, xbr - x) * max(0.0, ybr - y),
                    "cx": cx,
                    "cy": cy,
                    "score": float(score),
                    "source": "track_redetect",
                    "track_hint_id": track_id,
                }
            )
    return nms_detections(detections, args.iou)


def predict_track_motion_redetections(
    model,
    frame,
    previous_frame,
    tracks: list[Track],
    existing_detections: list[dict],
    sample_idx: int,
    frame_width: int,
    frame_height: int,
    args: argparse.Namespace,
) -> list[dict]:
    if previous_frame is None:
        return []

    def refine_motion_with_detector(
        motion_center: tuple[float, float],
    ) -> dict | None:
        roi_x, roi_y, roi_w, roi_h = build_centered_roi(
            motion_center,
            args.track_motion_detector_roi_size,
            frame_width,
            frame_height,
        )
        roi = frame[roi_y : roi_y + roi_h, roi_x : roi_x + roi_w]
        results = model.predict(
            source=[roi],
            imgsz=args.track_motion_detector_imgsz,
            conf=args.track_motion_detector_conf,
            iou=args.iou,
            device=args.device,
            max_det=args.track_motion_detector_max_det,
            verbose=False,
        )
        if not results:
            return None
        result = results[0]
        if result.boxes is None:
            return None

        best = None
        best_cost = float("inf")
        xyxy = result.boxes.xyxy.cpu().numpy()
        confs = result.boxes.conf.cpu().numpy()
        for (x1, y1, x2, y2), score in zip(xyxy, confs):
            x = max(0.0, roi_x + float(x1))
            y = max(0.0, roi_y + float(y1))
            xbr = min(float(frame_width), roi_x + float(x2))
            ybr = min(float(frame_height), roi_y + float(y2))
            cx = (x + xbr) / 2.0
            cy = (y + ybr) / 2.0
            dist = math.hypot(cx - motion_center[0], cy - motion_center[1])
            if dist > args.track_motion_detector_max_distance:
                continue
            cost = dist / max(1e-6, float(score))
            if cost < best_cost:
                best_cost = cost
                best = {
                    "x": x,
                    "y": y,
                    "w": max(0.0, xbr - x),
                    "h": max(0.0, ybr - y),
                    "area": max(0.0, xbr - x) * max(0.0, ybr - y),
                    "cx": cx,
                    "cy": cy,
                    "score": float(score),
                    "source": "track_motion_detector",
                }
        return best

    detections = []
    for track in tracks:
        gap = sample_idx - track.last_frame
        if gap <= 0 or gap > args.track_redetect_max_gap:
            continue
        if track.hits < args.track_redetect_min_track_hits:
            continue
        predicted_center = predict_track_center(
            track,
            sample_idx,
            use_motion=args.track_redetect_use_motion,
            normalize_motion=args.normalize_motion_prediction,
            max_motion_step=args.max_motion_step,
        )
        if any(
            math.hypot(det["cx"] - predicted_center[0], det["cy"] - predicted_center[1])
            <= args.track_redetect_skip_distance
            for det in existing_detections
        ):
            continue

        x0, y0, roi_w, roi_h = build_centered_roi(
            predicted_center,
            args.track_redetect_roi_size,
            frame_width,
            frame_height,
        )
        curr_roi = frame[y0 : y0 + roi_h, x0 : x0 + roi_w]
        prev_roi = previous_frame[y0 : y0 + roi_h, x0 : x0 + roi_w]
        curr_gray = cv2.cvtColor(curr_roi, cv2.COLOR_BGR2GRAY)
        prev_gray = cv2.cvtColor(prev_roi, cv2.COLOR_BGR2GRAY)
        diff = cv2.absdiff(curr_gray, prev_gray)
        diff = cv2.GaussianBlur(diff, (3, 3), 0)
        _, mask = cv2.threshold(diff, args.track_motion_threshold, 255, cv2.THRESH_BINARY)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.dilate(mask, kernel, iterations=1)

        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask, connectivity=8)
        best = None
        best_cost = float("inf")
        for label_idx in range(1, num_labels):
            area = int(stats[label_idx, cv2.CC_STAT_AREA])
            if area < args.track_motion_min_area or area > args.track_motion_max_area:
                continue
            cx = x0 + float(centroids[label_idx][0])
            cy = y0 + float(centroids[label_idx][1])
            dist = math.hypot(cx - predicted_center[0], cy - predicted_center[1])
            if dist > args.track_redetect_max_distance:
                continue
            cost = dist + 0.02 * area
            if cost < best_cost:
                best_cost = cost
                best = label_idx

        if best is None:
            continue
        motion_cx = x0 + float(centroids[best][0])
        motion_cy = y0 + float(centroids[best][1])
        refined = None
        if args.track_motion_detector_refine:
            refined = refine_motion_with_detector((motion_cx, motion_cy))
        if refined is not None:
            det = refined
        else:
            reference_size = resolve_track_motion_reference_size(track, args)
            if args.track_motion_box_mode == "track_size" and reference_size is not None:
                ref_w, ref_h = reference_size
                box_w = max(2.0, float(ref_w) * float(args.track_motion_size_scale))
                box_h = max(2.0, float(ref_h) * float(args.track_motion_size_scale))
                x = max(0.0, motion_cx - box_w / 2.0)
                y = max(0.0, motion_cy - box_h / 2.0)
                xbr = min(float(frame_width), motion_cx + box_w / 2.0)
                ybr = min(float(frame_height), motion_cy + box_h / 2.0)
            else:
                left = int(stats[best, cv2.CC_STAT_LEFT])
                top = int(stats[best, cv2.CC_STAT_TOP])
                width = int(stats[best, cv2.CC_STAT_WIDTH])
                height = int(stats[best, cv2.CC_STAT_HEIGHT])
                pad = max(0, int(args.track_motion_box_pad))
                x = max(0.0, x0 + left - pad)
                y = max(0.0, y0 + top - pad)
                xbr = min(float(frame_width), x0 + left + width + pad)
                ybr = min(float(frame_height), y0 + top + height + pad)
            det = {
                "x": x,
                "y": y,
                "w": max(0.0, xbr - x),
                "h": max(0.0, ybr - y),
                "area": max(0.0, xbr - x) * max(0.0, ybr - y),
                "cx": (x + xbr) / 2.0,
                "cy": (y + ybr) / 2.0,
                "score": float(args.track_motion_score),
                "source": "track_motion",
            }
        det["track_hint_id"] = track.track_id
        detections.append(det)

    return nms_detections(detections, args.iou)


def draw_detections(frame: cv2.typing.MatLike, detections: list[dict]) -> cv2.typing.MatLike:
    canvas = frame.copy()
    for det in detections:
        x = int(round(det["x"]))
        y = int(round(det["y"]))
        w = int(round(det["w"]))
        h = int(round(det["h"]))
        cv2.rectangle(canvas, (x, y), (x + w, y + h), (0, 255, 255), 2)
        cv2.putText(
            canvas,
            f"T{det.get('track_id', -1)} {det['score']:.2f}",
            (x, max(12, y - 4)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 255, 255),
            1,
            cv2.LINE_AA,
        )
    return canvas


def predict_frame(model, frame, grid, imgsz: int, args: argparse.Namespace) -> list[dict]:
    detections = []
    tiles = [frame[y : y + h, x : x + w] for x, y, w, h in grid]
    results = model.predict(
        source=tiles,
        imgsz=imgsz,
        conf=args.current_conf,
        iou=args.iou,
        device=args.device,
        max_det=args.max_det,
        verbose=False,
    )
    for (x0, y0, _, _), result in zip(grid, results):
        if result.boxes is None:
            continue
        xyxy = result.boxes.xyxy.cpu().numpy()
        confs = result.boxes.conf.cpu().numpy()
        for (x1, y1, x2, y2), score in zip(xyxy, confs):
            x = max(0.0, x0 + float(x1))
            y = max(0.0, y0 + float(y1))
            xbr = x0 + float(x2)
            ybr = y0 + float(y2)
            detections.append(
                {
                    "x": x,
                    "y": y,
                    "w": max(0.0, xbr - x),
                    "h": max(0.0, ybr - y),
                    "area": max(0.0, xbr - x) * max(0.0, ybr - y),
                    "cx": (x + xbr) / 2.0,
                    "cy": (y + ybr) / 2.0,
                    "score": float(score),
                }
            )
    return nms_detections(detections, args.iou)


def process_video(group: str, video_path: Path, models: dict[str, object], args: argparse.Namespace) -> dict:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    clip_start_frame, clip_end_frame = args.clips_by_group.get(group, (0, total_frames))
    clip_start_frame = max(0, min(clip_start_frame, total_frames))
    clip_end_frame = max(clip_start_frame, min(clip_end_frame, total_frames))
    clip_span = max(0, clip_end_frame - clip_start_frame)
    max_frames = args.max_frames if args.max_frames > 0 else clip_span
    grid, tile_size, tile_overlap, imgsz, profile = resolve_inference_profile(width, height, args)
    model = models[profile]
    current_conf = args.conf
    if profile == "adaptive" and args.adaptive_conf > 0:
        current_conf = args.adaptive_conf
    args.current_conf = current_conf
    current_max_distance = args.max_distance
    current_max_gap = args.max_gap
    current_min_new_track_score = args.min_new_track_score
    if profile == "adaptive" and args.adaptive_max_distance > 0:
        current_max_distance = args.adaptive_max_distance
    if profile == "adaptive" and args.adaptive_max_gap > 0:
        current_max_gap = args.adaptive_max_gap
    if profile == "adaptive" and args.adaptive_min_new_track_score >= 0:
        current_min_new_track_score = args.adaptive_min_new_track_score

    video_out = args.output_dir / f"group_{group}"
    preview_dir = video_out / "preview_frames"
    preview_dir.mkdir(parents=True, exist_ok=True)
    detections_csv = video_out / "detections.csv"
    tracks_json = video_out / "tracks.json"
    summary_json = video_out / "summary.json"

    tracks: list[Track] = []
    next_id = 1
    processed = 0
    frame_idx = 0
    sample_idx = 0
    preview_every = max(1, int(args.preview_every))
    total_detections = 0
    total_redetections = 0
    total_motion_redetections = 0
    previous_processed_frame = None

    with detections_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=DETECTION_FIELDNAMES)
        writer.writeheader()

        while processed < max_frames and frame_idx < clip_end_frame:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_idx < clip_start_frame:
                frame_idx += 1
                continue
            if (frame_idx - clip_start_frame) % max(1, args.frame_step) != 0:
                frame_idx += 1
                continue

            detections = predict_frame(model, frame, grid, imgsz, args)
            if args.track_redetect and tracks:
                redetections = predict_track_redetections(
                    model,
                    frame,
                    tracks,
                    detections,
                    sample_idx=sample_idx,
                    frame_width=width,
                    frame_height=height,
                    args=args,
                )
                if redetections:
                    total_redetections += len(redetections)
                    detections = nms_detections(detections + redetections, args.iou)
            if args.track_motion_redetect and tracks:
                motion_redetections = predict_track_motion_redetections(
                    model,
                    frame,
                    previous_processed_frame,
                    tracks,
                    detections,
                    sample_idx=sample_idx,
                    frame_width=width,
                    frame_height=height,
                    args=args,
                )
                if motion_redetections:
                    total_motion_redetections += len(motion_redetections)
                    detections = nms_detections(detections + motion_redetections, args.iou)
            time_sec = frame_idx / fps
            for det in detections:
                det["frame"] = frame_idx
                det["time_sec"] = time_sec
                det["source"] = det.get("source", "detector")
            tracks, next_id = assign_tracks(
                tracks,
                detections,
                sample_idx=sample_idx,
                next_id=next_id,
                max_distance=current_max_distance,
                max_gap=current_max_gap,
                use_motion_prediction=args.use_motion_prediction,
                motion_distance_bonus=args.motion_distance_bonus,
                normalize_motion_prediction=args.normalize_motion_prediction,
                max_motion_step=args.max_motion_step,
                motion_gate_min_hits=args.motion_gate_min_hits,
                motion_gate_max_residual=args.motion_gate_max_residual,
                score_match_beta=args.score_match_beta,
                score_ema_alpha=args.score_ema_alpha,
                min_new_track_score=current_min_new_track_score,
                association_mode=args.association_mode,
            )
            detections = [det for det in detections if "track_id" in det]
            for det in detections:
                writer.writerow(
                    {
                        "group": group,
                        "video": str(video_path),
                        "frame": frame_idx,
                        "time_sec": round(time_sec, 6),
                        "track_id": det["track_id"],
                        "x": round(det["x"], 3),
                        "y": round(det["y"], 3),
                        "w": round(det["w"], 3),
                        "h": round(det["h"], 3),
                        "area": round(det["area"], 3),
                        "cx": round(det["cx"], 3),
                        "cy": round(det["cy"], 3),
                        "score": round(det["score"], 6),
                        "source": det.get("source", "detector"),
                    }
                )
            total_detections += len(detections)

            if processed % preview_every == 0:
                preview = draw_detections(frame, detections)
                cv2.imwrite(str(preview_dir / f"frame_{frame_idx:06d}.jpg"), preview)

            processed += 1
            sample_idx += 1
            previous_processed_frame = frame.copy()
            frame_idx += 1

    cap.release()

    track_payload = []
    for track in tracks:
        mean_score = safe_div(sum(float(box["score"]) for box in track.boxes), len(track.boxes))
        track_payload.append(
            {
                "track_id": track.track_id,
                "hits": track.hits,
                "first_frame": track.boxes[0]["frame"],
                "last_frame": track.boxes[-1]["frame"],
                "last_center": list(track.last_center),
                "prev_frame": track.prev_frame,
                "score_ema": track.score_ema,
                "mean_score": mean_score,
                "source_counts": summarize_track_sources(track.boxes),
                "boxes": track.boxes,
            }
        )

    if args.min_track_mean_score > 0:
        allowed_ids = {
            int(track["track_id"])
            for track in track_payload
            if float(track["mean_score"]) >= args.min_track_mean_score
        }
        filtered_tracks = [track for track in track_payload if int(track["track_id"]) in allowed_ids]
        with detections_csv.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        filtered_rows = [row for row in rows if int(row["track_id"]) in allowed_ids]
        with detections_csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=DETECTION_FIELDNAMES)
            writer.writeheader()
            writer.writerows(filtered_rows)
        track_payload = filtered_tracks
        total_detections = len(filtered_rows)
        source_breakdown = summarize_detection_sources(filtered_rows)
    else:
        with detections_csv.open(newline="", encoding="utf-8") as f:
            source_breakdown = summarize_detection_sources(list(csv.DictReader(f)))
    summary_tracks = len(track_payload)
    summary_persistent_tracks = sum(1 for track in track_payload if int(track.get("hits", 0)) >= args.min_track_hits)
    tracks_json.write_text(json.dumps(track_payload, indent=2), encoding="utf-8")

    summary = {
        "group": group,
        "video": str(video_path),
        "fps": fps,
        "total_frames": total_frames,
        "clip_start_frame": clip_start_frame,
        "clip_end_frame": clip_end_frame,
        "frame_step": args.frame_step,
        "processed_frames": processed,
        "detections": total_detections,
        "tracks": summary_tracks,
        "persistent_tracks": summary_persistent_tracks,
        "tile_size": tile_size,
        "tile_overlap": tile_overlap,
        "imgsz": imgsz,
        "grid_tiles": len(grid),
        "profile": profile,
        "conf": current_conf,
        "iou": args.iou,
        "weights": str(args.adaptive_weights if profile == "adaptive" and args.adaptive_weights else args.weights),
        "max_distance": current_max_distance,
        "max_gap": current_max_gap,
        "use_motion_prediction": args.use_motion_prediction,
        "normalize_motion_prediction": args.normalize_motion_prediction,
        "max_motion_step": args.max_motion_step,
        "motion_gate_min_hits": args.motion_gate_min_hits,
        "motion_gate_max_residual": args.motion_gate_max_residual,
        "score_match_beta": args.score_match_beta,
        "min_track_mean_score": args.min_track_mean_score,
        "min_new_track_score": current_min_new_track_score,
        "association_mode": args.association_mode,
        "adaptive_extra_grid_shift": args.adaptive_extra_grid_shift,
        "track_redetect": args.track_redetect,
        "track_redetect_roi_size": args.track_redetect_roi_size,
        "track_redetect_imgsz": args.track_redetect_imgsz,
        "track_redetect_conf": args.track_redetect_conf,
        "track_redetect_max_gap": args.track_redetect_max_gap,
        "track_redetect_min_track_hits": args.track_redetect_min_track_hits,
        "track_redetect_max_distance": args.track_redetect_max_distance,
        "track_redetect_skip_distance": args.track_redetect_skip_distance,
        "track_redetect_use_motion": args.track_redetect_use_motion,
        "track_motion_redetect": args.track_motion_redetect,
        "track_motion_threshold": args.track_motion_threshold,
        "track_motion_min_area": args.track_motion_min_area,
        "track_motion_max_area": args.track_motion_max_area,
        "track_motion_box_pad": args.track_motion_box_pad,
        "track_motion_box_mode": args.track_motion_box_mode,
        "track_motion_size_reference": args.track_motion_size_reference,
        "track_motion_history_window": args.track_motion_history_window,
        "track_motion_size_scale": args.track_motion_size_scale,
        "track_motion_score": args.track_motion_score,
        "track_motion_detector_refine": args.track_motion_detector_refine,
        "track_motion_detector_roi_size": args.track_motion_detector_roi_size,
        "track_motion_detector_imgsz": args.track_motion_detector_imgsz,
        "track_motion_detector_conf": args.track_motion_detector_conf,
        "track_motion_detector_max_det": args.track_motion_detector_max_det,
        "track_motion_detector_max_distance": args.track_motion_detector_max_distance,
        "redetections_before_nms": total_redetections,
        "motion_redetections_before_nms": total_motion_redetections,
        "source_breakdown": source_breakdown,
    }
    summary_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    from ultralytics import YOLO

    models = {"base": YOLO(str(args.weights))}
    if args.adaptive_weights is not None:
        models["adaptive"] = YOLO(str(args.adaptive_weights))
    else:
        models["adaptive"] = models["base"]
    summaries = []
    for group, video_path in list_rgb_videos(args.videos_root, args.groups):
        summaries.append(process_video(group, video_path, models, args))
    (args.output_dir / "run_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
