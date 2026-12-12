"""FastAPI backend serving project manifest, media, and live video stabilization."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path
from typing import Dict

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from presentation.backend.manifest import PROJECT_ROOT, build_manifest
from presentation.backend.prepare_assets import transcode_to_h264
from presentation.backend.stage_outputs import generate_pipeline_stage_outputs
from src.evaluator import compute_trajectory_smoothness
from src.stabilizer import StabilizerConfig, stabilize_video
from src.video_reader import write_video
from src.visualizer import save_trajectory_plot


LIVE_TMP_DIR = PROJECT_ROOT / "presentation" / "live_jobs"
LIVE_TMP_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}
MAX_UPLOAD_MB = 100

app = FastAPI(title="Classical Video Stabilization — Presentation Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount real project visualizations, browser-ready web videos, and live job outputs
app.mount(
    "/media/visualizations",
    StaticFiles(directory=str(PROJECT_ROOT / "outputs" / "visualizations")),
    name="visualizations",
)
web_videos_dir = PROJECT_ROOT / "presentation" / "web_videos"
web_videos_dir.mkdir(parents=True, exist_ok=True)
app.mount(
    "/media/web_videos",
    StaticFiles(directory=str(web_videos_dir)),
    name="web_videos",
)
app.mount(
    "/media/live",
    StaticFiles(directory=str(LIVE_TMP_DIR)),
    name="live_jobs",
)


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/api/manifest")
def get_manifest() -> Dict[str, object]:
    return build_manifest()


@app.post("/api/stabilize")
async def live_stabilize(
    file: UploadFile = File(...),
    method: str = Form("gaussian"),
    window_size: int = Form(15),
    crop_mode: str = Form("adaptive"),
) -> Dict[str, object]:
    """Run the existing classical OpenCV stabilization pipeline on an uploaded video."""
    filename = file.filename or "upload.mp4"
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format '{ext}'. Allowed formats: MP4, AVI, MOV, MKV.",
        )

    if method not in ("none", "moving_average", "gaussian"):
        raise HTTPException(status_code=400, detail="Invalid smoothing method.")
    if not (3 <= window_size <= 61):
        raise HTTPException(status_code=400, detail="Window size must be between 3 and 61.")
    if crop_mode not in ("none", "fixed", "adaptive"):
        raise HTTPException(status_code=400, detail="Invalid crop mode.")

    job_id = uuid.uuid4().hex[:12]
    job_dir = LIVE_TMP_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    raw_upload_path = job_dir / f"input{ext}"

    # Stream uploaded bytes with size cap
    written = 0
    max_bytes = MAX_UPLOAD_MB * 1024 * 1024
    try:
        with raw_upload_path.open("wb") as out_f:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                written += len(chunk)
                if written > max_bytes:
                    raise HTTPException(
                        status_code=413,
                        detail=f"File exceeds the {MAX_UPLOAD_MB} MB upload limit.",
                    )
                out_f.write(chunk)
    except HTTPException:
        shutil.rmtree(job_dir, ignore_errors=True)
        raise
    except Exception as exc:
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Upload error: {exc}")

    # Run the existing classical stabilization pipeline
    try:
        cfg = StabilizerConfig(
            smoothing_method=method,
            window_size=int(window_size),
            crop_mode=crop_mode,
            fixed_crop_ratio=0.05,
            max_adaptive_crop_ratio=0.12,
            border_mode="replicate",
        )
        result = stabilize_video(str(raw_upload_path), config=cfg)

        raw_stab_path = job_dir / "stabilized_raw.mp4"
        write_video(raw_stab_path, result.stabilized_frames, result.metadata.fps)

        # Ensure both original and stabilized videos are browser-playable H.264
        orig_web_path = transcode_to_h264(raw_upload_path, job_dir / "original_web.mp4", force=True)
        stab_web_path = transcode_to_h264(raw_stab_path, job_dir / "stabilized_web.mp4", force=True)

        # Save live trajectory plot & all 11 stage outputs
        traj_plot_path = save_trajectory_plot(
            result.raw_trajectory,
            result.smoothed_trajectory,
            fps=result.metadata.fps,
            out_path=job_dir / "trajectory.png",
            title=f"Live Upload — Camera Trajectory ({method.replace('_', ' ').title()}, W={window_size})",
        )
        stage_outputs = generate_pipeline_stage_outputs(
            result=result,
            out_dir=job_dir / "stages",
            url_prefix=f"/media/live/{job_id}/stages",
        )

        raw_smooth = compute_trajectory_smoothness(result.raw_trajectory)
        stab_smooth = compute_trajectory_smoothness(result.smoothed_trajectory)
        reduction_pct = (
            (1.0 - stab_smooth.trans_acc_rms / raw_smooth.trans_acc_rms) * 100.0
            if raw_smooth.trans_acc_rms > 1e-6
            else 0.0
        )

        return {
            "job_id": job_id,
            "original_url": f"/media/live/{job_id}/{orig_web_path.name}",
            "stabilized_url": f"/media/live/{job_id}/{stab_web_path.name}",
            "download_url": f"/api/download/{job_id}",
            "trajectory_plot_url": f"/media/live/{job_id}/{traj_plot_path.name}",
            "metadata": {
                "filename": filename,
                "width": result.metadata.width,
                "height": result.metadata.height,
                "fps": round(result.metadata.fps, 2),
                "frame_count": result.metadata.frame_count,
                "duration_sec": round(result.metadata.duration_sec, 2),
            },
            "metrics": {
                "raw_smoothness_rms": round(raw_smooth.trans_acc_rms, 3),
                "stabilized_smoothness_rms": round(stab_smooth.trans_acc_rms, 3),
                "smoothness_improvement_pct": round(reduction_pct, 1),
                "crop_area_lost_pct": round(result.crop_area_lost_pct, 2),
                "processing_time_sec": round(result.timings["total_sec"], 2),
                "processing_fps": round(result.timings["processing_fps"], 1),
            },
            "stages": stage_outputs,
        }
    except Exception as exc:
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=422, detail=f"Stabilization failed: {exc}")


@app.get("/api/download/{job_id}")
def download_stabilized(job_id: str) -> FileResponse:
    safe_id = "".join(c for c in job_id if c.isalnum())
    path = LIVE_TMP_DIR / safe_id / "stabilized_web.mp4"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Stabilized video not found.")
    return FileResponse(
        path=str(path),
        media_type="video/mp4",
        filename=f"stabilized_{safe_id}.mp4",
    )


# Serve built React presentation bundle if present
FRONTEND_DIST = PROJECT_ROOT / "presentation" / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
