import React, { useState } from "react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide08TrajectorySmoothing: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const [expIdx, setExpIdx] = useState(0);
  const [plotType, setPlotType] = useState<"single" | "compare">("single");
  const exp = manifest.experiments[expIdx] || manifest.experiments[0];

  const imgSrc =
    plotType === "single"
      ? exp?.visualizations.trajectory || exp?.visualizations.gt_trajectory
      : exp?.visualizations.smoothing_compare;

  return (
    <SlideLayout
      sectionLabel="07 / Stage 4 — Trajectory & Filtering"
      title="Camera Trajectory Accumulation and Smoothing"
      subtitle="Suppressing high-frequency camera tremor while preserving intentional low-frequency motion."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        <div className="lg:col-span-4 flex flex-col gap-3">
          <div className="academic-card rounded-lg p-3.5 space-y-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-sky-300">
              Cumulative Camera Path
            </h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Frame-to-frame estimates (dx, dy, dθ) are accumulated from frame 0 with{" "}
              <span className="text-slate-100 font-medium">angle unwrapping</span> to form a continuous
              camera trajectory X(t), Y(t), Θ(t).
            </p>
          </div>

          <div className="math-block rounded-lg p-3.5 text-xs text-slate-200 space-y-2">
            <div>
              <span className="text-sky-400">Moving Average (Box):</span>
              <div className="text-slate-300">P̃(t) = (1 / (2kₜ+1)) Σ P(t + j)</div>
            </div>
            <div>
              <span className="text-emerald-400">Gaussian Filter (σ = W / 3):</span>
              <div className="text-slate-300">P̃(t) = Σ wⱼ P(t + j) / Σ wⱼ,  wⱼ = exp(−j²/2σ²)</div>
            </div>
            <div className="text-[11px] text-slate-400">
              Symmetric boundary radius kₜ = min(r, t, N−1−t) eliminates linear pan lag at start/end.
            </div>
          </div>

          <div className="academic-card rounded-lg p-3.5 text-xs text-slate-300 space-y-1.5">
            <div className="font-semibold text-slate-100">Experimental Parameters</div>
            <div>• Window sizes tested: <span className="font-mono text-sky-300">W ∈ &#123;5, 15, 30&#125;</span> frames</div>
            <div>• At 30 FPS: 0.17s, 0.50s, and 1.00s temporal support</div>
            <div>• Uniform scale held at 1.0 during warping to prevent zoom breathing</div>
          </div>
        </div>

        <div className="lg:col-span-8 academic-card rounded-lg p-3 flex flex-col justify-between min-h-0">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2 shrink-0">
            <div className="flex flex-wrap gap-1.5">
              {manifest.experiments.map((item, idx) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setExpIdx(idx)}
                  className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                    expIdx === idx
                      ? "bg-sky-500 text-slate-950"
                      : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                  }`}
                >
                  {item.category}
                </button>
              ))}
            </div>
            <div className="flex gap-1.5">
              <button
                type="button"
                onClick={() => setPlotType("single")}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  plotType === "single"
                    ? "bg-emerald-500 text-slate-950"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                Raw vs. Smoothed
              </button>
              <button
                type="button"
                onClick={() => setPlotType("compare")}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  plotType === "compare"
                    ? "bg-emerald-500 text-slate-950"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                MA vs. Gaussian (W=5,15,30)
              </button>
            </div>
          </div>

          {imgSrc ? (
            <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
              <img
                src={imgSrc}
                alt="Camera trajectory smoothing plot"
                className="h-full max-h-[64vh] w-full object-contain rounded bg-white p-1"
              />
            </div>
          ) : (
            <div className="flex-1 flex items-center justify-center text-slate-500 text-sm">
              Trajectory plot unavailable
            </div>
          )}
        </div>
      </div>
    </SlideLayout>
  );
};
