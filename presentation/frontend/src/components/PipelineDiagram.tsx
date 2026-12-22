import React, { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import {
  AlertCircle,
  ChevronLeft,
  ChevronRight,
  Download,
  Loader2,
  Play,
  RotateCcw,
  Upload,
} from "lucide-react";
import { LiveStabilizeResponse } from "../types";
import { SyncVideoPlayer } from "./SyncVideoPlayer";

export interface PipelineStage {
  id: number;
  name: string;
  short: string;
  module: string;
  detail: string;
}

const STAGES: PipelineStage[] = [
  {
    id: 1,
    name: "Input Video",
    short: "Shaky BGR stream",
    module: "src/video_reader.py",
    detail:
      "Reads raw shaky video frames via cv2.VideoCapture, extracting FPS, resolution, and frame count while preserving original color frames for final synthesis.",
  },
  {
    id: 2,
    name: "Grayscale Conversion",
    short: "Luminance channel",
    module: "src/video_reader.py",
    detail:
      "Converts each BGR frame to single-channel grayscale (cv2.cvtColor) for gradient-based corner detection and optical flow tracking.",
  },
  {
    id: 3,
    name: "Shi-Tomasi Features",
    short: "Corner detection",
    module: "src/feature_detector.py",
    detail:
      "Detects up to 300 well-conditioned 2D corners via cv2.goodFeaturesToTrack() using minimum structure-tensor eigenvalue scoring.",
  },
  {
    id: 4,
    name: "Lucas-Kanade Flow",
    short: "Pyramidal tracking",
    module: "src/optical_flow.py",
    detail:
      "Tracks corners across consecutive frames with 3-level Pyramidal LK (21×21 window), filtering out-of-bounds points and implausible jumps.",
  },
  {
    id: 5,
    name: "RANSAC Estimation",
    short: "4-DOF similarity",
    module: "src/motion_estimator.py",
    detail:
      "Fits a robust 4-DOF similarity transform via cv2.estimateAffinePartial2D(RANSAC), classifying background inliers (green) and rejecting outliers (red).",
  },
  {
    id: 6,
    name: "Camera Trajectory",
    short: "Cumulative path",
    module: "src/trajectory.py",
    detail:
      "Decouples translation and rotation about the frame center and accumulates frame-to-frame (dx, dy, dθ) with angle unwrapping.",
  },
  {
    id: 7,
    name: "Trajectory Smoothing",
    short: "Low-pass filtering",
    module: "src/smoothing.py",
    detail:
      "Applies symmetric Moving Average or Gaussian smoothing to suppress high-frequency camera shake while preserving slow intentional camera pans.",
  },
  {
    id: 8,
    name: "Motion Correction",
    short: "Residual delta",
    module: "src/trajectory.py",
    detail:
      "Computes per-frame corrective offsets (smoothed − raw) for horizontal shift, vertical shift, and rotation without introducing zoom jitter.",
  },
  {
    id: 9,
    name: "Affine Warping",
    short: "cv2.warpAffine",
    module: "src/stabilizer.py",
    detail:
      "Applies the centered 2×3 similarity correction matrix to each original color frame; black borders appear where pixels shift inward.",
  },
  {
    id: 10,
    name: "Border Cropping",
    short: "Adaptive ROI",
    module: "src/stabilizer.py",
    detail:
      "Left: the yellow box marks the region that is kept (one common box for all frames). Right: the frame after cutting along the box and resizing back to original dimensions. Crop is capped at 12% per side.",
  },
  {
    id: 11,
    name: "Stabilized Output",
    short: "Synchronized MP4",
    module: "src/video_reader.py",
    detail:
      "Encodes the border-free stabilized video at original FPS and dimensions for synchronized side-by-side verification and download.",
  },
];

interface PipelineDiagramProps {
  defaultDemo: LiveStabilizeResponse | null;
}

export const PipelineDiagram: React.FC<PipelineDiagramProps> = ({ defaultDemo }) => {
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Active dataset/live job powering the 11-stage outputs
  const [activeJob, setActiveJob] = useState<LiveStabilizeResponse | null>(defaultDemo);
  const [currentStage, setCurrentStage] = useState<number>(1);
  const [revealedUpTo, setRevealedUpTo] = useState<number>(1);

  // Live upload controls
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [method, setMethod] = useState<"gaussian" | "moving_average" | "none">("gaussian");
  const [windowSize, setWindowSize] = useState<number>(15);
  const [cropMode, setCropMode] = useState<"adaptive" | "fixed" | "none">("adaptive");
  const [isProcessing, setIsProcessing] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    if (!activeJob && defaultDemo) {
      setActiveJob(defaultDemo);
    }
  }, [activeJob, defaultDemo]);

  useEffect(() => {
    if (!isProcessing) return;
    const t0 = Date.now();
    const id = window.setInterval(() => setElapsedSec((Date.now() - t0) / 1000), 100);
    return () => window.clearInterval(id);
  }, [isProcessing]);

  const stageInfo = STAGES[currentStage - 1];
  const stagesData = activeJob?.stages;

  const selectStage = (id: number) => {
    const clamped = Math.max(1, Math.min(STAGES.length, id));
    setCurrentStage(clamped);
    setRevealedUpTo((prev) => Math.max(prev, clamped));
  };

  const handleFilePick = (file: File | null) => {
    setErrorMsg(null);
    if (!file) return;
    const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (![".mp4", ".avi", ".mov", ".mkv"].includes(ext)) {
      setErrorMsg(`Unsupported format "${ext}". Allowed: MP4, AVI, MOV, MKV.`);
      setSelectedFile(null);
      return;
    }
    if (file.size > 100 * 1024 * 1024) {
      setErrorMsg("File exceeds the 100 MB upload limit.");
      setSelectedFile(null);
      return;
    }
    setSelectedFile(file);
  };

  const handleRunLive = async () => {
    if (!selectedFile) return;
    setIsProcessing(true);
    setElapsedSec(0);
    setErrorMsg(null);

    try {
      const form = new FormData();
      form.append("file", selectedFile);
      form.append("method", method);
      form.append("window_size", String(windowSize));
      form.append("crop_mode", cropMode);

      const resp = await fetch("/api/stabilize", { method: "POST", body: form });
      const payload = await resp.json();
      if (!resp.ok) throw new Error(payload?.detail || "Stabilization failed.");

      setActiveJob(payload as LiveStabilizeResponse);
      setCurrentStage(1);
      setRevealedUpTo(1);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Unexpected processing error.");
    } finally {
      setIsProcessing(false);
    }
  };

  const getStageBadge = (id: number): string | null => {
    if (!activeJob) return null;
    const m = activeJob.metadata;
    const st = activeJob.stages;
    switch (id) {
      case 1:
        return `${m.width}×${m.height} @ ${m.fps} FPS • ${m.frame_count} frames (${m.duration_sec}s)`;
      case 2:
        return st ? `Single-channel uint8 luminance (Frame t = ${st.rep_frame_idx})` : null;
      case 3:
        return st ? `${st.detected_count} Shi-Tomasi corners detected` : null;
      case 4:
        return st ? `${st.tracked_count} PyrLK tracked correspondences` : null;
      case 5:
        return st ? `${st.inlier_count} RANSAC inliers (${st.inlier_ratio_pct}%)` : null;
      case 6:
        return `Raw Acceleration RMS: ${activeJob.metrics.raw_smoothness_rms} px/f²`;
      case 7:
        return `Smoothed RMS: ${activeJob.metrics.stabilized_smoothness_rms} px/f² (−${activeJob.metrics.smoothness_improvement_pct}%)`;
      case 8:
        return st ? `Frame t=${st.rep_frame_idx}: δx=${st.corr_dx_px > 0 ? "+" : ""}${st.corr_dx_px}px, δy=${st.corr_dy_px > 0 ? "+" : ""}${st.corr_dy_px}px, δθ=${st.corr_da_deg}°` : null;
      case 9:
        return "Centered 2×3 similarity warp (shift + rotation, no bending)";
      case 10:
        return `Border-free output • Area lost: ${activeJob.metrics.crop_area_lost_pct}%`;
      case 11:
        return `Processed in ${activeJob.metrics.processing_time_sec}s (${activeJob.metrics.processing_fps} FPS)`;
      default:
        return null;
    }
  };

  const stageImgUrl = stagesData?.images?.[String(currentStage)] || null;
  const stageImgUrl2 = currentStage === 10 ? stagesData?.images?.["10b"] || null : null;

  return (
    <div
      className="flex flex-col gap-3 h-full min-h-0"
      onKeyDown={(e) => e.stopPropagation()}
    >
      {/* Top Integrated Live Upload + Step Controls Bar */}
      <div className="academic-card rounded-lg px-3 py-2 flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex flex-wrap items-center gap-2">
          <input
            ref={fileInputRef}
            type="file"
            accept=".mp4,.avi,.mov,.mkv,video/*"
            className="hidden"
            onChange={(e) => handleFilePick(e.target.files?.[0] || null)}
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 font-medium transition-colors"
          >
            <Upload className="w-3.5 h-3.5 text-sky-400" />
            {selectedFile ? selectedFile.name : "Upload Shaky Video"}
          </button>

          <select
            value={method}
            onChange={(e) => setMethod(e.target.value as "gaussian" | "moving_average" | "none")}
            className="bg-slate-950 border border-slate-700 rounded px-2 py-1 text-[11px] text-slate-200"
            title="Smoothing method"
          >
            <option value="gaussian">Gaussian</option>
            <option value="moving_average">Moving Avg</option>
            <option value="none">No Smoothing</option>
          </select>

          <select
            value={windowSize}
            onChange={(e) => setWindowSize(Number(e.target.value))}
            className="bg-slate-950 border border-slate-700 rounded px-2 py-1 text-[11px] font-mono text-sky-300"
            title="Smoothing window size"
          >
            <option value={5}>W = 5</option>
            <option value={15}>W = 15</option>
            <option value={30}>W = 30</option>
          </select>

          <select
            value={cropMode}
            onChange={(e) => setCropMode(e.target.value as "adaptive" | "fixed" | "none")}
            className="bg-slate-950 border border-slate-700 rounded px-2 py-1 text-[11px] text-slate-200"
            title="Border cropping mode"
          >
            <option value="adaptive">Adaptive Crop</option>
            <option value="fixed">Fixed 5% Crop</option>
            <option value="none">No Crop</option>
          </select>

          <button
            type="button"
            disabled={!selectedFile || isProcessing}
            onClick={handleRunLive}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-emerald-500 hover:bg-emerald-400 disabled:bg-slate-800 disabled:text-slate-500 text-slate-950 font-semibold transition-colors"
          >
            {isProcessing ? (
              <>
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                Running ({elapsedSec.toFixed(1)}s)
              </>
            ) : (
              <>
                <Play className="w-3.5 h-3.5" />
                Run Live Pipeline
              </>
            )}
          </button>
        </div>

        {/* Step-by-Step Walkthrough Controls */}
        <div className="flex items-center gap-1.5">
          <span className="hidden xl:inline text-[11px] font-mono text-slate-400 mr-1 truncate max-w-[200px]">
            Active: <span className="text-sky-300">{activeJob?.metadata.filename || "None"}</span>
          </span>
          <button
            type="button"
            disabled={currentStage <= 1}
            onClick={() => selectStage(currentStage - 1)}
            className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded bg-slate-800 hover:bg-slate-700 disabled:opacity-35 text-slate-200 transition-colors"
          >
            <ChevronLeft className="w-3.5 h-3.5" /> Step
          </button>
          <button
            type="button"
            disabled={currentStage >= STAGES.length}
            onClick={() => selectStage(currentStage + 1)}
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-sky-500 hover:bg-sky-400 disabled:opacity-35 text-slate-950 font-semibold transition-colors"
          >
            Next Step ({currentStage}/{STAGES.length}) <ChevronRight className="w-3.5 h-3.5" />
          </button>
          <button
            type="button"
            onClick={() => {
              setCurrentStage(1);
              setRevealedUpTo(1);
            }}
            title="Reset to Stage 01"
            className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {errorMsg && (
        <div className="rounded-lg px-3 py-2 bg-rose-500/15 border border-rose-500/40 text-rose-200 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Top-to-Bottom Layout: Horizontal Stage Tabs on Top, Centered Output Below */}
      <div className="flex-1 min-h-0 flex flex-col gap-2.5">
        {/* Top Horizontal Stage Tabs */}
        <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-6 lg:grid-cols-11 gap-1.5 shrink-0">
          {STAGES.map((stage) => {
            const isCurrent = stage.id === currentStage;
            const isRevealed = stage.id <= revealedUpTo;
            return (
              <button
                key={stage.id}
                type="button"
                onClick={() => selectStage(stage.id)}
                className={`text-left px-2 py-1.5 rounded-md border flex flex-col justify-between transition-all ${
                  isCurrent
                    ? "bg-sky-500/15 border-sky-400 shadow-[0_0_15px_rgba(56,189,248,0.18)]"
                    : isRevealed
                    ? "bg-slate-900/80 border-slate-700/80 hover:border-slate-500"
                    : "bg-slate-950/50 border-slate-800/60 opacity-60 hover:opacity-100 hover:border-slate-700"
                }`}
              >
                <span
                  className={`self-start text-[10px] font-mono px-1.5 py-0.5 rounded mb-1 ${
                    isCurrent
                      ? "bg-sky-400 text-slate-950 font-bold"
                      : isRevealed
                      ? "bg-emerald-500/20 text-emerald-300"
                      : "bg-slate-800 text-slate-500"
                  }`}
                >
                  {String(stage.id).padStart(2, "0")}
                </span>
                <span
                  className={`text-xs leading-snug line-clamp-2 ${
                    isCurrent ? "font-semibold text-slate-50" : "text-slate-300"
                  }`}
                >
                  {stage.name}
                </span>
              </button>
            );
          })}
        </div>

        {/* Centered Active Stage Output Panel */}
        <motion.div
          key={`${activeJob?.job_id || "none"}-${currentStage}`}
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.2 }}
          className="flex-1 min-h-0 w-full academic-card-accent rounded-lg p-3 flex flex-col justify-between gap-2"
        >
          {/* Stage Header */}
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800/80 pb-2">
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded bg-sky-500 text-slate-950 font-mono text-xs font-bold">
                STAGE {String(stageInfo.id).padStart(2, "0")}
              </span>
              <h3 className="text-sm lg:text-base font-semibold text-slate-50">{stageInfo.name}</h3>
            </div>
            <div className="flex items-center gap-2">
              {getStageBadge(currentStage) && (
                <span className="font-mono text-[11px] text-emerald-300 bg-emerald-500/10 border border-emerald-500/30 px-2 py-0.5 rounded">
                  {getStageBadge(currentStage)}
                </span>
              )}
              <span className="font-mono text-[11px] text-sky-300 bg-slate-950/80 px-2 py-0.5 rounded border border-sky-500/25">
                {stageInfo.module}
              </span>
            </div>
          </div>

          {/* Centered Stage Visual Output */}
          <div className="flex-1 min-h-0 w-full flex items-center justify-center overflow-hidden">
            {currentStage === 11 && activeJob ? (
              <div className="w-full h-full flex flex-col justify-center gap-1.5">
                <SyncVideoPlayer
                  leftSrc={activeJob.original_url}
                  rightSrc={activeJob.stabilized_url}
                  leftLabel="Input Shaky Video"
                  rightLabel="Stabilized Output"
                  compact={true}
                />
                <div className="flex items-center justify-between px-1 text-xs shrink-0">
                  <span className="font-mono text-slate-300">
                    Smoothness:{" "}
                    <span className="text-emerald-300 font-semibold">
                      −{activeJob.metrics.smoothness_improvement_pct}%
                    </span>{" "}
                    | Crop Lost:{" "}
                    <span className="text-sky-300">{activeJob.metrics.crop_area_lost_pct}%</span>
                  </span>
                  <a
                    href={activeJob.download_url}
                    download
                    className="inline-flex items-center gap-1.5 px-3 py-1 rounded bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-xs transition-colors"
                  >
                    <Download className="w-3.5 h-3.5" /> Download Stabilized MP4
                  </a>
                </div>
              </div>
            ) : stageImgUrl && stageImgUrl2 ? (
              <div className="w-full h-full grid grid-cols-2 gap-2">
                {[
                  { src: stageImgUrl, label: "Crop box (yellow = region kept)" },
                  { src: stageImgUrl2, label: "After crop & resize" },
                ].map((item) => (
                  <div key={item.label} className="flex flex-col items-center justify-center gap-1 min-h-0">
                    <img
                      src={item.src}
                      alt={`Stage ${stageInfo.id}: ${item.label}`}
                      className="max-h-[46vh] w-full object-contain rounded bg-slate-950/80 border border-slate-800"
                    />
                    <span className="text-[11px] font-mono text-sky-300">{item.label}</span>
                  </div>
                ))}
              </div>
            ) : stageImgUrl ? (
              <img
                src={stageImgUrl}
                alt={`Stage ${stageInfo.id}: ${stageInfo.name} output`}
                className="h-full max-h-[52vh] w-full object-contain rounded bg-slate-950/80 border border-slate-800"
              />
            ) : (
              <div className="text-xs text-slate-400">
                Stage output image unavailable. Upload a video and click Run Live Pipeline.
              </div>
            )}
          </div>

          {/* Concise Stage Explanation */}
          <p className="text-sm text-slate-200 leading-relaxed border-t border-slate-800/80 pt-2 text-center">
            {stageInfo.detail}
          </p>
        </motion.div>
      </div>
    </div>
  );
};
