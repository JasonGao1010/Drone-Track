# How much does the matching rule matter?

[Replay R034](README.md#replay-the-stored-detections) on the last temporal region of videos 01, 17 and 21. Both rules score the same 146 predictions against 184 annotated boxes after requiring four track hits.

| Match rule | TP | FP | FN | Precision | Recall | F1 |
|:--|--:|--:|--:|--:|--:|--:|
| Center distance ≤ 30 px | 140 | 6 | 44 | 0.959 | 0.761 | 0.848 |
| IoU ≥ 0.50 | 126 | 20 | 58 | 0.863 | 0.685 | 0.764 |

## Two nearly identical center errors

![Frame 4030 of video 01 on the left, frame 4850 of video 17 on the right. Both panels use the same pixel scale.](assets/boxes.svg)

| Video / frame | Annotation (px) | Prediction (px) | Center error | IoU |
|:--|--:|--:|--:|--:|
| 01 / 4030 | 43.42 × 16.86 | 53.53 × 17.00 | 1.615 px | 0.784 |
| 17 / 4850 | 11.91 × 8.00 | 17.77 × 9.09 | 1.618 px | 0.487 |

[Draw the two pairs](scripts/compare_boxes.py) from the original coordinates. The solid outline is the annotation. The dashed blue box is the prediction. On the right, the predicted width exceeds the annotated width by 49%.

Joining `out/center/bbox_by_frame.csv` and `out/iou/bbox_by_frame.csv` on video and frame identifies 14 matches that pass only the center rule. Eleven occur in video 17 and three in video 21. All 140 center matches carry the `detector` source label. These matches alone do not isolate the effect of motion recovery.

## Track continuity

| Video | First test frame | Center matches | Fragments | ID switches |
|:--|--:|--:|--:|--:|
| 01 | 3790 | 55 / 67 | 1 | 0 |
| 17 | 4554 | 55 / 80 | 3 | 2 |
| 21 | 2120 | 30 / 37 | 3 | 1 |

The [presence intervals](labels/interval_labels.csv) overlap 72 sampled frames in this region. All contain a target. Tracks appear in 42 of them, giving 58.3% recall. There are no negative examples for estimating the false-positive rate.

The [tile manifest](experiments/exp-20260419-r003-yolo-dataset-v3/tile_manifest.csv) defines time boundaries within the original development videos. Stored tracks can cross those boundaries. These counts measure how the matching rules behave on the recorded predictions.
