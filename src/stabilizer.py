"""End-to-end classical computer vision video stabilization pipeline."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from .feature_detector import FeatureDetectorConfig, detect_features
from .motion_estimator import (
    MotionEstimate,
    MotionEstimatorConfig,
    build_centered_similarity_matrix,
    estimate_motion,
)
from .optical_flow import OpticalFlowConfig, TrackResult, track_features
from .smoothing import smooth_trajectory
from .trajectory import MotionCorrection, Trajectory, accumulate_trajectory, compute_correction
from .video_reader import VideoMetadata, read_video


@dataclass
class StabilizerConfig:
    """Full configuration for the classical video stabilization pipeline."""

    feature_config: FeatureDetectorConfig = field(default_factory=FeatureDetectorConfig)
    flow_config: OpticalFlowConfig = field(default_factory=OpticalFlowConfig)
    motion_config: MotionEstimatorConfig = field(default_factory=MotionEstimatorConfig)
    smoothing_method: str = "gaussian"  # "none", "moving_average", "gaussian"
    window_size: int = 15
    gaussian_sigma: Optional[float] = None
    include_scale: bool = False
    crop_mode: str = "adaptive"  # "none", "fixed", "adaptive"
    fixed_crop_ratio: float = 0.05  # per-side fraction for "fixed" mode
    max_adaptive_crop_ratio: float = 0.15  # cap per-side crop in "adaptive" mode
    border_mode: str = "black"  # "black" or "replicate"
    process_width: Optional[int] = None


@dataclass
class FrameDiagnostics:
    """Per-step tracking and RANSAC diagnostics for visualization."""

    frame_idx: int  # index t (transition t -> t+1)
    detected_pts: np.ndarray  # shape (K, 2) in original resolution
    prev_pts: np.ndarray  # shape (M, 2) in original resolution
    curr_pts: np.ndarray  # shape (M, 2) in original resolution
    inlier_mask: np.ndarray  # shape (M,) bool
    estimate: MotionEstimate


@dataclass
class StabilizationResult:
    """Complete output of a stabilization run, including diagnostics and timing."""

    metadata: VideoMetadata
    config: StabilizerConfig
    original_frames: List[np.ndarray]
    stabilized_frames: List[np.ndarray]
    warped_uncropped_frames: List[np.ndarray]
    estimates: List[MotionEstimate]
    raw_trajectory: Trajectory
    smoothed_trajectory: Trajectory
    correction: MotionCorrection
    diagnostics: List[FrameDiagnostics]
    crop_box: Tuple[int, int, int, int]  # (x1, y1, x2, y2)
    crop_area_lost_pct: float
    timings: Dict[str, float]


def _compute_adaptive_crop_box(
    width: int,
    height: int,
    correction: MotionCorrection,
    max_crop_ratio: float,
) -> Tuple[int, int, int, int]:
    """Compute the largest centered aspect-ratio-preserving crop box without black borders.

    Projects the inverse warp onto the 4 frame corners for every frame to find
    the worst-case inward border intrusion, then enforces aspect ratio and caps
    at ``max_crop_ratio`` per side.
    """
    cx, cy = width / 2.0, height / 2.0
    max_margin_frac = 0.0

    # Sample boundary points of a unit mask warped by each frame's correction
    corners = np.array(
        [[0.0, 0.0], [width - 1.0, 0.0], [width - 1.0, height - 1.0], [0.0, height - 1.0]],
        dtype=np.float64,
    )

    for i in range(len(correction.dx)):
        dx = float(correction.dx[i])
        dy = float(correction.dy[i])
        da = float(correction.da[i])
        s = float(correction.scale[i])

        # Conservative analytical bound for centered similarity warp intrusion
        # Shift intrusion
        frac_x = abs(dx) / float(width)
        frac_y = abs(dy) / float(height)

        # Rotation intrusion at corners
        rot_x = (abs(np.sin(da)) * (height / 2.0) + (1.0 - np.cos(da)) * (width / 2.0)) / float(width)
        rot_y = (abs(np.sin(da)) * (width / 2.0) + (1.0 - np.cos(da)) * (height / 2.0)) / float(height)

        # Scale intrusion when shrinking (s < 1)
        scale_intrusion = max(0.0, (1.0 - s) * 0.5)

        margin_frac = max(frac_x + rot_x + scale_intrusion, frac_y + rot_y + scale_intrusion)
        if margin_frac > max_margin_frac:
            max_margin_frac = margin_frac

    # Add tiny safety padding (0.5%) if any motion occurred
    if max_margin_frac > 0.0:
        max_margin_frac += 0.005

    clamped_frac = min(max_margin_frac, max_crop_ratio)
    mx = int(np.ceil(clamped_frac * width))
    my = int(np.ceil(clamped_frac * height))

    x1 = min(mx, width // 4)
    y1 = min(my, height // 4)
    x2 = max(width - x1, x1 + 2)
    y2 = max(height - y1, y1 + 2)
    return (x1, y1, x2, y2)


def _compute_crop_box(
    width: int,
    height: int,
    correction: MotionCorrection,
    config: StabilizerConfig,
) -> Tuple[Tuple[int, int, int, int], float]:
    """Determine crop box and percentage of image area lost."""
    mode = config.crop_mode.lower().strip()
    if mode == "none":
        return (0, 0, width, height), 0.0

    if mode == "fixed":
        r = max(0.0, min(config.fixed_crop_ratio, 0.40))
        mx = int(round(r * width))
        my = int(round(r * height))
        box = (mx, my, width - mx, height - my)
    elif mode == "adaptive":
        box = _compute_adaptive_crop_box(
            width, height, correction, config.max_adaptive_crop_ratio
        )
    else:
        raise ValueError(f"Unsupported crop_mode: {config.crop_mode!r}")

    x1, y1, x2, y2 = box
    crop_area = max(1, (x2 - x1) * (y2 - y1))
    total_area = max(1, width * height)
    area_lost_pct = (1.0 - crop_area / float(total_area)) * 100.0
    return box, area_lost_pct


def analyze_video_motion(
    color_frames: List[np.ndarray],
    gray_frames: List[np.ndarray],
    metadata: VideoMetadata,
    config: StabilizerConfig,
) -> Tuple[List[MotionEstimate], Trajectory, List[FrameDiagnostics], Dict[str, float]]:
    """Run Steps 2-5: Feature detection, optical flow tracking, RANSAC, and trajectory.

    Separated from smoothing/warping so comparative smoothing experiments reuse
    the exact same motion trajectory with zero drift.
    """
    t0 = time.perf_counter()
    n_frames = len(gray_frames)
    scale_to_orig = 1.0 / metadata.scale_factor
    proc_shape = gray_frames[0].shape[:2]

    estimates: List[MotionEstimate] = []
    diagnostics: List[FrameDiagnostics] = []

    t_detect_total = 0.0
    t_flow_total = 0.0
    t_motion_total = 0.0

    # Initial feature detection on frame 0
    td0 = time.perf_counter()
    active_pts = detect_features(gray_frames[0], config.feature_config)
    t_detect_total += time.perf_counter() - td0

    for t in range(n_frames - 1):
        # Periodic or low-count re-detection
        need_redetect = (
            len(active_pts) < config.flow_config.min_features
            or (
                config.flow_config.redetect_interval > 0
                and t > 0
                and (t % config.flow_config.redetect_interval == 0)
            )
        )
        if need_redetect:
            td0 = time.perf_counter()
            active_pts = detect_features(gray_frames[t], config.feature_config)
            t_detect_total += time.perf_counter() - td0

        detected_orig = (
            active_pts.reshape(-1, 2) * scale_to_orig
            if len(active_pts) > 0
            else np.empty((0, 2), dtype=np.float32)
        )

        # Optical flow tracking t -> t+1
        tf0 = time.perf_counter()
        track_res: TrackResult = track_features(
            gray_frames[t], gray_frames[t + 1], active_pts, config.flow_config
        )
        t_flow_total += time.perf_counter() - tf0

        # If tracking dropped too many points, retry once with fresh detection on frame t
        if len(track_res.prev_pts) < config.motion_config.min_inliers:
            td0 = time.perf_counter()
            fresh_pts = detect_features(gray_frames[t], config.feature_config)
            t_detect_total += time.perf_counter() - td0
            tf0 = time.perf_counter()
            track_res = track_features(
                gray_frames[t], gray_frames[t + 1], fresh_pts, config.flow_config
            )
            t_flow_total += time.perf_counter() - tf0
            detected_orig = (
                fresh_pts.reshape(-1, 2) * scale_to_orig
                if len(fresh_pts) > 0
                else np.empty((0, 2), dtype=np.float32)
            )

        # RANSAC global motion estimation
        tm0 = time.perf_counter()
        est = estimate_motion(
            track_res.prev_pts,
            track_res.curr_pts,
            frame_shape=proc_shape,
            config=config.motion_config,
            scale_to_original=scale_to_orig,
        )
        t_motion_total += time.perf_counter() - tm0

        estimates.append(est)
        diagnostics.append(
            FrameDiagnostics(
                frame_idx=t,
                detected_pts=detected_orig,
                prev_pts=track_res.prev_pts * scale_to_orig,
                curr_pts=track_res.curr_pts * scale_to_orig,
                inlier_mask=est.inlier_mask,
                estimate=est,
            )
        )

        # Propagate tracked inliers to next frame
        if est.valid and np.any(est.inlier_mask):
            active_pts = track_res.curr_pts[est.inlier_mask].reshape(-1, 1, 2)
        elif len(track_res.curr_pts) > 0:
            active_pts = track_res.curr_pts.reshape(-1, 1, 2)
        else:
            active_pts = np.empty((0, 1, 2), dtype=np.float32)

    raw_trajectory = accumulate_trajectory(estimates)
    t_analysis_total = time.perf_counter() - t0

    timings = {
        "feature_detection_sec": t_detect_total,
        "optical_flow_sec": t_flow_total,
        "motion_estimation_sec": t_motion_total,
        "analysis_total_sec": t_analysis_total,
    }
    return estimates, raw_trajectory, diagnostics, timings


def apply_smoothing_and_warp(
    color_frames: List[np.ndarray],
    metadata: VideoMetadata,
    estimates: List[MotionEstimate],
    raw_trajectory: Trajectory,
    diagnostics: List[FrameDiagnostics],
    analysis_timings: Dict[str, float],
    config: StabilizerConfig,
) -> StabilizationResult:
    """Run Steps 6-8: Smooth trajectory, warp frames, and crop borders."""
    ts0 = time.perf_counter()
    smoothed_traj = smooth_trajectory(
        raw_trajectory,
        method=config.smoothing_method,
        window_size=config.window_size,
        sigma=config.gaussian_sigma,
    )
    correction = compute_correction(
        raw_trajectory, smoothed_traj, include_scale=config.include_scale
    )
    t_smooth = time.perf_counter() - ts0

    tw0 = time.perf_counter()
    h, w = metadata.height, metadata.width
    cx, cy = w / 2.0, h / 2.0
    crop_box, crop_area_lost_pct = _compute_crop_box(w, h, correction, config)
    x1, y1, x2, y2 = crop_box

    cv_border = (
        cv2.BORDER_REPLICATE
        if config.border_mode.lower() == "replicate"
        else cv2.BORDER_CONSTANT
    )

    warped_uncropped: List[np.ndarray] = []
    stabilized_frames: List[np.ndarray] = []

    for i, frame in enumerate(color_frames):
        mat = build_centered_similarity_matrix(
            dx=float(correction.dx[i]),
            dy=float(correction.dy[i]),
            da=float(correction.da[i]),
            scale=float(correction.scale[i]),
            cx=cx,
            cy=cy,
        )
        warped = cv2.warpAffine(
            frame,
            mat,
            (w, h),
            flags=cv2.INTER_LINEAR,
            borderMode=cv_border,
        )
        warped_uncropped.append(warped)

        if (x1, y1, x2, y2) != (0, 0, w, h):
            cropped = warped[y1:y2, x1:x2]
            out_frame = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)
        else:
            out_frame = warped
        stabilized_frames.append(out_frame)

    t_warp = time.perf_counter() - tw0

    total_sec = analysis_timings["analysis_total_sec"] + t_smooth + t_warp
    n_frames = len(color_frames)
    timings = dict(analysis_timings)
    timings.update(
        {
            "smoothing_sec": t_smooth,
            "warping_and_crop_sec": t_warp,
            "total_sec": total_sec,
            "ms_per_frame": (total_sec / max(1, n_frames)) * 1000.0,
            "processing_fps": n_frames / max(1e-6, total_sec),
        }
    )

    return StabilizationResult(
        metadata=metadata,
        config=config,
        original_frames=color_frames,
        stabilized_frames=stabilized_frames,
        warped_uncropped_frames=warped_uncropped,
        estimates=estimates,
        raw_trajectory=raw_trajectory,
        smoothed_trajectory=smoothed_traj,
        correction=correction,
        diagnostics=diagnostics,
        crop_box=crop_box,
        crop_area_lost_pct=crop_area_lost_pct,
        timings=timings,
    )


def stabilize_video(
    video_path: str,
    config: Optional[StabilizerConfig] = None,
    max_frames: Optional[int] = None,
) -> StabilizationResult:
    """Load and stabilize a video end-to-end."""
    cfg = config or StabilizerConfig()
    color_frames, gray_frames, metadata = read_video(
        video_path, max_frames=max_frames, process_width=cfg.process_width
    )
    estimates, raw_traj, diagnostics, analysis_timings = analyze_video_motion(
        color_frames, gray_frames, metadata, cfg
    )
    return apply_smoothing_and_warp(
        color_frames=color_frames,
        metadata=metadata,
        estimates=estimates,
        raw_trajectory=raw_traj,
        diagnostics=diagnostics,
        analysis_timings=analysis_timings,
        config=cfg,
    )
