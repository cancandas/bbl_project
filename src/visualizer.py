"""Visualization utilities for classical video stabilization diagnostics and reports."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .motion_estimator import MotionEstimate
from .stabilizer import FrameDiagnostics
from .trajectory import Trajectory
from .video_reader import write_video


def _bgr_to_rgb(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def draw_feature_points(
    frame: np.ndarray,
    pts: np.ndarray,
    color: tuple[int, int, int] = (0, 255, 255),
    radius: int = 3,
) -> np.ndarray:
    """Draw detected corner points onto a copy of ``frame``."""
    vis = frame.copy()
    if pts is not None and len(pts) > 0:
        for x, y in pts.reshape(-1, 2):
            cv2.circle(vis, (int(round(x)), int(round(y))), radius, color, -1, cv2.LINE_AA)
            cv2.circle(vis, (int(round(x)), int(round(y))), radius + 1, (0, 0, 0), 1, cv2.LINE_AA)
    return vis


def draw_optical_flow(
    frame: np.ndarray,
    prev_pts: np.ndarray,
    curr_pts: np.ndarray,
    scale_arrow: float = 2.5,
) -> np.ndarray:
    """Draw Lucas-Kanade optical flow displacement vectors onto a copy of ``frame``."""
    vis = frame.copy()
    if prev_pts is None or len(prev_pts) == 0:
        return vis

    for p0, p1 in zip(prev_pts.reshape(-1, 2), curr_pts.reshape(-1, 2)):
        x0, y0 = float(p0[0]), float(p0[1])
        dx = (float(p1[0]) - x0) * scale_arrow
        dy = (float(p1[1]) - y0) * scale_arrow
        pt0 = (int(round(x0)), int(round(y0)))
        pt1 = (int(round(x0 + dx)), int(round(y0 + dy)))
        cv2.arrowedLine(vis, pt0, pt1, (0, 220, 255), 1, cv2.LINE_AA, tipLength=0.3)
        cv2.circle(vis, pt0, 2, (0, 255, 0), -1, cv2.LINE_AA)
    return vis


def draw_ransac_classification(
    frame: np.ndarray,
    prev_pts: np.ndarray,
    curr_pts: np.ndarray,
    inlier_mask: np.ndarray,
    estimate: MotionEstimate,
    scale_arrow: float = 2.5,
) -> np.ndarray:
    """Draw RANSAC inliers (green) and outliers (red) with estimated motion parameters."""
    vis = frame.copy()
    if prev_pts is not None and len(prev_pts) > 0:
        p0_arr = prev_pts.reshape(-1, 2)
        p1_arr = curr_pts.reshape(-1, 2)
        mask = inlier_mask.reshape(-1).astype(bool) if len(inlier_mask) == len(p0_arr) else np.ones(len(p0_arr), dtype=bool)

        for p0, p1, is_inlier in zip(p0_arr, p1_arr, mask):
            color = (40, 220, 40) if is_inlier else (30, 30, 240)
            x0, y0 = float(p0[0]), float(p0[1])
            dx = (float(p1[0]) - x0) * scale_arrow
            dy = (float(p1[1]) - y0) * scale_arrow
            pt0 = (int(round(x0)), int(round(y0)))
            pt1 = (int(round(x0 + dx)), int(round(y0 + dy)))
            cv2.arrowedLine(vis, pt0, pt1, color, 1, cv2.LINE_AA, tipLength=0.3)
            cv2.circle(vis, pt0, 3 if not is_inlier else 2, color, -1, cv2.LINE_AA)

    # HUD banner with RANSAC summary
    h, w = vis.shape[:2]
    banner_h = 54
    overlay = vis.copy()
    cv2.rectangle(overlay, (0, 0), (w, banner_h), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.72, vis, 0.28, 0, vis)

    outliers = estimate.total_count - estimate.inlier_count
    line1 = (
        f"RANSAC Inliers (Green): {estimate.inlier_count}/{estimate.total_count} "
        f"({estimate.inlier_ratio * 100:.1f}%)  |  Outliers (Red): {outliers}"
    )
    line2 = (
        f"Estimated Motion: dx={estimate.dx:+.2f} px, dy={estimate.dy:+.2f} px, "
        f"da={np.rad2deg(estimate.da):+.3f} deg, scale={np.exp(estimate.log_s):.4f}"
    )
    cv2.putText(vis, line1, (10, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (240, 240, 240), 1, cv2.LINE_AA)
    cv2.putText(vis, line2, (10, 44), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (180, 255, 180), 1, cv2.LINE_AA)
    return vis


def save_feature_detection_image(
    frame: np.ndarray,
    pts: np.ndarray,
    out_path: str | Path,
    title: str = "Shi-Tomasi Corner Detection",
) -> Path:
    """Save a titled matplotlib figure showing detected corner features."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    vis = draw_feature_points(frame, pts)

    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    ax.imshow(_bgr_to_rgb(vis))
    ax.set_title(f"{title} (N = {len(pts)} features)", fontsize=12, fontweight="bold")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def save_shi_tomasi_vs_harris_image(
    frame: np.ndarray,
    st_pts: np.ndarray,
    harris_pts: np.ndarray,
    out_path: str | Path,
    title: str = "Corner Detector Comparison: Shi-Tomasi vs. Harris",
) -> Path:
    """Save side-by-side comparison of Shi-Tomasi and Harris corner detection."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    vis_st = draw_feature_points(frame, st_pts, color=(0, 255, 255))
    vis_ha = draw_feature_points(frame, harris_pts, color=(255, 165, 0))

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), dpi=150)
    axes[0].imshow(_bgr_to_rgb(vis_st))
    axes[0].set_title(f"Shi-Tomasi Corners (N = {len(st_pts)})", fontsize=11, fontweight="bold")
    axes[0].axis("off")

    axes[1].imshow(_bgr_to_rgb(vis_ha))
    axes[1].set_title(f"Harris Corners (N = {len(harris_pts)})", fontsize=11, fontweight="bold")
    axes[1].axis("off")

    fig.suptitle(title, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def save_optical_flow_image(
    frame: np.ndarray,
    prev_pts: np.ndarray,
    curr_pts: np.ndarray,
    out_path: str | Path,
    title: str = "Pyramidal Lucas-Kanade Optical Flow",
) -> Path:
    """Save a titled figure showing tracked optical flow vectors."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    vis = draw_optical_flow(frame, prev_pts, curr_pts)

    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    ax.imshow(_bgr_to_rgb(vis))
    ax.set_title(f"{title} ({len(prev_pts)} tracked correspondences, vectors 2.5x scaled)", fontsize=11, fontweight="bold")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def save_ransac_image(
    frame: np.ndarray,
    prev_pts: np.ndarray,
    curr_pts: np.ndarray,
    inlier_mask: np.ndarray,
    estimate: MotionEstimate,
    out_path: str | Path,
    title: str = "RANSAC Inlier / Outlier Classification",
) -> Path:
    """Save a figure illustrating RANSAC inliers vs. outliers."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    vis = draw_ransac_classification(frame, prev_pts, curr_pts, inlier_mask, estimate)

    fig, ax = plt.subplots(figsize=(9, 5.4), dpi=150)
    ax.imshow(_bgr_to_rgb(vis))
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def save_trajectory_plot(
    raw_traj: Trajectory,
    smoothed_traj: Trajectory,
    fps: float,
    out_path: str | Path,
    title: str = "Estimated vs. Smoothed Camera Trajectory",
    smoothed_label: str = "Smoothed Trajectory",
    include_scale: bool = False,
) -> Path:
    """Plot cumulative X, Y, Rotation (and optionally Scale) over time."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    t = np.arange(len(raw_traj)) / max(fps, 1.0)
    n_rows = 4 if include_scale else 3
    fig, axes = plt.subplots(n_rows, 1, figsize=(10, 2.7 * n_rows), sharex=True, dpi=150)

    axes[0].plot(t, raw_traj.x, color="#d62728", alpha=0.75, lw=1.3, label="Original (Shaky)")
    axes[0].plot(t, smoothed_traj.x, color="#1f77b4", lw=2.0, label=smoothed_label)
    axes[0].set_ylabel("X Translation (px)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(loc="upper right", fontsize=9)

    axes[1].plot(t, raw_traj.y, color="#d62728", alpha=0.75, lw=1.3, label="Original (Shaky)")
    axes[1].plot(t, smoothed_traj.y, color="#1f77b4", lw=2.0, label=smoothed_label)
    axes[1].set_ylabel("Y Translation (px)")
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(t, np.rad2deg(raw_traj.a), color="#d62728", alpha=0.75, lw=1.3, label="Original (Shaky)")
    axes[2].plot(t, np.rad2deg(smoothed_traj.a), color="#1f77b4", lw=2.0, label=smoothed_label)
    axes[2].set_ylabel("Rotation (deg)")
    axes[2].grid(True, alpha=0.3)

    if include_scale:
        axes[3].plot(t, np.exp(raw_traj.log_s), color="#d62728", alpha=0.75, lw=1.3)
        axes[3].plot(t, np.exp(smoothed_traj.log_s), color="#1f77b4", lw=2.0)
        axes[3].set_ylabel("Cumulative Scale")
        axes[3].grid(True, alpha=0.3)

    axes[-1].set_xlabel("Time (seconds)")
    fig.suptitle(title, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def save_smoothing_comparison_plot(
    raw_traj: Trajectory,
    smoothed_dict: Dict[str, Trajectory],
    fps: float,
    out_path: str | Path,
    title: str = "Camera Trajectory Smoothing Comparison",
) -> Path:
    """Compare multiple smoothing methods or window sizes on the same axes."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    t = np.arange(len(raw_traj)) / max(fps, 1.0)
    fig, axes = plt.subplots(3, 1, figsize=(11, 8.2), sharex=True, dpi=150)

    axes[0].plot(t, raw_traj.x, color="#888888", lw=1.0, alpha=0.7, label="Original (No Smoothing)")
    axes[1].plot(t, raw_traj.y, color="#888888", lw=1.0, alpha=0.7)
    axes[2].plot(t, np.rad2deg(raw_traj.a), color="#888888", lw=1.0, alpha=0.7)

    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#9467bd", "#d62728", "#17becf"]
    for idx, (label, traj) in enumerate(smoothed_dict.items()):
        c = colors[idx % len(colors)]
        axes[0].plot(t, traj.x, lw=1.8, color=c, label=label)
        axes[1].plot(t, traj.y, lw=1.8, color=c)
        axes[2].plot(t, np.rad2deg(traj.a), lw=1.8, color=c)

    axes[0].set_ylabel("X Translation (px)")
    axes[1].set_ylabel("Y Translation (px)")
    axes[2].set_ylabel("Rotation (deg)")
    axes[2].set_xlabel("Time (seconds)")
    for ax in axes:
        ax.grid(True, alpha=0.3)
    axes[0].legend(loc="best", fontsize=8.5, ncol=2)

    fig.suptitle(title, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def save_interframe_motion_plot(
    orig_medians: np.ndarray,
    stab_medians_dict: Dict[str, np.ndarray],
    fps: float,
    out_path: str | Path,
    title: str = "Inter-Frame Background Motion Magnitude",
) -> Path:
    """Plot per-frame median feature displacement before vs. after stabilization."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    t = np.arange(len(orig_medians)) / max(fps, 1.0)
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=150)
    ax.plot(t, orig_medians, color="#d62728", alpha=0.8, lw=1.2, label=f"Original (mean={np.mean(orig_medians):.2f} px)")

    colors = ["#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e"]
    for idx, (label, vals) in enumerate(stab_medians_dict.items()):
        t_s = np.arange(len(vals)) / max(fps, 1.0)
        ax.plot(t_s, vals, color=colors[idx % len(colors)], lw=1.6, label=f"{label} (mean={np.mean(vals):.2f} px)")

    ax.set_xlabel("Time (seconds)")
    ax.set_ylabel("Median Displacement (px/frame)")
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=9)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def save_four_panel_figure(
    orig_frame: np.ndarray,
    diag: FrameDiagnostics,
    raw_traj: Trajectory,
    smoothed_traj: Trajectory,
    stab_frame: np.ndarray,
    fps: float,
    out_path: str | Path,
    title: str = "Classical Video Stabilization Pipeline Overview",
) -> Path:
    """Generate the academic 4-panel explanation figure.

    Panels:
        1. Original input frame
        2. Feature tracking & RANSAC inlier/outlier visualization
        3. Camera trajectory & smoothing plot (X & Y)
        4. Stabilized output frame
    """
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    vis_track = draw_ransac_classification(
        orig_frame,
        diag.prev_pts,
        diag.curr_pts,
        diag.inlier_mask,
        diag.estimate,
    )

    fig, axes = plt.subplots(2, 2, figsize=(13, 8.2), dpi=160)

    axes[0, 0].imshow(_bgr_to_rgb(orig_frame))
    axes[0, 0].set_title(f"(a) Original Input Frame (t = {diag.frame_idx})", fontsize=11, fontweight="bold")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(_bgr_to_rgb(vis_track))
    axes[0, 1].set_title("(b) PyrLK Optical Flow & RANSAC Inliers/Outliers", fontsize=11, fontweight="bold")
    axes[0, 1].axis("off")

    t = np.arange(len(raw_traj)) / max(fps, 1.0)
    ax_traj = axes[1, 0]
    ax_traj.plot(t, raw_traj.x, color="#d62728", alpha=0.65, lw=1.1, label="Raw X")
    ax_traj.plot(t, smoothed_traj.x, color="#1f77b4", lw=1.8, label="Smoothed X")
    ax_traj.plot(t, raw_traj.y, color="#ff7f0e", alpha=0.65, lw=1.1, linestyle="--", label="Raw Y")
    ax_traj.plot(t, smoothed_traj.y, color="#2ca02c", lw=1.8, linestyle="--", label="Smoothed Y")
    ax_traj.axvline(diag.frame_idx / max(fps, 1.0), color="black", linestyle=":", lw=1.2, alpha=0.7)
    ax_traj.set_title("(c) Camera Trajectory & Smoothing", fontsize=11, fontweight="bold")
    ax_traj.set_xlabel("Time (s)")
    ax_traj.set_ylabel("Cumulative Shift (px)")
    ax_traj.grid(True, alpha=0.3)
    ax_traj.legend(loc="best", fontsize=8, ncol=2)

    axes[1, 1].imshow(_bgr_to_rgb(stab_frame))
    axes[1, 1].set_title(f"(d) Stabilized Output Frame (t = {diag.frame_idx})", fontsize=11, fontweight="bold")
    axes[1, 1].axis("off")

    fig.suptitle(title, fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def save_side_by_side_video(
    orig_frames: Sequence[np.ndarray],
    stab_frames: Sequence[np.ndarray],
    fps: float,
    out_path: str | Path,
    left_label: str = "Original (Shaky)",
    right_label: str = "Stabilized",
) -> Path:
    """Create a synchronized side-by-side comparison video with timestamps and labels."""
    n = min(len(orig_frames), len(stab_frames))
    if n == 0:
        raise ValueError("Empty frame sequences for side-by-side video.")

    h, w = orig_frames[0].shape[:2]
    divider_w = 4
    combined_frames: List[np.ndarray] = []

    for i in range(n):
        left = orig_frames[i].copy()
        right = stab_frames[i].copy()
        if right.shape[:2] != (h, w):
            right = cv2.resize(right, (w, h), interpolation=cv2.INTER_LINEAR)

        ts = i / max(fps, 1.0)
        ts_text = f"Frame {i:04d} | {ts:05.2f}s"

        # Draw subtle header bars on both halves
        for panel, label, accent in (
            (left, left_label, (60, 60, 230)),
            (right, right_label, (40, 200, 60)),
        ):
            bar = panel.copy()
            cv2.rectangle(bar, (0, 0), (w, 34), (15, 15, 15), -1)
            cv2.addWeighted(bar, 0.72, panel, 0.28, 0, panel)
            cv2.putText(panel, label, (10, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.62, accent, 2, cv2.LINE_AA)
            cv2.putText(panel, ts_text, (w - 205, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (235, 235, 235), 1, cv2.LINE_AA)

        divider = np.full((h, divider_w, 3), 240, dtype=np.uint8)
        combined_frames.append(np.hstack([left, divider, right]))

    return write_video(out_path, combined_frames, fps=fps)
