"""Generate real visual outputs for all 11 stages of the stabilization pipeline.

Used both for the pre-loaded default sequence on Slide 4 and for any new video
uploaded live via ``POST /api/stabilize``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.motion_estimator import build_centered_similarity_matrix
from src.stabilizer import StabilizationResult
from src.visualizer import (
    draw_feature_points,
    draw_optical_flow,
    draw_ransac_classification,
)


def _save_bgr_image(img_bgr: np.ndarray, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), img_bgr)


def _save_raw_trajectory_plot(result: StabilizationResult, out_path: Path) -> None:
    t = np.arange(len(result.raw_trajectory)) / max(result.metadata.fps, 1.0)
    fig, axes = plt.subplots(3, 1, figsize=(8.5, 5.2), sharex=True, dpi=130, facecolor="#0b1120")
    for ax in axes:
        ax.set_facecolor("#0f172a")
        ax.tick_params(colors="#94a3b8", labelsize=8.5)
        for spine in ax.spines.values():
            spine.set_color("#334155")
        ax.grid(True, color="#1e293b", alpha=0.8)

    axes[0].plot(t, result.raw_trajectory.x, color="#fb7185", lw=1.5)
    axes[0].set_ylabel("X (px)", color="#e2e8f0", fontsize=9)
    axes[1].plot(t, result.raw_trajectory.y, color="#fbbf24", lw=1.5)
    axes[1].set_ylabel("Y (px)", color="#e2e8f0", fontsize=9)
    axes[2].plot(t, np.rad2deg(result.raw_trajectory.a), color="#38bdf8", lw=1.5)
    axes[2].set_ylabel("Rot (°)", color="#e2e8f0", fontsize=9)
    axes[2].set_xlabel("Time (s)", color="#cbd5e1", fontsize=9)

    fig.suptitle("Stage 06 — Raw Cumulative Camera Trajectory", color="#f1f5f9", fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)


def _save_smoothed_trajectory_plot(result: StabilizationResult, out_path: Path) -> None:
    t = np.arange(len(result.raw_trajectory)) / max(result.metadata.fps, 1.0)
    fig, axes = plt.subplots(3, 1, figsize=(8.5, 5.2), sharex=True, dpi=130, facecolor="#0b1120")
    for ax in axes:
        ax.set_facecolor("#0f172a")
        ax.tick_params(colors="#94a3b8", labelsize=8.5)
        for spine in ax.spines.values():
            spine.set_color("#334155")
        ax.grid(True, color="#1e293b", alpha=0.8)

    axes[0].plot(t, result.raw_trajectory.x, color="#fb7185", alpha=0.55, lw=1.1, label="Raw")
    axes[0].plot(t, result.smoothed_trajectory.x, color="#34d399", lw=2.0, label="Smoothed")
    axes[0].set_ylabel("X (px)", color="#e2e8f0", fontsize=9)
    axes[0].legend(loc="upper right", fontsize=8, facecolor="#0f172a", edgecolor="#334155", labelcolor="#e2e8f0")

    axes[1].plot(t, result.raw_trajectory.y, color="#fb7185", alpha=0.55, lw=1.1)
    axes[1].plot(t, result.smoothed_trajectory.y, color="#34d399", lw=2.0)
    axes[1].set_ylabel("Y (px)", color="#e2e8f0", fontsize=9)

    axes[2].plot(t, np.rad2deg(result.raw_trajectory.a), color="#fb7185", alpha=0.55, lw=1.1)
    axes[2].plot(t, np.rad2deg(result.smoothed_trajectory.a), color="#34d399", lw=2.0)
    axes[2].set_ylabel("Rot (°)", color="#e2e8f0", fontsize=9)
    axes[2].set_xlabel("Time (s)", color="#cbd5e1", fontsize=9)

    m_label = result.config.smoothing_method.replace("_", " ").title()
    fig.suptitle(
        f"Stage 07 — Trajectory Smoothing ({m_label}, W={result.config.window_size})",
        color="#f1f5f9",
        fontsize=11,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(out_path, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)


def _save_correction_plot(result: StabilizationResult, out_path: Path) -> None:
    t = np.arange(len(result.correction.dx)) / max(result.metadata.fps, 1.0)
    fig, axes = plt.subplots(3, 1, figsize=(8.5, 5.2), sharex=True, dpi=130, facecolor="#0b1120")
    for ax in axes:
        ax.set_facecolor("#0f172a")
        ax.tick_params(colors="#94a3b8", labelsize=8.5)
        for spine in ax.spines.values():
            spine.set_color("#334155")
        ax.grid(True, color="#1e293b", alpha=0.8)
        ax.axhline(0.0, color="#475569", lw=0.8, linestyle="--")

    axes[0].plot(t, result.correction.dx, color="#38bdf8", lw=1.5)
    axes[0].set_ylabel("δx (px)", color="#e2e8f0", fontsize=9)
    axes[1].plot(t, result.correction.dy, color="#a78bfa", lw=1.5)
    axes[1].set_ylabel("δy (px)", color="#e2e8f0", fontsize=9)
    axes[2].plot(t, np.rad2deg(result.correction.da), color="#34d399", lw=1.5)
    axes[2].set_ylabel("δθ (°)", color="#e2e8f0", fontsize=9)
    axes[2].set_xlabel("Time (s)", color="#cbd5e1", fontsize=9)

    fig.suptitle("Stage 08 — Per-Frame Motion Correction (Smoothed − Raw)", color="#f1f5f9", fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)


def generate_pipeline_stage_outputs(
    result: StabilizationResult,
    out_dir: Path,
    url_prefix: str,
) -> Dict[str, object]:
    """Generate visual artifacts for Stages 1–10 (Stage 11 is the synchronized video pair).

    Returns a dictionary mapping stage keys ``"1".."10"`` to image URLs plus a
    representative frame summary for HUD captions.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    n_diags = len(result.diagnostics)

    # Pick a representative frame with strong correction & plenty of correspondences
    if n_diags > 4:
        lo = max(1, int(n_diags * 0.15))
        hi = max(lo + 1, int(n_diags * 0.85))
        corr_mag = np.hypot(result.correction.dx[lo:hi], result.correction.dy[lo:hi])
        rep_idx = lo + int(np.argmax(corr_mag))
    else:
        rep_idx = 0

    orig_bgr = result.original_frames[rep_idx]
    gray = cv2.cvtColor(orig_bgr, cv2.COLOR_BGR2GRAY)
    gray_bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    diag = result.diagnostics[min(rep_idx, max(0, n_diags - 1))]

    # Stage 1: Raw Input Frame
    _save_bgr_image(orig_bgr, out_dir / "stage_01_input.jpg")

    # Stage 2: Grayscale Frame
    _save_bgr_image(gray_bgr, out_dir / "stage_02_grayscale.jpg")

    # Stage 3: Shi-Tomasi Corners
    feat_vis = draw_feature_points(gray_bgr, diag.detected_pts, color=(0, 235, 255), radius=3)
    _save_bgr_image(feat_vis, out_dir / "stage_03_features.jpg")

    # Stage 4: Pyramidal Lucas-Kanade Optical Flow
    flow_vis = draw_optical_flow(orig_bgr, diag.prev_pts, diag.curr_pts, scale_arrow=2.5)
    _save_bgr_image(flow_vis, out_dir / "stage_04_optical_flow.jpg")

    # Stage 5: RANSAC Inliers / Outliers
    ransac_vis = draw_ransac_classification(
        orig_bgr, diag.prev_pts, diag.curr_pts, diag.inlier_mask, diag.estimate, scale_arrow=2.5
    )
    _save_bgr_image(ransac_vis, out_dir / "stage_05_ransac.jpg")

    # Stage 6: Raw Trajectory
    _save_raw_trajectory_plot(result, out_dir / "stage_06_raw_trajectory.png")

    # Stage 7: Smoothed Trajectory
    _save_smoothed_trajectory_plot(result, out_dir / "stage_07_smoothed_trajectory.png")

    # Stage 8: Per-Frame Motion Correction
    _save_correction_plot(result, out_dir / "stage_08_correction.png")

    # Stage 9: Affine Warping (explicit black borders, NO overlay)
    h, w = result.metadata.height, result.metadata.width
    mat = build_centered_similarity_matrix(
        dx=float(result.correction.dx[rep_idx]),
        dy=float(result.correction.dy[rep_idx]),
        da=float(result.correction.da[rep_idx]),
        scale=float(result.correction.scale[rep_idx]),
        cx=w / 2.0,
        cy=h / 2.0,
    )
    warped_black = cv2.warpAffine(
        orig_bgr, mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT
    )
    _save_bgr_image(warped_black, out_dir / "stage_09_warped_clean.jpg")

    # Stage 10: Border Cropping — (a) same warped frame with the amber crop box, (b) result after crop + resize
    x1, y1, x2, y2 = result.crop_box
    boxed = warped_black.copy()
    if (x1, y1, x2, y2) != (0, 0, w, h):
        cv2.rectangle(boxed, (x1, y1), (x2, y2), (56, 189, 248), 3)  # BGR -> amber
    _save_bgr_image(boxed, out_dir / "stage_10_crop_box.jpg")
    _save_bgr_image(result.stabilized_frames[rep_idx], out_dir / "stage_10_cropped.jpg")

    prefix = url_prefix.rstrip("/")
    return {
        "rep_frame_idx": rep_idx,
        "detected_count": int(len(diag.detected_pts)),
        "tracked_count": int(len(diag.prev_pts)),
        "inlier_count": int(diag.estimate.inlier_count),
        "inlier_ratio_pct": round(diag.estimate.inlier_ratio * 100.0, 1),
        "corr_dx_px": round(float(result.correction.dx[rep_idx]), 2),
        "corr_dy_px": round(float(result.correction.dy[rep_idx]), 2),
        "corr_da_deg": round(float(np.rad2deg(result.correction.da[rep_idx])), 3),
        "crop_area_lost_pct": round(result.crop_area_lost_pct, 2),
        "images": {
            "1": f"{prefix}/stage_01_input.jpg",
            "2": f"{prefix}/stage_02_grayscale.jpg",
            "3": f"{prefix}/stage_03_features.jpg",
            "4": f"{prefix}/stage_04_optical_flow.jpg",
            "5": f"{prefix}/stage_05_ransac.jpg",
            "6": f"{prefix}/stage_06_raw_trajectory.png",
            "7": f"{prefix}/stage_07_smoothed_trajectory.png",
            "8": f"{prefix}/stage_08_correction.png",
            "9": f"{prefix}/stage_09_warped_clean.jpg",
            "10": f"{prefix}/stage_10_crop_box.jpg",
            "10b": f"{prefix}/stage_10_cropped.jpg",
        },
    }
