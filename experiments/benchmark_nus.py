"""Benchmark: NUS Video Stabilization Dataset (Liu et al., SIGGRAPH 2013).

Runs the classical pipeline on every video of a benchmark dataset folder,
computes the standard Cropping / Distortion / Stability metrics with the
DIFRINT protocol (see ``src/benchmark_metrics.py``) and compares the averages
with numbers published by other methods on the same dataset.

Expected layout (one sub-folder per category, any nesting below it)::

    data/nus/
        Regular/0.avi, 1.avi, ...
        QuickRotation/...
        Zooming/...
        Parallax/...
        Crowd/...
        Running/...

Results are appended video by video to ``outputs/metrics/nus/per_video.csv`` so
an interrupted run can be resumed.
"""

from __future__ import annotations

import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple

import pandas as pd

import cv2
import numpy as np

from src.benchmark_metrics import compute_benchmark_metrics
from src.stabilizer import StabilizerConfig, analyze_video_motion, apply_smoothing_and_warp
from src.video_reader import read_video

VIDEO_EXTENSIONS = (".avi", ".mp4", ".mov", ".mkv", ".m4v")

# Published NUS averages, copied from FuSta (Liu et al., ICCV 2021,
# "Hybrid Neural Fusion for Full-frame Video Stabilization", Table 2, NUS block).
# All metrics computed with the DIFRINT protocol; higher is better.
PUBLISHED_NUS_RESULTS = [
    # (method, type, cropping, distortion, stability)
    ("Bundled Camera Paths (Liu et al., 2013)", "classical (mesh-based)", 0.84, 0.93, 0.89),
    ("L1Stabilizer (ref. [18] in FuSta)", "classical (L1-optimal paths)", 0.74, 0.92, 0.89),
    ("Adobe Premiere Pro 2020 Warp Stabilizer", "commercial", 0.74, 0.82, 0.87),
    ("Yu & Ramamoorthi (2020)", "deep learning", 0.86, 0.91, 0.85),
    ("StabNet (Wang et al., 2018)", "deep learning (online)", 0.66, 0.88, 0.82),
    ("DIFRINT (Choi & Kweon, 2020)", "deep learning (full-frame)", 1.00, 0.96, 0.83),
    ("FuSta (Liu et al., 2021)", "deep learning (full-frame)", 1.00, 0.96, 0.85),
]
PUBLISHED_SOURCE = "FuSta, ICCV 2021, Table 2 (arXiv:2102.06205)"


def discover_videos(dataset_dir: Path, exclude: Sequence[str] = ()) -> List[Path]:
    """List all video files under ``dataset_dir`` (sorted, case-insensitive excludes)."""
    vids = [
        p
        for p in dataset_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS
    ]
    if exclude:
        low = [e.lower() for e in exclude]
        vids = [p for p in vids if not any(e in str(p.relative_to(dataset_dir)).lower() for e in low)]
    return sorted(vids)


def _category(video: Path, dataset_dir: Path) -> str:
    rel = video.relative_to(dataset_dir)
    return rel.parts[0] if len(rel.parts) > 1 else "all"


def _row(video_id: str, category: str, method: str, m, sec: float, fps: Optional[float]) -> dict:
    return {
        "video": video_id,
        "category": category,
        "method": method,
        "cropping_ratio": m.cropping_ratio,
        "cropping_ratio_min": m.cropping_ratio_min,
        "distortion": m.distortion,
        "stability": m.stability,
        "stability_translation": m.stability_translation,
        "stability_rotation": m.stability_rotation,
        "num_frames": m.num_frames,
        "skipped_pairs_crop": m.skipped_pairs_crop,
        "skipped_pairs_stability": m.skipped_pairs_stability,
        "metric_sec": sec,
        "processing_fps": fps,
        "frame_offset": None,  # only set for external (released) outputs
        "input_frames": None,
        "output_frames": None,
    }


def summarize(per_video: pd.DataFrame) -> pd.DataFrame:
    """Per-category means plus two overall averages (over videos / over categories)."""
    cols = ["cropping_ratio", "distortion", "stability", "stability_translation", "stability_rotation"]
    by_cat = per_video.groupby(["method", "category"])[cols].mean().reset_index()
    by_cat["videos"] = per_video.groupby(["method", "category"]).size().values
    over_videos = per_video.groupby("method")[cols].mean().reset_index()
    over_videos["category"] = "AVERAGE (over videos)"
    over_videos["videos"] = per_video.groupby("method").size().values
    over_cats = by_cat.groupby("method")[cols].mean().reset_index()
    over_cats["category"] = "AVERAGE (over categories)"
    over_cats["videos"] = over_videos["videos"].values
    return pd.concat([by_cat, over_videos, over_cats], ignore_index=True)


