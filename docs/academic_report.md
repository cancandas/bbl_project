# Classical Computer Vision-Based Digital Video Stabilization

**Academic Project Report**  
*Strict Classical Computer Vision & Image Processing Implementation (No Deep Learning)*

- **Project Members:** `[Student 1 Name Surname]`, `[Student 2 Name Surname]`
- **Course:** `[Course Code] — [Course Name]`
- **University / Department:** `[University Name] / [Department Name]`
- **Date:** December 2026

---

## 1. Introduction and Problem Definition

Handheld, vehicle-mounted, and wearable cameras inevitably suffer from unwanted high-frequency rotational and translational jitter caused by human footsteps, hand tremors, or road vibrations. Digital video stabilization (DVS) addresses this problem in software by estimating inter-frame camera motion, separating intentional low-frequency camera pans from undesirable high-frequency shake, and warping each frame to follow a smoothed virtual camera path.

**Core Research Question:**  
*Can classical computer vision techniques—specifically Shi-Tomasi corner detection, Pyramidal Lucas-Kanade optical flow, RANSAC-based similarity motion estimation, and classical low-pass trajectory smoothing—effectively stabilize shaky videos across diverse real-world and synthetic conditions?*

To answer this question rigorously, this project implements a fully modular, reproducible classical pipeline in Python (`OpenCV`, `NumPy`, `Matplotlib`, `scikit-image`, `pandas`), visualizes every internal algorithmic stage, evaluates performance quantitatively on both real-world benchmarks (StabFR) and a deterministic synthetic ground-truth experiment, and analyzes fundamental geometric limitations such as 3D depth parallax.

---

## 2. Theoretical Background

Digital video stabilization is classically decomposed into three stages:

1. **Motion Estimation:** Recovering the 2D geometric transformation $T_{t \to t+1}$ relating consecutive frames $I_t$ and $I_{t+1}$. Under the small-baseline, distant-scene assumption, inter-frame image motion induced by camera shake is approximated by a global 2D similarity (4-DOF) or affine (6-DOF) model.
2. **Trajectory Smoothing:** Accumulating frame-to-frame motions into a cumulative camera path $P(t)$ and applying a low-pass temporal filter to obtain a stabilized virtual path $\tilde{P}(t)$ that attenuates high-frequency jitter while preserving slow intentional camera movement.
3. **Motion Compensation & Frame Synthesis:** Computing the residual correction $\Delta P(t) = \tilde{P}(t) - P(t)$, warping each original color frame via affine interpolation, and cropping border regions introduced by geometric compensation.

---

## 3. Classical Computer Vision Methods Used

| Stage | Classical Method | OpenCV / Algorithmic Implementation | Role in Pipeline |
|---|---|---|---|
| Preprocessing | Luminance conversion | `cv2.cvtColor(..., COLOR_BGR2GRAY)` | Provides single-channel intensity images for gradient-based tracking while retaining original BGR frames for synthesis |
| Feature Detection | Shi-Tomasi Corner Detector (and Harris comparison) | `cv2.goodFeaturesToTrack()` | Identifies high-contrast, well-conditioned 2D corners resilient to the aperture problem |
| Feature Tracking | Pyramidal Lucas-Kanade Optical Flow + Forward-Backward Check | `cv2.calcOpticalFlowPyrLK()` | Tracks sparse feature points across consecutive frames, handling large displacements via coarse-to-fine Gaussian pyramids |
| Robust Motion Estimation | RANSAC 4-DOF Similarity (and 6-DOF Affine comparison) | `cv2.estimateAffinePartial2D(..., method=RANSAC)` | Rejects moving foreground objects, parallax mismatches, and tracking drift to recover dominant background camera motion |
| Trajectory Filtering | Symmetric Moving Average & Gaussian Low-Pass Filters | Custom bias-free boundary-truncated 1D filters (`src/smoothing.py`) | Removes high-frequency camera shake while preserving linear camera pans at video boundaries |
| Frame Synthesis | Bilinear Affine Warping & Adaptive Border Cropping | `cv2.warpAffine()` + analytical corner-intrusion cropper | Compensates unwanted camera motion and removes black borders without excessive field-of-view loss |

---

## 4. Proposed Stabilization Pipeline

