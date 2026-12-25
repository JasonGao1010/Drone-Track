"""Draw two stored R034 predictions and their CVAT boxes at the same pixel scale."""

from pathlib import Path
from xml.etree import ElementTree as ET

from evaluate_bbox import center, center_distance, iou, load_annotations
from evaluation import load_detections

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "experiments/exp-20260420-r034-history-gated-motion-redetect-full"
EXAMPLES = (("01", 4030), ("17", 4850))


def outline(panel, box, color, dashed=False):
    x, y = center(box)
    shape = ET.SubElement(
        panel,
        "rect",
        x=format(box["xtl"], ".4f"),
        y=format(box["ytl"], ".4f"),
        width=format(box["xbr"] - box["xtl"], ".4f"),
        height=format(box["ybr"] - box["ytl"], ".4f"),
        fill="none",
        stroke=color,
    )
    shape.set("stroke-width", "0.38")
    if dashed:
        shape.set("stroke-dasharray", "1.1 0.75")
    ET.SubElement(
        panel, "circle", cx=format(x, ".4f"), cy=format(y, ".4f"), r="0.56", fill=color
    )


def main():
    annotations, ignored, _ = load_annotations(ROOT / "annotations")
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        viewBox="0 0 144 32",
        width="1440",
        height="320",
    )
    ET.SubElement(svg, "rect", width="144", height="32", fill="#f6f7f9")
    for index, (group, frame) in enumerate(EXAMPLES):
        if frame in ignored[group]:
            raise ValueError(f"Ignored frame {group}/{frame}")
        (reference,) = annotations[group][frame]
        (prediction,) = load_detections(RUN / f"group_{group}", True, 4)[frame]
        x, y = center(reference)
        panel = ET.SubElement(
            svg, "g", transform=f"translate({36 + 72 * index - x:.4f} {16 - y:.4f})"
        )
        outline(panel, reference, "#182330")
        outline(panel, prediction, "#0068db", dashed=True)
        distance = center_distance(reference, prediction)
        print(
            f"{group}/{frame}  center {distance:.3f} px  IoU {iou(reference, prediction):.3f}"
        )
    output = ROOT / "assets" / "boxes.svg"
    output.parent.mkdir(exist_ok=True)
    ET.indent(svg)
    output.write_text(ET.tostring(svg, encoding="unicode") + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
