# Qualitative Panels

Generated comparison panels for report packaging.

Legend: green boxes are CVAT annotations; yellow boxes are persistent method predictions.

## Group 01 clear segment

- Group/frame/time: `01` / `50` / `2.0s`
- Caption: Clear high-resolution case: tiled detector routes are stable; B1 still produces clutter boxes.
- Detections: {'B1 RGB motion': 2, 'YOLOv1 tiled': 1, 'Clean R010': 1, 'R020-R017 demo': 1}

![g01_clear_stable](g01_clear_stable.png)

## Group 17 no-target interval

- Group/frame/time: `17` / `600` / `24.0s`
- Caption: No-target interval: the classical motion baseline fires on background motion, while detector routes stay quiet.
- Detections: {'B1 RGB motion': 8, 'YOLOv1 tiled': 0, 'Clean R010': 0, 'R020-R017 demo': 0}

![g17_no_target_fp](g17_no_target_fp.png)

## Group 17 hard_3 tiny target

- Group/frame/time: `17` / `3890` / `155.6s`
- Caption: Hardest low-resolution slice: R020-R017 recovers the tiny target missed by the clean temporal-split routes.
- Detections: {'B1 RGB motion': 0, 'YOLOv1 tiled': 0, 'Clean R010': 0, 'R020-R017 demo': 1}

![g17_hard3_recovery](g17_hard3_recovery.png)

## Group 21 difficult background

- Group/frame/time: `21` / `1280` / `51.2s`
- Caption: Complex background interval: the adaptive/deployment route keeps the target localized where earlier baselines miss.
- Detections: {'B1 RGB motion': 0, 'YOLOv1 tiled': 0, 'Clean R010': 1, 'R020-R017 demo': 1}

![g21_difficult_background](g21_difficult_background.png)

## Remaining miss case

- Group/frame/time: `01` / `3700` / `148.0s`
- Caption: Honest failure: a late high-resolution frame where all compared routes miss the annotated target.
- Detections: {'B1 RGB motion': 0, 'YOLOv1 tiled': 0, 'Clean R010': 0, 'R020-R017 demo': 0}

![g01_remaining_failure](g01_remaining_failure.png)
