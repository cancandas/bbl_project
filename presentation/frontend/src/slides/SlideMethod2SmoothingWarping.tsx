import React, { useState } from "react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const SlideMethod2SmoothingWarping: React.FC<{ manifest: PresentationManifest }> = ({
  manifest,
}) => {
  const [view, setView] = useState<"trajectory" | "compare" | "warp">("trajectory");
  const walking = manifest.experiments[0];

  const imgSrc =
    view === "trajectory"
      ? walking?.visualizations.trajectory
      : view === "compare"
      ? walking?.visualizations.smoothing_compare
      : manifest.extras.slide09_warp_and_crop;

  return (
    <SlideLayout
      sectionLabel="05 / Proposed Approach II"
      title="Trajectory Smoothing, Motion Correction & Adaptive Cropping"
      subtitle="Attenuating high-frequency jitter with Gaussian smoothing (W=15), warping color frames, and removing black borders."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Left: Core Smoothing & Warping Formulation */}
        <div className="lg:col-span-5 flex flex-col justify-between gap-3">
          <div className="academic-card rounded-lg p-3.5 space-y-1.5 flex-1 flex flex-col justify-center">
            <h3 className="text-sm lg:text-base font-semibold text-sky-300">
              1. Cumulative Path &amp; Gaussian Smoothing
            </h3>
            <div className="math-block rounded px-3 py-2 text-sm text-sky-200 space-y-1">
              <div>P(t) = Σ (dx<sub>c</sub>, dy<sub>c</sub>, wrap(dθ))</div>
              <div className="text-emerald-300">
                P̃(t) = Σ wⱼ P(t + j) / Σ wⱼ, &nbsp; wⱼ = exp(−j² / 2σ²)
              </div>
            </div>
            <p className="text-xs lg:text-sm text-slate-300 leading-relaxed">
              Compared Moving Average vs. Gaussian (W ∈ &#123;5, 15, 30&#125;, symmetric boundary kₜ = min(r, t, N−1−t)).{" "}
              <span className="text-emerald-300 font-semibold">Gaussian (W=15)</span> beats MA in both smoothness (0.49 vs. 0.61 px/f²) and lower crop loss (16.4% vs. 18.6%).
            </p>
          </div>

          <div className="academic-card rounded-lg p-3.5 space-y-1.5 flex-1 flex flex-col justify-center">
            <h3 className="text-sm lg:text-base font-semibold text-sky-300">
              2. Residual Correction &amp; Affine Warping
            </h3>
            <div className="math-block rounded px-3 py-2 text-sm text-sky-200">
              δx = X̃ − X, &nbsp; δy = Ỹ − Y, &nbsp; δθ = wrap(Θ̃ − Θ)
            </div>
            <p className="text-xs lg:text-sm text-slate-300 leading-relaxed">
              Reconstructed into a centered 2×3 matrix (scale fixed at 1.0 to avoid zoom breathing) and applied via{" "}
              <code className="text-sky-300">cv2.warpAffine()</code>.
            </p>
          </div>

          <div className="academic-card rounded-lg p-3.5 space-y-1.5 flex-1 flex flex-col justify-center">
            <h3 className="text-sm lg:text-base font-semibold text-emerald-300">
              3. Aspect-Preserving Adaptive Cropping
            </h3>
            <p className="text-xs lg:text-sm text-slate-300 leading-relaxed">
              Warping introduces black margins along frame edges. We compute the tightest centered crop box from worst-case corner intrusion (capped at 12%/side), then resize back to original resolution and report exact area lost (%).
            </p>
          </div>
        </div>

        {/* Right: Switchable Trajectory / Warp & Crop Visual */}
        <div className="lg:col-span-7 academic-card rounded-lg p-3 flex flex-col justify-between min-h-0">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2 shrink-0">
            <span className="text-xs font-mono uppercase tracking-wider text-slate-300">
              StabFR Walking #1 — Gaussian (W = 15)
            </span>
            <div className="flex flex-wrap gap-1.5">
              <button
                type="button"
                onClick={() => setView("trajectory")}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  view === "trajectory"
                    ? "bg-sky-500 text-slate-950 font-semibold"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                Gaussian (W=15)
              </button>
              <button
                type="button"
                onClick={() => setView("compare")}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  view === "compare"
                    ? "bg-sky-500 text-slate-950 font-semibold"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                MA vs. Gaussian (W=5,15,30)
              </button>
              <button
                type="button"
                onClick={() => setView("warp")}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  view === "warp"
                    ? "bg-sky-500 text-slate-950 font-semibold"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                Warping &amp; Cropping
              </button>
            </div>
          </div>

          {imgSrc ? (
            <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
              <img
                src={imgSrc}
                alt="Trajectory smoothing and warping visualization"
                className={`h-full max-h-[60vh] w-full object-contain rounded border border-slate-800 ${
                  view === "warp" ? "bg-slate-950/70" : "bg-white p-1"
                }`}
              />
            </div>
          ) : null}

          <p className="text-xs lg:text-sm text-slate-300 mt-2 shrink-0 leading-relaxed">
            {view === "trajectory"
              ? "Gaussian smoothing attenuates rhythmic walking bounce by 91.7% (5.93 → 0.49 px/f²) while tracking the slow lateral camera pan."
              : view === "compare"
              ? "Window sensitivity across W ∈ {5, 15, 30}: W=5 leaves residual shake; W=30 maximizes smoothness but increases crop (23–26%); Gaussian W=15 gives the best balance."
              : "Original frame → warped frame with black border intrusion (cyan = adaptive ROI) → final clean cropped output (16.4% area lost)."}
          </p>
        </div>
      </div>
    </SlideLayout>
  );
};
