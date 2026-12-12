"""Camera trajectory accumulation and correction calculation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from .motion_estimator import MotionEstimate


@dataclass
class Trajectory:
    """Cumulative camera motion trajectory across N frames.

    Frame 0 is anchored at the origin ``(0, 0, 0, 0)``.
    """

    x: np.ndarray  # cumulative horizontal translation (pixels), shape (N,)
    y: np.ndarray  # cumulative vertical translation (pixels), shape (N,)
    a: np.ndarray  # cumulative unwrapped rotation (radians), shape (N,)
    log_s: np.ndarray  # cumulative log scale, shape (N,)

    def __len__(self) -> int:
        return len(self.x)

    def copy(self) -> "Trajectory":
        return Trajectory(
            x=self.x.copy(),
            y=self.y.copy(),
            a=self.a.copy(),
            log_s=self.log_s.copy(),
        )


@dataclass
class MotionCorrection:
    """Per-frame geometric correction required to map original to smoothed trajectory."""

    dx: np.ndarray  # pixels, shape (N,)
    dy: np.ndarray  # pixels, shape (N,)
    da: np.ndarray  # radians, shape (N,)
    scale: np.ndarray  # multiplicative scale factor, shape (N,)


def wrap_angle(angle: np.ndarray | float) -> np.ndarray | float:
    """Wrap angle(s) into the principal interval ``[-pi, pi)``."""
    return (angle + np.pi) % (2.0 * np.pi) - np.pi


def accumulate_trajectory(estimates: Sequence[MotionEstimate]) -> Trajectory:
    """Accumulate frame-to-frame motion estimates into a continuous trajectory.

    For ``N`` frames there are ``N - 1`` inter-frame motion estimates.
    """
    n_steps = len(estimates)
    dx = np.array([e.dx for e in estimates], dtype=np.float64)
    dy = np.array([e.dy for e in estimates], dtype=np.float64)
    da = np.array([wrap_angle(e.da) for e in estimates], dtype=np.float64)
    dlog_s = np.array([e.log_s for e in estimates], dtype=np.float64)

    x = np.concatenate([[0.0], np.cumsum(dx)])
    y = np.concatenate([[0.0], np.cumsum(dy)])
    a = np.concatenate([[0.0], np.cumsum(da)])
    # Ensure continuous unwrapped rotation representation
    a = np.unwrap(a)
    log_s = np.concatenate([[0.0], np.cumsum(dlog_s)])

    return Trajectory(x=x, y=y, a=a, log_s=log_s)


def compute_correction(
    original: Trajectory,
    smoothed: Trajectory,
    include_scale: bool = False,
) -> MotionCorrection:
    """Compute per-frame warp corrections from original and smoothed trajectories.

    If a static scene point moved to cumulative position ``original[t]`` and we
    wish it to lie at ``smoothed[t]``, the frame must be shifted by
    ``smoothed[t] - original[t]``.
    """
    corr_dx = smoothed.x - original.x
    corr_dy = smoothed.y - original.y
    corr_da = wrap_angle(smoothed.a - original.a)
    if include_scale:
        corr_scale = np.exp(smoothed.log_s - original.log_s)
    else:
        corr_scale = np.ones_like(corr_dx, dtype=np.float64)

    return MotionCorrection(dx=corr_dx, dy=corr_dy, da=corr_da, scale=corr_scale)
