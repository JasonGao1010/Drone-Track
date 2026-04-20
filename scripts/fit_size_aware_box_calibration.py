#!/usr/bin/env python3
"""Fit and apply size-aware box calibration around existing detection centers."""

from __future__ import annotations

import argparse
import csv
import json
import math
import shutil
from pathlib import Path

from evaluate_bbox import center_distance, iou, load_annotations, load_detections, load_run_summary, match_frame


FIELDNAMES = [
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

WIDTH_FEATURE_FAMILIES = (
    "log_w",
    "log_w_quadratic",
    "log_w_log_h",
    "log_w_log_h_cy",
)

HEIGHT_FEATURE_FAMILIES = (
    "log_h",
    "log_h_quadratic",
    "log_w_log_h",
    "log_w_log_h_cy",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--annotations-dir", type=Path, default=Path("annotations"))
    parser.add_argument("--groups", nargs="*", default=[], help="Groups to process; default is every group in run_summary.json.")
    parser.add_argument(
        "--fit-groups",
        nargs="*",
        default=[],
        help="Groups to fit from annotations; groups not listed fall back to the default fixed scales.",
    )
    parser.add_argument("--match", choices=["center", "iou"], default="center")
    parser.add_argument("--center-threshold", type=float, default=30.0)
    parser.add_argument("--iou-threshold", type=float, default=0.1)
    parser.add_argument("--require-persistent", action="store_true")
    parser.add_argument("--min-track-hits", type=int, default=4)
    parser.add_argument("--default-width-scale", type=float, default=1.0)
    parser.add_argument("--default-height-scale", type=float, default=1.0)
    parser.add_argument("--min-scale", type=float, default=0.75)
    parser.add_argument("--max-scale", type=float, default=1.60)
    parser.add_argument(
        "--width-feature-family",
        choices=WIDTH_FEATURE_FAMILIES,
        default="log_w",
        help="Feature family used when fitting calibrated box widths.",
    )
    parser.add_argument(
        "--height-feature-family",
        choices=HEIGHT_FEATURE_FAMILIES,
        default="log_h",
        help="Feature family used when fitting calibrated box heights.",
    )
    parser.add_argument(
        "--tag",
        default="size_aware_box_calibration",
        help="Short label stored in summary metadata.",
    )
    return parser.parse_args()


def safe_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def format_float(value: float) -> str:
    return f"{value:.6f}".rstrip("0").rstrip(".")


def normalize_box(box: dict) -> dict:
    x = safe_float(box.get("x", box.get("xtl")))
    y = safe_float(box.get("y", box.get("ytl")))
    w = safe_float(box.get("w"), safe_float(box.get("xbr")) - safe_float(box.get("xtl")))
    h = safe_float(box.get("h"), safe_float(box.get("ybr")) - safe_float(box.get("ytl")))
    cx = safe_float(box.get("cx"), x + w / 2.0)
    cy = safe_float(box.get("cy"), y + h / 2.0)
    return {
        "x": x,
        "y": y,
        "w": max(w, 1e-6),
        "h": max(h, 1e-6),
        "cx": cx,
        "cy": cy,
        "score": safe_float(box.get("score")),
    }


def feature_vector(box: dict, family: str, image_height: float) -> list[float]:
    norm_h = max(float(image_height), 1.0)
    log_w = math.log(max(box["w"], 1e-6))
    log_h = math.log(max(box["h"], 1e-6))
    cy_norm = box["cy"] / norm_h
    if family == "log_w":
        return [1.0, log_w]
    if family == "log_w_quadratic":
        return [1.0, log_w, log_w * log_w]
    if family == "log_h":
        return [1.0, log_h]
    if family == "log_h_quadratic":
        return [1.0, log_h, log_h * log_h]
    if family == "log_w_log_h":
        return [1.0, log_w, log_h]
    if family == "log_w_log_h_cy":
        return [1.0, log_w, log_h, cy_norm]
    raise ValueError(f"Unknown feature family: {family}")


def solve_linear_system(matrix: list[list[float]], vector: list[float]) -> list[float] | None:
    size = len(vector)
    augmented = [row[:] + [rhs] for row, rhs in zip(matrix, vector)]
    for col in range(size):
        pivot = max(range(col, size), key=lambda row: abs(augmented[row][col]))
        if abs(augmented[pivot][col]) <= 1e-12:
            return None
        if pivot != col:
            augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        pivot_value = augmented[col][col]
        for j in range(col, size + 1):
            augmented[col][j] /= pivot_value
        for row in range(size):
            if row == col:
                continue
            factor = augmented[row][col]
            if abs(factor) <= 1e-15:
                continue
            for j in range(col, size + 1):
                augmented[row][j] -= factor * augmented[col][j]
    return [augmented[row][size] for row in range(size)]


def fit_log_linear(feature_rows: list[list[float]], targets: list[float]) -> list[float]:
    valid = [
        (features, target)
        for features, target in zip(feature_rows, targets)
        if target > 0 and all(math.isfinite(value) for value in features)
    ]
    if not valid:
        return [0.0, 1.0]

    feature_count = len(valid[0][0])
    xtx = [[0.0 for _ in range(feature_count)] for _ in range(feature_count)]
    xty = [0.0 for _ in range(feature_count)]
    mean_log_target = sum(math.log(target) for _, target in valid) / len(valid)
    for features, target in valid:
        log_target = math.log(target)
        for i in range(feature_count):
            xty[i] += features[i] * log_target
            for j in range(feature_count):
                xtx[i][j] += features[i] * features[j]
    for i in range(feature_count):
        xtx[i][i] += 1e-8
    coefficients = solve_linear_system(xtx, xty)
    if coefficients is None:
        coefficients = [mean_log_target] + [0.0 for _ in range(feature_count - 1)]
    return coefficients


def dot(features: list[float], coefficients: list[float]) -> float:
    return sum(feature * coefficient for feature, coefficient in zip(features, coefficients))


def clamp_scale(scale: float, min_scale: float, max_scale: float) -> float:
    if min_scale > 0:
        scale = max(min_scale, scale)
    if max_scale > 0:
        scale = min(max_scale, scale)
    return scale


def calibrated_size(original_size: float, predicted_size: float, min_scale: float, max_scale: float) -> tuple[float, float]:
    if original_size <= 0:
        return 0.0, 1.0
    scale = clamp_scale(predicted_size / original_size, min_scale, max_scale)
    return original_size * scale, scale


def build_calibrated_box(box: dict, model: dict, min_scale: float, max_scale: float) -> tuple[dict, dict]:
    normalized = normalize_box(box)
    x = normalized["x"]
    y = normalized["y"]
    w = normalized["w"]
    h = normalized["h"]
    cx = normalized["cx"]
    cy = normalized["cy"]
    if model.get("mode") == "fixed_scale":
        predicted_w = w * model.get("default_width_scale", 1.0)
        predicted_h = h * model.get("default_height_scale", 1.0)
    else:
        image_height = safe_float(model.get("image_height"), 1.0)
        width_features = feature_vector(normalized, model["width_feature_family"], image_height)
        height_features = feature_vector(normalized, model["height_feature_family"], image_height)
        predicted_w = math.exp(dot(width_features, model["width_coefficients"]))
        predicted_h = math.exp(dot(height_features, model["height_coefficients"]))
    new_w, width_scale = calibrated_size(w, predicted_w, min_scale, max_scale)
    new_h, height_scale = calibrated_size(h, predicted_h, min_scale, max_scale)
    new_x = cx - new_w / 2.0
    new_y = cy - new_h / 2.0
    calibrated = dict(box)
    calibrated.update(
        {
            "x": new_x,
            "y": new_y,
            "w": new_w,
            "h": new_h,
            "area": new_w * new_h,
            "cx": cx,
            "cy": cy,
            "xtl": new_x,
            "ytl": new_y,
            "xbr": new_x + new_w,
            "ybr": new_y + new_h,
        }
    )
    return calibrated, {"width_scale": width_scale, "height_scale": height_scale}


def write_detection_row(writer: csv.DictWriter, row: dict) -> None:
    output = dict(row)
    for key in ("x", "y", "w", "h", "area", "cx", "cy"):
        output[key] = format_float(safe_float(output.get(key)))
    writer.writerow({key: output.get(key, "") for key in FIELDNAMES})


def collect_fit_pairs(
    group: str,
    args: argparse.Namespace,
    annotations: dict[str, dict[int, list[dict]]],
    ignored_frames: dict[str, set[int]],
    run_summary: dict[str, dict],
) -> list[dict]:
    group_dir = args.input_dir / f"group_{group}"
    summary = run_summary[group]
    detections = load_detections(group_dir, args.require_persistent, args.min_track_hits)
    gt_by_frame = annotations.get(group, {})
    ignored = ignored_frames.get(group, set())
    frame_step = int(summary["frame_step"])
    total_frames = int(summary["total_frames"])
    clip_start_frame = int(summary.get("clip_start_frame", 0))
    clip_end_frame = int(summary.get("clip_end_frame", total_frames))
    sampled_frames = list(range(clip_start_frame, clip_end_frame, frame_step))

    pairs = []
    for frame in sampled_frames:
        if frame in ignored:
            continue
        gt_boxes = gt_by_frame.get(frame, [])
        det_boxes = detections.get(frame, [])
        if not gt_boxes or not det_boxes:
            continue
        matches = match_frame(
            gt_boxes,
            det_boxes,
            mode=args.match,
            iou_threshold=args.iou_threshold,
            center_threshold=args.center_threshold,
        )
        for match in matches:
            gt_box = gt_boxes[match["gt_index"]]
            det_box = det_boxes[match["det_index"]]
            gt_w = safe_float(gt_box["xbr"]) - safe_float(gt_box["xtl"])
            gt_h = safe_float(gt_box["ybr"]) - safe_float(gt_box["ytl"])
            det_w = safe_float(det_box["xbr"]) - safe_float(det_box["xtl"])
            det_h = safe_float(det_box["ybr"]) - safe_float(det_box["ytl"])
            if min(gt_w, gt_h, det_w, det_h) <= 0:
                continue
            pairs.append(
                {
                    "frame": frame,
                    "gt": gt_box,
                    "det": det_box,
                    "gt_w": gt_w,
                    "gt_h": gt_h,
                    "det_w": det_w,
                    "det_h": det_h,
                    "iou_before": iou(gt_box, det_box),
                    "center_distance": center_distance(gt_box, det_box),
                }
            )
    return pairs


def fit_group_model(group: str, pairs: list[dict], args: argparse.Namespace, annotation_meta: dict | None = None) -> dict:
    annotation_meta = annotation_meta or {}
    image_height = safe_float(annotation_meta.get("height"), 1.0)
    image_width = safe_float(annotation_meta.get("width"), 1.0)
    if not pairs:
        return {
            "group": group,
            "mode": "fixed_scale",
            "fit_applied": False,
            "match_count": 0,
            "width_feature_family": args.width_feature_family,
            "height_feature_family": args.height_feature_family,
            "width_coefficients": [],
            "height_coefficients": [],
            "default_width_scale": args.default_width_scale,
            "default_height_scale": args.default_height_scale,
            "image_width": image_width,
            "image_height": image_height,
            "min_scale": args.min_scale,
            "max_scale": args.max_scale,
        }

    width_feature_rows = [
        feature_vector(normalize_box(pair["det"]), args.width_feature_family, image_height)
        for pair in pairs
    ]
    height_feature_rows = [
        feature_vector(normalize_box(pair["det"]), args.height_feature_family, image_height)
        for pair in pairs
    ]
    width_coefficients = fit_log_linear(width_feature_rows, [pair["gt_w"] for pair in pairs])
    height_coefficients = fit_log_linear(height_feature_rows, [pair["gt_h"] for pair in pairs])
    model = {
        "group": group,
        "mode": (
            "power_law"
            if args.width_feature_family == "log_w" and args.height_feature_family == "log_h"
            else "feature_aware_linear"
        ),
        "fit_applied": True,
        "match_count": len(pairs),
        "match_mode": args.match,
        "width_feature_family": args.width_feature_family,
        "height_feature_family": args.height_feature_family,
        "width_coefficients": width_coefficients,
        "height_coefficients": height_coefficients,
        "image_width": image_width,
        "image_height": image_height,
        "min_scale": args.min_scale,
        "max_scale": args.max_scale,
        "mean_center_distance": sum(pair["center_distance"] for pair in pairs) / len(pairs),
        "mean_iou_before": sum(pair["iou_before"] for pair in pairs) / len(pairs),
    }
    if args.width_feature_family == "log_w" and len(width_coefficients) >= 2:
        model["width_log_intercept"] = width_coefficients[0]
        model["width_exponent"] = width_coefficients[1]
    if args.height_feature_family == "log_h" and len(height_coefficients) >= 2:
        model["height_log_intercept"] = height_coefficients[0]
        model["height_exponent"] = height_coefficients[1]

    iou_after = []
    width_scales = []
    height_scales = []
    for pair in pairs:
        calibrated, scales = build_calibrated_box(pair["det"], model, args.min_scale, args.max_scale)
        iou_after.append(iou(pair["gt"], calibrated))
        width_scales.append(scales["width_scale"])
        height_scales.append(scales["height_scale"])
    model.update(
        {
            "mean_iou_after": sum(iou_after) / len(iou_after),
            "mean_width_scale": sum(width_scales) / len(width_scales),
            "mean_height_scale": sum(height_scales) / len(height_scales),
        }
    )
    return model


def apply_group_model(group_dir: Path, output_group_dir: Path, model: dict, args: argparse.Namespace) -> dict:
    output_group_dir.mkdir(parents=True, exist_ok=True)
    with (group_dir / "detections.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    width_scales = []
    height_scales = []
    with (output_group_dir / "detections.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for row in rows:
            calibrated, scales = build_calibrated_box(row, model, args.min_scale, args.max_scale)
            width_scales.append(scales["width_scale"])
            height_scales.append(scales["height_scale"])
            write_detection_row(writer, calibrated)

    tracks_path = group_dir / "tracks.json"
    if tracks_path.exists():
        tracks = json.loads(tracks_path.read_text(encoding="utf-8"))
        for track in tracks:
            calibrated_boxes = []
            for box in track.get("boxes", []):
                calibrated, _ = build_calibrated_box(box, model, args.min_scale, args.max_scale)
                calibrated_boxes.append(calibrated)
            track["boxes"] = calibrated_boxes
        (output_group_dir / "tracks.json").write_text(
            json.dumps(tracks, indent=2),
            encoding="utf-8",
        )

    summary = json.loads((group_dir / "summary.json").read_text(encoding="utf-8"))
    summary.update(
        {
            "box_size_calibration": True,
            "box_size_calibration_tag": args.tag,
            "box_size_calibration_mode": model["mode"],
            "box_size_calibration_fit_applied": model.get("fit_applied", False),
            "box_size_calibration_match_count": model.get("match_count", 0),
            "box_size_calibration_match_mode": model.get("match_mode", args.match),
            "box_width_feature_family": model.get("width_feature_family"),
            "box_height_feature_family": model.get("height_feature_family"),
            "box_width_coefficients": model.get("width_coefficients", []),
            "box_height_coefficients": model.get("height_coefficients", []),
            "box_scale_min": args.min_scale,
            "box_scale_max": args.max_scale,
            "box_size_calibration_mean_width_scale": sum(width_scales) / len(width_scales) if width_scales else 1.0,
            "box_size_calibration_mean_height_scale": sum(height_scales) / len(height_scales) if height_scales else 1.0,
        }
    )
    if "width_log_intercept" in model:
        summary["box_width_log_intercept"] = model["width_log_intercept"]
    if "width_exponent" in model:
        summary["box_width_exponent"] = model["width_exponent"]
    if "height_log_intercept" in model:
        summary["box_height_log_intercept"] = model["height_log_intercept"]
    if "height_exponent" in model:
        summary["box_height_exponent"] = model["height_exponent"]
    if "mean_iou_before" in model:
        summary["box_size_calibration_mean_iou_before"] = model["mean_iou_before"]
    if "mean_iou_after" in model:
        summary["box_size_calibration_mean_iou_after"] = model["mean_iou_after"]
    (output_group_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    args = parse_args()
    if args.default_width_scale <= 0 or args.default_height_scale <= 0:
        raise SystemExit("default scales must be positive")
    if args.min_scale <= 0 or args.max_scale <= 0:
        raise SystemExit("min/max scale must be positive")
    if args.min_scale > args.max_scale:
        raise SystemExit("min-scale must be <= max-scale")

    run_summary = load_run_summary(args.input_dir)
    groups = args.groups or sorted(run_summary.keys())
    fit_groups = set(args.fit_groups or groups)
    annotations, ignored_frames, annotation_metas = load_annotations(args.annotations_dir)

    models = {}
    for group in groups:
        if group not in run_summary:
            raise SystemExit(f"Group {group} is missing from {args.input_dir / 'run_summary.json'}")
        if group in fit_groups:
            pairs = collect_fit_pairs(group, args, annotations, ignored_frames, run_summary)
            models[group] = fit_group_model(group, pairs, args, annotation_metas.get(group))
        else:
            models[group] = {
                "group": group,
                "mode": "fixed_scale",
                "fit_applied": False,
                "match_count": 0,
                "width_feature_family": args.width_feature_family,
                "height_feature_family": args.height_feature_family,
                "width_coefficients": [],
                "height_coefficients": [],
                "default_width_scale": args.default_width_scale,
                "default_height_scale": args.default_height_scale,
                "image_width": safe_float(annotation_metas.get(group, {}).get("width"), 1.0),
                "image_height": safe_float(annotation_metas.get(group, {}).get("height"), 1.0),
                "min_scale": args.min_scale,
                "max_scale": args.max_scale,
            }

    if args.output_dir.exists():
        shutil.rmtree(args.output_dir)
    args.output_dir.mkdir(parents=True)

    summaries = []
    for group in groups:
        group_dir = args.input_dir / f"group_{group}"
        if not group_dir.exists():
            raise SystemExit(f"Missing group output: {group_dir}")
        summaries.append(apply_group_model(group_dir, args.output_dir / group_dir.name, models[group], args))

    (args.output_dir / "run_summary.json").write_text(
        json.dumps(summaries, indent=2),
        encoding="utf-8",
    )
    (args.output_dir / "size_calibration_models.json").write_text(
        json.dumps({group: models[group] for group in groups}, indent=2),
        encoding="utf-8",
    )
    print(json.dumps({group: models[group] for group in groups}, indent=2))


if __name__ == "__main__":
    main()
