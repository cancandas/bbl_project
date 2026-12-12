"""Classical corner feature detection (Shi-Tomasi and Harris)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


@dataclass
class FeatureDetectorConfig:
    """Configuration for classical corner detection."""

    method: str = "shi_tomasi"  # "shi_tomasi" or "harris"
    max_corners: int = 300
    quality_level: float = 0.01
    min_distance: float = 20.0
    block_size: int = 3
    harris_k: float = 0.04
    border_margin: int = 12


def detect_features(
    gray_frame: np.ndarray,
    config: Optional[FeatureDetectorConfig] = None,
    mask: Optional[np.ndarray] = None,
) -> np.ndarray:
    """Detect trackable corner features in a grayscale frame.

    Uses OpenCV's ``cv2.goodFeaturesToTrack`` with either Shi-Tomasi minimum
    eigenvalue scoring (default) or Harris corner response scoring.

    Returns:
        Array of shape ``(N, 1, 2)`` with dtype ``float32`` (empty ``(0, 1, 2)``
        if no features are found).
    """
    cfg = config or FeatureDetectorConfig()
    h, w = gray_frame.shape[:2]

    roi_mask = np.zeros((h, w), dtype=np.uint8)
    m = max(0, min(cfg.border_margin, min(h, w) // 4))
    roi_mask[m : h - m, m : w - m] = 255
    if mask is not None:
        roi_mask = cv2.bitwise_and(roi_mask, mask)

    use_harris = cfg.method.lower() == "harris"
    corners = cv2.goodFeaturesToTrack(
        gray_frame,
        maxCorners=cfg.max_corners,
        qualityLevel=cfg.quality_level,
        minDistance=cfg.min_distance,
        mask=roi_mask,
        blockSize=cfg.block_size,
        useHarrisDetector=use_harris,
        k=cfg.harris_k,
    )

    if corners is None:
        return np.empty((0, 1, 2), dtype=np.float32)
    return corners.astype(np.float32)
