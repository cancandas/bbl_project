"""Centralized data manifest auto-discovering real project outputs and metrics."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from src.video_reader import inspect_video


PROJECT_ROOT = Path(__file__).resolve().parents[2]
METRICS_DIR = PROJECT_ROOT / "outputs" / "metrics"
VIS_DIR = PROJECT_ROOT / "outputs" / "visualizations"
WEB_VIDEOS_DIR = PROJECT_ROOT / "presentation" / "web_videos"


def _read_csv_records(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    df = pd.read_csv(path)
    # Replace NaN with None for valid JSON serialization
    return df.where(pd.notnull(df), None).to_dict(orient="records")


def _url_if_exists(rel_static_prefix: str, file_path: Path) -> str | None:
    if file_path.exists():
        return f"{rel_static_prefix}/{file_path.name}"
    return None


def _video_info(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {"available": False}
    meta = inspect_video(path)
    return {
        "available": True,
        "width": meta.width,
        "height": meta.height,
        "fps": round(meta.fps, 2),
        "frame_count": meta.frame_count,
        "duration_sec": round(meta.duration_sec, 2),
    }


def build_manifest() -> Dict[str, Any]:
    """Assemble a complete JSON-serializable manifest of actual project data."""
    experiments = [
        {
            "id": "exp1_walking1",
            "title": "Experiment 1 — Walking #1",
            "category": "Handheld Walking",
            "dataset": "StabFR (Full-Reference, 2018)",
            "description": "Rhythmic handheld footstep bounce combined with slow lateral pan in an outdoor park scene.",
            "caption": "Gaussian smoothing (W=15) eliminates 91.7% of translational acceleration while preserving the intentional walking path.",
            "primary_method": "Gaussian (W=15)",
            "video_meta": _video_info(PROJECT_ROOT / "data/input/walking1_shaky.mp4"),
            "videos": {
                "original": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp1_walking1_original.mp4"),
                "gaussian": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp1_walking1_gaussian_w15.mp4"),
                "moving_average": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp1_walking1_ma_w15.mp4"),
            },
            "visualizations": {
                "features": _url_if_exists("/media/visualizations/exp1_walking1", VIS_DIR / "exp1_walking1/01_feature_detection.png"),
                "harris_compare": _url_if_exists("/media/visualizations/exp1_walking1", VIS_DIR / "exp1_walking1/01b_shi_tomasi_vs_harris.png"),
                "optical_flow": _url_if_exists("/media/visualizations/exp1_walking1", VIS_DIR / "exp1_walking1/02_optical_flow.png"),
                "ransac": _url_if_exists("/media/visualizations/exp1_walking1", VIS_DIR / "exp1_walking1/03_ransac_inliers_outliers.png"),
                "trajectory": _url_if_exists("/media/visualizations/exp1_walking1", VIS_DIR / "exp1_walking1/04_trajectory_gaussian.png"),
                "smoothing_compare": _url_if_exists("/media/visualizations/exp1_walking1", VIS_DIR / "exp1_walking1/05_smoothing_comparison.png"),
                "interframe_motion": _url_if_exists("/media/visualizations/exp1_walking1", VIS_DIR / "exp1_walking1/06_interframe_motion.png"),
                "four_panel": _url_if_exists("/media/visualizations/exp1_walking1", VIS_DIR / "exp1_walking1/07_four_panel_overview.png"),
            },
            "thumbnail": _url_if_exists("/media/visualizations/presentation_extras", VIS_DIR / "presentation_extras/thumb_walking1.jpg"),
            "metrics": _read_csv_records(METRICS_DIR / "exp1_walking1_metrics.csv"),
        },
        {
            "id": "exp2_driving1",
            "title": "Experiment 2 — Driving #1",
            "category": "Vehicle Motion",
            "dataset": "StabFR (Full-Reference, 2018)",
            "description": "Continuous forward driving and turning motion combined with high-frequency road vibration.",
            "caption": "Removes 96.7% of high-frequency road vibration while preserving >800 px of intentional vehicle turning motion.",
            "primary_method": "Gaussian (W=15)",
            "video_meta": _video_info(PROJECT_ROOT / "data/input/driving1_shaky.mp4"),
            "videos": {
                "original": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp2_driving1_original.mp4"),
                "gaussian": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp2_driving1_gaussian_w15.mp4"),
                "moving_average": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp2_driving1_ma_w15.mp4"),
            },
            "visualizations": {
                "features": _url_if_exists("/media/visualizations/exp2_driving1", VIS_DIR / "exp2_driving1/01_feature_detection.png"),
                "optical_flow": _url_if_exists("/media/visualizations/exp2_driving1", VIS_DIR / "exp2_driving1/02_optical_flow.png"),
                "ransac": _url_if_exists("/media/visualizations/exp2_driving1", VIS_DIR / "exp2_driving1/03_ransac_inliers_outliers.png"),
                "trajectory": _url_if_exists("/media/visualizations/exp2_driving1", VIS_DIR / "exp2_driving1/04_trajectory_gaussian.png"),
                "smoothing_compare": _url_if_exists("/media/visualizations/exp2_driving1", VIS_DIR / "exp2_driving1/05_smoothing_comparison.png"),
                "interframe_motion": _url_if_exists("/media/visualizations/exp2_driving1", VIS_DIR / "exp2_driving1/06_interframe_motion.png"),
                "four_panel": _url_if_exists("/media/visualizations/exp2_driving1", VIS_DIR / "exp2_driving1/07_four_panel_overview.png"),
            },
            "thumbnail": _url_if_exists("/media/visualizations/presentation_extras", VIS_DIR / "presentation_extras/thumb_driving1.jpg"),
            "metrics": _read_csv_records(METRICS_DIR / "exp2_driving1_metrics.csv"),
        },
        {
            "id": "exp3_largeParallax1",
            "title": "Experiment 3 — Large Parallax #1",
            "category": "Challenging 3D Parallax",
            "dataset": "StabFR (Full-Reference, 2018)",
            "description": "Indoor cafeteria walkthrough with strong depth variation between near ceiling fixtures and distant background.",
            "caption": "Demonstrates global 2D model limits: RANSAC stabilizes the mid-ground plane while rejecting near-range parallax features as outliers.",
            "primary_method": "Gaussian (W=15)",
            "video_meta": _video_info(PROJECT_ROOT / "data/input/largeParallax1_shaky.mp4"),
            "videos": {
                "original": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp3_largeParallax1_original.mp4"),
                "gaussian": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp3_largeParallax1_gaussian_w15.mp4"),
                "moving_average": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp3_largeParallax1_ma_w15.mp4"),
            },
            "visualizations": {
                "features": _url_if_exists("/media/visualizations/exp3_largeParallax1", VIS_DIR / "exp3_largeParallax1/01_feature_detection.png"),
                "optical_flow": _url_if_exists("/media/visualizations/exp3_largeParallax1", VIS_DIR / "exp3_largeParallax1/02_optical_flow.png"),
                "ransac": _url_if_exists("/media/visualizations/exp3_largeParallax1", VIS_DIR / "exp3_largeParallax1/03_ransac_inliers_outliers.png"),
                "trajectory": _url_if_exists("/media/visualizations/exp3_largeParallax1", VIS_DIR / "exp3_largeParallax1/04_trajectory_gaussian.png"),
                "smoothing_compare": _url_if_exists("/media/visualizations/exp3_largeParallax1", VIS_DIR / "exp3_largeParallax1/05_smoothing_comparison.png"),
                "interframe_motion": _url_if_exists("/media/visualizations/exp3_largeParallax1", VIS_DIR / "exp3_largeParallax1/06_interframe_motion.png"),
                "four_panel": _url_if_exists("/media/visualizations/exp3_largeParallax1", VIS_DIR / "exp3_largeParallax1/07_four_panel_overview.png"),
            },
            "thumbnail": _url_if_exists("/media/visualizations/presentation_extras", VIS_DIR / "presentation_extras/thumb_largeParallax1.jpg"),
            "metrics": _read_csv_records(METRICS_DIR / "exp3_largeParallax1_metrics.csv"),
            "parallax_model_comparison": _read_csv_records(METRICS_DIR / "exp3_parallax_model_comparison.csv"),
        },
        {
            "id": "exp4_synthetic",
            "title": "Experiment 4 — Synthetic Ground Truth",
            "category": "Controlled Ground-Truth Shake",
            "dataset": "Deterministic Synthetic Benchmark (seed=42)",
            "description": "Real outdoor scene warped with known multi-frequency translation (±11 px) and rotation (±1.6°) without black borders.",
            "caption": "Recovers ground-truth motion to 0.03 px RMSE, boosting PSNR from 22.93 to 32.67 dB and SSIM from 0.611 to 0.909.",
            "primary_method": "Gaussian (W=30)",
            "video_meta": _video_info(PROJECT_ROOT / "data/synthetic/synthetic_shaky.mp4"),
            "videos": {
                "original": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp4_synthetic_original.mp4"),
                "gaussian": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp4_synthetic_gaussian_w30.mp4"),
                "moving_average": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp4_synthetic_ma_w30.mp4"),
            },
            "visualizations": {
                "features": _url_if_exists("/media/visualizations/exp4_synthetic", VIS_DIR / "exp4_synthetic/01_feature_detection.png"),
                "optical_flow": _url_if_exists("/media/visualizations/exp4_synthetic", VIS_DIR / "exp4_synthetic/02_optical_flow.png"),
                "ransac": _url_if_exists("/media/visualizations/exp4_synthetic", VIS_DIR / "exp4_synthetic/03_ransac_inliers_outliers.png"),
                "gt_trajectory": _url_if_exists("/media/visualizations/exp4_synthetic", VIS_DIR / "exp4_synthetic/04_gt_vs_estimated_trajectory.png"),
                "smoothing_compare": _url_if_exists("/media/visualizations/exp4_synthetic", VIS_DIR / "exp4_synthetic/05_smoothing_comparison.png"),
                "interframe_motion": _url_if_exists("/media/visualizations/exp4_synthetic", VIS_DIR / "exp4_synthetic/06_interframe_motion.png"),
                "four_panel": _url_if_exists("/media/visualizations/exp4_synthetic", VIS_DIR / "exp4_synthetic/07_four_panel_overview.png"),
            },
            "thumbnail": _url_if_exists("/media/visualizations/presentation_extras", VIS_DIR / "presentation_extras/thumb_synthetic.jpg"),
            "metrics": _read_csv_records(METRICS_DIR / "exp4_synthetic_metrics.csv"),
            "motion_accuracy": _read_csv_records(METRICS_DIR / "exp4_motion_estimation_accuracy.csv"),
        },
    ]

    default_demo_path = VIS_DIR / "presentation_extras/pipeline_stages/default_demo.json"
    default_pipeline_demo = (
        json.loads(default_demo_path.read_text(encoding="utf-8"))
        if default_demo_path.exists()
        else None
    )

    return {
        "experiments": experiments,
        "default_pipeline_demo": default_pipeline_demo,
        "extras": {
            "slide05_grayscale_vs_corners": _url_if_exists(
                "/media/visualizations/presentation_extras",
                VIS_DIR / "presentation_extras/slide05_grayscale_vs_corners.png",
            ),
            "slide09_warp_and_crop": _url_if_exists(
                "/media/visualizations/presentation_extras",
                VIS_DIR / "presentation_extras/slide09_warp_and_crop.png",
            ),
        },
    }
