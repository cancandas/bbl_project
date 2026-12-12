import React, { useState } from "react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide06OpticalFlow: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const [expIdx, setExpIdx] = useState(0);
  const exp = manifest.experiments[expIdx] || manifest.experiments[0];

  return (
    <SlideLayout
      sectionLabel="05 / Stage 2 — Feature Tracking"
      title="Feature Tracking: Pyramidal Lucas-Kanade Optical Flow"
      subtitle="Estimating sparse frame-to-frame feature displacement vectors across multi-scale Gaussian pyramids."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        <div className="lg:col-span-4 flex flex-col justify-between gap-3">
          <div className="academic-card rounded-lg p-4 space-y-2 flex-1 flex flex-col justify-center">
            <h3 className="text-base font-semibold text-sky-300">Brightness Constancy &amp; Pyramids</h3>
            <p className="text-sm text-slate-200 leading-relaxed">
              Lucas-Kanade assumes a tracked patch maintains constant intensity over a{" "}
              <span className="font-mono text-slate-100">21×21</span> window. Standard LK fails on
              displacements &gt; 1–2 px, so <span className="text-white font-semibold">3-level Gaussian pyramids</span>{" "}
              solve flow coarse-to-fine to capture large handheld jolts.
            </p>
          </div>

          <div className="math-block rounded-lg p-4 space-y-2 flex-1 flex flex-col justify-center">
            <div className="text-xs font-mono uppercase tracking-wider text-sky-400">
              Optical Flow Equation
            </div>
            <div className="text-sm lg:text-base text-slate-100">Iₓ·u + Iᵧ·v + Iₜ = 0</div>
            <div className="text-base text-sky-300 font-semibold">[u, v]ᵀ = −(AᵀA)⁻¹ Aᵀb</div>
            <div className="text-xs text-slate-400 leading-relaxed">
              A = [Iₓ, Iᵧ], b = Iₜ over 21×21 window; refined coarse-to-fine across 3 pyramid levels.
            </div>
          </div>

          <div className="academic-card rounded-lg p-4 space-y-2 flex-1 flex flex-col justify-center">
            <div className="text-sm font-mono font-semibold text-sky-400">Robustness Safeguards</div>
            <ul className="text-sm text-slate-200 space-y-1.5 leading-relaxed">
              <li>• <span className="text-white font-medium">Forward-Backward Check:</span> Track t→t+1→t; reject error &gt; 1.5 px.</li>
              <li>• <span className="text-white font-medium">Bounds &amp; Jump Filter:</span> Drop out-of-frame or &gt; 20% diagonal jumps.</li>
              <li>• <span className="text-white font-medium">Adaptive Refresh:</span> Re-detect when active points &lt; 80.</li>
            </ul>
          </div>
        </div>

        <div className="lg:col-span-8 academic-card rounded-lg p-3 flex flex-col justify-between min-h-0">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2 shrink-0">
            <span className="text-xs font-mono uppercase tracking-wider text-slate-300">
              Tracked Displacement Vectors (2.5× scaled)
            </span>
            <div className="flex flex-wrap gap-1.5">
              {manifest.experiments.slice(0, 3).map((item, idx) => (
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
          </div>

          {exp?.visualizations.optical_flow ? (
            <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
              <img
                src={exp.visualizations.optical_flow}
                alt="Pyramidal Lucas-Kanade optical flow visualization"
                className="h-full max-h-[62vh] w-full object-contain rounded bg-slate-950/70 border border-slate-800"
              />
            </div>
          ) : (
            <div className="flex-1 flex items-center justify-center text-slate-500 text-sm">
              Optical flow image unavailable
            </div>
          )}

          <p className="text-sm text-slate-300 mt-2 shrink-0 leading-relaxed">
            Green dots mark frame-t corners and cyan arrows show estimated motion to frame t+1 via{" "}
            <code className="text-sky-300">cv2.calcOpticalFlowPyrLK()</code>.
          </p>
        </div>
      </div>
    </SlideLayout>
  );
};
