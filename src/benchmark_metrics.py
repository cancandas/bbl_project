"""Standard video stabilization benchmark metrics (Cropping, Distortion, Stability).

Re-implements the evaluation protocol of the widely used DIFRINT ``metrics.py``
(Choi & Kweon, 2020), which is the protocol behind most published NUS results
(e.g. FuSta, Liu et al. 2021, Table 2):

* SIFT features (OpenCV defaults), brute-force L2 kNN matching (k=2),
  Lowe ratio test 0.7, at least 11 good matches, ``cv2.findHomography`` with
  RANSAC reprojection threshold 5.0.
* Cropping ratio  (per frame i, H: original_i -> stabilized_i):
  ``1 / sqrt(H[0,0]^2 + H[0,1]^2)``; reported as the mean over frames (clamped to 1).
* Distortion value: ratio of the two eigenvalues of ``H[:2,:2]`` (smaller/larger
  in the original sorting); reported as the *minimum* over frames.
* Stability score: homographies between consecutive *stabilized* frames are
  right-multiplied into a camera path ``P``; translation magnitude
  ``||P[:2,2]||`` and rotation ``atan2(P[1,0], P[0,0])`` are transformed with an
  FFT; score = energy in bins 1..5 / energy in bins 1..N/2 (DC excluded);
  final score = mean of the translation and rotation scores.

Differences from the reference script are limited to robustness: frames whose
homography cannot be estimated are skipped instead of crashing (the reference
script would raise an exception), and the number of skipped frames is reported.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import cv2
import numpy as np

RATIO_TEST = 0.7
MIN_MATCH_COUNT = 10
RANSAC_THRESH = 5.0
LOW_FREQ_BINS = 5


@dataclass
class BenchmarkMetrics:
    """Benchmark scores for one stabilized video (higher is better for all)."""

    cropping_ratio: float  # mean over frames, clamped to <= 1
    cropping_ratio_min: float
    distortion: float  # min over frames
    stability: float  # (translation + rotation) / 2
    stability_translation: float
    stability_rotation: float
    num_frames: int
    skipped_pairs_crop: int
    skipped_pairs_stability: int


def _to_gray(frame: np.ndarray) -> np.ndarray:
    if frame.ndim == 3:
        return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return frame


class _SiftHomography:
    """SIFT + ratio test + RANSAC homography estimation, as in DIFRINT."""

    def __init__(self) -> None:
        self.sift = cv2.SIFT_create()
        self.matcher = cv2.BFMatcher()

    def features(self, gray: np.ndarray) -> Tuple[Sequence[cv2.KeyPoint], Optional[np.ndarray]]:
        return self.sift.detectAndCompute(gray, None)

    def homography(
        self,
        feat_a: Tuple[Sequence[cv2.KeyPoint], Optional[np.ndarray]],
        feat_b: Tuple[Sequence[cv2.KeyPoint], Optional[np.ndarray]],
    ) -> Optional[np.ndarray]:
        kp_a, des_a = feat_a
        kp_b, des_b = feat_b
        if des_a is None or des_b is None or len(kp_a) < 2 or len(kp_b) < 2:
            return None
        good = []
        for pair in self.matcher.knnMatch(des_a, des_b, k=2):
            if len(pair) == 2 and pair[0].distance < RATIO_TEST * pair[1].distance:
                good.append(pair[0])
        if len(good) <= MIN_MATCH_COUNT:
            return None
        src = np.float32([kp_a[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
        dst = np.float32([kp_b[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
        mat, _ = cv2.findHomography(src, dst, cv2.RANSAC, RANSAC_THRESH)
        return mat


def _low_frequency_ratio(signal: np.ndarray) -> float:
    """Energy share of FFT bins 1..5 within the one-sided spectrum (DC excluded)."""
    if signal.size < 3:
        return float("nan")
    power = np.abs(np.fft.fft(signal)) ** 2
    power = np.delete(power, 0)
    power = power[: len(power) // 2]
    total = float(np.sum(power))
    if total <= 0.0:
        return 1.0  # perfectly static path: all (zero) energy is "low frequency"
    return float(np.sum(power[:LOW_FREQ_BINS]) / total)


def compute_benchmark_metrics(
    original_frames: List[np.ndarray],
    stabilized_frames: List[np.ndarray],
) -> BenchmarkMetrics:
    """Compute Cropping ratio, Distortion value and Stability score.

    Both frame lists must be temporally aligned (frame i of the output corresponds
    to frame i of the input). Frames may be BGR or grayscale.
    """
    n = min(len(original_frames), len(stabilized_frames))
    if n < 2:
        raise ValueError("At least two frames are required for benchmark metrics.")

    est = _SiftHomography()
    stab_feats = [est.features(_to_gray(stabilized_frames[i])) for i in range(n)]

    # Pass 1: cropping ratio and distortion (original_i -> stabilized_i)
    cr_seq: List[float] = []
    dv_seq: List[float] = []
    skipped_crop = 0
    for i in range(n):
        mat = est.homography(est.features(_to_gray(original_frames[i])), stab_feats[i])
        if mat is None:
            skipped_crop += 1
            continue
        scale = float(np.sqrt(mat[0, 1] ** 2 + mat[0, 0] ** 2))
        cr_seq.append(1.0 / scale if scale > 0 else 0.0)
        eig = np.sort(np.linalg.eig(mat[0:2, 0:2])[0])[::-1]
        dv_seq.append(float(np.real(eig[1] / eig[0])))

    # Pass 2: stability (stabilized_i -> stabilized_{i+1}, accumulated path)
    p_t = np.eye(3)
    trans: List[float] = []
    rot: List[float] = []
    skipped_stab = 0
    for i in range(n - 1):
        mat = est.homography(stab_feats[i], stab_feats[i + 1])
        if mat is None:
            skipped_stab += 1
            continue
        p_t = p_t @ mat
        trans.append(float(np.hypot(p_t[0, 2], p_t[1, 2])))
        rot.append(float(np.degrees(np.arctan2(p_t[1, 0], p_t[0, 0]))))

    ss_t = _low_frequency_ratio(np.asarray(trans))
    ss_r = _low_frequency_ratio(np.asarray(rot))

    nan = float("nan")
    return BenchmarkMetrics(
        cropping_ratio=min(float(np.mean(cr_seq)), 1.0) if cr_seq else nan,
        cropping_ratio_min=min(float(np.min(cr_seq)), 1.0) if cr_seq else nan,
        distortion=abs(float(np.min(dv_seq))) if dv_seq else nan,
        stability=(ss_t + ss_r) / 2.0,
        stability_translation=ss_t,
        stability_rotation=ss_r,
        num_frames=n,
        skipped_pairs_crop=skipped_crop,
        skipped_pairs_stability=skipped_stab,
    )
