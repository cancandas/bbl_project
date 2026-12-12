# Classical Computer Vision-Based Video Stabilization

A complete, modular, and reproducible academic implementation of digital video stabilization using **classical computer vision and image processing techniques only** (no deep learning, neural networks, or learned optical flow).

## Pipeline Overview

```
Input Video (Shaky)
  -> Grayscale Preprocessing (OpenCV)
  -> Corner Feature Detection (Shi-Tomasi / Harris via cv2.goodFeaturesToTrack)
  -> Pyramidal Lucas-Kanade Optical Flow + Forward-Backward Consistency Check
  -> RANSAC Global Motion Estimation (4-DOF Similarity via cv2.estimateAffinePartial2D)
  -> Center-Decoupled Camera Trajectory Accumulation
  -> Trajectory Smoothing (No Smoothing vs. Moving Average vs. Gaussian)
  -> Motion Correction & Affine Frame Warping (cv2.warpAffine)
  -> Adaptive / Fixed Border Cropping
  -> Stabilized Output Video + Synchronized Side-by-Side Comparison
```

## Project Structure

```
.
├── data/
│   ├── input/              # Real-world shaky input videos (StabFR dataset)
│   ├── references/         # Paired StabFR reference videos
│   └── synthetic/          # Deterministic synthetic shaky/reference pair + GT trajectory
├── outputs/
│   ├── stabilized/         # Stabilized MP4 outputs
│   ├── comparisons/        # Synchronized side-by-side comparison MP4 videos
│   ├── visualizations/     # Feature, flow, RANSAC, trajectory, and 4-panel figures
│   └── metrics/            # Quantitative CSV tables for all experiments
├── src/
│   ├── video_reader.py     # Video I/O, metadata extraction, optional aspect-preserving resize
│   ├── feature_detector.py # Shi-Tomasi & Harris corner detection
│   ├── optical_flow.py     # Pyramidal Lucas-Kanade tracking + FB consistency filtering
│   ├── motion_estimator.py # RANSAC 4-DOF similarity / 6-DOF affine estimation (center-decoupled)
│   ├── trajectory.py       # Cumulative trajectory & angle-wrapped correction calculation
│   ├── smoothing.py        # Symmetric Moving Average & Gaussian filters
│   ├── stabilizer.py       # End-to-end pipeline, adaptive/fixed cropping, timing profiler
│   ├── evaluator.py        # Inter-frame motion, acceleration smoothness, PSNR, SSIM, GT error
│   ├── visualizer.py       # Diagnostic overlays, plots, 4-panel figures, side-by-side videos
│   └── synthetic_generator.py # Border-free deterministic synthetic shake generator
├── experiments/
│   ├── common.py           # Shared experiment runner and visualization pipeline
│   ├── experiment_1.py     # Exp 1: Basic handheld shake (StabFR Walking #1)
│   ├── experiment_2.py     # Exp 2: Driving motion & smoothing sensitivity (StabFR Driving #1)
│   ├── experiment_3.py     # Exp 3: Large parallax & limitations (StabFR Large Parallax #1)
│   └── experiment_4.py     # Exp 4: Synthetic ground-truth motion & PSNR/SSIM evaluation
├── docs/
│   └── academic_report.md  # Full 11-section academic report with math & measured results
├── requirements.txt
├── README.md
└── main.py
```

## Installation

Create and activate a Python 3.10+ virtual environment, then install dependencies:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

## Usage

### Run All Academic Experiments (1–4)

```bash
python main.py experiments --only all
```

Run an individual experiment (`1`, `2`, `3`, or `4`):

```bash
python main.py experiments --only 1
```

### Stabilize a Custom Video

```bash
python main.py stabilize \
  --input data/input/walking1_shaky.mp4 \
  --output outputs/stabilized/custom_out.mp4 \
  --method gaussian \
  --window 15 \
  --crop-mode adaptive \
  --side-by-side \
  --plot-trajectory
```

## Datasets

- **Primary Dataset (StabFR — Full-Reference Video Stabilization Dataset, 2018):**
  https://zhangleibit.github.io/download/stabfr/dataset.html
  - `walking1` (938x490 @ 30 FPS, 700 frames)
  - `driving1` (988x454 @ 30 FPS, 500 frames)
  - `largeParallax1` (818x542 @ 30 FPS, 500 frames)
- **Synthetic Ground-Truth Dataset (`data/synthetic/`):**
  Generated deterministically (`seed=42`) from a real high-texture outdoor frame (`760x400 @ 30 FPS`, 240 frames) using multi-frequency sinusoidal + micro-jitter similarity warps without artificial black borders.

## Interactive Academic Presentation & Live Demo

An interactive 17-slide PowerPoint-style web presentation (React + TypeScript + Tailwind + Framer Motion + Recharts) integrated with a FastAPI backend that serves all actual project outputs and runs the real OpenCV stabilization pipeline live on uploaded videos.

### 1. Edit Student & Course Information
Edit the centralized config file before presenting:
- `presentation/frontend/src/presentation.config.ts` (`student1Name`, `student2Name`, `courseCode`, `courseName`, `universityName`, `departmentName`, `presentationDate`).

If you edit frontend files, rebuild the static bundle:
```bash
cd presentation/frontend
npm install
npm run build
```

### 2. Prepare Browser-Compatible H.264 Videos (One-Time)
```bash
python -m presentation.backend.prepare_assets
```

### 3. Launch the Presentation & Live Stabilization Backend
```bash
python -m uvicorn presentation.backend.app:app --host 127.0.0.1 --port 8000
```
Then open **http://127.0.0.1:8000** in Chrome, Edge, or Firefox.

- **Keyboard shortcuts:** `→` / `Space` (Next), `←` (Previous), `Home` / `End`, `F` (Fullscreen).
- **Live Demo (Slide 15):** Upload any `.mp4`, `.avi`, `.mov`, or `.mkv` video (up to 100 MB), select smoothing method & window size, click **Stabilize Video**, compare side-by-side in sync, and download the stabilized MP4.

## Academic Report

See [docs/academic_report.md](docs/academic_report.md) for the complete mathematical formulation, experimental setup, quantitative tables, smoothing comparison, and failure-case analysis.