def comparison_table(per_video: pd.DataFrame, ours_method: str) -> pd.DataFrame:
    """Our overall averages next to the published results."""
    rows = [
        {"method": name, "type": kind, "cropping_ratio": c, "distortion": d, "stability": s,
         "source": PUBLISHED_SOURCE}
        for name, kind, c, d, s in PUBLISHED_NUS_RESULTS
    ]
    externals = [m for m in per_video["method"].unique() if m not in (ours_method, "input")]
    for method, label, kind in (
        (ours_method, "Ours: Shi-Tomasi + PyrLK + RANSAC + Gaussian", "classical (2D similarity)"),
        *[(m, f"{m} (released outputs, re-measured)", "external outputs") for m in externals],
        ("input", "Unstabilized input (reference point)", "-"),
    ):
        sub = per_video[per_video["method"] == method]
        if sub.empty:
            continue
        rows.append({
            "method": label,
            "type": kind,
            "cropping_ratio": round(float(sub["cropping_ratio"].mean()), 2),
            "distortion": round(float(sub["distortion"].mean()), 2),
            "stability": round(float(sub["stability"].mean()), 2),
            "source": f"this repo ({len(sub)} videos, same metric protocol)",
        })
    return pd.DataFrame(rows)


def estimate_frame_offset(
    inp: List[np.ndarray], out: List[np.ndarray], max_offset: int = 3, samples: int = 5
) -> int:
    """Offset k such that output frame j shows input frame j + k (released results
    of other methods sometimes drop a few leading frames). Chosen by the total
    number of SIFT/RANSAC inliers over a few evenly spaced frames."""
    n = min(len(out), len(inp) - max_offset)
    if n < 10:
        return 0
    sift = cv2.SIFT_create()
    bf = cv2.BFMatcher()
    gray = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) if f.ndim == 3 else f  # noqa: E731
    idx = np.linspace(n * 0.2, n * 0.8, samples).astype(int)
    scores = np.zeros(max_offset + 1)
    for j in idx:
        ko, do = sift.detectAndCompute(gray(out[j]), None)
        if do is None:
            continue
        for k in range(max_offset + 1):
            ki, di = sift.detectAndCompute(gray(inp[j + k]), None)
            if di is None:
                continue
            good = [p[0] for p in bf.knnMatch(di, do, k=2)
                    if len(p) == 2 and p[0].distance < 0.7 * p[1].distance]
            if len(good) < 10:
                continue
            _, mask = cv2.findHomography(np.float32([ki[m.queryIdx].pt for m in good]),
                                         np.float32([ko[m.trainIdx].pt for m in good]),
                                         cv2.RANSAC, 5.0)
            scores[k] += 0 if mask is None else int(mask.sum())
    return int(np.argmax(scores))


def _process_video(job: tuple) -> Tuple[List[dict], List[str], Optional[str]]:
    """Stabilize one video and score it (runs in a worker process)."""
    path, vid, cat, cfg, ours, need_ours, need_input, externals = job
    rows: List[dict] = []
    log: List[str] = []
    try:
        color, gray, meta = read_video(path, process_width=cfg.process_width)
        if need_ours:
            est, raw, diags, timings = analyze_video_motion(color, gray, meta, cfg)
            res = apply_smoothing_and_warp(color, meta, est, raw, diags, timings, cfg)
            res.warped_uncropped_frames.clear()  # free memory early
            t0 = time.perf_counter()
            m = compute_benchmark_metrics(color, res.stabilized_frames)
            rows.append(_row(vid, cat, ours, m, time.perf_counter() - t0, res.timings["processing_fps"]))
            log.append(f"    ours : C={m.cropping_ratio:.3f} D={m.distortion:.3f} S={m.stability:.3f}")
            del res
        if need_input:
            t0 = time.perf_counter()
            m = compute_benchmark_metrics(color, color)
            rows.append(_row(vid, cat, "input", m, time.perf_counter() - t0, None))
            log.append(f"    input: S={m.stability:.3f}")
        for name, ext_path in externals:
            ext_frames, _, _ = read_video(ext_path)
            off = estimate_frame_offset(color, ext_frames)
            n = min(len(ext_frames), len(color) - off)
            t0 = time.perf_counter()
            m = compute_benchmark_metrics(color[off:off + n], ext_frames[:n])
            row = _row(vid, cat, name, m, time.perf_counter() - t0, None)
            row.update({"frame_offset": off, "input_frames": len(color), "output_frames": len(ext_frames)})
            rows.append(row)
            log.append(f"    {name}: C={m.cropping_ratio:.3f} D={m.distortion:.3f} S={m.stability:.3f} "
                       f"(offset {off}, {n}/{len(color)} frames)")
            del ext_frames
    except Exception as exc:  # keep going; the caller records the failure
        return [], log, f"{type(exc).__name__}: {exc}"
    return rows, log, None


