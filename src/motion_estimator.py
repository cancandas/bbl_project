"""RANSAC-based global camera motion estimation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np


@dataclass
class MotionEstimatorConfig:
    """Configuration for RANSAC-based inter-frame motion estimation."""

    model: str = "similarity"  # "similarity" (4-DOF) or "affine" (6-DOF)
    ransac_reproj_threshold: float = 3.0
    max_iters: int = 2000
    confidence: float = 0.99
    refine_iters: int = 10
    min_inliers: int = 10


@dataclass
class MotionEstimate:
    """Estimated inter-frame camera motion parameterized around frame center."""

    dx: float  # horizontal shift at frame center (pixels)
    dy: float  # vertical shift at frame center (pixels)
    da: float  # rotation angle (radians)
    log_s: float  # log uniform scale (0.0 for scale=1.0)
    matrix: np.ndarray  # 2x3 affine matrix in processing coordinates
    inlier_mask: np.ndarray  # boolean mask of shape (M,)
    inlier_count: int
    total_count: int
    valid: bool

    @property
    def inlier_ratio(self) -> float:
        return (self.inlier_count / self.total_count) if self.total_count > 0 else 0.0


def decompose_centered_similarity(
    matrix: np.ndarray, cx: float, cy: float
) -> Tuple[float, float, float, float]:
    """Decompose a 2x3 affine/similarity matrix into center-decoupled parameters.

    Expresses the transformation around the image center ``(cx, cy)`` as:
        p' - c = s * R(da) * (p - c) + [dx, dy]^T

    Decoupling translation from rotation around the image center ensures that
    smoothing the rotation angle does not induce spurious translational drift.

    Returns:
        Tuple ``(dx, dy, da, log_s)``.
    """
    m00, m01, m02 = float(matrix[0, 0]), float(matrix[0, 1]), float(matrix[0, 2])
    m10, m11, m12 = float(matrix[1, 0]), float(matrix[1, 1]), float(matrix[1, 2])

    da = float(np.arctan2(m10, m00))
    scale = float(np.hypot(m00, m10))
    scale = max(scale, 1e-6)
    log_s = float(np.log(scale))

    # Image of the frame center under M minus the frame center
    dx = m00 * cx + m01 * cy + m02 - cx
    dy = m10 * cx + m11 * cy + m12 - cy
    return dx, dy, da, log_s


def build_centered_similarity_matrix(
    dx: float, dy: float, da: float, scale: float, cx: float, cy: float
) -> np.ndarray:
    """Construct a 2x3 OpenCV warp matrix for a similarity transform about ``(cx, cy)``."""
    cos_a = float(scale * np.cos(da))
    sin_a = float(scale * np.sin(da))
    tx = cx + dx - (cos_a * cx - sin_a * cy)
    ty = cy + dy - (sin_a * cx + cos_a * cy)
    return np.array(
        [[cos_a, -sin_a, tx], [sin_a, cos_a, ty]],
        dtype=np.float64,
    )


def estimate_motion(
    prev_pts: np.ndarray,
    curr_pts: np.ndarray,
    frame_shape: Tuple[int, int],
    config: Optional[MotionEstimatorConfig] = None,
    scale_to_original: float = 1.0,
) -> MotionEstimate:
    """Estimate inter-frame global motion from point correspondences via RANSAC.

    Args:
        prev_pts: Source points in frame t, shape (M, 2).
        curr_pts: Destination points in frame t+1, shape (M, 2).
        frame_shape: Processing frame ``(height, width)``.
        config: MotionEstimatorConfig.
        scale_to_original: Multiplier to convert processing-resolution pixels
            back to original video resolution (``1.0 / scale_factor``).
    """
    cfg = config or MotionEstimatorConfig()
    h, w = frame_shape
    cx, cy = w / 2.0, h / 2.0
    total = len(prev_pts)
    identity = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float64)

    min_req = 3 if cfg.model.lower() == "affine" else 2
    if total < max(min_req, cfg.min_inliers):
        return MotionEstimate(
            dx=0.0,
            dy=0.0,
            da=0.0,
            log_s=0.0,
            matrix=identity,
            inlier_mask=np.zeros((total,), dtype=bool),
            inlier_count=0,
            total_count=total,
            valid=False,
        )

    pts_src = prev_pts.reshape(-1, 1, 2).astype(np.float32)
    pts_dst = curr_pts.reshape(-1, 1, 2).astype(np.float32)

    if cfg.model.lower() == "affine":
        mat, inliers = cv2.estimateAffine2D(
            pts_src,
            pts_dst,
            method=cv2.RANSAC,
            ransacReprojThreshold=cfg.ransac_reproj_threshold,
            maxIters=cfg.max_iters,
            confidence=cfg.confidence,
            refineIters=cfg.refine_iters,
        )
    else:
        mat, inliers = cv2.estimateAffinePartial2D(
            pts_src,
            pts_dst,
            method=cv2.RANSAC,
            ransacReprojThreshold=cfg.ransac_reproj_threshold,
            maxIters=cfg.max_iters,
            confidence=cfg.confidence,
            refineIters=cfg.refine_iters,
        )

    if mat is None or inliers is None:
        return MotionEstimate(
            dx=0.0,
            dy=0.0,
            da=0.0,
            log_s=0.0,
            matrix=identity,
            inlier_mask=np.zeros((total,), dtype=bool),
            inlier_count=0,
            total_count=total,
            valid=False,
        )

    mask = inliers.reshape(-1).astype(bool)
    inlier_count = int(np.sum(mask))
    if inlier_count < cfg.min_inliers:
        return MotionEstimate(
            dx=0.0,
            dy=0.0,
            da=0.0,
            log_s=0.0,
            matrix=identity,
            inlier_mask=mask,
            inlier_count=inlier_count,
            total_count=total,
            valid=False,
        )

    dx, dy, da, log_s = decompose_centered_similarity(mat, cx, cy)
    dx *= scale_to_original
    dy *= scale_to_original

    return MotionEstimate(
        dx=dx,
        dy=dy,
        da=da,
        log_s=log_s,
        matrix=mat.astype(np.float64),
        inlier_mask=mask,
        inlier_count=inlier_count,
        total_count=total,
        valid=True,
    )
