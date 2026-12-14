"""Experiment 3: Challenging Parallax Scene & Limitations Analysis (StabFR Large Parallax #1)."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from experiments.common import run_standard_video_experiment
from src.motion_estimator import MotionEstimatorConfig
from src.stabilizer import StabilizerConfig


def run_experiment_3(
    video_path: str | Path = "data/input/largeParallax1_shaky.mp4",
    max_frames: int | None = None,
) -> pd.DataFrame:
    """Run Experiment 3 on Full-Reference Large Parallax #1."""
    print("=" * 72)
    print("Experiment 3: Challenging Parallax Scene (StabFR Large Parallax #1)")
    print("=" * 72)
    cfg_sim = StabilizerConfig(
        motion_config=MotionEstimatorConfig(ransac_reproj_threshold=3.0),
        crop_mode="adaptive",
        max_adaptive_crop_ratio=0.12,
        border_mode="replicate",
    )
    df, _, _ = run_standard_video_experiment(
        exp_tag="exp3_largeParallax1",
        title_prefix="Exp 3 (Large Parallax #1)",
        video_path=video_path,
        base_config=cfg_sim,
        window_sizes=(5, 15, 30),
        primary_window=15,
        max_frames=max_frames,
        include_harris_comparison=False,
    )
    print(
        df[
            [
                "Method",
                "InterFrame_Motion_Median_px",
                "Traj_Smoothness_Trans_RMS_px",
                "Cropping_Area_Lost_pct",
                "Mean_RANSAC_Inlier_Ratio_pct",
            ]
        ].to_string(index=False)
    )
    return df


if __name__ == "__main__":
    run_experiment_3()
