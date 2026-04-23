#!/usr/bin/env python3
"""Generate quantitative figures for the IEEE-style journal papers."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "paper" / "figures"
ZH_OUT_DIR = ROOT / "paper" / "report_final_figures"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=["en", "zh"], default="en")
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser.parse_args()


def resolve_output_dir(args: argparse.Namespace) -> Path:
    if args.output_dir is not None:
        return args.output_dir
    return ZH_OUT_DIR if args.language == "zh" else OUT_DIR


def setup_style(language: str) -> None:
    font_family: str | list[str] = "DejaVu Sans"
    if language == "zh":
        font_path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
        font_manager.fontManager.addfont(font_path)
        font_family = font_manager.FontProperties(fname=font_path).get_name()
    plt.rcParams.update(
        {
            "font.family": font_family,
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8,
            "mathtext.fontset": "dejavusans",
            "axes.unicode_minus": False,
            "figure.dpi": 200,
            "savefig.dpi": 300,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "axes.spines.top": False,
            "axes.spines.right": False,
        },
    )


def save_fig(fig: plt.Figure, stem: str, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_dir / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(output_dir / f"{stem}.png", bbox_inches="tight")
    plt.close(fig)


def load_json(relpath: str) -> dict:
    with (ROOT / relpath).open("r", encoding="utf-8") as f:
        return json.load(f)


def overall_f1(relpath: str) -> float:
    return float(load_json(relpath)["overall"]["f1"])


def draw_box(ax, xy, width, height, text, fc, ec="#2f2f2f", fontsize=8):
    box = FancyBboxPatch(
        xy,
        width,
        height,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        linewidth=1.1,
        facecolor=fc,
        edgecolor=ec,
    )
    ax.add_patch(box)
    ax.text(
        xy[0] + width / 2,
        xy[1] + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
    )


def generate_method_overview(language: str, output_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(11.7, 4.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    blue = "#d7ebff"
    green = "#dcefdc"
    orange = "#ffe5cc"
    gray = "#efefef"
    red = "#ffe1e1"
    yellow = "#fff4c7"

    draw_box(
        ax,
        (0.02, 0.60),
        0.12,
        0.18,
        "RGB / IR 视频\n组 01、17、21" if language == "zh" else "RGB / IR videos\nGroups 01, 17, 21",
        gray,
    )
    draw_box(
        ax,
        (0.17, 0.60),
        0.17,
        0.18,
        "分辨率自适应\nRGB 双分支\n01 用 v1，\n17/21 用 v3"
        if language == "zh"
        else "Resolution-adaptive\nRGB dual branch\nv1 for 01,\nv3 for 17/21",
        blue,
    )
    draw_box(
        ax,
        (0.37, 0.60),
        0.16,
        0.18,
        "切片检测 + NMS\nYOLOv8n 推理\n640/0.25 或 448/0.6"
        if language == "zh"
        else "Tiled detection + NMS\nYOLOv8n inference\n640/0.25 or 448/0.6",
        blue,
    )
    draw_box(
        ax,
        (0.56, 0.60),
        0.16,
        0.18,
        "分数感知贪心\n关联\n最大间隔 = 3,\n最大距离 = 70"
        if language == "zh"
        else "Score-aware greedy\nassociation\nmax gap = 3,\nmax dist = 70",
        green,
        fontsize=7.7,
    )
    draw_box(
        ax,
        (0.75, 0.60),
        0.20,
        0.18,
        "历史门控运动\n重检测\nR033 -> R034\n研究主线恢复模块"
        if language == "zh"
        else "History-gated motion\nre-detection\nR033 -> R034\nclean recovery block",
        green,
        fontsize=7.9,
    )

    draw_box(
        ax,
        (0.02, 0.14),
        0.15,
        0.19,
        "负消融\nIR 后验验证、\nMOG2、迟滞跟踪"
        if language == "zh"
        else "Negative ablations\nIR late validation,\nMOG2, hysteresis",
        red,
    )
    draw_box(
        ax,
        (0.22, 0.14),
        0.18,
        0.19,
        "若稳定轨迹\n未匹配：\n局部运动搜索"
        if language == "zh"
        else "If a stable track is\nunmatched:\nlocal motion search",
        green,
        fontsize=7.9,
    )
    draw_box(
        ax,
        (0.43, 0.14),
        0.18,
        0.19,
        "按历史残差\n门控候选，并复用\n轨迹框尺度"
        if language == "zh"
        else "Gate candidate by\nhistory residual and\nreuse track-size box",
        green,
        fontsize=7.9,
    )
    draw_box(
        ax,
        (0.64, 0.14),
        0.15,
        0.19,
        "分层评测\n中心、IoU、\n存在性、FPR、\n连续性"
        if language == "zh"
        else "Layered evaluation\ncenter, IoU,\npresence, FPR,\ncontinuity",
        yellow,
        fontsize=7.8,
    )
    draw_box(
        ax,
        (0.82, 0.14),
        0.15,
        0.19,
        "工程分支\nR020 去扩框、\nR023b 桥接、\nR030 框校准"
        if language == "zh"
        else "Engineering branch\nR020 de-expansion,\nR023b bridge,\nR030 box calibration",
        orange,
        fontsize=7.7,
    )

    arrows = [
        ((0.14, 0.69), (0.17, 0.69)),
        ((0.34, 0.69), (0.37, 0.69)),
        ((0.53, 0.69), (0.56, 0.69)),
        ((0.72, 0.69), (0.75, 0.69)),
        ((0.85, 0.60), (0.31, 0.33)),
        ((0.40, 0.24), (0.43, 0.24)),
        ((0.61, 0.24), (0.64, 0.24)),
        ((0.79, 0.24), (0.82, 0.24)),
        ((0.095, 0.60), (0.095, 0.33)),
    ]
    for start, end in arrows:
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops=dict(arrowstyle="-|>", lw=1.2, color="#4a4a4a"),
        )

    ax.text(
        0.27,
        0.40,
        "只有未匹配的稳定轨迹才会触发局部恢复；\n重检测候选绝不会新建轨迹。"
        if language == "zh"
        else "Only unmatched stable tracks trigger local recovery;\nre-detections never start new tracks.",
        fontsize=7.9,
        color="#256d4c",
    )
    ax.text(
        0.60,
        0.37,
        "分层评测把困难片段召回、\n框质量、误警和连续性拆开审计。"
        if language == "zh"
        else "Layered evaluation separates hard-case recall,\nbox quality, false alarms, and continuity.",
        fontsize=7.5,
        color="#7a6500",
    )
    ax.text(
        0.79,
        0.46,
        "研究主线到此结束；\n之后才进入同视频工程分支。"
        if language == "zh"
        else "The clean route ends before the\nengineering-only exact-video branch.",
        fontsize=7.3,
        color="#8a4f08",
    )
    ax.text(
        0.03,
        0.9,
        "端到端流程：双分支 RGB 检测、历史门控恢复与分层评测。"
        if language == "zh"
        else "End-to-end process: dual-branch RGB detection, history-gated recovery, and layered evaluation.",
        fontsize=10,
        weight="bold",
    )

    save_fig(fig, "method_overview", output_dir)


def generate_performance_ladder(language: str, output_dir: Path) -> None:
    ladder_steps = [
        (
            "B1",
            overall_f1(
                "experiments/exp-20260419-continued-rgb-b1-sweep/evals/004_thr10_mina3_maxa300_box48_dist40_gap3_hits3/bbox_metrics.json"
            ),
            "#d0d0d0",
        ),
        (
            "MOG2",
            overall_f1(
                "experiments/exp-20260419-b3-mog2-default/eval_persistent_center30/bbox_metrics.json"
            ),
            "#d0d0d0",
        ),
        (
            "YOLOv1\n切片" if language == "zh" else "YOLOv1",
            overall_f1(
                "experiments/exp-20260419-yolo-infer-v1-fixed-eval/bbox_persistent_center30/bbox_metrics.json"
            ),
            "#8ecae6",
        ),
        (
            "自适应\n双分支" if language == "zh" else "Adaptive\nhybrid",
            overall_f1(
                "experiments/exp-20260419-yolo-infer-hybrid-adaptive-eval/bbox_persistent_center30/bbox_metrics.json"
            ),
            "#5aa9e6",
        ),
        (
            "R009",
            overall_f1(
                "experiments/exp-20260419-r009-score-smooth-eval/bbox_persistent_center30/bbox_metrics.json"
            ),
            "#74c69d",
        ),
        (
            "R010",
            overall_f1(
                "experiments/exp-20260419-r010-hard3-c035_score-eval/bbox_persistent_center30/bbox_metrics.json"
            ),
            "#74c69d",
        ),
        (
            "R033",
            overall_f1(
                "experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_persistent_center30/bbox_metrics.json"
            ),
            "#52b788",
        ),
        (
            "R034",
            overall_f1(
                "experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_persistent_center30/bbox_metrics.json"
            ),
            "#40916c",
        ),
        (
            "R020-\nR017",
            overall_f1(
                "experiments/exp-20260419-r020-r017-boxcalib-balanced-eval/bbox_persistent_center30/bbox_metrics.json"
            ),
            "#f4a261",
        ),
        (
            "R030",
            overall_f1(
                "experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/bbox_persistent_center30/bbox_metrics.json"
            ),
            "#e76f51",
        ),
    ]
    methods = [label for label, _, _ in ladder_steps]
    scores = [score for _, score, _ in ladder_steps]
    colors = [color for _, _, color in ladder_steps]

    fig, ax = plt.subplots(figsize=(10.8, 3.4))
    bars = ax.bar(range(len(methods)), scores, color=colors, edgecolor="#2f2f2f", linewidth=0.7)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("30 px 中心 F1" if language == "zh" else "Center F1 at 30 px")
    ax.set_xticks(range(len(methods)))
    ax.set_xticklabels(methods)
    ax.set_title(
        "从传统基线到最终系统的性能阶梯"
        if language == "zh"
        else "Performance ladder from classical baselines to the final system",
        pad=10,
    )
    ax.grid(axis="y", linestyle="--", alpha=0.25)
    ax.axvspan(7.5, 9.5, color="#fde6d8", alpha=0.32, zorder=0)
    ax.axvline(7.5, color="#9b7e69", linestyle=(0, (4, 2)), linewidth=1.1)

    for idx, label in [
        (1.5, "传统方法" if language == "zh" else "Classical"),
        (4.5, "研究主线" if language == "zh" else "Clean research"),
        (8.25, "部署 / 演示" if language == "zh" else "Deployment / demo"),
    ]:
        ax.text(idx, 1.015, label, ha="center", va="bottom", fontsize=8, color="#4f4f4f")

    for bar, score in zip(bars, scores):
        y = min(score + 0.018, 1.0)
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            y,
            f"{score:.3f}",
            ha="center",
            va="bottom",
            fontsize=7.5,
        )

    ax.text(
        8.5,
        0.07,
        "同视频校准 / 后处理分支\n不可与研究主线直接比较"
        if language == "zh"
        else "Exact-video calibrated / postprocessed\nNot directly comparable to the clean split",
        ha="center",
        va="bottom",
        fontsize=7.2,
        color="#8a4f08",
        bbox=dict(
            boxstyle="round,pad=0.25",
            facecolor="#fff4ec",
            edgecolor="#cf9b72",
            alpha=0.96,
        ),
    )

    save_fig(fig, "performance_ladder", output_dir)


def interval_f1(relpath: str, group: str, interval: str) -> float:
    data = load_json(relpath)
    for item in data["by_interval"]:
        if item["group"] == group and item["interval"] == interval:
            return float(item["f1"])
    raise KeyError(f"Missing interval {group}/{interval} in {relpath}")


def metric_triplet(center_path: str, presence_path: str, iou05_path: str) -> tuple[float, float, float]:
    center = float(load_json(center_path)["overall"]["f1"])
    presence = float(load_json(presence_path)["overall"]["f1"])
    iou05 = float(load_json(iou05_path)["overall"]["f1"])
    return center, presence, iou05


def generate_route_tradeoffs(language: str, output_dir: Path) -> None:
    clean_routes = {
        "R010": (
            *metric_triplet(
                "experiments/exp-20260419-r010-hard3-c035_score-eval/bbox_persistent_center30/bbox_metrics.json",
                "experiments/exp-20260419-r010-hard3-c035_score-eval/presence_persistent/presence_metrics.json",
                "experiments/exp-20260419-r010-hard3-c035_score-eval/bbox_persistent_iou05/bbox_metrics.json",
            ),
            interval_f1(
                "experiments/exp-20260419-r010-hard3-c035_score-eval/bbox_interval_persistent_center30/bbox_interval_metrics.json",
                "17",
                "hard_3",
            ),
        ),
        "R033": (
            *metric_triplet(
                "experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_persistent_center30/bbox_metrics.json",
                "experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/presence_persistent/presence_metrics.json",
                "experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_persistent_iou05/bbox_metrics.json",
            ),
            interval_f1(
                "experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_interval_persistent_center30/bbox_interval_metrics.json",
                "17",
                "hard_3",
            ),
        ),
        "R034": (
            *metric_triplet(
                "experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_persistent_center30/bbox_metrics.json",
                "experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/presence_persistent/presence_metrics.json",
                "experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_persistent_iou05/bbox_metrics.json",
            ),
            interval_f1(
                "experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_interval_persistent_center30/bbox_interval_metrics.json",
                "17",
                "hard_3",
            ),
        ),
    }

    deploy_routes = {
        "R020-R017": metric_triplet(
            "experiments/exp-20260419-r020-r017-boxcalib-balanced-eval/bbox_persistent_center30/bbox_metrics.json",
            "experiments/exp-20260419-r020-r017-boxcalib-balanced-eval/presence_persistent/presence_metrics.json",
            "experiments/exp-20260419-r020-r017-boxcalib-balanced-eval/bbox_persistent_iou05/bbox_metrics.json",
        ),
        "R023b": metric_triplet(
            "experiments/exp-20260420-r023b-r020-r017-global-motionbridge-eval/bbox_persistent_center30/bbox_metrics.json",
            "experiments/exp-20260420-r023b-r020-r017-global-motionbridge-eval/presence_persistent/presence_metrics.json",
            "experiments/exp-20260420-r023b-r020-r017-global-motionbridge-eval/bbox_persistent_iou05/bbox_metrics.json",
        ),
        "R030": metric_triplet(
            "experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/bbox_persistent_center30/bbox_metrics.json",
            "experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/presence_persistent/presence_metrics.json",
            "experiments/exp-20260420-r030-r023b-featureaware-boxcalib-eval/bbox_persistent_iou05/bbox_metrics.json",
        ),
    }

    fig, axes = plt.subplots(1, 2, figsize=(11.2, 3.8), constrained_layout=True)
    clean_metrics = (
        ["中心 F1", "存在性 F1", "IoU@0.5 F1", "hard_3 F1"]
        if language == "zh"
        else ["Center F1", "Presence F1", "IoU@0.5 F1", "hard_3 F1"]
    )
    deploy_metrics = (
        ["中心 F1", "存在性 F1", "IoU@0.5 F1"]
        if language == "zh"
        else ["Center F1", "Presence F1", "IoU@0.5 F1"]
    )
    clean_colors = ["#95d5b2", "#74c69d", "#52b788"]
    deploy_colors = ["#f6bd60", "#f28482", "#e76f51"]

    width = 0.22
    x = range(len(clean_metrics))
    for idx, (name, values) in enumerate(clean_routes.items()):
        axes[0].bar(
            [v + (idx - 1) * width for v in x],
            values,
            width=width,
            label=name,
            color=clean_colors[idx],
            edgecolor="#2f2f2f",
            linewidth=0.6,
        )
    axes[0].set_title("研究主线路线取舍" if language == "zh" else "Clean-route trade-offs")
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(clean_metrics)
    axes[0].set_ylim(0, 1.05)
    axes[0].grid(axis="y", linestyle="--", alpha=0.25)
    axes[0].legend(frameon=False, loc="upper left")

    x2 = range(len(deploy_metrics))
    for idx, (name, values) in enumerate(deploy_routes.items()):
        axes[1].bar(
            [v + (idx - 1) * width for v in x2],
            values,
            width=width,
            label=name,
            color=deploy_colors[idx],
            edgecolor="#2f2f2f",
            linewidth=0.6,
        )
    axes[1].set_title("同视频部署 / 演示取舍" if language == "zh" else "Deployment / demo trade-offs")
    axes[1].set_xticks(list(x2))
    axes[1].set_xticklabels(deploy_metrics)
    axes[1].set_ylim(0, 1.05)
    axes[1].grid(axis="y", linestyle="--", alpha=0.25)
    axes[1].legend(frameon=False, loc="upper left")

    fig.suptitle(
        "按指标区分的路线偏好：R034 在研究主线的中心 F1、存在性 F1 与困难片段召回上最佳；R030 在同视频校准框质量上最佳。"
        if language == "zh"
        else "Metric-specific route preferences: R034 is best for clean center/presence and hard-case recall; R030 is best for exact-video box quality.",
        fontsize=10,
        y=1.04,
    )

    save_fig(fig, "route_tradeoffs", output_dir)


def generate_hard3_gain(language: str, output_dir: Path) -> None:
    routes = ["R010", "R033", "R034"]
    scores = [
        interval_f1(
            "experiments/exp-20260419-r010-hard3-c035_score-eval/bbox_interval_persistent_center30/bbox_interval_metrics.json",
            "17",
            "hard_3",
        ),
        interval_f1(
            "experiments/exp-20260420-r033-history-motion-redetect-tracksize-full-eval/bbox_interval_persistent_center30/bbox_interval_metrics.json",
            "17",
            "hard_3",
        ),
        interval_f1(
            "experiments/exp-20260420-r034-history-gated-motion-redetect-full-eval/bbox_interval_persistent_center30/bbox_interval_metrics.json",
            "17",
            "hard_3",
        ),
    ]
    colors = ["#74c69d", "#52b788", "#2d6a4f"]

    fig, ax = plt.subplots(figsize=(7.8, 3.5))
    bars = ax.bar(routes, scores, color=colors, edgecolor="#2f2f2f", linewidth=0.7)
    ax.set_ylim(0, 0.66)
    ax.set_ylabel("17 组 hard_3 的中心 F1" if language == "zh" else "Center F1 on group 17 hard_3")
    ax.set_title("研究主线困难片段专项对比" if language == "zh" else "Dedicated hard-case comparison on the clean route", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.25)

    for bar, score in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            score + 0.015,
            f"{score:.3f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    ax.annotate(
        "+0.250 绝对提升\n+80.6% 相对提升" if language == "zh" else "+0.250 absolute\n+80.6% relative",
        xy=(2, scores[-1]),
        xytext=(1.1, 0.60),
        textcoords="data",
        arrowprops=dict(arrowstyle="-|>", lw=1.1, color="#2d6a4f"),
        fontsize=8,
        color="#1b4332",
        ha="left",
        va="center",
    )

    save_fig(fig, "hard3_gain", output_dir)


def main() -> None:
    args = parse_args()
    output_dir = resolve_output_dir(args)
    setup_style(args.language)
    generate_method_overview(args.language, output_dir)
    generate_performance_ladder(args.language, output_dir)
    generate_route_tradeoffs(args.language, output_dir)
    generate_hard3_gain(args.language, output_dir)
    print(f"Saved figures to {output_dir}")


if __name__ == "__main__":
    main()
