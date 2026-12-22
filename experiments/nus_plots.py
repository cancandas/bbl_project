"""Histograms of per-video NUS benchmark scores.

Usage:  python -m experiments.nus_plots [--out-dir outputs/metrics/nus]
Writes  outputs/visualizations/nus/nus_histograms.png
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OURS_COLOR = "#257de0"  # categorical slot 1
INPUT_COLOR = "#f47230"  # categorical slot 2
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
SURFACE = "#ffffff"


def _style(ax: plt.Axes, title: str, xlabel: str) -> None:
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold", color=TEXT, pad=8)
    ax.set_xlabel(xlabel, color=TEXT_2, fontsize=9)
    ax.set_ylabel("Video sayısı", color=TEXT_2, fontsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#bbbbbb")
    ax.tick_params(colors=TEXT_2, labelsize=8)


def _mean_line(ax: plt.Axes, x: float, color: str, label: str, y_frac: float, left: bool = False) -> None:
    ax.axvline(x, color=color, linewidth=1.5, linestyle="--")
    ax.text(x, ax.get_ylim()[1] * y_frac, f"{label}\n{x:.2f} " if left else f" {label}\n {x:.2f}",
            color=TEXT, fontsize=8, va="top", ha="right" if left else "left",
            bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5))


def plot(out_dir: Path, fig_path: Path) -> None:
    df = pd.read_csv(out_dir / "per_video.csv")
    ours_name = next(m for m in df["method"].unique() if m.startswith("ours_"))
    ours = df[df["method"] == ours_name].set_index("video").sort_index()
    inp = df[df["method"] == "input"].set_index("video").sort_index()
    common = ours.index.intersection(inp.index)
    delta = ours.loc[common, "stability"] - inp.loc[common, "stability"]

    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), facecolor=SURFACE)
    fig.suptitle(f"NUS benchmark – video bazında skor dağılımları ({len(ours)} video, yüksek = iyi)",
                 x=0.01, ha="left", fontsize=13, fontweight="bold", color=TEXT)

    # (a) stability: ours vs input, dodged bars on shared bins
    ax = axes[0, 0]
    bins = np.arange(0.30, 1.0001, 0.05)
    c_o, _ = np.histogram(ours["stability"], bins)
    c_i, _ = np.histogram(inp["stability"], bins)
    w = (bins[1] - bins[0]) / 2
    ax.bar(bins[:-1] + w * 0.5, c_i, width=w, color=INPUT_COLOR, edgecolor=SURFACE, linewidth=1,
           label=f"Stabilize edilmemiş giriş (ort. {inp['stability'].mean():.2f}, kesikli çizgi)")
    ax.bar(bins[:-1] + w * 1.5, c_o, width=w, color=OURS_COLOR, edgecolor=SURFACE, linewidth=1,
           label=f"Bizim yöntem (ort. {ours['stability'].mean():.2f}, kesikli çizgi)")
    _style(ax, "(a) Stability skoru: giriş vs bizim yöntem", "Stability score")
    ax.legend(frameon=False, fontsize=8, loc="upper left", labelcolor=TEXT)
    ax.set_ylim(0, max(c_o.max(), c_i.max()) * 1.25)
    ax.axvline(inp["stability"].mean(), color=INPUT_COLOR, linewidth=1.5, linestyle="--")
    ax.axvline(ours["stability"].mean(), color=OURS_COLOR, linewidth=1.5, linestyle="--")

    # (b) per-video stability gain
    ax = axes[0, 1]
    bins_d = np.arange(np.floor(delta.min() * 20) / 20, np.ceil(delta.max() * 20) / 20 + 1e-9, 0.025)
    ax.hist(delta, bins=bins_d, color=OURS_COLOR, edgecolor=SURFACE, linewidth=1)
    ax.axvline(0, color=TEXT_2, linewidth=1)
    _style(ax, "(b) Stability kazancı (bizim − giriş), video başına", "ΔStability")
    improved = int((delta > 0).sum())
    ax.text(0.98, 0.95, f"İyileşen: {improved}/{len(delta)} video\nOrtalama Δ: {delta.mean():+.3f}\n"
            f"Medyan Δ: {delta.median():+.3f}", transform=ax.transAxes, ha="right", va="top",
            fontsize=9, color=TEXT)

    # (c) cropping ratio
    ax = axes[1, 0]
    ax.hist(ours["cropping_ratio"], bins=np.arange(0.5, 1.0001, 0.025), color=OURS_COLOR,
            edgecolor=SURFACE, linewidth=1)
    _style(ax, "(c) Cropping ratio (bizim yöntem)", "Cropping ratio")
    _mean_line(ax, ours["cropping_ratio"].mean(), TEXT_2, "Ortalama", 0.97, left=True)
    ax.text(0.70, ax.get_ylim()[1] * 0.80, "kenar başına %15\nkırpma sınırı (≈0.70)", ha="center",
            fontsize=8, color=TEXT_2)

    # (d) distortion
    ax = axes[1, 1]
    ax.hist(ours["distortion"], bins=np.arange(0.90, 1.0001, 0.005), color=OURS_COLOR,
            edgecolor=SURFACE, linewidth=1)
    _style(ax, "(d) Distortion value (bizim yöntem)", "Distortion value")
    ax.set_xlim(0.90, 1.002)
    _mean_line(ax, ours["distortion"].mean(), TEXT_2, "Ortalama", 0.97, left=True)

    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_path, dpi=150, facecolor=SURFACE)
    print(f"Saved: {fig_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="outputs/metrics/nus")
    ap.add_argument("--fig", default="outputs/visualizations/nus/nus_histograms.png")
    args = ap.parse_args()
    plot(Path(args.out_dir), Path(args.fig))


if __name__ == "__main__":
    main()
