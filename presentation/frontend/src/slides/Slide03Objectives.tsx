import React from "react";
import {
  Activity,
  BarChart3,
  Crosshair,
  GitCommitHorizontal,
  Layers,
  ShieldCheck,
  Sliders,
} from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";

const OBJECTIVES = [
  {
    num: "01",
    icon: Crosshair,
    title: "Reliable Feature Detection",
    method: "Shi-Tomasi Corners",
    desc: "Identify strong 2D corners with high minimum eigenvalues resilient to the aperture problem.",
  },
  {
    num: "02",
    icon: Activity,
    title: "Inter-Frame Feature Tracking",
    method: "Pyramidal Lucas-Kanade",
    desc: "Track sparse feature displacements across consecutive frames with forward-backward consistency filtering.",
  },
  {
    num: "03",
    icon: Layers,
    title: "Global Motion Estimation",
    method: "4-DOF Similarity Model",
    desc: "Estimate frame-to-frame translation (dx, dy), rotation (dθ), and scale about the frame center.",
  },
  {
    num: "04",
    icon: ShieldCheck,
    title: "Robust Outlier Rejection",
    method: "RANSAC Consensus",
    desc: "Eliminate moving foreground objects, parallax mismatches, and tracking errors from the dominant background fit.",
  },
  {
    num: "05",
    icon: Sliders,
    title: "Trajectory Smoothing",
    method: "Moving Average & Gaussian",
    desc: "Low-pass filter the cumulative trajectory across window sizes W ∈ {5, 15, 30} with bias-free boundaries.",
  },
  {
    num: "06",
    icon: GitCommitHorizontal,
    title: "Corrective Warping & Cropping",
    method: "cv2.warpAffine + Adaptive ROI",
    desc: "Apply residual corrective warps to original color frames and remove black borders with minimal area loss.",
  },
  {
    num: "07",
    icon: BarChart3,
    title: "Quantitative & Visual Evaluation",
    method: "StabFR + Synthetic GT",
    desc: "Measure inter-frame motion, acceleration RMS, PSNR/SSIM (aligned), cropping ratio, and CPU processing speed.",
  },
];

export const Slide03Objectives: React.FC = () => {
  return (
    <SlideLayout
      sectionLabel="02 / Scope & Approach"
      title="Project Objectives and Proposed Classical Approach"
      subtitle="Seven modular engineering stages designed for mathematical transparency, reproducibility, and real-time CPU execution."
    >
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 my-auto">
        {OBJECTIVES.map((obj) => (
          <div
            key={obj.num}
            className="academic-card rounded-lg p-4 flex flex-col justify-between hover:border-sky-500/40 transition-colors"
          >
            <div>
              <div className="flex items-center justify-between mb-3">
                <span className="font-mono text-xs text-sky-400 bg-sky-500/10 border border-sky-500/25 px-2 py-0.5 rounded">
                  {obj.num}
                </span>
                <obj.icon className="w-4 h-4 text-slate-400" />
              </div>
              <h3 className="text-sm font-semibold text-slate-100">{obj.title}</h3>
              <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">{obj.desc}</p>
            </div>
            <div className="mt-3 pt-2.5 border-t border-slate-800/80 text-[11px] font-mono text-sky-300/90">
              {obj.method}
            </div>
          </div>
        ))}

        {/* Summary highlight card filling the 8th slot */}
        <div className="academic-card-accent rounded-lg p-4 flex flex-col justify-between">
          <div>
            <div className="text-[11px] font-mono uppercase tracking-widest text-sky-300 mb-2">
              Design Guarantees
            </div>
            <ul className="space-y-2 text-xs text-slate-200">
              <li>• 100% Classical CV (Zero Neural Nets)</li>
              <li>• Real-time CPU speed (&gt;200 FPS)</li>
              <li>• Controlled smoothing benchmarks</li>
              <li>• Honest failure-case analysis</li>
            </ul>
          </div>
          <div className="mt-3 pt-2.5 border-t border-sky-500/25 text-[11px] font-mono text-emerald-300">
            4 Complete Experiments + Live Demo
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
