"""Shared experiment execution, visualization, and reporting helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from src.evaluator import (
    InterFrameMotionMetrics,
    compute_trajectory_smoothness,
    measure_interframe_motion,
)
from src.feature_detector import FeatureDetectorConfig, detect_features
from src.stabilizer import (
    StabilizationResult,
    StabilizerConfig,
    analyze_video_motion,
    apply_smoothing_and_warp,
)
from src.trajectory import Trajectory
from src.video_reader import read_video, write_video
from src.visualizer import (
    save_feature_detection_image,
    save_four_panel_figure,
    save_interframe_motion_plot,
    save_optical_flow_image,
    save_ransac_image,
    save_shi_tomasi_vs_harris_image,
    save_side_by_side_video,
    save_smoothing_comparison_plot,
    save_trajectory_plot,
)


def select_representative_frame_index(result: StabilizationResult) -> int:
    """Pick a representative non-trivial frame with strong motion and clear RANSAC behavior."""
    diags = result.diagnostics
    if not diags:
        return 0
    # Look in the middle 60% of the video for a frame with representative motion
    start = max(1, int(len(diags) * 0.2))
    end = max(start + 1, int(len(diags) * 0.8))
    best_idx = start
    best_score = -1.0
    for i in range(start, end):
        est = diags[i].estimate
        mag = float(np.hypot(est.dx, est.dy))
        # Prefer frames with visible motion and enough correspondences
        if est.total_count >= 30:
            score = mag
            if score > best_score:
                best_score = score
                best_idx = i
    return best_idx


def run_standard_video_experiment(
    exp_tag: str,
    title_prefix: str,
    video_path: str | Path,
    base_config: Optional[StabilizerConfig] = None,
    window_sizes: Sequence[int] = (5, 15, 30),
    primary_window: int = 15,
    max_frames: Optional[int] = None,
    include_harris_comparison: bool = False,
) -> Tuple[pd.DataFrame, Dict[str, StabilizationResult], InterFrameMotionMetrics]:
    """Run baseline + Moving Average + Gaussian smoothing sweep on a video.

    Reuses the exact same feature detection, optical flow, and RANSAC motion
    estimates across all smoothing configurations for a fair comparison.
    """
    cfg = base_config or StabilizerConfig()
    color_frames, gray_frames, metadata = read_video(
        video_path, max_frames=max_frames, process_width=cfg.process_width
    )
    estimates, raw_traj, diagnostics, analysis_timings = analyze_video_motion(
        color_frames, gray_frames, metadata, cfg
    )

    vis_dir = Path("outputs/visualizations") / exp_tag
    stab_dir = Path("outputs/stabilized")
    comp_dir = Path("outputs/comparisons")
    metrics_dir = Path("outputs/metrics")
    for d in (vis_dir, stab_dir, comp_dir, metrics_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Measure original video inter-frame motion & smoothness
    orig_ifm = measure_interframe_motion(color_frames)
    orig_smooth = compute_trajectory_smoothness(raw_traj)

    rows: List[Dict[str, object]] = [
        {
            "Experiment": exp_tag,
            "Method": "Original (No Smoothing)",
            "Window": 0,
            "InterFrame_Motion_Median_px": round(orig_ifm.mean_of_medians_px, 4),
            "InterFrame_Motion_Mean_px": round(orig_ifm.overall_mean_px, 4),
            "Traj_Smoothness_Trans_RMS_px": round(orig_smooth.trans_acc_rms, 4),
            "Traj_Smoothness_Rot_RMS_deg": round(orig_smooth.rot_acc_rms_deg, 4),
            "Obs_Traj_Smoothness_Trans_RMS_px": round(
                compute_trajectory_smoothness(orig_ifm.estimated_trajectory).trans_acc_rms, 4
            ),
            "PSNR_dB": "N/A (no pixel-aligned ref)",
            "SSIM": "N/A (no pixel-aligned ref)",
            "Cropping_Area_Lost_pct": 0.0,
            "Total_Time_sec": 0.0,
            "Time_per_Frame_ms": 0.0,
            "Processing_FPS": "N/A",
            "Mean_RANSAC_Inlier_Ratio_pct": round(
                float(np.mean([e.inlier_ratio for e in estimates]) * 100.0), 2
            ),
        }
    ]

    results: Dict[str, StabilizationResult] = {}
    smoothed_trajs_for_plot: Dict[str, Trajectory] = {}
    stab_ifm_for_plot: Dict[str, np.ndarray] = {}

    for method_name, method_key in (("Moving Average", "moving_average"), ("Gaussian", "gaussian")):
        for w in window_sizes:
            run_cfg = StabilizerConfig(
                feature_config=cfg.feature_config,
                flow_config=cfg.flow_config,
                motion_config=cfg.motion_config,
                smoothing_method=method_key,
                window_size=int(w),
                gaussian_sigma=cfg.gaussian_sigma,
                include_scale=cfg.include_scale,
                crop_mode=cfg.crop_mode,
                fixed_crop_ratio=cfg.fixed_crop_ratio,
                max_adaptive_crop_ratio=cfg.max_adaptive_crop_ratio,
                border_mode=cfg.border_mode,
                process_width=cfg.process_width,
            )
            res = apply_smoothing_and_warp(
                color_frames=color_frames,
                metadata=metadata,
                estimates=estimates,
                raw_trajectory=raw_traj,
                diagnostics=diagnostics,
                analysis_timings=analysis_timings,
                config=run_cfg,
            )
            key = f"{method_key}_w{w}"
            label = f"{method_name} (W={w})"
            results[key] = res
            smoothed_trajs_for_plot[label] = res.smoothed_trajectory

            # Measure output video motion & smoothness
            stab_ifm = measure_interframe_motion(res.stabilized_frames)
            theo_smooth = compute_trajectory_smoothness(res.smoothed_trajectory)
            obs_smooth = compute_trajectory_smoothness(stab_ifm.estimated_trajectory)

            if w == primary_window:
                stab_ifm_for_plot[label] = stab_ifm.per_frame_median_px

            rows.append(
                {
                    "Experiment": exp_tag,
                    "Method": label,
                    "Window": int(w),
                    "InterFrame_Motion_Median_px": round(stab_ifm.mean_of_medians_px, 4),
                    "InterFrame_Motion_Mean_px": round(stab_ifm.overall_mean_px, 4),
                    "Traj_Smoothness_Trans_RMS_px": round(theo_smooth.trans_acc_rms, 4),
                    "Traj_Smoothness_Rot_RMS_deg": round(theo_smooth.rot_acc_rms_deg, 4),
                    "Obs_Traj_Smoothness_Trans_RMS_px": round(obs_smooth.trans_acc_rms, 4),
                    "PSNR_dB": "N/A (no pixel-aligned ref)",
                    "SSIM": "N/A (no pixel-aligned ref)",
                    "Cropping_Area_Lost_pct": round(res.crop_area_lost_pct, 2),
                    "Total_Time_sec": round(res.timings["total_sec"], 3),
                    "Time_per_Frame_ms": round(res.timings["ms_per_frame"], 2),
                    "Processing_FPS": round(res.timings["processing_fps"], 1),
                    "Mean_RANSAC_Inlier_Ratio_pct": round(
                        float(np.mean([e.inlier_ratio for e in estimates]) * 100.0), 2
                    ),
                }
            )

    # Primary outputs (Moving Average & Gaussian at primary_window)
    ma_res = results[f"moving_average_w{primary_window}"]
    gauss_res = results[f"gaussian_w{primary_window}"]

    write_video(stab_dir / f"{exp_tag}_ma_w{primary_window}.mp4", ma_res.stabilized_frames, metadata.fps)
    write_video(stab_dir / f"{exp_tag}_gaussian_w{primary_window}.mp4", gauss_res.stabilized_frames, metadata.fps)
    save_side_by_side_video(
        color_frames,
        gauss_res.stabilized_frames,
        fps=metadata.fps,
        out_path=comp_dir / f"{exp_tag}_side_by_side.mp4",
        left_label="Original (Shaky)",
        right_label=f"Stabilized (Gaussian W={primary_window})",
    )

    # Representative frame visualizations
    rep_idx = select_representative_frame_index(gauss_res)
    diag = gauss_res.diagnostics[rep_idx]
    rep_frame = color_frames[rep_idx]

    save_feature_detection_image(
        rep_frame,
        diag.detected_pts,
        vis_dir / "01_feature_detection.png",
        title=f"{title_prefix} — Shi-Tomasi Corner Detection (Frame {rep_idx})",
    )
    if include_harris_comparison:
        harris_pts = detect_features(
            gray_frames[rep_idx],
            FeatureDetectorConfig(
                method="harris",
                max_corners=cfg.feature_config.max_corners,
                quality_level=cfg.feature_config.quality_level,
                min_distance=cfg.feature_config.min_distance,
            ),
        )
        save_shi_tomasi_vs_harris_image(
            rep_frame,
            diag.detected_pts,
            harris_pts.reshape(-1, 2) / metadata.scale_factor if len(harris_pts) else harris_pts,
            vis_dir / "01b_shi_tomasi_vs_harris.png",
            title=f"{title_prefix} — Shi-Tomasi vs. Harris Corner Detection (Frame {rep_idx})",
        )

    save_optical_flow_image(
        rep_frame,
        diag.prev_pts,
        diag.curr_pts,
        vis_dir / "02_optical_flow.png",
        title=f"{title_prefix} — Pyramidal Lucas-Kanade Optical Flow (Frame {rep_idx}→{rep_idx+1})",
    )
    save_ransac_image(
        rep_frame,
        diag.prev_pts,
        diag.curr_pts,
        diag.inlier_mask,
        diag.estimate,
        vis_dir / "03_ransac_inliers_outliers.png",
        title=f"{title_prefix} — RANSAC Similarity Estimation (Frame {rep_idx}→{rep_idx+1})",
    )
    save_trajectory_plot(
        raw_traj,
        gauss_res.smoothed_trajectory,
        fps=metadata.fps,
        out_path=vis_dir / "04_trajectory_gaussian.png",
        title=f"{title_prefix} — Camera Trajectory (Gaussian W={primary_window})",
        smoothed_label=f"Gaussian Smoothed (W={primary_window})",
    )
    save_smoothing_comparison_plot(
        raw_traj,
        smoothed_trajs_for_plot,
        fps=metadata.fps,
        out_path=vis_dir / "05_smoothing_comparison.png",
        title=f"{title_prefix} — Trajectory Smoothing Comparison (MA vs. Gaussian, W={list(window_sizes)})",
    )
    save_interframe_motion_plot(
        orig_ifm.per_frame_median_px,
        stab_ifm_for_plot,
        fps=metadata.fps,
        out_path=vis_dir / "06_interframe_motion.png",
        title=f"{title_prefix} — Inter-Frame Background Displacement",
    )
    save_four_panel_figure(
        rep_frame,
        diag,
        raw_traj,
        gauss_res.smoothed_trajectory,
        gauss_res.stabilized_frames[rep_idx],
        fps=metadata.fps,
        out_path=vis_dir / "07_four_panel_overview.png",
        title=f"{title_prefix} — Classical Video Stabilization Overview",
    )

    df = pd.DataFrame(rows)
    df.to_csv(metrics_dir / f"{exp_tag}_metrics.csv", index=False)
    return df, results, orig_ifm
