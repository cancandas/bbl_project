"""Quantitative evaluation metrics for classical video stabilization."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

from .feature_detector import FeatureDetectorConfig, detect_features
from .motion_estimator import MotionEstimatorConfig, estimate_motion
from .optical_flow import OpticalFlowConfig, track_features
from .trajectory import Trajectory, accumulate_trajectory, wrap_angle


@dataclass
class InterFrameMotionMetrics:
    """Measured background feature displacement between consecutive frames."""

    per_frame_median_px: np.ndarray
    per_frame_mean_px: np.ndarray
    mean_of_medians_px: float
    overall_mean_px: float
    overall_std_px: float
    estimated_trajectory: Trajectory


@dataclass
class SmoothnessMetrics:
    """Second-order temporal difference (acceleration) smoothness metrics."""

    trans_acc_mse: float  # px^2 / frame^4
    trans_acc_rms: float  # px / frame^2
    rot_acc_mse_deg2: float  # deg^2 / frame^4
    rot_acc_rms_deg: float  # deg / frame^2


@dataclass
class ReferenceQualityMetrics:
    """Frame-to-frame image similarity metrics on valid overlapping regions."""

    psnr_mean: float
    psnr_std: float
    ssim_mean: float
    ssim_std: float
    valid_area_pct: float


@dataclass
class SyntheticAccuracyMetrics:
    """Motion estimation and residual trajectory accuracy against synthetic ground truth."""

    est_mae_dx_px: float
    est_mae_dy_px: float
    est_mae_da_deg: float
    est_rmse_dx_px: float
    est_rmse_dy_px: float
    est_rmse_da_deg: float
    raw_traj_rmse_xy_px: float
    stab_traj_rmse_xy_px: float
    raw_traj_rmse_a_deg: float
    stab_traj_rmse_a_deg: float


def measure_interframe_motion(
    frames: List[np.ndarray],
    feature_config: Optional[FeatureDetectorConfig] = None,
    flow_config: Optional[OpticalFlowConfig] = None,
    motion_config: Optional[MotionEstimatorConfig] = None,
) -> InterFrameMotionMetrics:
    """Measure inter-frame background feature displacement on a video sequence.

    Re-runs Shi-Tomasi + PyrLK + RANSAC directly on the given frames so that
    original and stabilized videos are evaluated identically.
    """
    f_cfg = feature_config or FeatureDetectorConfig()
    lk_cfg = flow_config or OpticalFlowConfig()
    m_cfg = motion_config or MotionEstimatorConfig()

    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    h, w = grays[0].shape[:2]

    medians: List[float] = []
    means: List[float] = []
    estimates = []

    for t in range(len(grays) - 1):
        pts = detect_features(grays[t], f_cfg)
        tr = track_features(grays[t], grays[t + 1], pts, lk_cfg)
        est = estimate_motion(tr.prev_pts, tr.curr_pts, (h, w), m_cfg)
        estimates.append(est)

        if est.valid and np.any(est.inlier_mask):
            disp = np.linalg.norm(
                tr.curr_pts[est.inlier_mask] - tr.prev_pts[est.inlier_mask], axis=1
            )
            medians.append(float(np.median(disp)))
            means.append(float(np.mean(disp)))
        elif len(tr.prev_pts) > 0:
            disp = np.linalg.norm(tr.curr_pts - tr.prev_pts, axis=1)
            medians.append(float(np.median(disp)))
            means.append(float(np.mean(disp)))
        else:
            medians.append(0.0)
            means.append(0.0)

    med_arr = np.array(medians, dtype=np.float64)
    mean_arr = np.array(means, dtype=np.float64)
    traj = accumulate_trajectory(estimates)

    return InterFrameMotionMetrics(
        per_frame_median_px=med_arr,
        per_frame_mean_px=mean_arr,
        mean_of_medians_px=float(np.mean(med_arr)) if len(med_arr) else 0.0,
        overall_mean_px=float(np.mean(mean_arr)) if len(mean_arr) else 0.0,
        overall_std_px=float(np.std(med_arr)) if len(med_arr) else 0.0,
        estimated_trajectory=traj,
    )


def compute_trajectory_smoothness(trajectory: Trajectory) -> SmoothnessMetrics:
    """Compute second-order temporal difference (acceleration) smoothness.

    acceleration_t = trajectory[t+1] - 2 * trajectory[t] + trajectory[t-1]

    Lower values indicate a smoother camera trajectory.
    """
    n = len(trajectory)
    if n < 3:
        return SmoothnessMetrics(0.0, 0.0, 0.0, 0.0)

    acc_x = trajectory.x[2:] - 2.0 * trajectory.x[1:-1] + trajectory.x[:-2]
    acc_y = trajectory.y[2:] - 2.0 * trajectory.y[1:-1] + trajectory.y[:-2]

    # Angle-wrapped first differences, then second difference
    da_fwd = wrap_angle(trajectory.a[2:] - trajectory.a[1:-1])
    da_bwd = wrap_angle(trajectory.a[1:-1] - trajectory.a[:-2])
    acc_a_deg = np.rad2deg(wrap_angle(da_fwd - da_bwd))

    trans_acc_mse = float(np.mean(acc_x**2 + acc_y**2))
    trans_acc_rms = float(np.sqrt(trans_acc_mse))
    rot_acc_mse = float(np.mean(acc_a_deg**2))
    rot_acc_rms = float(np.sqrt(rot_acc_mse))

    return SmoothnessMetrics(
        trans_acc_mse=trans_acc_mse,
        trans_acc_rms=trans_acc_rms,
        rot_acc_mse_deg2=rot_acc_mse,
        rot_acc_rms_deg=rot_acc_rms,
    )


def compute_reference_quality(
    candidate_frames: List[np.ndarray],
    reference_frames: List[np.ndarray],
    border_margin_ratio: float = 0.12,
    sample_step: int = 1,
    start_frame: int = 0,
) -> ReferenceQualityMetrics:
    """Compute PSNR and SSIM on the valid interior overlapping region.

    This should only be called when ``candidate_frames`` and ``reference_frames``
    share the same geometric pixel grid (e.g., synthetic ground-truth experiments
    using uncropped warped frames). Cropping a fixed interior margin avoids
    black-border distortion.
    """
    n = min(len(candidate_frames), len(reference_frames))
    if n <= start_frame:
        return ReferenceQualityMetrics(0.0, 0.0, 0.0, 0.0, 0.0)

    h, w = reference_frames[0].shape[:2]
    mx = int(round(w * border_margin_ratio))
    my = int(round(h * border_margin_ratio))
    x1, y1, x2, y2 = mx, my, w - mx, h - my
    valid_area_pct = ((x2 - x1) * (y2 - y1)) / float(w * h) * 100.0

    psnrs: List[float] = []
    ssims: List[float] = []

    for i in range(start_frame, n, max(1, sample_step)):
        cand = candidate_frames[i]
        ref = reference_frames[i]
        if cand.shape[:2] != ref.shape[:2]:
            cand = cv2.resize(cand, (w, h), interpolation=cv2.INTER_LINEAR)

        c_roi = cand[y1:y2, x1:x2]
        r_roi = ref[y1:y2, x1:x2]

        mse = float(np.mean((r_roi.astype(np.float64) - c_roi.astype(np.float64)) ** 2))
        if mse > 1e-10:
            psnrs.append(float(10.0 * np.log10((255.0**2) / mse)))
        c_gray = cv2.cvtColor(c_roi, cv2.COLOR_BGR2GRAY)
        r_gray = cv2.cvtColor(r_roi, cv2.COLOR_BGR2GRAY)
        ssims.append(float(structural_similarity(r_gray, c_gray, data_range=255)))

    return ReferenceQualityMetrics(
        psnr_mean=float(np.mean(psnrs)) if psnrs else 0.0,
        psnr_std=float(np.std(psnrs)) if psnrs else 0.0,
        ssim_mean=float(np.mean(ssims)) if ssims else 0.0,
        ssim_std=float(np.std(ssims)) if ssims else 0.0,
        valid_area_pct=valid_area_pct,
    )


def evaluate_synthetic_motion_accuracy(
    gt_trajectory: Trajectory,
    est_trajectory: Trajectory,
    smoothed_trajectory: Trajectory,
) -> SyntheticAccuracyMetrics:
    """Compare estimated & stabilized trajectories against synthetic ground truth.

    In a static-scene synthetic experiment where frame ``t`` was warped by
    ``gt_trajectory[t]``, the ideal stabilized residual relative to the static
    reference is ``gt_trajectory[t] + correction[t] = gt_trajectory[t] + (smoothed[t] - est[t])``.
    """
    gt_dx = np.diff(gt_trajectory.x)
    gt_dy = np.diff(gt_trajectory.y)
    gt_da = wrap_angle(np.diff(gt_trajectory.a))

    est_dx = np.diff(est_trajectory.x)
    est_dy = np.diff(est_trajectory.y)
    est_da = wrap_angle(np.diff(est_trajectory.a))

    err_dx = est_dx - gt_dx
    err_dy = est_dy - gt_dy
    err_da_deg = np.rad2deg(wrap_angle(est_da - gt_da))

    # Residual camera shake relative to the static ground truth
    # Subtract mean offset so constant global framing shift does not penalize residual shake
    raw_x = gt_trajectory.x - np.mean(gt_trajectory.x)
    raw_y = gt_trajectory.y - np.mean(gt_trajectory.y)
    raw_a_deg = np.rad2deg(gt_trajectory.a - np.mean(gt_trajectory.a))

    res_x = gt_trajectory.x + (smoothed_trajectory.x - est_trajectory.x)
    res_y = gt_trajectory.y + (smoothed_trajectory.y - est_trajectory.y)
    res_a = gt_trajectory.a + (smoothed_trajectory.a - est_trajectory.a)

    res_x = res_x - np.mean(res_x)
    res_y = res_y - np.mean(res_y)
    res_a_deg = np.rad2deg(res_a - np.mean(res_a))

    return SyntheticAccuracyMetrics(
        est_mae_dx_px=float(np.mean(np.abs(err_dx))),
        est_mae_dy_px=float(np.mean(np.abs(err_dy))),
        est_mae_da_deg=float(np.mean(np.abs(err_da_deg))),
        est_rmse_dx_px=float(np.sqrt(np.mean(err_dx**2))),
        est_rmse_dy_px=float(np.sqrt(np.mean(err_dy**2))),
        est_rmse_da_deg=float(np.sqrt(np.mean(err_da_deg**2))),
        raw_traj_rmse_xy_px=float(np.sqrt(np.mean(raw_x**2 + raw_y**2))),
        stab_traj_rmse_xy_px=float(np.sqrt(np.mean(res_x**2 + res_y**2))),
        raw_traj_rmse_a_deg=float(np.sqrt(np.mean(raw_a_deg**2))),
        stab_traj_rmse_a_deg=float(np.sqrt(np.mean(res_a_deg**2))),
    )
