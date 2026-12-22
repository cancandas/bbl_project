"""Experiment 4: Synthetic Ground-Truth Camera Motion Evaluation."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.common import select_representative_frame_index
from src.evaluator import (
    compute_reference_quality,
    compute_trajectory_smoothness,
    evaluate_synthetic_motion_accuracy,
    measure_interframe_motion,
)
from src.stabilizer import (
    StabilizerConfig,
    analyze_video_motion,
    apply_smoothing_and_warp,
)
from src.synthetic_generator import SyntheticConfig, create_synthetic_dataset
from src.trajectory import Trajectory
from src.video_reader import read_video, write_video
from src.visualizer import (
    save_feature_detection_image,
    save_four_panel_figure,
    save_interframe_motion_plot,
    save_optical_flow_image,
    save_ransac_image,
    save_side_by_side_video,
    save_smoothing_comparison_plot,
)


def _save_gt_vs_estimated_plot(
    gt_traj: Trajectory,
    est_traj: Trajectory,
    smoothed_traj: Trajectory,
    fps: float,
    out_path: Path,
) -> None:
    """Plot Ground-Truth vs. Estimated vs. Stabilized residual trajectory."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    t = np.arange(len(gt_traj)) / max(fps, 1.0)

    res_x = gt_traj.x + (smoothed_traj.x - est_traj.x)
    res_y = gt_traj.y + (smoothed_traj.y - est_traj.y)
    res_a = gt_traj.a + (smoothed_traj.a - est_traj.a)

    fig, axes = plt.subplots(3, 1, figsize=(10.5, 8.2), sharex=True, dpi=150)

    axes[0].plot(t, gt_traj.x, color="#111111", lw=1.8, label="Ground Truth Shake")
    axes[0].plot(t, est_traj.x, color="#d62728", lw=1.2, linestyle="--", label="Estimated Trajectory (LK+RANSAC)")
    axes[0].plot(t, res_x, color="#2ca02c", lw=1.8, label="Residual After Stabilization")
    axes[0].set_ylabel("X Shift (px)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(loc="upper right", fontsize=9)

    axes[1].plot(t, gt_traj.y, color="#111111", lw=1.8)
    axes[1].plot(t, est_traj.y, color="#d62728", lw=1.2, linestyle="--")
    axes[1].plot(t, res_y, color="#2ca02c", lw=1.8)
    axes[1].set_ylabel("Y Shift (px)")
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(t, np.rad2deg(gt_traj.a), color="#111111", lw=1.8)
    axes[2].plot(t, np.rad2deg(est_traj.a), color="#d62728", lw=1.2, linestyle="--")
    axes[2].plot(t, np.rad2deg(res_a), color="#2ca02c", lw=1.8)
    axes[2].set_ylabel("Rotation (deg)")
    axes[2].set_xlabel("Time (seconds)")
    axes[2].grid(True, alpha=0.3)

    fig.suptitle("Exp 4 (Synthetic Ground Truth) — Motion Estimation & Residual Error", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def run_experiment_4(
    source_video_path: str | Path = "data/references/walking1_reference.mp4",
) -> pd.DataFrame:
    """Run Experiment 4: Deterministic Synthetic Camera Shake Ground-Truth Evaluation."""
    print("=" * 72)
    print("Experiment 4: Synthetic Ground-Truth Camera Motion Evaluation")
    print("=" * 72)

    syn_cfg = SyntheticConfig(
        num_frames=240,
        fps=30.0,
        out_width=760,
        out_height=400,
        seed=42,
        amp_x_px=11.0,
        amp_y_px=8.5,
        amp_rot_deg=1.6,
    )
    shaky_path, ref_path, _, gt_traj = create_synthetic_dataset(
        source_video_path=source_video_path,
        output_dir="data/synthetic",
        config=syn_cfg,
    )

    color_frames, gray_frames, metadata = read_video(shaky_path)
    ref_frames, _, _ = read_video(ref_path)

    base_cfg = StabilizerConfig(
        crop_mode="adaptive",
        max_adaptive_crop_ratio=0.12,
        border_mode="replicate",
    )
    estimates, raw_traj, diagnostics, analysis_timings = analyze_video_motion(
        color_frames, gray_frames, metadata, base_cfg
    )

    vis_dir = Path("outputs/visualizations/exp4_synthetic")
    stab_dir = Path("outputs/stabilized")
    comp_dir = Path("outputs/comparisons")
    metrics_dir = Path("outputs/metrics")
    for d in (vis_dir, stab_dir, comp_dir, metrics_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Evaluate original shaky video against static stable reference on valid interior ROI
    # Skip frame 0 (unwarped anchor frame where MSE == 0)
    orig_ifm = measure_interframe_motion(color_frames)
    orig_smooth = compute_trajectory_smoothness(raw_traj)
    orig_qual = compute_reference_quality(
        color_frames, ref_frames, border_margin_ratio=0.12, start_frame=1
    )

    rows: List[Dict[str, object]] = [
        {
            "Experiment": "exp4_synthetic",
            "Method": "Original (Shaky)",
            "Window": 0,
            "InterFrame_Motion_Median_px": round(orig_ifm.mean_of_medians_px, 4),
            "Traj_Smoothness_Trans_RMS_px": round(orig_smooth.trans_acc_rms, 4),
            "Traj_Smoothness_Rot_RMS_deg": round(orig_smooth.rot_acc_rms_deg, 4),
            "PSNR_dB": round(orig_qual.psnr_mean, 2),
            "SSIM": round(orig_qual.ssim_mean, 4),
            "Residual_XY_RMSE_px": round(
                float(np.sqrt(np.mean((gt_traj.x - np.mean(gt_traj.x)) ** 2 + (gt_traj.y - np.mean(gt_traj.y)) ** 2))),
                3,
            ),
            "Residual_Rot_RMSE_deg": round(
                float(np.sqrt(np.mean(np.rad2deg(gt_traj.a - np.mean(gt_traj.a)) ** 2))), 3
            ),
            "Cropping_Area_Lost_pct": 0.0,
            "Total_Time_sec": 0.0,
            "Time_per_Frame_ms": 0.0,
        }
    ]

    window_sizes = (5, 15, 30)
    primary_window = 15  # Same window as the real-video experiments (no per-experiment tuning)
    results = {}
    smoothed_trajs: Dict[str, Trajectory] = {}
    stab_ifm_plot: Dict[str, np.ndarray] = {}

    for method_name, method_key in (("Moving Average", "moving_average"), ("Gaussian", "gaussian")):
        for w in window_sizes:
            run_cfg = StabilizerConfig(
                smoothing_method=method_key,
                window_size=w,
                crop_mode="adaptive",
                max_adaptive_crop_ratio=0.12,
                border_mode="replicate",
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
            smoothed_trajs[label] = res.smoothed_trajectory

            stab_ifm = measure_interframe_motion(res.stabilized_frames)
            theo_smooth = compute_trajectory_smoothness(res.smoothed_trajectory)
            # Compute PSNR/SSIM on uncropped warped frames (exact 1:1 pixel grid with reference!)
            # over the valid interior overlapping region (excluding 12% border margin and anchor frame 0).
            qual = compute_reference_quality(
                res.warped_uncropped_frames, ref_frames, border_margin_ratio=0.12, start_frame=1
            )
            acc = evaluate_synthetic_motion_accuracy(gt_traj, raw_traj, res.smoothed_trajectory)

            if w == primary_window:
                stab_ifm_plot[label] = stab_ifm.per_frame_median_px

            rows.append(
                {
                    "Experiment": "exp4_synthetic",
                    "Method": label,
                    "Window": w,
                    "InterFrame_Motion_Median_px": round(stab_ifm.mean_of_medians_px, 4),
                    "Traj_Smoothness_Trans_RMS_px": round(theo_smooth.trans_acc_rms, 4),
                    "Traj_Smoothness_Rot_RMS_deg": round(theo_smooth.rot_acc_rms_deg, 4),
                    "PSNR_dB": round(qual.psnr_mean, 2),
                    "SSIM": round(qual.ssim_mean, 4),
                    "Residual_XY_RMSE_px": round(acc.stab_traj_rmse_xy_px, 3),
                    "Residual_Rot_RMSE_deg": round(acc.stab_traj_rmse_a_deg, 3),
                    "Cropping_Area_Lost_pct": round(res.crop_area_lost_pct, 2),
                    "Total_Time_sec": round(res.timings["total_sec"], 3),
                    "Time_per_Frame_ms": round(res.timings["ms_per_frame"], 2),
                }
            )

    ma_res = results[f"moving_average_w{primary_window}"]
    gauss_res = results[f"gaussian_w{primary_window}"]

    # Save motion estimation accuracy summary
    est_acc = evaluate_synthetic_motion_accuracy(gt_traj, raw_traj, gauss_res.smoothed_trajectory)
    acc_df = pd.DataFrame(
        [
            {
                "Metric": "Inter-frame dx error (px)",
                "MAE": round(est_acc.est_mae_dx_px, 4),
                "RMSE": round(est_acc.est_rmse_dx_px, 4),
            },
            {
                "Metric": "Inter-frame dy error (px)",
                "MAE": round(est_acc.est_mae_dy_px, 4),
                "RMSE": round(est_acc.est_rmse_dy_px, 4),
            },
            {
                "Metric": "Inter-frame rotation error (deg)",
                "MAE": round(est_acc.est_mae_da_deg, 4),
                "RMSE": round(est_acc.est_rmse_da_deg, 4),
            },
        ]
    )
    acc_df.to_csv(metrics_dir / "exp4_motion_estimation_accuracy.csv", index=False)

    # Save videos
    write_video(stab_dir / f"exp4_synthetic_ma_w{primary_window}.mp4", ma_res.stabilized_frames, metadata.fps)
    write_video(stab_dir / f"exp4_synthetic_gaussian_w{primary_window}.mp4", gauss_res.stabilized_frames, metadata.fps)
    save_side_by_side_video(
        color_frames,
        gauss_res.stabilized_frames,
        fps=metadata.fps,
        out_path=comp_dir / "exp4_synthetic_side_by_side.mp4",
        left_label="Synthetic Shaky",
        right_label=f"Stabilized (Gaussian W={primary_window})",
    )

    # Save visualizations
    rep_idx = select_representative_frame_index(gauss_res)
    diag = gauss_res.diagnostics[rep_idx]
    rep_frame = color_frames[rep_idx]

    save_feature_detection_image(
        rep_frame,
        diag.detected_pts,
        vis_dir / "01_feature_detection.png",
        title=f"Exp 4 (Synthetic) — Shi-Tomasi Corner Detection (Frame {rep_idx})",
    )
    save_optical_flow_image(
        rep_frame,
        diag.prev_pts,
        diag.curr_pts,
        vis_dir / "02_optical_flow.png",
        title=f"Exp 4 (Synthetic) — PyrLK Optical Flow (Frame {rep_idx}→{rep_idx+1})",
    )
    save_ransac_image(
        rep_frame,
        diag.prev_pts,
        diag.curr_pts,
        diag.inlier_mask,
        diag.estimate,
        vis_dir / "03_ransac_inliers_outliers.png",
        title=f"Exp 4 (Synthetic) — RANSAC Estimation (Frame {rep_idx}→{rep_idx+1})",
    )
    _save_gt_vs_estimated_plot(
        gt_traj,
        raw_traj,
        gauss_res.smoothed_trajectory,
        fps=metadata.fps,
        out_path=vis_dir / "04_gt_vs_estimated_trajectory.png",
    )
    save_smoothing_comparison_plot(
        raw_traj,
        smoothed_trajs,
        fps=metadata.fps,
        out_path=vis_dir / "05_smoothing_comparison.png",
        title="Exp 4 (Synthetic) — Trajectory Smoothing Comparison (MA vs. Gaussian, W=5, 15, 30)",
    )
    save_interframe_motion_plot(
        orig_ifm.per_frame_median_px,
        stab_ifm_plot,
        fps=metadata.fps,
        out_path=vis_dir / "06_interframe_motion.png",
        title="Exp 4 (Synthetic) — Inter-Frame Background Displacement",
    )
    save_four_panel_figure(
        rep_frame,
        diag,
        raw_traj,
        gauss_res.smoothed_trajectory,
        gauss_res.stabilized_frames[rep_idx],
        fps=metadata.fps,
        out_path=vis_dir / "07_four_panel_overview.png",
        title="Exp 4 (Synthetic Ground Truth) — Pipeline Overview",
    )

    df = pd.DataFrame(rows)
    df.to_csv(metrics_dir / "exp4_synthetic_metrics.csv", index=False)

    print("\nMotion Estimation Accuracy vs. Known Ground Truth:")
    print(acc_df.to_string(index=False))
    print("\nStabilization & Image Quality Results (Interior Valid Region):")
    print(df[["Method", "InterFrame_Motion_Median_px", "Traj_Smoothness_Trans_RMS_px", "PSNR_dB", "SSIM", "Residual_XY_RMSE_px", "Cropping_Area_Lost_pct"]].to_string(index=False))
    return df


if __name__ == "__main__":
    run_experiment_4()