def run_nus_benchmark(
    dataset_dir: str | Path = "data/nus",
    out_dir: str | Path = "outputs/metrics/nus",
    config: Optional[StabilizerConfig] = None,
    exclude: Iterable[str] = (),
    limit: Optional[int] = None,
    evaluate_input: bool = True,
    workers: int = 1,
    external_methods: Optional[dict] = None,
) -> pd.DataFrame:
    """Run the full benchmark and write per-video, summary and comparison CSVs.

    ``external_methods`` maps a method name to a folder holding another method's
    stabilized outputs with the same relative paths as the inputs (e.g. the
    Bundled Camera Paths results released with NUS); they are scored with the
    same metric code."""
    dataset_dir = Path(dataset_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = config or StabilizerConfig(max_adaptive_crop_ratio=0.12, border_mode="replicate")
    ours = f"ours_{cfg.smoothing_method}_w{cfg.window_size}"

    videos = discover_videos(dataset_dir, tuple(exclude))
    if not videos:
        raise FileNotFoundError(f"No videos found under {dataset_dir}")
    if limit is not None:
        videos = videos[:limit]

    per_video_path = out_dir / "per_video.csv"
    done = set()
    if per_video_path.exists():
        prev = pd.read_csv(per_video_path)
        done = set(zip(prev["video"], prev["method"]))

    print("=" * 72)
    print(f"NUS benchmark: {len(videos)} videos under {dataset_dir} | method: {ours}")
    print("=" * 72)

    jobs = []
    for video in videos:
        vid = str(video.relative_to(dataset_dir)).replace("\\", "/")
        need_ours = (vid, ours) not in done
        need_input = evaluate_input and (vid, "input") not in done
        externals = []
        for name, ext_dir in (external_methods or {}).items():
            ext_path = Path(ext_dir) / video.relative_to(dataset_dir)
            if (vid, name) not in done and ext_path.exists():
                externals.append((name, str(ext_path)))
        if need_ours or need_input or externals:
            jobs.append((str(video), vid, _category(video, dataset_dir), cfg, ours, need_ours,
                         need_input, externals))
    print(f"{len(jobs)} videos to process ({len(videos) - len(jobs)} already done), workers={workers}")

    def _store(k: int, vid: str, rows: List[dict], log: List[str], err: Optional[str]) -> None:
        print(f"[{k}/{len(jobs)}] {vid}", flush=True)
        for line in log:
            print(line, flush=True)
        if err is not None:
            print(f"    FAILED: {err}", flush=True)
            with open(out_dir / "failures.txt", "a", encoding="utf-8") as fh:
                fh.write(f"{vid}\t{err}\n")
            return
        pd.DataFrame(rows).to_csv(
            per_video_path, mode="a", header=not per_video_path.exists(), index=False
        )

    if workers <= 1:
        for k, job in enumerate(jobs, 1):
            _store(k, job[1], *_process_video(job))
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(_process_video, job): job[1] for job in jobs}
            for k, fut in enumerate(as_completed(futures), 1):
                _store(k, futures[fut], *fut.result())

    per_video = pd.read_csv(per_video_path)
    summary = summarize(per_video)
    summary.to_csv(out_dir / "summary_by_category.csv", index=False)
    comp = comparison_table(per_video, ours)
    comp.to_csv(out_dir / "comparison_with_published.csv", index=False)

    print("\nComparison on NUS (higher is better):")
    print(comp[["method", "cropping_ratio", "distortion", "stability"]].to_string(index=False))
    print(f"\nSaved: {per_video_path}, summary_by_category.csv, comparison_with_published.csv")
    return comp
