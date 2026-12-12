import React, { useState } from "react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide05FeatureDetection: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const [view, setView] = useState<"before_after" | "harris">("before_after");
  const walking = manifest.experiments[0];
  const imgSrc =
    view === "before_after"
      ? manifest.extras.slide05_grayscale_vs_corners || walking?.visualizations.features
      : walking?.visualizations.harris_compare;

  return (
    <SlideLayout
      sectionLabel="04 / Stage 1 — Feature Detection"
      title="Feature Detection: Shi-Tomasi Corner Detector"
      subtitle="Selecting well-conditioned 2D corners that can be reliably tracked across consecutive frames."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Theory & Implementation */}
        <div className="lg:col-span-4 flex flex-col gap-3.5">
          <div className="academic-card rounded-lg p-4 space-y-2.5">
            <h3 className="text-sm font-semibold text-sky-300">Why Corners for Tracking?</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Flat regions lack intensity gradients, and straight edges suffer from the{" "}
              <span className="text-slate-100 font-medium">aperture problem</span> (motion along an
              edge is ambiguous). Corners have strong gradients in two orthogonal directions.
            </p>
          </div>

          <div className="math-block rounded-lg p-3.5 text-xs text-slate-200 space-y-1.5">
            <div className="text-[10px] uppercase tracking-wider text-sky-400">Structure Tensor & Score</div>
            <div>M = Σ [ Iₓ²   IₓIᵧ ;  IₓIᵧ   Iᵧ² ]</div>
            <div className="text-sky-300 font-semibold">R_ShiTomasi = min(λ₁, λ₂) &gt; τ</div>
            <div className="text-[11px] text-slate-400">
              vs. Harris: R = λ₁λ₂ − k(λ₁ + λ₂)²
            </div>
          </div>

          <div className="academic-card rounded-lg p-4 space-y-1.5">
            <div className="text-[11px] font-mono text-sky-400">cv2.goodFeaturesToTrack()</div>
            <ul className="text-xs text-slate-300 space-y-1 font-mono">
              <li>maxCorners     = 300</li>
              <li>qualityLevel   = 0.01</li>
              <li>minDistance    = 20.0 px</li>
              <li>blockSize      = 3, border = 12 px</li>
            </ul>
            <p className="text-[11px] text-slate-400 pt-1">
              Periodic re-detection every 5 frames (or when count &lt; 80) maintains uniform scene coverage.
            </p>
          </div>
        </div>

        {/* Real Project Visual Output */}
        <div className="lg:col-span-8 academic-card rounded-lg p-3 flex flex-col justify-between min-h-0">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2 shrink-0">
            <span className="text-xs font-mono uppercase tracking-wider text-slate-300">
              Actual Project Output — StabFR Walking #1
            </span>
            <div className="flex gap-1.5">
              <button
                type="button"
                onClick={() => setView("before_after")}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  view === "before_after"
                    ? "bg-sky-500 text-slate-950"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                Grayscale → Corners
              </button>
              <button
                type="button"
                onClick={() => setView("harris")}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  view === "harris"
                    ? "bg-sky-500 text-slate-950"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                Shi-Tomasi vs. Harris
              </button>
            </div>
          </div>

          {imgSrc ? (
            <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
              <img
                src={imgSrc}
                alt="Shi-Tomasi corner detection output"
                className="h-full max-h-[62vh] w-full object-contain rounded bg-slate-950/70 border border-slate-800"
              />
            </div>
          ) : (
            <div className="flex-1 flex items-center justify-center text-slate-500 text-sm">
              Feature detection image unavailable
            </div>
          )}

          <p className="text-xs text-slate-400 mt-2 shrink-0">
            {view === "before_after"
              ? "Detected Shi-Tomasi corners concentrate on high-contrast foliage, tree trunks, and structural edges while avoiding textureless pavement."
              : "Under identical thresholds (qualityLevel=0.01, minDistance=20), Shi-Tomasi extracts 259 evenly distributed corners vs. 186 for Harris."}
          </p>
        </div>
      </div>
    </SlideLayout>
  );
};
