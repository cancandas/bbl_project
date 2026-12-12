"""Prepare browser-compatible H.264 videos and supplementary diagnostic frames.

Reuses the completed project's real input videos, stabilized outputs, and
existing stabilization modules without altering any experimental results.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Iterable, Tuple

import cv2
import imageio_ffmpeg
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from presentation.backend.stage_outputs import generate_pipeline_stage_outputs
from src.evaluator import compute_trajectory_smoothness
from src.feature_detector import FeatureDetectorConfig, detect_features
from src.stabilizer import StabilizerConfig, stabilize_video
from src.visualizer import draw_feature_points


PROJECT_ROOT = Path(__file__).resolve().parents[2]
WEB_VIDEOS_DIR = PROJECT_ROOT / "presentation" / "web_videos"
SUPP_VIS_DIR = PROJECT_ROOT / "outputs" / "visualizations" / "presentation_extras"


def transcode_to_h264(src: Path, dst: Path, force: bool = False) -> Path:
    """Transcode a video to browser-compatible H.264 (yuv420p, faststart)."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and not force and dst.stat().st_mtime >= src.stat().st_mtime:
        return dst

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(src),
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "22",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-an",
        str(dst),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg transcoding failed for {src}: {res.stderr[-500:]}")
    return dst


def generate_supplementary_frames() -> None:
    """Generate Slide 5 grayscale vs. corners and Slide 9 warping/border figures from real walking1 data."""
    SUPP_VIS_DIR.mkdir(parents=True, exist_ok=True)
    walking_path = PROJECT_ROOT / "data" / "input" / "walking1_shaky.mp4"
    if not walking_path.exists():
        return

    # Run on walking1 using the exact completed pipeline (reproducible)
    cfg = StabilizerConfig(
        smoothing_method="gaussian",
        window_size=15,
        crop_mode="adaptive",
        max_adaptive_crop_ratio=0.12,
        border_mode="black",  # show actual black borders before cropping for Slide 9!
    )
    result = stabilize_video(str(walking_path), config=cfg)

    # Pick frame with large correction to clearly illustrate warping & black border
    corr_mags = np.hypot(result.correction.dx, result.correction.dy)
    idx_warp = int(np.argmax(corr_mags[50:650])) + 50
    orig_bgr = result.original_frames[idx_warp]
    gray = cv2.cvtColor(orig_bgr, cv2.COLOR_BGR2GRAY)
    corners = detect_features(gray, FeatureDetectorConfig())

    # 1. Slide 5: Grayscale original vs. Shi-Tomasi corners
    gray_bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    corners_vis = draw_feature_points(gray_bgr, corners.reshape(-1, 2), color=(0, 230, 255), radius=3)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), dpi=150, facecolor="#0b1120")
    for ax in axes:
        ax.set_facecolor("#0b1120")
        ax.axis("off")
    axes[0].imshow(gray, cmap="gray")
    axes[0].set_title(f"Original Grayscale Frame (t = {idx_warp})", color="#e2e8f0", fontsize=11, fontweight="bold")
    axes[1].imshow(cv2.cvtColor(corners_vis, cv2.COLOR_BGR2RGB))
    axes[1].set_title(f"Detected Shi-Tomasi Corners (N = {len(corners)})", color="#38bdf8", fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(SUPP_VIS_DIR / "slide05_grayscale_vs_corners.png", facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)

    # 2. Slide 9: Original -> Warped (Black Borders) -> Cropped Stabilized
    warped_black = result.warped_uncropped_frames[idx_warp]
    x1, y1, x2, y2 = result.crop_box
    warped_annotated = warped_black.copy()
    cv2.rectangle(warped_annotated, (x1, y1), (x2, y2), (56, 189, 248), 3)
    stab_cropped = result.stabilized_frames[idx_warp]

    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.1), dpi=150, facecolor="#0b1120")
    for ax in axes:
        ax.set_facecolor("#0b1120")
        ax.axis("off")
    axes[0].imshow(cv2.cvtColor(orig_bgr, cv2.COLOR_BGR2RGB))
    axes[0].set_title(f"1. Original Shaky (t = {idx_warp})", color="#e2e8f0", fontsize=10.5, fontweight="bold")
    axes[1].imshow(cv2.cvtColor(warped_annotated, cv2.COLOR_BGR2RGB))
    axes[1].set_title(
        f"2. Warped + Crop Box (dx={result.correction.dx[idx_warp]:+.1f}, dy={result.correction.dy[idx_warp]:+.1f} px)",
        color="#fbbf24",
        fontsize=10.5,
        fontweight="bold",
    )
    axes[2].imshow(cv2.cvtColor(stab_cropped, cv2.COLOR_BGR2RGB))
    axes[2].set_title(
        f"3. Cropped Output ({result.crop_area_lost_pct:.1f}% Area Lost)",
        color="#4ade80",
        fontsize=10.5,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(SUPP_VIS_DIR / "slide09_warp_and_crop.png", facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)

    # 3. Default 11-stage outputs for Slide 4 interactive walkthrough (using walking1)
    stages_dir = SUPP_VIS_DIR / "pipeline_stages"
    stage_payload = generate_pipeline_stage_outputs(
        result=result,
        out_dir=stages_dir,
        url_prefix="/media/visualizations/presentation_extras/pipeline_stages",
    )
    raw_sm = compute_trajectory_smoothness(result.raw_trajectory)
    stab_sm = compute_trajectory_smoothness(result.smoothed_trajectory)
    red_pct = (
        (1.0 - stab_sm.trans_acc_rms / raw_sm.trans_acc_rms) * 100.0
        if raw_sm.trans_acc_rms > 1e-6
        else 0.0
    )
    default_demo = {
        "job_id": "default_walking1",
        "original_url": "/media/web_videos/exp1_walking1_original.mp4",
        "stabilized_url": "/media/web_videos/exp1_walking1_gaussian_w15.mp4",
        "download_url": "/media/web_videos/exp1_walking1_gaussian_w15.mp4",
        "metadata": {
            "filename": "walking1_shaky.mp4 (StabFR Default)",
            "width": result.metadata.width,
            "height": result.metadata.height,
            "fps": round(result.metadata.fps, 2),
            "frame_count": result.metadata.frame_count,
            "duration_sec": round(result.metadata.duration_sec, 2),
        },
        "metrics": {
            "raw_smoothness_rms": round(raw_sm.trans_acc_rms, 3),
            "stabilized_smoothness_rms": round(stab_sm.trans_acc_rms, 3),
            "smoothness_improvement_pct": round(red_pct, 1),
            "crop_area_lost_pct": round(result.crop_area_lost_pct, 2),
            "processing_time_sec": round(result.timings["total_sec"], 2),
            "processing_fps": round(result.timings["processing_fps"], 1),
        },
        "stages": stage_payload,
    }
    (stages_dir / "default_demo.json").write_text(
        json.dumps(default_demo, indent=2), encoding="utf-8"
    )

    # 4. Dataset preview thumbnails for Slide 10
    thumbs: Iterable[Tuple[str, Path]] = [
        ("thumb_walking1.jpg", PROJECT_ROOT / "data" / "input" / "walking1_shaky.mp4"),
        ("thumb_driving1.jpg", PROJECT_ROOT / "data" / "input" / "driving1_shaky.mp4"),
        ("thumb_largeParallax1.jpg", PROJECT_ROOT / "data" / "input" / "largeParallax1_shaky.mp4"),
        ("thumb_synthetic.jpg", PROJECT_ROOT / "data" / "synthetic" / "synthetic_shaky.mp4"),
    ]
    for name, vpath in thumbs:
        if vpath.exists():
            cap = cv2.VideoCapture(str(vpath))
            cap.set(cv2.CAP_PROP_POS_FRAMES, 60)
            ok, frm = cap.read()
            cap.release()
            if ok and frm is not None:
                cv2.imwrite(str(SUPP_VIS_DIR / name), frm)


def prepare_all_web_assets(force: bool = False) -> None:
    """Transcode all project experiment videos to browser H.264 and build extra frames."""
    video_pairs = [
        (PROJECT_ROOT / "data/input/walking1_shaky.mp4", WEB_VIDEOS_DIR / "exp1_walking1_original.mp4"),
        (PROJECT_ROOT / "outputs/stabilized/exp1_walking1_gaussian_w15.mp4", WEB_VIDEOS_DIR / "exp1_walking1_gaussian_w15.mp4"),
        (PROJECT_ROOT / "outputs/stabilized/exp1_walking1_ma_w15.mp4", WEB_VIDEOS_DIR / "exp1_walking1_ma_w15.mp4"),
        (PROJECT_ROOT / "data/input/driving1_shaky.mp4", WEB_VIDEOS_DIR / "exp2_driving1_original.mp4"),
        (PROJECT_ROOT / "outputs/stabilized/exp2_driving1_gaussian_w15.mp4", WEB_VIDEOS_DIR / "exp2_driving1_gaussian_w15.mp4"),
        (PROJECT_ROOT / "outputs/stabilized/exp2_driving1_ma_w15.mp4", WEB_VIDEOS_DIR / "exp2_driving1_ma_w15.mp4"),
        (PROJECT_ROOT / "data/input/largeParallax1_shaky.mp4", WEB_VIDEOS_DIR / "exp3_largeParallax1_original.mp4"),
        (PROJECT_ROOT / "outputs/stabilized/exp3_largeParallax1_gaussian_w15.mp4", WEB_VIDEOS_DIR / "exp3_largeParallax1_gaussian_w15.mp4"),
        (PROJECT_ROOT / "outputs/stabilized/exp3_largeParallax1_ma_w15.mp4", WEB_VIDEOS_DIR / "exp3_largeParallax1_ma_w15.mp4"),
        (PROJECT_ROOT / "data/synthetic/synthetic_shaky.mp4", WEB_VIDEOS_DIR / "exp4_synthetic_original.mp4"),
        (PROJECT_ROOT / "outputs/stabilized/exp4_synthetic_gaussian_w30.mp4", WEB_VIDEOS_DIR / "exp4_synthetic_gaussian_w30.mp4"),
        (PROJECT_ROOT / "outputs/stabilized/exp4_synthetic_ma_w30.mp4", WEB_VIDEOS_DIR / "exp4_synthetic_ma_w30.mp4"),
    ]
    for src, dst in video_pairs:
        if src.exists():
            print(f"Transcoding {src.name} -> {dst.name}")
            transcode_to_h264(src, dst, force=force)

    print("Generating supplementary presentation frames (Slide 5, Slide 9, Slide 10 thumbnails)...")
    generate_supplementary_frames()
    print("All web presentation assets are ready.")


if __name__ == "__main__":
    prepare_all_web_assets()
