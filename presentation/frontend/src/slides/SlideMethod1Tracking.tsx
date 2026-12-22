import React, { useState } from "react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const SlideMethod1Tracking: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const [view, setView] = useState<"features" | "harris" | "flow" | "ransac">("ransac");
  const walking = manifest.experiments[0];
  const parallax = manifest.experiments[2];

  const imgSrc =
    view === "features"
      ? manifest.extras.slide05_grayscale_vs_corners || walking?.visualizations.features
      : view === "harris"
      ? walking?.visualizations.harris_compare
      : view === "flow"
      ? walking?.visualizations.optical_flow
      : parallax?.visualizations.ransac || walking?.visualizations.ransac;

  return (
    <SlideLayout
      sectionLabel="04 / Proposed Method – Stage 1"
      title="Feature Detection, Optical Flow & RANSAC Motion Estimation"
      subtitle="Core front-end stages: Shi-Tomasi corners → Pyramidal Lucas-Kanade tracking → 4-DOF Similarity via RANSAC."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Left: 3 Core Front-End Blocks */}
        <div className="lg:col-span-5 flex flex-col justify-between gap-3">
          <div className="academic-card rounded-lg p-3.5 space-y-1.5 flex-1 flex flex-col justify-center">
            <div className="flex items-center justify-between">
              <h3 className="text-sm lg:text-base font-semibold text-sky-300">1. Shi-Tomasi Corner Detection</h3>
              <span className="font-mono text-xs text-slate-400">cv2.goodFeaturesToTrack()</span>
            </div>
            <div className="math-block rounded px-3 py-2 text-sm text-sky-200">
              R<sub>ST</sub> = min(λ₁, λ₂) &gt; τ &nbsp;|&nbsp; M = Σ [Iₓ², IₓIᵧ; IₓIᵧ, Iᵧ²]
            </div>
            <p className="text-xs lg:text-sm text-slate-300 leading-relaxed">
              Selects up to 300 well-conditioned corners (min distance 20 px). Under identical thresholds, Shi-Tomasi yields{" "}
              <span className="text-sky-300 font-semibold">259</span> uniform corners vs.{" "}
              <span className="text-amber-300 font-semibold">186</span> for Harris.
            </p>
          </div>

          <div className="academic-card rounded-lg p-3.5 space-y-1.5 flex-1 flex flex-col justify-center">
            <div className="flex items-center justify-between">
              <h3 className="text-sm lg:text-base font-semibold text-sky-300">2. Pyramidal Lucas-Kanade Flow</h3>
              <span className="font-mono text-xs text-slate-400">cv2.calcOpticalFlowPyrLK()</span>
            </div>
            <div className="math-block rounded px-3 py-2 text-sm text-sky-200">
              Iₓ·u + Iᵧ·v + Iₜ = 0 &nbsp;⇒&nbsp; [u, v]ᵀ = −(AᵀA)⁻¹Aᵀb
            </div>
            <p className="text-xs lg:text-sm text-slate-300 leading-relaxed">
              3-level Gaussian pyramids (21×21 window) track large inter-frame jolts coarse-to-fine; auto re-detects corners when count drops below 80.
            </p>
          </div>

          <div className="academic-card rounded-lg p-3.5 space-y-1.5 flex-1 flex flex-col justify-center">
            <div className="flex items-center justify-between">
              <h3 className="text-sm lg:text-base font-semibold text-sky-300">3. RANSAC 4-DOF Similarity</h3>
              <span className="font-mono text-xs text-slate-400">estimateAffinePartial2D</span>
            </div>
            <div className="math-block rounded px-3 py-2 text-sm text-sky-200">
              p&prime; − c = s·R(Δθ)(p − c) + [dx<sub>c</sub>, dy<sub>c</sub>]ᵀ
            </div>
            <p className="text-xs lg:text-sm text-slate-300 leading-relaxed">
              RANSAC (ε = 3.0 px, 99% conf) separates static background <span className="text-emerald-300 font-semibold">inliers</span> from moving/parallax <span className="text-rose-300 font-semibold">outliers</span>, decoupled about center c = (W/2, H/2).
            </p>
          </div>
        </div>

        {/* Right: Switchable Real Diagnostic Visual */}
        <div className="lg:col-span-7 academic-card rounded-lg p-3 flex flex-col justify-between min-h-0">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2 shrink-0">
            <span className="text-xs font-mono uppercase tracking-wider text-slate-300">
              Actual Pipeline Stage Output
            </span>
            <div className="flex flex-wrap gap-1.5">
              {(
                [
                  ["features", "Shi-Tomasi"],
                  ["harris", "Shi-Tomasi vs. Harris"],
                  ["flow", "Optical Flow"],
                  ["ransac", "RANSAC"],
                ] as const
              ).map(([key, label]) => (
                <button
                  key={key}
                  type="button"
                  onClick={() => setView(key)}
                  className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                    view === key
                      ? "bg-sky-500 text-slate-950 font-semibold"
                      : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          {imgSrc ? (
            <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
              <img
                src={imgSrc}
                alt="Front-end feature tracking and RANSAC visualization"
                className="h-full max-h-[60vh] w-full object-contain rounded bg-slate-950/70 border border-slate-800"
              />
            </div>
          ) : null}

          <p className="text-xs lg:text-sm text-slate-300 mt-2 shrink-0 leading-relaxed">
            {view === "features"
              ? "Detected Shi-Tomasi corners concentrate on textured structures while ignoring flat surfaces."
              : view === "harris"
              ? "Direct comparison on Walking #1: Shi-Tomasi detects 259 evenly distributed corners vs. 186 for Harris under identical thresholds (q=0.01, d=20 px)."
              : view === "flow"
              ? "Pyramidal LK tracks sparse corner displacements (arrows 2.5× scaled) between consecutive frames."
              : "RANSAC retains static background correspondences (green) while rejecting near-range parallax features (red)."}
          </p>
        </div>
      </div>
    </SlideLayout>
  );
};