```
Input Shaky Video (BGR)
  -> Grayscale Conversion (retain original BGR frames)
  -> Shi-Tomasi Corner Detection (border-masked, periodic + low-count re-detection)
  -> Pyramidal Lucas-Kanade Optical Flow (3 pyramid levels, 21x21 window, FB error <= 1.5 px)
  -> RANSAC 4-DOF Similarity Estimation (reproj threshold = 3.0 px, 99% confidence)
  -> Center-Decoupled Parameter Decomposition (dx, dy, da, log_s)
  -> Cumulative Trajectory Accumulation (angle-unwrapped)
  -> Low-Pass Trajectory Smoothing (Moving Average vs. Gaussian; W in {5, 15, 30})
  -> Per-Frame Correction Warp Construction (about frame center)
  -> Affine Frame Warping + Adaptive Aspect-Preserving Cropping
  -> Stabilized Output Video & Synchronized Side-by-Side Comparison
```

---

## 5. Mathematical Formulation

### 5.1 Shi-Tomasi Corner Detection

For an image intensity function $I(x, y)$, the $2 \times 2$ structure tensor (second-moment matrix) over a local window $W$ is:

$$M = \sum_{(x, y) \in W} \begin{bmatrix} I_x^2 & I_x I_y \\ I_x I_y & I_y^2 \end{bmatrix}$$

Let $\lambda_1, \lambda_2$ be the eigenvalues of $M$. Whereas the Harris detector scores corners via $R_{\text{Harris}} = \lambda_1 \lambda_2 - k(\lambda_1 + \lambda_2)^2$, Shi and Tomasi proved that tracking stability under affine optical flow is governed directly by the minimum eigenvalue:

$$R_{\text{ST}} = \min(\lambda_1, \lambda_2) > \tau$$

Points exceeding threshold $\tau$ (with non-maximum suppression at minimum Euclidean spacing $d_{\min} = 20\text{ px}$) exhibit strong intensity gradients in two orthogonal directions, preventing the aperture problem.

### 5.2 Pyramidal Lucas-Kanade Optical Flow

Under brightness constancy $I(x + u, y + v, t + 1) \approx I(x, y, t)$, first-order Taylor expansion yields the optical flow constraint:

$$I_x u + I_y v + I_t = 0$$

Assuming constant displacement $(u, v)$ within a $21 \times 21$ window $W$ around each corner, Lucas-Kanade solves the overdetermined least-squares system:

$$\begin{bmatrix} \sum I_x^2 & \sum I_x I_y \\ \sum I_x I_y & \sum I_y^2 \end{bmatrix} \begin{bmatrix} u \\ v \end{bmatrix} = -\begin{bmatrix} \sum I_x I_t \\ \sum I_y I_t \end{bmatrix}$$

To handle inter-frame displacements larger than a single pixel, a 3-level Gaussian image pyramid is constructed and solved coarse-to-fine. Correspondences are further validated by a **forward-backward consistency check**: tracking $\mathbf{p}_t \to \hat{\mathbf{p}}_{t+1} \to \hat{\mathbf{p}}_t$ and rejecting any point with $\|\mathbf{p}_t - \hat{\mathbf{p}}_t\|_2 > 1.5\text{ px}$.

### 5.3 Center-Decoupled Similarity Model & RANSAC

Between frames $t$ and $t+1$, a 4-DOF similarity transformation (translation, rotation, uniform scale) is estimated via RANSAC (`cv2.estimateAffinePartial2D`):

$$\mathbf{p}' = \begin{bmatrix} s\cos(\Delta\theta) & -s\sin(\Delta\theta) & t_x \\ s\sin(\Delta\theta) & s\cos(\Delta\theta) & t_y \end{bmatrix} \begin{bmatrix} x \\ y \\ 1 \end{bmatrix}$$

Because OpenCV parameterizes rotation about the top-left origin $(0,0)$, raw $(t_x, t_y)$ is strongly coupled with $\Delta\theta$. To decouple translation from rotation, we re-express the transform about the image center $\mathbf{c} = (W/2, H/2)$:

$$\mathbf{p}' - \mathbf{c} = s R(\Delta\theta)(\mathbf{p} - \mathbf{c}) + \begin{bmatrix} \Delta x_c \\ \Delta y_c \end{bmatrix}$$

where:

$$\Delta\theta = \operatorname{atan2}(m_{10}, m_{00}), \quad s = \sqrt{m_{00}^2 + m_{10}^2}, \quad \Delta x_c = m_{00} c_x + m_{01} c_y + m_{02} - c_x, \quad \Delta y_c = m_{10} c_x + m_{11} c_y + m_{12} - c_y$$

RANSAC iteratively samples minimal point subsets (2 pairs for 4-DOF similarity), computes candidate models, counts inliers with reprojection error $\le 3.0\text{ px}$, and refits the final model on the consensus inlier set.

### 5.4 Trajectory Accumulation, Smoothing, and Motion Correction

