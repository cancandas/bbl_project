"""Deterministic synthetic camera shake generator for ground-truth evaluation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np

from .motion_estimator import build_centered_similarity_matrix
from .trajectory import Trajectory
from .video_reader import write_video


@dataclass
class SyntheticConfig:
    """Parameters for deterministic synthetic camera motion generation."""

    num_frames: int = 240
    fps: float = 30.0
    out_width: int = 760
    out_height: int = 400
    seed: int = 42
    amp_x_px: float = 11.0
    amp_y_px: float = 8.5
    amp_rot_deg: float = 1.6


def generate_synthetic_trajectory(cfg: SyntheticConfig) -> Trajectory:
    """Generate a deterministic zero-mean camera shake trajectory.

    Combines multiple realistic handheld-shake frequencies (1.5–5.5 Hz) with
    a small deterministic pseudo-random jitter, smoothly tapered at frame 0
    so ``trajectory[0] == (0, 0, 0, 0)``.
    """
    rng = np.random.default_rng(cfg.seed)
    t = np.arange(cfg.num_frames, dtype=np.float64) / cfg.fps

    # Smooth ramp-in over the first 10 frames so t=0 starts cleanly at 0
    ramp = np.minimum(1.0, np.arange(cfg.num_frames, dtype=np.float64) / 10.0)

    x = (
        0.55 * cfg.amp_x_px * np.sin(2.0 * np.pi * 1.8 * t)
        + 0.30 * cfg.amp_x_px * np.sin(2.0 * np.pi * 3.3 * t + 0.7)
        + 0.15 * cfg.amp_x_px * np.sin(2.0 * np.pi * 5.1 * t + 1.9)
        + rng.normal(0.0, 0.8, size=cfg.num_frames)
    ) * ramp

    y = (
        0.50 * cfg.amp_y_px * np.sin(2.0 * np.pi * 2.2 * t + 0.4)
        + 0.35 * cfg.amp_y_px * np.sin(2.0 * np.pi * 3.9 * t + 1.3)
        + 0.15 * cfg.amp_y_px * np.sin(2.0 * np.pi * 5.7 * t + 2.5)
        + rng.normal(0.0, 0.7, size=cfg.num_frames)
    ) * ramp

    a_deg = (
        0.60 * cfg.amp_rot_deg * np.sin(2.0 * np.pi * 1.6 * t + 0.9)
        + 0.40 * cfg.amp_rot_deg * np.sin(2.0 * np.pi * 3.5 * t + 2.1)
        + rng.normal(0.0, 0.10, size=cfg.num_frames)
    ) * ramp

    x[0] = 0.0
    y[0] = 0.0
    a_deg[0] = 0.0

    return Trajectory(
        x=x,
        y=y,
        a=np.deg2rad(a_deg),
        log_s=np.zeros(cfg.num_frames, dtype=np.float64),
    )


def create_synthetic_dataset(
    source_video_path: str | Path,
    output_dir: str | Path = "data/synthetic",
    config: SyntheticConfig | None = None,
) -> Tuple[Path, Path, Path, Trajectory]:
    """Create border-free synthetically shaky and stable reference videos.

    Extracts a real, high-texture outdoor frame from ``source_video_path``,
    applies known centered similarity transformations on the larger source
    canvas, and crops the central ``(out_width, out_height)`` viewport so the
    generated shaky video has no artificial black borders.
    """
    cfg = config or SyntheticConfig()
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(source_video_path))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open source video: {source_video_path}")
    ok, base_frame = cap.read()
    cap.release()
    if not ok or base_frame is None:
        raise RuntimeError(f"Could not read frame 0 from: {source_video_path}")

    src_h, src_w = base_frame.shape[:2]
    if src_w < cfg.out_width + 40 or src_h < cfg.out_height + 40:
        scale = max((cfg.out_width + 80) / src_w, (cfg.out_height + 80) / src_h)
        base_frame = cv2.resize(
            base_frame,
            (int(np.ceil(src_w * scale)), int(np.ceil(src_h * scale))),
            interpolation=cv2.INTER_CUBIC,
        )
        src_h, src_w = base_frame.shape[:2]

    cx, cy = src_w / 2.0, src_h / 2.0
    x1 = (src_w - cfg.out_width) // 2
    y1 = (src_h - cfg.out_height) // 2
    x2 = x1 + cfg.out_width
    y2 = y1 + cfg.out_height

    gt_traj = generate_synthetic_trajectory(cfg)
    ref_crop = base_frame[y1:y2, x1:x2].copy()

    ref_frames = []
    shaky_frames = []
    for i in range(cfg.num_frames):
        ref_frames.append(ref_crop)
        mat = build_centered_similarity_matrix(
            dx=float(gt_traj.x[i]),
            dy=float(gt_traj.y[i]),
            da=float(gt_traj.a[i]),
            scale=1.0,
            cx=cx,
            cy=cy,
        )
        warped_full = cv2.warpAffine(
            base_frame,
            mat,
            (src_w, src_h),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REFLECT_101,
        )
        shaky_frames.append(warped_full[y1:y2, x1:x2])

    ref_path = write_video(out_dir / "synthetic_reference.mp4", ref_frames, cfg.fps)
    shaky_path = write_video(out_dir / "synthetic_shaky.mp4", shaky_frames, cfg.fps)
    gt_path = out_dir / "synthetic_ground_truth.npz"
    np.savez(
        gt_path,
        x=gt_traj.x,
        y=gt_traj.y,
        a=gt_traj.a,
        log_s=gt_traj.log_s,
        fps=cfg.fps,
    )
    return shaky_path, ref_path, gt_path, gt_traj
