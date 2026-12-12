"""Experiment 3: Challenging Parallax Scene & Limitations Analysis (StabFR Large Parallax #1)."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from experiments.common import run_standard_video_experiment
from src.motion_estimator import MotionEstimatorConfig
from src.stabilizer import StabilizerConfig, stabilize_video


def run_experiment_3(
    video_path: str | Path = "data/input/largeParallax1_shaky.mp4",
    max_frames: int | None = None,
) -> pd.DataFrame:
    """Run Experiment 3 on Full-Reference Large Parallax #1.

    Also compares 4-DOF Similarity vs. 6-DOF Full Affine RANSAC inlier ratios
    to analyze the limits of single global 2D motion models under parallax.
    """
    print("=" * 72)
    print("Experiment 3: Challenging Parallax Scene (StabFR Large Parallax #1)")
    print("=" * 72)
    cfg_sim = StabilizerConfig(
        motion_config=MotionEstimatorConfig(model="similarity", ransac_reproj_threshold=3.0),
        crop_mode="adaptive",
        max_adaptive_crop_ratio=0.12,
        border_mode="replicate",
    )
    df, results, _ = run_standard_video_experiment(
        exp_tag="exp3_largeParallax1",
        title_prefix="Exp 3 (Large Parallax #1)",
        video_path=video_path,
        base_config=cfg_sim,
        window_sizes=(5, 15, 30),
        primary_window=15,
        max_frames=max_frames,
        include_harris_comparison=False,
    )

    # Additional diagnostic: compare Similarity vs Full Affine RANSAC inlier statistics
    cfg_aff = StabilizerConfig(
        motion_config=MotionEstimatorConfig(model="affine", ransac_reproj_threshold=3.0),
        smoothing_method="gaussian",
        window_size=15,
        crop_mode="adaptive",
        max_adaptive_crop_ratio=0.12,
        border_mode="replicate",
    )
    aff_res = stabilize_video(str(video_path), config=cfg_aff, max_frames=max_frames)
    sim_res = results["gaussian_w15"]

    sim_inlier_ratios = np.array([e.inlier_ratio for e in sim_res.estimates]) * 100.0
    aff_inlier_ratios = np.array([e.inlier_ratio for e in aff_res.estimates]) * 100.0

    diag_df = pd.DataFrame(
        [
            {
                "Model": "Similarity (estimateAffinePartial2D, 4-DOF)",
                "Mean_Inlier_Ratio_pct": round(float(np.mean(sim_inlier_ratios)), 2),
                "Min_Inlier_Ratio_pct": round(float(np.min(sim_inlier_ratios)), 2),
                "Std_Inlier_Ratio_pct": round(float(np.std(sim_inlier_ratios)), 2),
                "Cropping_Area_Lost_pct": round(sim_res.crop_area_lost_pct, 2),
            },
            {
                "Model": "Full Affine (estimateAffine2D, 6-DOF)",
                "Mean_Inlier_Ratio_pct": round(float(np.mean(aff_inlier_ratios)), 2),
                "Min_Inlier_Ratio_pct": round(float(np.min(aff_inlier_ratios)), 2),
                "Std_Inlier_Ratio_pct": round(float(np.std(aff_inlier_ratios)), 2),
                "Cropping_Area_Lost_pct": round(aff_res.crop_area_lost_pct, 2),
            },
        ]
    )
    diag_df.to_csv("outputs/metrics/exp3_parallax_model_comparison.csv", index=False)

    print(df[["Method", "InterFrame_Motion_Median_px", "Traj_Smoothness_Trans_RMS_px", "Cropping_Area_Lost_pct", "Mean_RANSAC_Inlier_Ratio_pct"]].to_string(index=False))
    print("\nParallax Model Comparison (Similarity vs. Full Affine):")
    print(diag_df.to_string(index=False))
    return df


if __name__ == "__main__":
    run_experiment_3()