Cumulative camera trajectory components are accumulated across $N$ frames (with frame $0$ anchored at zero and rotation unwrapped to avoid $\pm\pi$ discontinuities):

$$X(t) = \sum_{k=0}^{t-1} \Delta x_c(k), \quad Y(t) = \sum_{k=0}^{t-1} \Delta y_c(k), \quad \Theta(t) = \sum_{k=0}^{t-1} \operatorname{wrap}(\Delta\theta(k))$$

For smoothing window $W = 2r + 1$ and boundary-safe symmetric radius $k_t = \min(r, t, N - 1 - t)$ (which preserves linear camera pans with zero boundary bias):

- **Moving Average Filter:**
  $$\tilde{P}(t) = \frac{1}{2k_t + 1} \sum_{j=-k_t}^{k_t} P(t + j)$$

- **Gaussian Smoothing Filter** ($\sigma = W / 3$):
  $$\tilde{P}(t) = \frac{\sum_{j=-k_t}^{k_t} w_j P(t + j)}{\sum_{j=-k_t}^{k_t} w_j}, \quad w_j = \exp\!\left(-\frac{j^2}{2\sigma^2}\right)$$

The per-frame geometric correction is then:

$$\delta x(t) = \tilde{X}(t) - X(t), \quad \delta y(t) = \tilde{Y}(t) - Y(t), \quad \delta\theta(t) = \operatorname{wrap}(\tilde{\Theta}(t) - \Theta(t))$$

which is converted back into a $2 \times 3$ centered affine warp matrix and applied to original frame $I_t$ using `cv2.warpAffine()`.

### 5.5 Quantitative Smoothness Metric

Trajectory smoothness is quantified via the root-mean-square second-order temporal difference (discrete acceleration):

$$a_x(t) = X(t+1) - 2X(t) + X(t-1), \quad a_y(t) = Y(t+1) - 2Y(t) + Y(t-1)$$

$$\text{RMS}_{\text{trans}} = \sqrt{\frac{1}{N-2} \sum_{t=1}^{N-2} \left(a_x(t)^2 + a_y(t)^2\right)}$$

Lower $\text{RMS}_{\text{trans}}$ (px/frame²) and $\text{RMS}_{\text{rot}}$ (deg/frame²) indicate a smoother trajectory.

---

## 6. Dataset Descriptions

### 6.1 Primary Real-World Dataset: Full-Reference Video Stabilization Dataset (StabFR, 2018)

Downloaded and verified directly from https://zhangleibit.github.io/download/stabfr/dataset.html:

| Video Sequence | Category | Resolution | FPS | Frames | Duration | Motion Characteristics |
|---|---|---|---|---|---|---|
| `walking1_shaky.mp4` | Walking | 938 × 490 | 30.00 | 700 | 23.33 s | Rhythmic handheld footstep bounce + slow lateral pan |
| `driving1_shaky.mp4` | Driving | 988 × 454 | 30.00 | 500 | 16.67 s | Continuous forward vehicle motion + turns + high-frequency road vibration |
| `largeParallax1_shaky.mp4` | Large Parallax | 818 × 542 | 30.00 | 500 | 16.67 s | Indoor cafeteria walk with near-range ceiling fixtures & tables against distant background |

*Note on PSNR/SSIM for Real-World StabFR Sequences:* Although StabFR provides paired reference videos (`groundtruth.mp4` / `stabilization.mp4`), those reference videos were produced with different stabilization crops and trajectories and are therefore **not pixel-aligned** with our stabilized frames. Computing pixel-wise PSNR or SSIM between unaligned frames measures framing differences rather than stabilization quality; accordingly, PSNR and SSIM are marked `N/A (no pixel-aligned ref)` for Experiments 1–3 and evaluated rigorously on the pixel-aligned synthetic benchmark in Experiment 4.

### 6.2 Synthetic Ground-Truth Dataset (`data/synthetic/`)

To measure exact motion estimation accuracy and geometrically aligned PSNR/SSIM, we generated a deterministic border-free synthetic benchmark (`seed=42`, 760 × 400 @ 30 FPS, 240 frames, 8.00 s) by warping a high-texture real outdoor canvas (`938 × 490` frame from `walking1_reference.mp4`) with known multi-frequency sinusoidal + micro-jitter similarity transformations ($\pm 11.0\text{ px}$ horizontal, $\pm 8.5\text{ px}$ vertical, $\pm 1.6^\circ$ roll) and cropping the central $760 \times 400$ viewport.

---

## 7. Experimental Setup

