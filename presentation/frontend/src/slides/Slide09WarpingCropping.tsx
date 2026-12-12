import React from "react";
import { Crop, Move, ShieldAlert } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide09WarpingCropping: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  return (
    <SlideLayout
      sectionLabel="08 / Stage 5 — Synthesis & Border Handling"
      title="Motion Correction, Affine Warping, and Border Cropping"
      subtitle="Applying residual geometric corrections to original color frames while minimizing field-of-view loss."
    >
      <div className="flex-1 min-h-0 flex flex-col gap-3">
        {/* Real 3-stage visual: Original -> Warped (Black Borders) -> Cropped Output */}
        <div className="flex-1 min-h-0 academic-card rounded-lg p-3 flex flex-col">
          <div className="flex items-center justify-between mb-1.5 shrink-0">
            <span className="text-xs font-mono uppercase tracking-wider text-sky-300">
              Actual Warping &amp; Cropping Demonstration — StabFR Walking #1
            </span>
            <span className="text-xs font-mono text-slate-400">
              cv2.warpAffine() + Adaptive Aspect-Preserving ROI
            </span>
          </div>
          {manifest.extras.slide09_warp_and_crop ? (
            <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
              <img
                src={manifest.extras.slide09_warp_and_crop}
                alt="Original frame, warped frame with black border and crop box, and final cropped stabilized output"
                className="h-full max-h-[46vh] w-full object-contain rounded border border-slate-800"
              />
            </div>
          ) : (
            <div className="h-56 flex items-center justify-center text-slate-500 text-sm">
              Warping visualization unavailable
            </div>
          )}
        </div>

        {/* Bottom 3 Technical Explanation Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5 shrink-0">
          <div className="academic-card rounded-lg p-4 space-y-2">
            <div className="flex items-center gap-2 text-sky-300 text-sm font-semibold uppercase tracking-wider">
              <Move className="w-4 h-4" />
              Motion Compensation
            </div>
            <div className="math-block rounded px-3 py-2 text-sm text-sky-200">
              δx = X̃ − X, &nbsp; δy = Ỹ − Y, &nbsp; δθ = wrap(Θ̃ − Θ)
            </div>
            <p className="text-sm text-slate-300 leading-relaxed">
              Reconstructed into a centered 2×3 similarity warp matrix and applied to each original
              color frame via <code className="text-slate-100">cv2.warpAffine()</code>.
            </p>
          </div>

          <div className="academic-card rounded-lg p-4 space-y-2">
            <div className="flex items-center gap-2 text-amber-300 text-sm font-semibold uppercase tracking-wider">
              <ShieldAlert className="w-4 h-4" />
              Black Border Artifact
            </div>
            <p className="text-sm text-slate-200 leading-relaxed">
              Shifting or rotating a frame pulls undefined exterior pixels into the viewport (visible
              as black margins in panel 2). Larger smoothing windows require larger warps and create
              wider borders.
            </p>
          </div>

          <div className="academic-card rounded-lg p-4 space-y-2">
            <div className="flex items-center gap-2 text-emerald-300 text-sm font-semibold uppercase tracking-wider">
              <Crop className="w-4 h-4" />
              Adaptive Cropping Strategy
            </div>
            <p className="text-sm text-slate-200 leading-relaxed">
              Computes the tightest centered aspect-preserving crop box from worst-case corner
              intrusion (capped at 12% per side to protect FOV), then resizes back to original
              dimensions and logs exact <span className="text-emerald-300 font-semibold">area lost (%)</span>.
            </p>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
