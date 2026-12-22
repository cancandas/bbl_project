"""Our NUS averages added to FuSta's published NUS comparison (Table 2).

Usage:  python -m experiments.nus_comparison_plot [--out-dir outputs/metrics/nus]
Writes  outputs/visualizations/nus/nus_vs_published.png
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from experiments.benchmark_nus import PUBLISHED_NUS_RESULTS  # noqa: E402

OURS_COLOR = "#257de0"  # categorical slot 1
INPUT_COLOR = "#f47230"  # categorical slot 2
PUBLISHED_COLOR = "#8c8c8c"
REMEASURED_COLOR = "#00b894"  # categorical slot 3
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
SURFACE = "#ffffff"

SHORT_NAMES = {
    "Bundled Camera Paths (Liu et al., 2013)": "Bundled Paths (2013)",
    "L1Stabilizer (ref. [18] in FuSta)": "L1Stabilizer",
    "Adobe Premiere Pro 2020 Warp Stabilizer": "Adobe Warp Stabilizer",
    "Yu & Ramamoorthi (2020)": "Yu & Ramamoorthi (2020)",
    "StabNet (Wang et al., 2018)": "StabNet (2018)",
    "DIFRINT (Choi & Kweon, 2020)": "DIFRINT (2020)",
    "FuSta (Liu et al., 2021)": "FuSta (2021)",
}


def build_rows(out_dir: Path) -> pd.DataFrame:
    rows = [
        {"name": SHORT_NAMES.get(n, n), "kind": "published", "C": c, "D": d, "S": s}
        for n, _, c, d, s in PUBLISHED_NUS_RESULTS
    ]
    df = pd.read_csv(out_dir / "per_video.csv")
    ours_name = next(m for m in df["method"].unique() if m.startswith("ours_"))
    for method, name, kind in ((ours_name, "Bizim yöntem", "ours"),
                               ("bundled_official", "Bundled Paths – bizim ölçüm", "remeasured"),
                               ("input", "Stabilize edilmemiş giriş", "input")):
        sub = df[df["method"] == method]
        if sub.empty:
            continue
        rows.append({"name": name, "kind": kind, "C": sub["cropping_ratio"].mean(),
                     "D": sub["distortion"].mean(), "S": sub["stability"].mean()})
    out = pd.DataFrame(rows)
    # Order rows by stability (best on top); the input reference always last.
    pub_ours = out[out["kind"] != "input"].sort_values(["S", "C"], ascending=[True, True])
    return pd.concat([out[out["kind"] == "input"], pub_ours], ignore_index=True)


def plot(out_dir: Path, fig_path: Path, footnote: str = "") -> None:
    rows = build_rows(out_dir)
    n_videos = len(pd.read_csv(out_dir / "per_video.csv").query("method == 'input'"))
    colors = {"published": PUBLISHED_COLOR, "ours": OURS_COLOR, "input": INPUT_COLOR,
              "remeasured": REMEASURED_COLOR}
    has_remeasured = (rows["kind"] == "remeasured").any()

    fig, axes = plt.subplots(1, 3, figsize=(15, 6.2), sharey=True, facecolor=SURFACE)
    panels = [("S", "Stability ↑"), ("C", "Cropping ratio ↑"), ("D", "Distortion ↑")]
    y = range(len(rows))
    for ax, (col, title) in zip(axes, panels):
        for yi, r in zip(y, rows.itertuples(index=False)):
            val = getattr(r, col)
            color = colors[r.kind]
            ax.hlines(yi, 0.6, val, color=GRID, linewidth=2, zorder=1)
            ax.scatter(val, yi, s=110 if r.kind == "ours" else 70, color=color,
                       edgecolor=SURFACE, linewidth=2, zorder=3)
            weight = "bold" if r.kind == "ours" else "normal"
            ax.text(val + 0.008, yi, f"{val:.2f}", va="center", ha="left", fontsize=9,
                    color=TEXT, fontweight=weight)
        ax.set_xlim(0.6, 1.06)
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=TEXT, pad=8)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color("#bbbbbb")
        ax.tick_params(colors=TEXT_2, labelsize=9, left=False)
        # separator above the input reference row
        ax.axhline(0.5, color="#bbbbbb", linewidth=0.8, linestyle=":")

    axes[0].set_yticks(list(y))
    axes[0].set_yticklabels(rows["name"], fontsize=10, color=TEXT)
    for lbl, kind in zip(axes[0].get_yticklabels(), rows["kind"]):
        if kind == "ours":
            lbl.set_fontweight("bold")
        elif kind == "input":
            lbl.set_color(TEXT_2)

    fig.suptitle("NUS benchmark: FuSta (ICCV 2021) Tablo 2'deki yöntemler + bizim yöntem",
                 x=0.01, ha="left", fontsize=14, fontweight="bold", color=TEXT)
    fig.text(0.01, 0.925,
             "Gri: FuSta Tablo 2'den alınan değerler   ·   Mavi: bizim yöntem (bu repo, "
             f"{n_videos} video, DIFRINT protokolü)   ·   "
             + ("Yeşil: Bundled Paths'in yayımlanmış çıktıları, bizim kodla ölçüldü (kalibrasyon)   ·   "
                if has_remeasured else "")
             + "Turuncu: hiç stabilize edilmemiş giriş (referans)",
             fontsize=9.5, color=TEXT_2)
    if footnote:
        fig.text(0.01, 0.015, footnote, fontsize=8.5, color=TEXT_2, wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.91))
    fig_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_path, dpi=150, facecolor=SURFACE)
    print(f"Saved: {fig_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="outputs/metrics/nus")
    ap.add_argument("--fig", default="outputs/visualizations/nus/nus_vs_published.png")
    ap.add_argument("--footnote", default="")
    args = ap.parse_args()
    plot(Path(args.out_dir), Path(args.fig), args.footnote)


if __name__ == "__main__":
    main()