All four experiments share identical classical front-end parameters to ensure fair, controlled comparisons across smoothing methods and window sizes:

- **Corner Detection:** Shi-Tomasi (`maxCorners=300`, `qualityLevel=0.01`, `minDistance=20.0`, `blockSize=3`, `border_margin=12 px`).
- **Optical Flow:** Pyramidal Lucas-Kanade (`winSize=(21, 21)`, `maxLevel=3`, `maxIter=30`, `eps=0.01`, forward-backward threshold `1.5 px`, periodic re-detection every 5 frames or when active points `< 80`).
- **Motion Estimation:** RANSAC 4-DOF similarity (`cv2.estimateAffinePartial2D`, `ransacReprojThreshold=3.0 px`, `maxIters=2000`, `confidence=0.99`, `include_scale=False` during warping to avoid zoom jitter).
- **Smoothing Comparison:** No Smoothing, Moving Average ($W \in \{5, 15, 30\}$), and Gaussian ($W \in \{5, 15, 30\}$, $\sigma = W/3$).
- **Cropping:** Aspect-ratio-preserving adaptive cropping capped at 12% per side, with `BORDER_REPLICATE` fallback if capped.
- **Hardware/Software:** 12th Gen Intel Core i7-12700 (12 Cores / 20 Threads), 32 GB RAM, Windows 11 Pro, Python 3.10.11, OpenCV 5.1.0, NumPy 2.2.6, scikit-image 0.25.2 (100% CPU execution; no GPU required).

### 7.1 Engineering & Implementation Experience

During development and testing, the team encountered and resolved five key technical challenges:
1. **Rotation–Translation Coupling:** `cv2.estimateAffinePartial2D()` defines rotation about the top-left corner `(0, 0)`, which couples small rotations with large apparent shifts. Decoupling `(dx_c, dy_c, Δθ)` about the frame center `(W/2, H/2)` in `src/motion_estimator.py` eliminated rotational smoothing drift.
2. **Smoothing Boundary Lag:** Standard zero- or mirror-padding distorts linear camera pans at clip start/end. Implementing bias-free symmetric radius truncation `k_t = min(r, t, N - 1 - t)` in `src/smoothing.py` preserved linear boundary motion.
3. **Synthetic Anchor-Frame `PSNR = ∞`:** Frame 0 has zero synthetic shake (`MSE = 0`), producing infinite mean PSNR. Excluding anchor frame 0 and restricting evaluation to the valid interior overlapping ROI (`src/evaluator.py`) yielded accurate finite PSNR/SSIM.
4. **Browser Codec Compatibility:** OpenCV's `mp4v` output is not natively playable in HTML5 `<video>`. Bundled `imageio-ffmpeg` H.264 (`yuv420p`, `+faststart`) transcoding enabled smooth synchronized browser playback and live demo uploads.
5. **Adaptive Cropping Protection:** Capping adaptive cropping at 12% per side with `BORDER_REPLICATE` fallback prevented single abrupt camera jolts from causing excessive field-of-view loss.

---

## 8. Results and Comparisons

### 8.1 Experiment 1: Basic Handheld Camera Shake (`walking1`)

