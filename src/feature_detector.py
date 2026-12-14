"""Shi-Tomasi corner feature detection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


@dataclass
class FeatureDetectorConfig:
    """Configuration for Shi-Tomasi corner detection."""

    max_corners: int = 300
    quality_level: float = 0.01
    min_distance: float = 20.0
    block_size: int = 3
    border_margin: int = 12


def detect_features(
    gray_frame: np.ndarray,
    config: Optional[FeatureDetectorConfig] = None,
    mask: Optional[np.ndarray] = None,
) -> np.ndarray:
    """Detect trackable Shi-Tomasi corner features in a grayscale frame.

    Returns:
        Array of shape ``(N, 1, 2)`` with dtype ``float32``.
    """
    cfg = config or FeatureDetectorConfig()
    h, w = gray_frame.shape[:2]

    roi_mask = np.zeros((h, w), dtype=np.uint8)
    m = max(0, min(cfg.border_margin, min(h, w) // 4))
    roi_mask[m : h - m, m : w - m] = 255
    if mask is not None:
        roi_mask = cv2.bitwise_and(roi_mask, mask)

    corners = cv2.goodFeaturesToTrack(
        gray_frame,
        maxCorners=cfg.max_corners,
        qualityLevel=cfg.quality_level,
        minDistance=cfg.min_distance,
        mask=roi_mask,
        blockSize=cfg.block_size,
        useHarrisDetector=False,
    )

    if corners is None:
        return np.empty((0, 1, 2), dtype=np.float32)
    return corners.astype(np.float32)
