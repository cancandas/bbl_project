import React, { useState } from "react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide07MotionRansac: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  // Default to Large Parallax #1 (index 2) where both green inliers and red outliers are vividly visible
  const [expIdx, setExpIdx] = useState(2);
  const exp = manifest.experiments[expIdx] || manifest.experiments[0];

  return (
    <SlideLayout
      sectionLabel="06 / Stage 3 — Motion Estimation & Outlier Rejection"
      title="Global Camera Motion Estimation and RANSAC"
      subtitle="Fitting a 4-DOF center-decoupled similarity model while rejecting moving objects and parallax outliers."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        <div className="lg:col-span-5 flex flex-col gap-3">
          <div className="math-block rounded-lg p-3.5 text-xs text-slate-200 space-y-1.5">
            <div className="text-[10px] uppercase tracking-wider text-sky-400">
              4-DOF Similarity Model — cv2.estimateAffinePartial2D()
            </div>
            <div>[ x&prime; ]   [ s·cos(Δθ)  −s·sin(Δθ)  tₓ ] [ x ]</div>
            <div>[ y&prime; ] = [ s·sin(Δθ)   s·cos(Δθ)  tᵧ ] [ y ]</div>
            <div className="pt-1 text-sky-300">
              Center-decoupled: p&prime; − c = s·R(Δθ)(p − c) + [dx_c, dy_c]ᵀ
            </div>
            <div className="text-[11px] text-slate-400">
              Decoupling around frame center c = (W/2, H/2) prevents rotation smoothing from inducing translational drift.
            </div>
          </div>

          <div className="academic-card rounded-lg p-3.5 space-y-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200">
              RANSAC Consensus (reprojThreshold = 3.0 px, conf = 0.99)
            </h3>
            <div className="grid grid-cols-2 gap-2.5 text-xs">
              <div className="p-2.5 rounded bg-emerald-500/10 border border-emerald-500/30">
                <div className="font-semibold text-emerald-300">Inliers (Green)</div>
                <p className="text-slate-300 mt-1 text-[11px] leading-relaxed">
                  Static background correspondences agreeing with the dominant global camera motion (error ≤ 3 px).
                </p>
              </div>
              <div className="p-2.5 rounded bg-rose-500/10 border border-rose-500/30">
                <div className="font-semibold text-rose-300">Outliers (Red)</div>
                <p className="text-slate-300 mt-1 text-[11px] leading-relaxed">
                  Near-range parallax features, moving pedestrians/vehicles, or bad flow tracks rejected from the final fit.
                </p>
              </div>
            </div>
          </div>

          <div className="academic-card rounded-lg p-3 text-xs text-slate-300 leading-relaxed">
            <span className="text-sky-300 font-semibold">Why Similarity over Full Affine?</span>{" "}
            A 4-DOF similarity transform avoids spurious shear and anisotropic stretching, making it more stable than 6-DOF affine under noise.
          </div>
        </div>

        <div className="lg:col-span-7 academic-card rounded-lg p-3 flex flex-col justify-between min-h-0">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2 shrink-0">
            <span className="text-xs font-mono uppercase tracking-wider text-slate-300">
              RANSAC Inlier / Outlier Visualization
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

          {exp?.visualizations.ransac ? (
            <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
              <img
                src={exp.visualizations.ransac}
                alt="RANSAC inliers and outliers visualization"
                className="h-full max-h-[62vh] w-full object-contain rounded bg-slate-950/70 border border-slate-800"
              />
            </div>
          ) : (
            <div className="flex-1 flex items-center justify-center text-slate-500 text-sm">
              RANSAC image unavailable
            </div>
          )}

          <p className="text-xs text-slate-400 mt-2 shrink-0">
            HUD overlay displays exact per-frame inlier ratio and center-decoupled motion estimates (dx, dy, da, scale) from{" "}
            <code className="text-sky-300">src/motion_estimator.py</code>.
          </p>
        </div>
      </div>
    </SlideLayout>
  );
};
