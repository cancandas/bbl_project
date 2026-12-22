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
                "reference": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp1_walking1_reference.mp4"),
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
                "reference": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp2_driving1_reference.mp4"),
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
                "reference": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp3_largeParallax1_reference.mp4"),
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
            "caption": "Recovers ground-truth motion to 0.03 px RMSE, boosting PSNR from 22.93 to 27.15 dB and SSIM from 0.611 to 0.781 (same W=15 as all other experiments).",
            "primary_method": "Gaussian (W=15)",
            "video_meta": _video_info(PROJECT_ROOT / "data/synthetic/synthetic_shaky.mp4"),
            "videos": {
                "original": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp4_synthetic_original.mp4"),
                "gaussian": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp4_synthetic_gaussian_w15.mp4"),
                "moving_average": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp4_synthetic_ma_w15.mp4"),
                "reference": _url_if_exists("/media/web_videos", WEB_VIDEOS_DIR / "exp4_synthetic_reference.mp4"),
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

    # Read streamlined core implementation source files for the final Implementation Codes slide
    code_modules_spec = [
        (
            "feature_detector.py",
            "src/feature_detector.py",
            "Shi-Tomasi corner detection via cv2.goodFeaturesToTrack() with border ROI masking.",
        ),
        (
            "optical_flow.py",
            "src/optical_flow.py",
            "3-level Pyramidal Lucas-Kanade optical flow tracking with bounds & jump filtering.",
        ),
        (
            "motion_estimator.py",
            "src/motion_estimator.py",
            "RANSAC 4-DOF similarity estimation (estimateAffinePartial2D) decoupled about frame center.",
        ),
        (
            "trajectory.py",
            "src/trajectory.py",
            "Cumulative trajectory accumulation, angle unwrapping, and residual correction calculation.",
        ),
        (
            "smoothing.py",
            "src/smoothing.py",
            "Bias-free boundary-truncated symmetric Gaussian low-pass trajectory filter.",
        ),
        (
            "stabilizer.py",
            "src/stabilizer.py",
            "End-to-end pipeline orchestration, cv2.warpAffine synthesis, and adaptive cropping (core view).",
        ),
    ]
    implementation_codes = []
    for filename, rel_path, summary in code_modules_spec:
        fpath = PROJECT_ROOT / rel_path
        if fpath.exists():
            code_text = fpath.read_text(encoding="utf-8")
            if filename == "smoothing.py":
                # Present only the final selected Gaussian smoothing implementation
                lines = code_text.splitlines()
                header = [
                    '"""Symmetric Gaussian trajectory smoothing filter (final selected method)."""',
                    "",
                    *lines[2:10],
                    "",
                ]
                gauss_1d = lines[32:56]
                gauss_traj = lines[72:85]
                code_text = "\n".join([*header, "", *gauss_1d, "", "", *gauss_traj]) + "\n"
            elif filename == "stabilizer.py":
                # Concise core pipeline view (omitting timing profilers & visualization diagnostics)
                code_text = '''"""End-to-end classical CV video stabilization pipeline (core logic)."""

from __future__ import annotations

from typing import List, Tuple

import cv2
import numpy as np

from .feature_detector import FeatureDetectorConfig, detect_features
from .motion_estimator import MotionEstimatorConfig, build_centered_similarity_matrix, estimate_motion
from .optical_flow import OpticalFlowConfig, track_features
from .smoothing import smooth_gaussian
from .trajectory import MotionCorrection, accumulate_trajectory, compute_correction
from .video_reader import read_video


def compute_adaptive_crop_box(
    width: int, height: int, correction: MotionCorrection, max_crop_ratio: float = 0.12
) -> Tuple[int, int, int, int]:
    """Compute the largest centered aspect-ratio-preserving crop box without black borders."""
    max_margin = 0.0
    for dx, dy, da, s in zip(correction.dx, correction.dy, correction.da, correction.scale):
        frac_x, frac_y = abs(float(dx)) / width, abs(float(dy)) / height
        rot_x = (abs(np.sin(da)) * (height / 2.0) + (1.0 - np.cos(da)) * (width / 2.0)) / width
        rot_y = (abs(np.sin(da)) * (width / 2.0) + (1.0 - np.cos(da)) * (height / 2.0)) / height
        scale_in = max(0.0, (1.0 - float(s)) * 0.5)
        max_margin = max(max_margin, frac_x + rot_x + scale_in, frac_y + rot_y + scale_in)

    clamped = min(max_margin + (0.005 if max_margin > 0.0 else 0.0), max_crop_ratio)
    mx, my = int(np.ceil(clamped * width)), int(np.ceil(clamped * height))
    x1, y1 = min(mx, width // 4), min(my, height // 4)
    return (x1, y1, max(width - x1, x1 + 2), max(height - y1, y1 + 2))


def stabilize_video(
    video_path: str, window_size: int = 15, max_crop_ratio: float = 0.12
) -> List[np.ndarray]:
    """Run the full 4-DOF classical stabilization pipeline on an input video."""
    feat_cfg, flow_cfg, mot_cfg = FeatureDetectorConfig(), OpticalFlowConfig(), MotionEstimatorConfig()
    color_frames, gray_frames, meta = read_video(video_path)
    h, w = meta.height, meta.width
    cx, cy = w / 2.0, h / 2.0

    # Steps 2-4: Shi-Tomasi detection -> PyrLK tracking -> RANSAC 4-DOF estimation
    estimates = []
    active_pts = detect_features(gray_frames[0], feat_cfg)
    for t in range(len(gray_frames) - 1):
        if len(active_pts) < flow_cfg.min_features or (t > 0 and t % flow_cfg.redetect_interval == 0):
            active_pts = detect_features(gray_frames[t], feat_cfg)

        track = track_features(gray_frames[t], gray_frames[t + 1], active_pts, flow_cfg)
        if len(track.prev_pts) < mot_cfg.min_inliers:
            active_pts = detect_features(gray_frames[t], feat_cfg)
            track = track_features(gray_frames[t], gray_frames[t + 1], active_pts, flow_cfg)

        est = estimate_motion(track.prev_pts, track.curr_pts, gray_frames[0].shape[:2], mot_cfg)
        estimates.append(est)
        active_pts = (
            track.curr_pts[est.inlier_mask].reshape(-1, 1, 2)
            if (est.valid and np.any(est.inlier_mask))
            else track.curr_pts.reshape(-1, 1, 2)
        )

    # Steps 5-6: Cumulative trajectory -> Symmetric Gaussian smoothing -> Residual correction
    raw_traj = accumulate_trajectory(estimates)
    smooth_traj = smooth_gaussian(raw_traj, window_size=window_size)
    correction = compute_correction(raw_traj, smooth_traj, include_scale=False)

    # Steps 7-8: Centered affine warping -> Adaptive border cropping & resize
    x1, y1, x2, y2 = compute_adaptive_crop_box(w, h, correction, max_crop_ratio)
    stabilized = []
    for i, frame in enumerate(color_frames):
        mat = build_centered_similarity_matrix(
            float(correction.dx[i]), float(correction.dy[i]),
            float(correction.da[i]), float(correction.scale[i]), cx, cy,
        )
        warped = cv2.warpAffine(frame, mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out = cv2.resize(warped[y1:y2, x1:x2], (w, h), interpolation=cv2.INTER_LINEAR)
        stabilized.append(out)
    return stabilized
'''
            implementation_codes.append(
                {
                    "filename": filename,
                    "path": rel_path,
                    "summary": summary,
                    "code": code_text,
                }
            )

    return {
        "experiments": experiments,
        "fair_comparison": _read_csv_records(METRICS_DIR / "fair_comparison_vs_reference.csv"),
        "nus": {
            "comparison": [
                r
                for r in _read_csv_records(METRICS_DIR / "nus_official_v2" / "comparison_with_published.csv")
                if not str(r.get("method", "")).startswith("bundled_official")
            ],
            "by_category": [
                r
                for r in _read_csv_records(METRICS_DIR / "nus_official_v2" / "summary_by_category.csv")
                if not str(r.get("method", "")).startswith("bundled_official")
            ],
        },
        "default_pipeline_demo": default_pipeline_demo,
        "implementation_codes": implementation_codes,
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
