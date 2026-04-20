#!/usr/bin/env python3
"""Sample representative frames from the paired RGB/IR drone videos."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("OPENCV_FFMPEG_LOGLEVEL", "quiet")

import cv2


MODALITY_BY_TOKEN = {
    "_01_": "rgb",
    "_02_": "ir",
}


def infer_modality(path: Path) -> str:
    name = path.name
    for token, modality in MODALITY_BY_TOKEN.items():
        if token in name:
            return modality
    return "unknown"


def iter_videos(root: Path):
    for path in sorted(root.glob("*/*.mp4")):
        group = path.parent.name
        yield group, infer_modality(path), path


def sample_video(path: Path, out_dir: Path, every_sec: float, max_frames: int) -> dict:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = total_frames / fps if fps else 0.0
    step = max(1, int(round(every_sec * fps)))

    out_dir.mkdir(parents=True, exist_ok=True)
    samples = []
    frame_idx = 0
    saved = 0
    next_sample = 0

    while saved < max_frames:
        ok, frame = cap.read()
        if not ok:
            break
        if frame_idx >= next_sample:
            timestamp = frame_idx / fps
            frame_name = f"frame_{frame_idx:06d}_t{timestamp:07.2f}.jpg"
            frame_path = out_dir / frame_name
            cv2.imwrite(str(frame_path), frame)
            samples.append(
                {
                    "frame": frame_idx,
                    "time_sec": round(timestamp, 3),
                    "path": str(frame_path),
                }
            )
            saved += 1
            next_sample += step
        frame_idx += 1

    cap.release()
    return {
        "video": str(path),
        "fps": fps,
        "total_frames": total_frames,
        "duration_sec": duration_sec,
        "every_sec": every_sec,
        "samples": samples,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--videos-root", type=Path, default=Path("raw/videos"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--groups", nargs="*", default=None)
    parser.add_argument("--modalities", nargs="*", default=["rgb", "ir"])
    parser.add_argument("--every-sec", type=float, default=10.0)
    parser.add_argument("--max-frames-per-video", type=int, default=12)
    args = parser.parse_args()

    manifest = []
    wanted_groups = set(args.groups) if args.groups else None
    wanted_modalities = set(args.modalities)

    for group, modality, video_path in iter_videos(args.videos_root):
        if wanted_groups and group not in wanted_groups:
            continue
        if modality not in wanted_modalities:
            continue
        target_dir = args.output_dir / f"group_{group}" / modality
        manifest.append(
            sample_video(
                video_path,
                target_dir,
                every_sec=args.every_sec,
                max_frames=args.max_frames_per_video,
            )
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "sample_manifest.json").open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"sampled {sum(len(item['samples']) for item in manifest)} frames")
    print(args.output_dir / "sample_manifest.json")


if __name__ == "__main__":
    main()
