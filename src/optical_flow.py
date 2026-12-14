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
    max_displacement_ratio: float = 0.20
    min_features: int = 80
    redetect_interval: int = 5


@dataclass
class TrackResult:
    """Filtered point correspondences between consecutive frames."""

    prev_pts: np.ndarray  # shape (M, 2), float32
    curr_pts: np.ndarray  # shape (M, 2), float32
    raw_count: int


def track_features(
    prev_gray: np.ndarray,
    curr_gray: np.ndarray,
    prev_pts: np.ndarray,
    config: Optional[OpticalFlowConfig] = None,
) -> TrackResult:
    """Track corner points from ``prev_gray`` to ``curr_gray`` via PyrLK.

    Filters out failed tracks, out-of-bounds points, and implausibly large
    displacements; remaining outliers are rejected downstream by RANSAC.
    """
    cfg = config or OpticalFlowConfig()
    if prev_pts is None or len(prev_pts) == 0:
        empty = np.empty((0, 2), dtype=np.float32)
        return TrackResult(empty, empty, 0)

    pts_in = prev_pts.reshape(-1, 1, 2).astype(np.float32)
    raw_count = len(pts_in)

    criteria = (
        cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT,
        cfg.max_iter,
        cfg.epsilon,
    )
    curr_pts, status, _ = cv2.calcOpticalFlowPyrLK(
        prev_gray,
        curr_gray,
        pts_in,
        None,
        winSize=cfg.win_size,
        maxLevel=cfg.max_level,
        criteria=criteria,
    )
    if curr_pts is None or status is None:
        empty = np.empty((0, 2), dtype=np.float32)
        return TrackResult(empty, empty, raw_count)

    valid = status.reshape(-1) == 1
    h, w = curr_gray.shape[:2]
    prev_xy = pts_in.reshape(-1, 2)
    curr_xy = curr_pts.reshape(-1, 2)

    in_bounds = (
        (curr_xy[:, 0] >= 0)
        & (curr_xy[:, 0] < w)
        & (curr_xy[:, 1] >= 0)
        & (curr_xy[:, 1] < h)
    )
    max_disp = cfg.max_displacement_ratio * float(np.hypot(w, h))
    disp = np.linalg.norm(curr_xy - prev_xy, axis=1)
    valid &= in_bounds & (disp <= max_disp)

    return TrackResult(
        prev_pts=prev_xy[valid].astype(np.float32),
        curr_pts=curr_xy[valid].astype(np.float32),
        raw_count=raw_count,
    )
