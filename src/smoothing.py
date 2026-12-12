"""Classical trajectory smoothing filters (Moving Average and Gaussian)."""

from __future__ import annotations

from typing import Optional

import numpy as np

from .trajectory import Trajectory


def _symmetric_moving_average_1d(signal: np.ndarray, window_size: int) -> np.ndarray:
    """Apply a symmetric moving average filter with bias-free boundary truncation.

    For interior frame ``i``, averages over ``[i - r, i + r]`` where
    ``r = window_size // 2``. Near boundaries, uses the largest symmetric window
    ``[i - k, i + k]`` with ``k = min(r, i, N - 1 - i)`` so that linear camera
    pans are preserved without boundary lag or reflection overshoot.
    """
    n = len(signal)
    radius = max(0, int(window_size) // 2)
    if radius == 0 or n <= 2:
        return signal.astype(np.float64).copy()

    out = np.empty(n, dtype=np.float64)
    csum = np.concatenate([[0.0], np.cumsum(signal, dtype=np.float64)])
    for i in range(n):
        k = min(radius, i, n - 1 - i)
        out[i] = (csum[i + k + 1] - csum[i - k]) / float(2 * k + 1)
    return out


def _symmetric_gaussian_1d(
    signal: np.ndarray, window_size: int, sigma: Optional[float] = None
) -> np.ndarray:
    """Apply a symmetric 1D Gaussian filter with bias-free boundary truncation."""
    n = len(signal)
    radius = max(0, int(window_size) // 2)
    if radius == 0 or n <= 2:
        return signal.astype(np.float64).copy()

    sig = float(sigma) if (sigma is not None and sigma > 0) else max(1.0, window_size / 3.0)
    offsets = np.arange(-radius, radius + 1, dtype=np.float64)
    full_kernel = np.exp(-0.5 * (offsets / sig) ** 2)

    out = np.empty(n, dtype=np.float64)
    for i in range(n):
        k = min(radius, i, n - 1 - i)
        if k == 0:
            out[i] = signal[i]
        else:
            ker = full_kernel[radius - k : radius + k + 1]
            ker = ker / np.sum(ker)
            out[i] = float(np.dot(signal[i - k : i + k + 1], ker))
    return out


def smooth_none(trajectory: Trajectory) -> Trajectory:
    """Identity baseline (no trajectory smoothing)."""
    return trajectory.copy()


def smooth_moving_average(trajectory: Trajectory, window_size: int = 15) -> Trajectory:
    """Smooth all trajectory channels with a symmetric Moving Average filter."""
    return Trajectory(
        x=_symmetric_moving_average_1d(trajectory.x, window_size),
        y=_symmetric_moving_average_1d(trajectory.y, window_size),
        a=_symmetric_moving_average_1d(trajectory.a, window_size),
        log_s=_symmetric_moving_average_1d(trajectory.log_s, window_size),
    )


def smooth_gaussian(
    trajectory: Trajectory,
    window_size: int = 15,
    sigma: Optional[float] = None,
) -> Trajectory:
    """Smooth all trajectory channels with a symmetric Gaussian filter."""
    return Trajectory(
        x=_symmetric_gaussian_1d(trajectory.x, window_size, sigma=sigma),
        y=_symmetric_gaussian_1d(trajectory.y, window_size, sigma=sigma),
        a=_symmetric_gaussian_1d(trajectory.a, window_size, sigma=sigma),
        log_s=_symmetric_gaussian_1d(trajectory.log_s, window_size, sigma=sigma),
    )


def smooth_trajectory(
    trajectory: Trajectory,
    method: str = "gaussian",
    window_size: int = 15,
    sigma: Optional[float] = None,
) -> Trajectory:
    """Dispatch helper for trajectory smoothing methods."""
    m = method.lower().strip()
    if m in ("none", "identity", "raw"):
        return smooth_none(trajectory)
    if m in ("moving_average", "ma", "box"):
        return smooth_moving_average(trajectory, window_size=window_size)
    if m in ("gaussian", "gauss"):
        return smooth_gaussian(trajectory, window_size=window_size, sigma=sigma)
    raise ValueError(f"Unsupported smoothing method: {method!r}")
