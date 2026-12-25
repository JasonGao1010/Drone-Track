import importlib.util
import json
import sys
import tempfile
import types
import unittest
from argparse import Namespace
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_script_module(stem: str):
    path = ROOT / "scripts" / f"{stem}.py"
    if stem == "infer_yolo_tiled" and "cv2" not in sys.modules:
        sys.modules["cv2"] = types.SimpleNamespace()
    spec = importlib.util.spec_from_file_location(stem, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[stem] = module
    spec.loader.exec_module(module)
    return module


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_detections_csv(path: Path, rows: list[dict]) -> None:
    fieldnames = [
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
    lines = [",".join(fieldnames)]
    for row in rows:
        lines.append(",".join(str(row.get(field, "")) for field in fieldnames))
    write_text(path, "\n".join(lines) + "\n")


def write_split_manifest(path: Path) -> None:
    write_text(
        path,
        "group,frame,split\n"
        "17,0,train\n"
        "17,1,train\n"
        "17,2,val\n"
        "17,3,test\n"
        "17,4,test\n",
    )


def write_minimal_annotations_xml(path: Path, frames: list[int]) -> None:
    box_entries = "\n".join(
        f'    <box frame="{frame}" xtl="0" ytl="0" xbr="10" ybr="10" outside="0" occluded="0" keyframe="1"/>'
        for frame in frames
    )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<annotations>
  <meta>
    <task>
      <name>group 17</name>
      <source>synthetic</source>
      <size>{max(frames) + 1 if frames else 0}</size>
      <original_size>
        <width>1280</width>
        <height>720</height>
      </original_size>
    </task>
  </meta>
  <track id="7" label="drone">
{box_entries}
  </track>
</annotations>
"""
    write_text(path, xml)


class EvaluationRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evaluation = load_script_module("evaluation")
        cls.evaluate_bbox = load_script_module("evaluate_bbox")
        cls.evaluate_presence = load_script_module("evaluate_presence")
        cls.infer_yolo_tiled = load_script_module("infer_yolo_tiled")
        cls.evaluate_bbox_intervals = load_script_module("evaluate_bbox_intervals")

    def test_run_summary_rejects_duplicate_groups(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            folder = Path(tmpdir)
            write_json(folder / "run_summary.json", [{"group": "17"}, {"group": "17"}])
            with self.assertRaisesRegex(ValueError, "Duplicate group 17"):
                self.evaluation.load_run_summary(folder)

    def test_full_video_and_split_are_mutually_exclusive(self):
        scope = Namespace(split="test", split_manifest="tiles.csv", allow_full_video_diagnostic=True)
        with self.assertRaisesRegex(ValueError, "either a temporal split"):
            self.evaluation.resolve_evaluation_scope(scope)

    def test_presence_prefers_pre_bridge_hits_for_persistence(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            run_dir = root / "run"
            group_dir = run_dir / "group_17"
            labels_path = root / "labels.csv"

            write_json(
                run_dir / "run_summary.json",
                [{"group": "17", "fps": 1.0, "frame_step": 1, "total_frames": 2}],
            )
            write_json(
                group_dir / "tracks.json",
                [{"track_id": 1, "hits": 1, "pre_bridge_hits": 4}],
            )
            write_detections_csv(
                group_dir / "detections.csv",
                [
                    {
                        "group": "17",
                        "video": "synthetic.mp4",
                        "frame": 0,
                        "time_sec": 0.0,
                        "track_id": 1,
                        "x": 0,
                        "y": 0,
                        "w": 10,
                        "h": 10,
                        "area": 100,
                        "cx": 5,
                        "cy": 5,
                        "score": 0.9,
                        "source": "detector",
                    }
                ],
            )
            write_text(
                labels_path,
                "group,start_sec,end_sec,target_present,subset,note\n"
                "17,0,1,1,test,synthetic interval\n",
            )

            result = self.evaluate_presence.evaluate(
                Namespace(
                    run_dir=run_dir,
                    labels=labels_path,
                    min_track_hits=3,
                    require_persistent=True,
                    allow_full_video_diagnostic=True,
                )
            )

            self.assertEqual(result["overall"]["tp"], 1)
            self.assertEqual(result["overall"]["fn"], 0)

    def test_bbox_uses_contiguous_fragments_and_source_quality(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            run_dir = root / "run"
            group_dir = run_dir / "group_17"
            annotations_dir = root / "annotations"

            write_json(
                run_dir / "run_summary.json",
                [{"group": "17", "fps": 1.0, "frame_step": 1, "total_frames": 3}],
            )
            write_json(
                group_dir / "tracks.json",
                [{"track_id": 1, "hits": 1, "pre_bridge_hits": 3}],
            )
            write_detections_csv(
                group_dir / "detections.csv",
                [
                    {
                        "group": "17",
                        "video": "synthetic.mp4",
                        "frame": 0,
                        "time_sec": 0.0,
                        "track_id": 1,
                        "x": 0,
                        "y": 0,
                        "w": 10,
                        "h": 10,
                        "area": 100,
                        "cx": 5,
                        "cy": 5,
                        "score": 0.9,
                        "source": "track_motion",
                    },
                    {
                        "group": "17",
                        "video": "synthetic.mp4",
                        "frame": 2,
                        "time_sec": 2.0,
                        "track_id": 1,
                        "x": 0,
                        "y": 0,
                        "w": 10,
                        "h": 10,
                        "area": 100,
                        "cx": 5,
                        "cy": 5,
                        "score": 0.9,
                        "source": "track_motion",
                    },
                ],
            )
            write_minimal_annotations_xml(annotations_dir / "17" / "annotations.xml", [0, 1, 2])

            result = self.evaluate_bbox.evaluate(
                Namespace(
                    run_dir=run_dir,
                    annotations_dir=annotations_dir,
                    match="center",
                    iou_threshold=0.1,
                    center_threshold=30.0,
                    require_persistent=True,
                    min_track_hits=3,
                    allow_full_video_diagnostic=True,
                )
            )

            self.assertEqual(result["overall"]["tp"], 2)
            self.assertEqual(result["overall"]["fn"], 1)
            self.assertEqual(
                result["track_continuity"]["mean_fragments_per_matched_gt_track"],
                2.0,
            )
            self.assertEqual(result["track_continuity"]["id_switches"], 0)
            self.assertEqual(result["by_source_match_quality"]["track_motion"]["matched"], 2)

    def test_bbox_temporal_scope_excludes_training_frames(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            run_dir = root / "run"
            group_dir = run_dir / "group_17"
            annotations_dir = root / "annotations"
            manifest_path = root / "tile_manifest.csv"

            write_json(
                run_dir / "run_summary.json",
                [{"group": "17", "fps": 1.0, "frame_step": 1, "total_frames": 5}],
            )
            write_detections_csv(
                group_dir / "detections.csv",
                [
                    {
                        "group": "17",
                        "video": "synthetic.mp4",
                        "frame": frame,
                        "time_sec": float(frame),
                        "track_id": 1,
                        "x": 0,
                        "y": 0,
                        "w": 10,
                        "h": 10,
                        "area": 100,
                        "cx": 5,
                        "cy": 5,
                        "score": 0.9,
                        "source": "detector",
                    }
                    for frame in range(5)
                ],
            )
            write_minimal_annotations_xml(
                annotations_dir / "17" / "annotations.xml", list(range(5))
            )
            write_split_manifest(manifest_path)

            result = self.evaluate_bbox.evaluate(
                Namespace(
                    run_dir=run_dir,
                    annotations_dir=annotations_dir,
                    match="center",
                    iou_threshold=0.1,
                    center_threshold=30.0,
                    require_persistent=False,
                    min_track_hits=3,
                    split_manifest=manifest_path,
                    split="test",
                )
            )

            self.assertEqual([row["frame"] for row in result["by_frame"]], [3, 4])
            self.assertEqual(result["overall"]["tp"], 2)
            self.assertEqual(
                result["evaluation_scope"]["mode"],
                "retrospective_temporal_frame_split_diagnostic",
            )
            self.assertFalse(result["evaluation_scope"]["reportable_as_strict_test"])

    def test_all_train_manifest_error_explains_valid_alternatives(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            manifest_path = Path(tmpdir) / "tile_manifest.csv"
            write_text(
                manifest_path,
                "group,frame,split\n17,0,train\n17,1,train\n",
            )

            with self.assertRaisesRegex(ValueError, "--split-mode all_train") as raised:
                self.evaluation.load_temporal_split_boundaries(manifest_path)

            self.assertIn("--split-mode temporal", str(raised.exception))
            self.assertIn("omit both --split-manifest and --split", str(raised.exception))
            self.assertIn("--allow-full-video-diagnostic", str(raised.exception))

    def test_presence_marks_fpr_unavailable_without_negative_frames(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            run_dir = root / "run"
            group_dir = run_dir / "group_17"
            labels_path = root / "labels.csv"
            manifest_path = root / "tile_manifest.csv"

            write_json(
                run_dir / "run_summary.json",
                [{"group": "17", "fps": 1.0, "frame_step": 1, "total_frames": 5}],
            )
            write_detections_csv(
                group_dir / "detections.csv",
                [
                    {
                        "group": "17",
                        "video": "synthetic.mp4",
                        "frame": 3,
                        "time_sec": 3.0,
                        "track_id": 1,
                        "x": 0,
                        "y": 0,
                        "w": 10,
                        "h": 10,
                        "area": 100,
                        "cx": 5,
                        "cy": 5,
                        "score": 0.9,
                        "source": "detector",
                    }
                ],
            )
            write_text(
                labels_path,
                "group,start_sec,end_sec,target_present,subset,note\n"
                "17,0,5,1,test,positive-only test region\n",
            )
            write_split_manifest(manifest_path)

            result = self.evaluate_presence.evaluate(
                Namespace(
                    run_dir=run_dir,
                    labels=labels_path,
                    min_track_hits=3,
                    require_persistent=False,
                    split_manifest=manifest_path,
                    split="test",
                )
            )

            self.assertEqual(result["overall"]["negative_frames"], 0)
            self.assertIsNone(result["overall"]["false_positive_rate"])
            self.assertFalse(result["overall"]["false_positive_rate_estimable"])

    def test_evaluation_scope_must_be_explicit(self):
        with self.assertRaisesRegex(ValueError, "Evaluation scope is required"):
            self.evaluate_bbox.resolve_evaluation_scope(Namespace())

    def test_infer_source_helpers_keep_default_detector_bucket(self):
        boxes = [
            {"source": "track_motion"},
            {"source": "detector"},
            {},
        ]
        rows = [
            {"source": "track_motion"},
            {"source": "detector"},
            {},
        ]

        self.assertEqual(
            self.infer_yolo_tiled.summarize_track_sources(boxes),
            {"detector": 2, "track_motion": 1},
        )
        self.assertEqual(
            self.infer_yolo_tiled.summarize_detection_sources(rows),
            {"detector": 2, "track_motion": 1},
        )

    def test_interval_subdivision_uses_label_identity_not_exact_times(self):
        labels = [
            {
                "group": "17",
                "start_sec": 70.0,
                "end_sec": 202.0,
                "target_present": "1",
                "subset": "difficult",
                "note": "target visible but harder interval",
            },
            {
                "group": "21",
                "start_sec": 40.0,
                "end_sec": 75.0,
                "target_present": "1",
                "subset": "difficult",
                "note": "different difficult interval",
            },
        ]

        intervals = self.evaluate_bbox_intervals.build_intervals(
            labels,
            subdivide_group17_hard=True,
        )

        derived = [row for row in intervals if row["source"] == "derived"]
        self.assertEqual([row["name"] for row in derived], ["hard_1", "hard_2", "hard_3"])
        self.assertAlmostEqual(derived[0]["start_sec"], 70.0)
        self.assertAlmostEqual(derived[0]["end_sec"], 114.0)
        self.assertAlmostEqual(derived[1]["start_sec"], 114.0)
        self.assertAlmostEqual(derived[1]["end_sec"], 158.0)
        self.assertAlmostEqual(derived[2]["start_sec"], 158.0)
        self.assertAlmostEqual(derived[2]["end_sec"], 202.0)

    def test_assign_tracks_respects_track_hint_even_with_reversed_track_order(self):
        for association_mode in ("greedy", "global_greedy"):
            with self.subTest(association_mode=association_mode):
                tracks = [
                    self.infer_yolo_tiled.Track(
                        track_id=2,
                        last_center=(10.0, 0.0),
                        last_frame=0,
                        hits=4,
                        score_ema=0.8,
                    ),
                    self.infer_yolo_tiled.Track(
                        track_id=1,
                        last_center=(0.0, 0.0),
                        last_frame=0,
                        hits=4,
                        score_ema=0.8,
                    ),
                ]
                detections = [
                    {
                        "x": 8.5,
                        "y": -1.0,
                        "w": 2.0,
                        "h": 2.0,
                        "area": 4.0,
                        "cx": 9.5,
                        "cy": 0.0,
                        "score": 0.95,
                        "source": "track_motion",
                        "track_hint_id": 1,
                    }
                ]

                updated_tracks, next_id = self.infer_yolo_tiled.assign_tracks(
                    tracks=tracks,
                    detections=detections,
                    sample_idx=1,
                    next_id=3,
                    max_distance=20.0,
                    max_gap=3,
                    use_motion_prediction=False,
                    motion_distance_bonus=1.15,
                    normalize_motion_prediction=False,
                    max_motion_step=0.0,
                    motion_gate_min_hits=0,
                    motion_gate_max_residual=0.0,
                    score_match_beta=0.0,
                    score_ema_alpha=0.5,
                    min_new_track_score=0.1,
                    association_mode=association_mode,
                )

                self.assertEqual(next_id, 3)
                self.assertEqual(detections[0]["track_id"], 1)
                track1 = next(track for track in updated_tracks if track.track_id == 1)
                track2 = next(track for track in updated_tracks if track.track_id == 2)
                self.assertEqual(track1.last_center, (9.5, 0.0))
                self.assertEqual(track2.last_center, (10.0, 0.0))
                self.assertEqual(track1.hits, 5)
                self.assertEqual(track2.hits, 4)
                self.assertEqual(len(track1.boxes), 1)
                self.assertEqual(len(track2.boxes), 0)


if __name__ == "__main__":
    unittest.main()
