"""Build the combined NUS comparison report (Markdown) from benchmark CSVs.

Usage:  python -m experiments.nus_report [--out-dir outputs/metrics/nus]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from experiments.benchmark_nus import PUBLISHED_NUS_RESULTS, PUBLISHED_SOURCE

CATEGORY_ORDER = ["Regular", "QuickRotation", "Zooming", "Parallax", "Crowd", "Running"]


def _fmt(x: float) -> str:
    return "-" if pd.isna(x) else f"{x:.2f}"


BUNDLED_PUBLISHED = next(r for r in PUBLISHED_NUS_RESULTS if r[0].startswith("Bundled"))


def _means(df: pd.DataFrame, method: str) -> pd.Series:
    return df[df["method"] == method][["cropping_ratio", "distortion", "stability"]].mean()


def build_report(out_dir: Path, dataset_label: str = "", compare_dir: Path | None = None,
                 compare_label: str = "") -> str:
    per_video = pd.read_csv(out_dir / "per_video.csv")
    ours_method = next(m for m in per_video["method"].unique() if m.startswith("ours_"))
    ours = per_video[per_video["method"] == ours_method]
    inp = per_video[per_video["method"] == "input"]

    # ---- Table 1: combined comparison --------------------------------------------
    rows = [(n, t, c, d, s, "FuSta Tablo 2") for n, t, c, d, s in PUBLISHED_NUS_RESULTS]
    rows.append(("**Bizim yöntem** (Shi-Tomasi + PyrLK + RANSAC + Gaussian w=15)",
                 "klasik (2D benzerlik)", ours["cropping_ratio"].mean(), ours["distortion"].mean(),
                 ours["stability"].mean(), f"bu repo, {len(ours)} video"))
    rows.append(("Stabilize edilmemiş giriş (referans)", "-", inp["cropping_ratio"].mean(),
                 inp["distortion"].mean(), inp["stability"].mean(), f"bu repo, {len(inp)} video"))
    table1 = pd.DataFrame(rows, columns=["Yöntem", "Tür", "C", "D", "S", "Kaynak"])

    lines = [
        "# NUS Benchmark Sonuçları",
        "",
        f"Veri seti: NUS (Liu et al., SIGGRAPH 2013){', ' + dataset_label if dataset_label else ''}, "
        f"{ours['category'].nunique()} kategori, {len(ours)} video. Metrikler DIFRINT protokolüyle hesaplandı "
        "(`src/benchmark_metrics.py`). Tüm metriklerde yüksek değer daha iyi.",
        "",
        "## Tablo 1: Yayınlanmış yöntemlerle birleşik karşılaştırma (NUS ortalaması)",
        "",
        "| Yöntem | Tür | Cropping ↑ | Distortion ↑ | Stability ↑ | Kaynak |",
        "|---|---|---|---|---|---|",
    ]
    for r in table1.itertuples(index=False):
        lines.append(f"| {r[0]} | {r[1]} | {_fmt(r[2])} | {_fmt(r[3])} | {_fmt(r[4])} | {r[5]} |")

    # ranking among published methods + ours (rounded to 2 decimals like the paper)
    rank_rows = [(n, round(c, 2), round(d, 2), round(s, 2)) for n, _, c, d, s, _ in rows[:-1]]
    lines += ["", "Sıralama (yayınlanmış 7 yöntem + bizim, 2 basamağa yuvarlanmış):", ""]
    for key, idx in (("Cropping", 1), ("Distortion", 2), ("Stability", 3)):
        ours_val = rank_rows[-1][idx]
        better = sum(1 for r in rank_rows[:-1] if r[idx] > ours_val)
        ties = sum(1 for r in rank_rows[:-1] if r[idx] == ours_val)
        tie_txt = f", {ties} yöntemle eşit" if ties else ""
        lines.append(f"- {key}: {better + 1}. sıra / {len(rank_rows)}{tie_txt}")

    # ---- Calibration: Bundled Paths released outputs re-measured ----------------
    if "bundled_official" in set(per_video["method"]):
        b = per_video[per_video["method"] == "bundled_official"]
        bm = b[["cropping_ratio", "distortion", "stability"]].mean()
        pub = dict(zip(("cropping_ratio", "distortion", "stability"), BUNDLED_PUBLISHED[2:]))
        lines += [
            "",
            "## Kalibrasyon: Bundled Camera Paths çıktıları bizim metrik koduyla",
            "",
            "Yazarların veri setiyle birlikte yayımladığı Bundled Paths çıktı videoları (`*stb.avi`) "
            "bizim metrik koduyla ölçüldü ve FuSta Tablo 2'deki Bundled değerleriyle karşılaştırıldı. "
            "Değerler tutarsa hem veri hem metrik kodu doğrulanmış olur.",
            "",
            "| | Cropping | Distortion | Stability |",
            "|---|---|---|---|",
            f"| FuSta Tablo 2 (yayınlanmış) | {pub['cropping_ratio']:.2f} | {pub['distortion']:.2f} | {pub['stability']:.2f} |",
            f"| Bizim ölçüm ({len(b)} video) | {bm['cropping_ratio']:.3f} | {bm['distortion']:.3f} | {bm['stability']:.3f} |",
            f"| Fark | {bm['cropping_ratio'] - pub['cropping_ratio']:+.3f} | "
            f"{bm['distortion'] - pub['distortion']:+.3f} | {bm['stability'] - pub['stability']:+.3f} |",
            "",
            f"Çıktılar girişe göre ortalama {b['frame_offset'].mean():.2f} kare kaydırılmış "
            f"(otomatik hizalandı); {int((b['output_frames'] < b['input_frames']).sum())} videoda "
            "çıktı girişten kısa, ölçüm ortak kısımda yapıldı.",
        ]

    # ---- Before / after: other copy of the dataset -------------------------------
    if compare_dir is not None and (compare_dir / "per_video.csv").exists():
        prev = pd.read_csv(compare_dir / "per_video.csv")
        prev_ours = next(m for m in prev["method"].unique() if m.startswith("ours_"))
        lines += [
            "",
            f"## Veri kopyasının etkisi: {compare_label or compare_dir} → {dataset_label or out_dir}",
            "",
            "| | Video | Cropping | Distortion | Stability |",
            "|---|---|---|---|---|",
        ]
        for lbl, df, meth in ((f"Bizim yöntem – {compare_label}", prev, prev_ours),
                              (f"Bizim yöntem – {dataset_label}", per_video, ours_method),
                              (f"Giriş – {compare_label}", prev, "input"),
                              (f"Giriş – {dataset_label}", per_video, "input")):
            m = _means(df, meth)
            lines.append(f"| {lbl} | {int((df['method'] == meth).sum())} | {m['cropping_ratio']:.3f} | "
                         f"{m['distortion']:.3f} | {m['stability']:.3f} |")

    # ---- Table 2: per category ---------------------------------------------------
    lines += [
        "",
        "## Tablo 2: Bizim yöntemin kategori bazında sonuçları",
        "",
        "| Kategori | Video | Cropping ↑ | Distortion ↑ | Stability ↑ | S (öteleme) | S (dönme) | Giriş Stability | ΔS |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    cats = [c for c in CATEGORY_ORDER if c in set(ours["category"])] + sorted(
        set(ours["category"]) - set(CATEGORY_ORDER))
    for cat in cats:
        o = ours[ours["category"] == cat]
        i = inp[inp["category"] == cat]
        s_in = i["stability"].mean() if len(i) else float("nan")
        lines.append(
            f"| {cat} | {len(o)} | {_fmt(o['cropping_ratio'].mean())} | {_fmt(o['distortion'].mean())} | "
            f"{_fmt(o['stability'].mean())} | {_fmt(o['stability_translation'].mean())} | "
            f"{_fmt(o['stability_rotation'].mean())} | {_fmt(s_in)} | {o['stability'].mean() - s_in:+.2f} |"
        )
    lines.append(
        f"| **Ortalama (videolar)** | {len(ours)} | {_fmt(ours['cropping_ratio'].mean())} | "
        f"{_fmt(ours['distortion'].mean())} | {_fmt(ours['stability'].mean())} | "
        f"{_fmt(ours['stability_translation'].mean())} | {_fmt(ours['stability_rotation'].mean())} | "
        f"{_fmt(inp['stability'].mean())} | {ours['stability'].mean() - inp['stability'].mean():+.2f} |"
    )
    cat_mean = ours.groupby("category")[["cropping_ratio", "distortion", "stability"]].mean().mean()
    lines.append(
        f"| **Ortalama (kategoriler)** | - | {_fmt(cat_mean['cropping_ratio'])} | "
        f"{_fmt(cat_mean['distortion'])} | {_fmt(cat_mean['stability'])} | | | | |"
    )

    fps = ours["processing_fps"].dropna()
    skipped = int(ours["skipped_pairs_crop"].sum() + ours["skipped_pairs_stability"].sum())
    lines += [
        "",
        "## Notlar",
        "",
        f"- Yayınlanmış değerler: {PUBLISHED_SOURCE}. Bu makale kategori bazında değer vermiyor, "
        "o yüzden kıyas yalnızca ortalama üzerinden yapılabiliyor. FuSta'nın ortalamayı videolar "
        "üzerinden mi kategoriler üzerinden mi aldığı belirtilmemiş; Tablo 1'de video ortalaması kullanıldı.",
        "- Distortion metriği homografinin anizotropik ölçeklenmesini ölçer. Bizim yöntem yalnızca "
        "2D benzerlik dönüşümü (öteleme + dönme, eşit ölçek) uyguladığı için yapısal olarak ~1.00 çıkar; "
        "mesh / homografi tabanlı yöntemlerle bu sütunda kıyas avantajlıdır ama yöntemin "
        "paralaks gibi durumları modelleyemediğinin de bir yansımasıdır.",
        "- Cropping: bizim yöntem kırpıp orijinal çözünürlüğe büyütüyor (adaptive crop, kenar başına "
        "en fazla %15). DIFRINT / FuSta full-frame yöntemler olduğu için 1.00 alıyor.",
        f"- Homografi kestirilemeyen ve atlanan kare çifti sayısı (toplam): {skipped}.",
    ]
    if len(fps):
        lines.append(f"- İşleme hızı (metrik hesabı hariç): ortalama {fps.mean():.0f} FPS (CPU).")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="outputs/metrics/nus")
    ap.add_argument("--dataset-label", default="")
    ap.add_argument("--compare-dir", default=None)
    ap.add_argument("--compare-label", default="")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out_dir = Path(args.out_dir)
    report = build_report(out_dir, args.dataset_label,
                          Path(args.compare_dir) if args.compare_dir else None, args.compare_label)
    path = out_dir / "nus_benchmark_report.md"
    path.write_text(report, encoding="utf-8")
    print(report)
    print(f"Saved: {path}")


if __name__ == "__main__":
    main()
