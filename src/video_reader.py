"""Video I/O and preprocessing utilities using OpenCV."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import numpy as np


@dataclass
class VideoMetadata:
    """Metadata describing a video stream."""

    path: str
    fps: float
    width: int
    height: int
    frame_count: int
    duration_sec: float
    process_width: int
    process_height: int
    scale_factor: float


def inspect_video(video_path: str | Path) -> VideoMetadata:
    """Read video metadata without loading all frames into memory."""
    path_str = str(video_path)
    cap = cv2.VideoCapture(path_str)
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video file: {path_str}")

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()

    duration_sec = frame_count / fps if fps > 0 else 0.0
    return VideoMetadata(
        path=path_str,
        fps=fps,
        width=width,
        height=height,
        frame_count=frame_count,
        duration_sec=duration_sec,
        process_width=width,
        process_height=height,
        scale_factor=1.0,
    )


def read_video(
    video_path: str | Path,
    max_frames: Optional[int] = None,
    process_width: Optional[int] = None,
) -> Tuple[List[np.ndarray], List[np.ndarray], VideoMetadata]:
    """Load color frames and grayscale processing frames from a video file.

    Args:
        video_path: Path to the input video.
        max_frames: Optional limit on the number of frames to read.
        process_width: Optional target width for grayscale feature tracking.
            Aspect ratio is preserved and original color frames are retained.

    Returns:
        Tuple of (color_frames, gray_frames, metadata).
    """
    path_str = str(video_path)
    cap = cv2.VideoCapture(path_str)
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video file: {path_str}")

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    orig_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if process_width is not None and 0 < process_width < orig_w:
        scale_factor = process_width / float(orig_w)
        proc_w = int(process_width)
        proc_h = int(round(orig_h * scale_factor))
    else:
        scale_factor = 1.0
        proc_w = orig_w
        proc_h = orig_h

    color_frames: List[np.ndarray] = []
    gray_frames: List[np.ndarray] = []

    while True:
        if max_frames is not None and len(color_frames) >= max_frames:
            break
        ok, frame = cap.read()
        if not ok or frame is None:
            break
        color_frames.append(frame)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if scale_factor != 1.0:
            gray = cv2.resize(gray, (proc_w, proc_h), interpolation=cv2.INTER_AREA)
        gray_frames.append(gray)

    cap.release()

    if not color_frames:
        raise RuntimeError(f"No frames could be decoded from: {path_str}")

    actual_count = len(color_frames)
    duration_sec = actual_count / fps if fps > 0 else 0.0
    metadata = VideoMetadata(
        path=path_str,
        fps=fps,
        width=orig_w,
        height=orig_h,
        frame_count=actual_count,
        duration_sec=duration_sec,
        process_width=proc_w,
        process_height=proc_h,
        scale_factor=scale_factor,
    )
    return color_frames, gray_frames, metadata


def write_video(
    output_path: str | Path,
    frames: List[np.ndarray],
    fps: float,
    codec: str = "mp4v",
) -> Path:
    """Write a sequence of BGR frames to a video file."""
    if not frames:
        raise ValueError("Cannot write an empty frame list.")

    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    height, width = frames[0].shape[:2]

    fourcc = cv2.VideoWriter_fourcc(*codec)
    writer = cv2.VideoWriter(str(out_path), fourcc, float(fps), (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"Failed to open VideoWriter for: {out_path}")

    for frame in frames:
        if frame.shape[0] != height or frame.shape[1] != width:
            frame = cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)
        writer.write(frame)

    writer.release()
    return out_path
