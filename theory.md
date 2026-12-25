# Tracking a small drone

## Tiled detection

A single resize of a high-resolution frame can erase a small target. [Dataset preparation](scripts/prepare_yolo_dataset.py) clips CVAT boxes to overlapping tiles and records the source frame for each tile. [Inference](scripts/infer_yolo_tiled.py) maps boxes back to full-frame pixels before non-maximum suppression.

In the [R034 run](experiments/exp-20260420-r034-history-gated-motion-redetect-full/run_summary.json), video 01 used 640-pixel tiles and a score threshold of 0.20. Videos 17 and 21 used 448-pixel tiles and a threshold of 0.35. The tracker processes every tenth frame.

## Association and recovery

For each active track, the greedy matcher selects the lowest-cost eligible detection. Let $p$ be the track’s predicted center, $c$ the candidate center and $s$ the candidate score. R034 uses

$$
C(p,c,s)=\frac{\lVert p-c\rVert_2}{\max(10^{-6},\sqrt{s})}.
$$

At equal distance, a higher score gives a lower cost. Distance, motion consistency and any track ID hint restrict the candidate set. Each detection can update at most one track.

After at least three hits, a track can trigger a local search for up to three sampling steps. If no detection lies within 25 pixels of the extrapolated center, the recovery stage compares two grayscale patches in a 256-pixel window. It extracts connected components from the filtered frame difference and checks their distance to the expected position. The recovered box uses the track’s size estimate.

## Matching and continuity

The [box evaluator](scripts/evaluate_bbox.py) pairs predictions and annotations one to one. The center rule takes the shortest available distance up to 30 pixels. The overlap rule takes the largest available intersection over union of at least 0.50. Both use the same filtered detections.

A gap in matched samples starts a new fragment, even if the same track ID returns. An ID change counts as a switch. [Presence](scripts/evaluate_presence.py) uses its own interval labels and asks only whether any eligible track appears on a sampled frame.

The [shared reader](scripts/evaluation.py) takes the first validation and test frames of each video as the two temporal boundaries. All tiles from a single frame must agree on the split. Track persistence uses the hit count before any gap bridging when that count is available.
