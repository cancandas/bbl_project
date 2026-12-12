"""Pyramidal Lucas-Kanade optical flow feature tracking."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np


@dataclass
class OpticalFlowConfig:
    """Configuration for Pyramidal Lucas-Kanade feature tracking."""

    win_size: Tuple[int, int] = (21, 21)
    max_level: int = 3
    max_iter: int = 30
    epsilon: float = 0.01
    fb_check: bool = True
    fb_threshold: float = 1.5
    max_displacement_ratio: float = 0.20
    min_features: int = 80
    redetect_interval: int = 5


@dataclass
class TrackResult:
    """Filtered point correspondences between consecutive frames."""

    prev_pts: np.ndarray  # shape (M, 2), float32
    curr_pts: np.ndarray  # shape (M, 2), float32
    fb_errors: np.ndarray  # shape (M,), float32
    raw_count: int


def track_features(
    prev_gray: np.ndarray,
    curr_gray: np.ndarray,
    prev_pts: np.ndarray,
    config: Optional[OpticalFlowConfig] = None,
) -> TrackResult:
    """Track corner points from ``prev_gray`` to ``curr_gray`` via PyrLK.

    Applies forward tracking, optional forward-backward consistency check,
    image-bounds validation, and maximum displacement rejection.
    """
    cfg = config or OpticalFlowConfig()
    if prev_pts is None or len(prev_pts) == 0:
        empty = np.empty((0, 2), dtype=np.float32)
        return TrackResult(empty, empty, np.empty((0,), dtype=np.float32), 0)

    pts_in = prev_pts.reshape(-1, 1, 2).astype(np.float32)
    raw_count = len(pts_in)

    criteria = (
        cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT,
        cfg.max_iter,
        cfg.epsilon,
    )
    lk_params = dict(
        winSize=cfg.win_size,
        maxLevel=cfg.max_level,
        criteria=criteria,
    )

    curr_pts, status_fwd, _ = cv2.calcOpticalFlowPyrLK(
        prev_gray, curr_gray, pts_in, None, **lk_params
    )
    if curr_pts is None or status_fwd is None:
        empty = np.empty((0, 2), dtype=np.float32)
        return TrackResult(empty, empty, np.empty((0,), dtype=np.float32), raw_count)

    valid = status_fwd.reshape(-1) == 1
    h, w = curr_gray.shape[:2]
    curr_xy = curr_pts.reshape(-1, 2)
    prev_xy = pts_in.reshape(-1, 2)

    in_bounds = (
        (curr_xy[:, 0] >= 0)
        & (curr_xy[:, 0] < w)
        & (curr_xy[:, 1] >= 0)
        & (curr_xy[:, 1] < h)
    )
    valid &= in_bounds

    # Reject implausibly large displacements relative to frame diagonal
    max_disp = cfg.max_displacement_ratio * float(np.hypot(w, h))
    disp = np.linalg.norm(curr_xy - prev_xy, axis=1)
    valid &= disp <= max_disp

    fb_errors = np.zeros(raw_count, dtype=np.float32)
    if cfg.fb_check and np.any(valid):
        back_pts, status_bwd, _ = cv2.calcOpticalFlowPyrLK(
            curr_gray, prev_gray, curr_pts, None, **lk_params
        )
        if back_pts is not None and status_bwd is not None:
            back_xy = back_pts.reshape(-1, 2)
            fb_errors = np.linalg.norm(prev_xy - back_xy, axis=1).astype(np.float32)
            valid &= (status_bwd.reshape(-1) == 1) & (fb_errors <= cfg.fb_threshold)

    return TrackResult(
        prev_pts=prev_xy[valid].astype(np.float32),
        curr_pts=curr_xy[valid].astype(np.float32),
        fb_errors=fb_errors[valid].astype(np.float32),
        raw_count=raw_count,
    )