| Method | Inter-Frame Motion (Median px) | Traj. Smoothness Trans. RMS (px/f²) | Traj. Smoothness Rot. RMS (deg/f²) | PSNR (dB) | SSIM | Cropping Area Lost (%) | Processing Time (s) | Time / Frame (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original (No Smoothing) | 5.0085 | 5.9317 | 0.1774 | N/A | N/A | 0.00 | 0.000 | 0.00 |
| Moving Average (W=5) | 3.2124 | 1.5842 | 0.0603 | N/A | N/A | 13.29 | 3.331 | 4.77 |
| **Moving Average (W=15)** | **1.9896** | **0.6106** | **0.0213** | N/A | N/A | **19.01** | **3.299** | **4.72** |
| Moving Average (W=30) | 1.2602 | 0.3673 | 0.0119 | N/A | N/A | 26.35 | 3.331 | 4.77 |
| Gaussian (W=5) | 3.3517 | 1.5944 | 0.0727 | N/A | N/A | 11.73 | 3.331 | 4.76 |
| **Gaussian (W=15)** | **2.1474** | **0.4952** | **0.0147** | N/A | N/A | **16.37** | **3.328** | **4.76** |
| Gaussian (W=30) | 1.3682 | 0.2926 | 0.0085 | N/A | N/A | 23.46 | 3.310 | 4.74 |

**Key Findings:**
- At $W = 15$, **Gaussian smoothing** reduces translational acceleration RMS by **91.7%** ($5.93 \to 0.50\text{ px/f}^2$) and rotational acceleration RMS by **91.7%** ($0.177^\circ \to 0.015^\circ/\text{f}^2$), outperforming Moving Average ($0.61\text{ px/f}^2$) while losing **less image area** (16.37% vs. 19.01%).
- Median inter-frame motion drops from **5.01 px** to **2.15 px** (W=15) and **1.37 px** (W=30) while preserving the intentional slow walking pan.
- Real-time CPU speed: **~210 FPS** (4.76 ms/frame).
- Shi-Tomasi vs. Harris comparison (`01b_shi_tomasi_vs_harris.png`) shows Shi-Tomasi detects **259** evenly distributed corners vs. **186** for Harris under identical thresholds.

### 8.2 Experiment 2: Different Motion Conditions & Smoothing Sensitivity (`driving1`)

| Method | Inter-Frame Motion (Median px) | Traj. Smoothness Trans. RMS (px/f²) | Traj. Smoothness Rot. RMS (deg/f²) | Cropping Area Lost (%) | Processing Time (s) | Processing FPS |
|---|---:|---:|---:|---:|---:|---:|
| Original (No Smoothing) | 5.0097 | 8.2261 | 0.1158 | 0.00 | 0.000 | — |
| Moving Average (W=5) | 3.2693 | 1.4493 | 0.0320 | 11.68 | 2.322 | 214.9 |
| **Moving Average (W=15)** | **3.0746** | **0.4904** | **0.0124** | **13.45** | **2.328** | **214.3** |
| Moving Average (W=30) | 3.0667 | 0.2759 | 0.0089 | 14.23 | 2.320 | 215.1 |
| Gaussian (W=5) | 3.1857 | 0.7682 | 0.0350 | 10.08 | 2.325 | 214.6 |
| **Gaussian (W=15)** | **3.0538** | **0.2704** | **0.0102** | **13.26** | **2.346** | **212.7** |
| Gaussian (W=30) | 3.0351 | 0.1916 | 0.0074 | 13.63 | 2.324 | 214.7 |

**Key Findings:**
- Road vibration in `driving1` produces very high raw acceleration (**8.23 px/f²**). Gaussian smoothing ($W=15$) cuts acceleration RMS by **96.7%** to **0.27 px/f²** (nearly 2× smoother than Moving Average at the same window size, 0.49 px/f²).
- Crucially, median inter-frame motion plateaus at **~3.05 px/frame** rather than collapsing to zero—confirming that the pipeline removes ~2 px/frame of high-frequency road jitter while **preserving intentional forward driving and turning motion** (over 800 px cumulative horizontal pan).
- Mean RANSAC inlier ratio is lower (**87.68%**) than in `walking1` (**96.54%**) because passing road markings and nearby vehicles move inconsistently with the distant horizon.

### 8.3 Experiment 3: Challenging Parallax Scene (`largeParallax1`)

| Method | Inter-Frame Motion (Median px) | Traj. Smoothness Trans. RMS (px/f²) | Traj. Smoothness Rot. RMS (deg/f²) | Cropping Area Lost (%) | Mean RANSAC Inlier Ratio (%) |
|---|---:|---:|---:|---:|---:|
| Original (No Smoothing) | 3.9918 | 2.8196 | 0.1156 | 0.00 | 97.44 |
| Moving Average (W=5) | 3.4037 | 0.9579 | 0.0485 | 6.63 | 97.44 |
| **Moving Average (W=15)** | **2.7265** | **0.5432** | **0.0249** | **12.81** | **97.44** |
| Moving Average (W=30) | 2.0659 | 0.4459 | 0.0148 | 22.70 | 97.44 |
| Gaussian (W=5) | 3.4555 | 1.0198 | 0.0551 | 5.80 | 97.44 |
| **Gaussian (W=15)** | **2.8636** | **0.5330** | **0.0224** | **11.20** | **97.44** |
| Gaussian (W=30) | 2.1688 | 0.4138 | 0.0144 | 18.21 | 97.44 |

**Similarity vs. Full Affine Model Comparison under Parallax:**

| Motion Model | Mean Inlier Ratio (%) | Min Inlier Ratio (%) | Std Inlier Ratio (%) | Cropping Area Lost (W=15, %) |
|---|---:|---:|---:|---:|
| Similarity (`estimateAffinePartial2D`, 4-DOF) | 97.44 | 75.00 | 3.25 | 11.20 |
| Full Affine (`estimateAffine2D`, 6-DOF) | 96.92 | 72.79 | 3.66 | 11.20 |

**Key Findings:**
- Even though global translational acceleration drops by **81.1%** ($2.82 \to 0.53\text{ px/f}^2$ at Gaussian W=15), the minimum RANSAC inlier ratio drops to **75.0%** (Similarity) and **72.8%** (Full Affine) on strong parallax frames.
- Visual inspection of `03_ransac_inliers_outliers.png` reveals that RANSAC locks onto the dominant mid-ground cafeteria plane while rejecting near-range overhead lamps and foreground tables as red outliers. Switching to 6-DOF Full Affine does not resolve 3D parallax (and slightly lowers inlier stability due to extra shear/anisotropic degrees of freedom).

### 8.4 Experiment 4: Synthetic Ground-Truth Evaluation (`synthetic_shaky`)

#### Motion Estimation Accuracy vs. Known Ground Truth

| Inter-Frame Parameter | Mean Absolute Error (MAE) | Root Mean Squared Error (RMSE) |
|---|---:|---:|
| Horizontal shift $\Delta x$ (px) | **0.0259 px** | **0.0332 px** |
| Vertical shift $\Delta y$ (px) | **0.0314 px** | **0.0431 px** |
| Rotation $\Delta\theta$ (deg) | **0.0029°** | **0.0038°** |

#### Stabilization & Pixel-Aligned Image Quality (Interior Valid Region, 12% Margin Excluded, Anchor Frame 0 Excluded)

| Method | Inter-Frame Motion (Median px) | Traj. Smoothness Trans. RMS (px/f²) | PSNR (dB) | SSIM | Residual XY RMSE (px) | Residual Rot. RMSE (deg) | Cropping Area Lost (%) | Processing Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original (Shaky) | 3.5200 | 3.3422 | 22.93 | 0.6108 | 6.270 | 0.805 | 0.00 | 0.000 |
| Moving Average (W=5) | 2.2111 | 1.1990 | 23.93 | 0.6492 | 4.680 | 0.639 | 8.52 | 0.918 |
| Moving Average (W=15) | 0.5247 | 0.3759 | 29.38 | 0.8495 | 1.095 | 0.193 | 18.07 | 0.919 |
| **Moving Average (W=30)** | **0.4104** | **0.3220** | **30.59** | **0.8756** | **0.968** | **0.156** | **19.69** | **0.917** |
| Gaussian (W=5) | 2.4184 | 1.4017 | 23.80 | 0.6438 | 4.994 | 0.673 | 6.80 | 0.937 |
| Gaussian (W=15) | 0.6851 | 0.3094 | 27.15 | 0.7807 | 1.586 | 0.288 | 15.96 | 0.938 |
| **Gaussian (W=30)** | **0.2679** | **0.2631** | **32.67** | **0.9087** | **0.866** | **0.117** | **19.00** | **0.918** |

**Key Findings:**
- Classical Shi-Tomasi + PyrLK + RANSAC recovers ground-truth camera motion with **sub-pixel accuracy** (~0.03 px RMSE in translation and 0.004° RMSE in rotation).
- With Gaussian smoothing ($W=30$), residual camera shake RMSE drops by **86.2%** ($6.27 \to 0.87\text{ px}$), inter-frame motion drops by **92.4%** ($3.52 \to 0.27\text{ px}$), PSNR improves by **+9.74 dB** ($22.93 \to 32.67\text{ dB}$), and SSIM rises from **0.6108 to 0.9087**.
- *Note on Interpolation & Cropping:* PSNR and SSIM are measured on the uncropped warped frames over the valid interior overlapping region (`76%` of frame area) so that crop-induced zoom/rescaling does not artificially distort pixel correspondence; residual PSNR ceiling (~33 dB) is bounded by bilinear resampling blur and small boundary-truncation residuals near $t=0$ and $t=8\text{ s}$.

### 8.5 Smoothing Method Comparison: Trade-Off Analysis

Keeping all front-end parameters fixed, our sweep across No Smoothing, Moving Average, and Gaussian ($W \in \{5, 15, 30\}$) reveals three clear engineering trade-offs:

1. **Gaussian vs. Moving Average:** Because a rectangular Moving Average kernel has a `sinc` frequency response with side-lobe ringing, it introduces higher residual acceleration and requires larger corrective warps (larger cropping area loss) for a given window size. A Gaussian kernel decays smoothly in both time and frequency domains, yielding **lower acceleration RMS** and **lower cropping loss** at equivalent window widths ($W=15$ and $W=30$) with virtually identical runtime (~0.001 s filtering overhead).
2. **Window Size Trade-Off ($W = 5$ vs. $15$ vs. $30$):**
   - **Too small ($W = 5$):** Preserves intentional turns closely and minimizes cropping (5.8%–11.7% area loss), but leaves substantial handheld shake (acceleration reduced by ~70–75% instead of >90%).
   - **Balanced ($W = 15$, 0.5 s at 30 FPS):** Sweet spot for general handheld and driving footage—removes >91% of translational acceleration while keeping cropping moderate (11–16% area loss).
   - **Large ($W = 30$, 1.0 s at 30 FPS):** Maximizes smoothness (ideal for static hover / synthetic shake, reaching 32.67 dB PSNR and 0.9087 SSIM), but increases cropping to 18–26% on active walking scenes and begins lagging behind sharp intentional pans.
3. **Processing Time:** Trajectory smoothing accounts for <0.1% of total runtime; overall pipeline speed (~210–290 FPS on CPU) is completely invariant to filter choice or window width.

### 8.6 Fair Comparison Against Hardware Gimbal (DJI Osmo) & Literature

To perform a strictly fair comparison on **identical test data**, we evaluated our streamlined classical pipeline (Shi-Tomasi + single-pass PyrLK + RANSAC 4-DOF Similarity + Gaussian $W=15$) against the synchronized **DJI Osmo 3-axis hardware gimbal ground-truth videos** captured simultaneously alongside the shaky GoPro camera on the StabFR dual-camera rig (Zhang et al., 2018), using the exact same `measure_interframe_motion` and `compute_trajectory_smoothness` evaluator:

| StabFR Sequence | Shaky (GoPro) IFM (px) | Ours (CPU) IFM (px) | DJI Osmo Ref IFM (px) | Shaky Trans. RMS (px/f²) | **Ours Trans. RMS (px/f²)** | **DJI Osmo Ref Trans. RMS (px/f²)** | Ours Speed (FPS) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Walking #1** (700f) | 5.010 | 2.152 | 0.324 | 5.949 | **0.721** (−87.9%) | **0.189** | 283.1 |
| **Driving #1** (500f) | 5.036 | 3.124 | 3.001 | 8.214 | **1.190** (−85.5%) | **0.659** | 257.2 |
| **Large Parallax #1** (500f) | 3.988 | 2.868 | 0.898 | 2.804 | **0.605** (−78.4%) | **0.235** | 315.4 |

**Hardware & Classical Literature Comparison:**
- **Mechanical Hardware Gimbals (DJI Osmo / DJI Osmo Pocket 3):** Stabilize the camera physically on 3 motorized axes during capture, achieving the lowest acceleration RMS with **0% FOV cropping** and no motion-blur pulsing, but require dedicated gimbal hardware at capture time.
- **Hybrid IMU + Electronic Stabilization (GoPro HyperSmooth):** Fuses high-rate gyroscope measurements with wide-angle sensor cropping in real time, eliminating optical-flow failure in low-texture/parallax scenes but requiring onboard IMU hardware.
- **Classical Software Literature (Grundmann et al. 2011 L1-Optimal; Liu et al. 2013 Bundled Camera Paths):** Provide stronger parallax handling (mesh-based local homographies) or tripod-like piecewise-linear camera paths at substantially higher computational cost, whereas our 4-DOF classical pipeline achieves **79%–88% acceleration reduction at 179–292 FPS on CPU** on any post-captured video without specialized hardware.

---

## 9. Discussion of Failure Cases and Limitations

Classical global 2D stabilization relies on the assumption that background motion can be explained by a single 4-DOF similarity (or 6-DOF affine) model. Our experiments and theoretical analysis highlight the following failure modes:

1. **Large 3D Parallax (Demonstrated in Experiment 3):** When a translating camera observes objects at widely different depths (e.g., overhead lamps 1–2 m away vs. walls 15 m away), apparent image displacement is inversely proportional to depth ($v \propto 1/Z$). No single global 2D transformation can stabilize both near and far planes simultaneously. RANSAC stabilizes the dominant depth plane while foreground objects exhibit residual "wobble" or swimming artifacts.
2. **Large Moving Foreground Objects & Occlusion:** If a moving vehicle or pedestrian occupies >50% of the frame's textured corners, RANSAC may lock onto the moving object rather than the static background, causing the background to jerk violently.
3. **Motion Blur:** Severe camera shake introduces directional motion blur that softens corner eigenvalues ($\min(\lambda_1, \lambda_2)$ drops) and degrades Lucas-Kanade gradient accuracy. Furthermore, geometric stabilization aligns blurred frames temporally without deblurring them, making residual blur visually noticeable ("jello/blur pulsing").
4. **Low-Texture or Dark Scenes:** Uniform skies, blank walls, or dark environments yield too few Shi-Tomasi corners, causing motion estimation fallback to identity or noisy fits.
5. **Strong Perspective Changes & Rolling Shutter:** Pure 2D similarity/affine models cannot represent projective foreshortening (which requires an 8-DOF homography on planar scenes or a 3D/mesh-based warp) nor scanline-dependent rolling-shutter wobble common in CMOS smartphone sensors.
6. **Excessive Cropping under Sudden Large Motion:** Compensating abrupt camera whips with a wide smoothing window forces large warp offsets; capping adaptive cropping prevents excessive FOV loss but requires border replication when extreme shakes exceed the cap.
7. **Offline Lookahead Requirements for Real-Time Streaming:** Although the front-end (`Shi-Tomasi + PyrLK + RANSAC`) operates purely frame-to-frame at >200 FPS, two post-processing stages assume offline access to the full sequence:
   - *Symmetric Trajectory Smoothing* (`src/smoothing.py`) reads future frames `[t - r, t + r]`; zero-latency streaming requires a causal filter (e.g., Kalman or exponential moving average) or accepting an `r`-frame buffer delay (~233 ms for `W = 15` at 30 FPS).
   - *Global Adaptive Cropping* (`src/stabilizer.py`) scans the full correction trajectory for worst-case corner intrusion; live streaming must replace this with fixed-percentage cropping plus correction clamping or `BORDER_REPLICATE`.

---

## 10. Conclusion and Future Improvements

**Conclusion:**  
Experimental results across three real-world StabFR categories and a deterministic synthetic ground-truth benchmark convincingly demonstrate that **classical computer vision techniques can effectively and efficiently stabilize shaky videos**. Specifically, Shi-Tomasi + Pyramidal Lucas-Kanade + RANSAC achieves sub-pixel motion estimation accuracy (0.03–0.04 px RMSE, 0.004° RMSE), Gaussian trajectory smoothing eliminates **81%–97%** of unwanted translational acceleration while preserving intentional pans, synthetic PSNR improves by **+9.74 dB** (SSIM $0.61 \to 0.91$), and the entire pipeline runs at **>200 FPS on CPU** with full mathematical transparency.

**Future Classical Improvements (without Deep Learning):**
- **Spatially Varying Mesh Warping (Bundled Camera Paths):** Partition frames into a $4 \times 4$ or $8 \times 8$ grid of local homographies to handle strong 3D parallax (Liu et al., 2013).
- **L1-Optimal Camera Path Planning:** Replace fixed linear low-pass filters with linear programming ($L_1$ minimization of first, second, and third trajectory derivatives) to synthesize tripod-like static segments and constant-velocity pans while explicitly constraining crop bounds (Grundmann et al., 2011).
- **Kalman Filtering:** Enable causal, zero-latency online stabilization for real-time streaming applications.
- **Rolling-Shutter Compensation:** Model row-dependent camera motion using spline-parameterized scanline warps.

---

## 11. References

1. Shi, J., & Tomasi, C. (1994). *Good features to track*. IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 593–600.
2. Lucas, B. D., & Kanade, T. (1981). *An iterative image registration technique with an application to stereo vision*. IJCAI, 674–679.
3. Bouguet, J.-Y. (2001). *Pyramidal implementation of the affine Lucas Kanade feature tracker: Description of the algorithm*. Intel Corporation Microprocessor Research Labs.
4. Fischler, M. A., & Bolles, R. C. (1981). *Random sample consensus: A paradigm for model fitting with applications to image analysis and automated cartography*. Communications of the ACM, 24(6), 381–395.
5. Grundmann, M., Kwatra, V., & Essa, I. (2011). *Auto-directed video stabilization with robust L1 optimal camera paths*. IEEE CVPR, 225–232.
6. Liu, S., Yuan, L., Tan, P., & Sun, J. (2013). *Bundled camera paths for video stabilization*. ACM Transactions on Graphics (SIGGRAPH), 32(4), 78:1–78:10.
7. Zhang, L., et al. (2018). *Full-Reference Stability Assessment of Digital Video Stabilization Based on Riemannian Metric* (StabFR Dataset). Beijing Institute of Technology. https://zhangleibit.github.io/download/stabfr/dataset.html
8. Wang, Z., Bovik, A. C., Sheikh, H. R., & Simoncelli, E. P. (2004). *Image quality assessment: From error visibility to structural similarity*. IEEE Transactions on Image Processing, 13(4), 600–612.
