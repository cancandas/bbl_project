"""Experiment 1: Basic Handheld Camera Shake (StabFR Walking #1)."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from experiments.common import run_standard_video_experiment
from src.stabilizer import StabilizerConfig


def run_experiment_1(
    video_path: str | Path = "data/input/walking1_shaky.mp4",
    max_frames: int | None = None,
) -> pd.DataFrame:
    """Run Experiment 1 on Full-Reference Walking #1."""
    print("=" * 72)
    print("Experiment 1: Basic Handheld Camera Shake (StabFR Walking #1)")
    print("=" * 72)
    cfg = StabilizerConfig(
        crop_mode="adaptive",
        max_adaptive_crop_ratio=0.12,
        border_mode="replicate",
    )
    df, _, _ = run_standard_video_experiment(
        exp_tag="exp1_walking1",
        title_prefix="Exp 1 (Walking #1)",
        video_path=video_path,
        base_config=cfg,
        window_sizes=(5, 15, 30),
        primary_window=15,
        max_frames=max_frames,
        include_harris_comparison=False,
    )
    print(df[["Method", "InterFrame_Motion_Median_px", "Traj_Smoothness_Trans_RMS_px", "Cropping_Area_Lost_pct", "Total_Time_sec"]].to_string(index=False))
    return df


if __name__ == "__main__":
    run_experiment_1()
