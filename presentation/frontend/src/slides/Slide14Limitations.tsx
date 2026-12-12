import React from "react";
import { AlertOctagon } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

const LIMITATIONS = [
  {
    title: "Large 3D Depth Parallax",
    desc: "Apparent motion scales as 1/Z. A single 2D similarity transform cannot simultaneously stabilize near foreground objects and distant backgrounds.",
  },
  {
    title: "Dominant Moving Foreground Objects",
    desc: "If moving crowds or vehicles cover >50% of tracked corners, RANSAC can lock onto foreground motion instead of the static background.",
  },
  {
    title: "Motion Blur & Low-Texture Scenes",
    desc: "Severe shake blurs corners (lowering λ_min) and leaves temporal blur pulsing even after geometric alignment; blank walls or dark scenes yield sparse features.",
  },
  {
    title: "Large Jumps, Occlusion & Rolling Shutter",
    desc: "Abrupt whips exceed pyramid search bounds or force heavy cropping; CMOS scanline wobble cannot be corrected by a global frame-wide matrix.",
  },
];

export const Slide14Limitations: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const parallax = manifest.experiments.find((e) => e.id === "exp3_largeParallax1");
  const modelRows = parallax?.parallax_model_comparison || [];

  return (
    <SlideLayout
      sectionLabel="13 / Critical Analysis"
      title="Challenging Cases and Limitations of Global 2D Stabilization"
      subtitle="Empirical failure-mode investigation on StabFR Large Parallax #1 and fundamental geometric constraints."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Left: Real Parallax Evidence */}
        <div className="lg:col-span-7 flex flex-col gap-2.5 min-h-0">
          <div className="flex-1 min-h-0 academic-card rounded-lg p-3 flex flex-col">
            <div className="flex items-center justify-between mb-1.5 shrink-0">
              <span className="text-xs font-mono uppercase tracking-wider text-amber-300">
                Exp 3 — Large Parallax #1 (RANSAC Outlier Rejection)
              </span>
              <span className="text-[11px] font-mono text-slate-400">
                Min Inlier Ratio drops to 75.0%
              </span>
            </div>
            {parallax?.visualizations.ransac ? (
              <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
                <img
                  src={parallax.visualizations.ransac}
                  alt="Large parallax RANSAC outliers on near-range ceiling fixtures"
                  className="h-full max-h-[45vh] w-full object-contain rounded bg-slate-950 border border-slate-800"
                />
              </div>
            ) : null}
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed shrink-0">
              Near-range overhead lamps and foreground tables (red arrows) exhibit larger parallax
              displacement than the mid-ground cafeteria (green inliers). Stabilizing the background
              leaves visible foreground wobble.
            </p>
          </div>

          {modelRows.length > 0 && (
            <div className="academic-card rounded-lg p-3">
              <div className="text-[11px] font-mono uppercase tracking-wider text-sky-300 mb-1.5">
                4-DOF Similarity vs. 6-DOF Full Affine on Large Parallax #1
              </div>
              <table className="w-full text-xs font-mono border-collapse">
                <thead>
                  <tr className="border-b border-slate-700 text-slate-400 text-[10px]">
                    <th className="py-1 text-left">Global Model</th>
                    <th className="py-1 text-right">Mean Inliers</th>
                    <th className="py-1 text-right">Min Inliers</th>
                    <th className="py-1 text-right">Std</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800 text-slate-200">
                  {modelRows.map((r) => (
                    <tr key={r.Model}>
                      <td className="py-1.5 font-sans text-xs">{r.Model}</td>
                      <td className="py-1.5 text-right">{r.Mean_Inlier_Ratio_pct.toFixed(2)}%</td>
                      <td className="py-1.5 text-right text-amber-300">{r.Min_Inlier_Ratio_pct.toFixed(2)}%</td>
                      <td className="py-1.5 text-right">{r.Std_Inlier_Ratio_pct.toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Right: Structured Failure Modes + Real-Time Streaming Constraints */}
        <div className="lg:col-span-5 flex flex-col gap-2.5">
          {LIMITATIONS.map((lim) => (
            <div key={lim.title} className="academic-card rounded-lg p-3 flex items-start gap-2.5">
              <AlertOctagon className="w-4 h-4 text-rose-400 mt-0.5 shrink-0" />
              <div>
                <h3 className="text-xs font-semibold text-slate-100">{lim.title}</h3>
                <p className="text-[11px] text-slate-400 mt-0.5 leading-relaxed">{lim.desc}</p>
              </div>
            </div>
          ))}
          <div className="academic-card-accent rounded-lg p-3 text-[11px] text-slate-200 space-y-1 leading-relaxed">
            <div className="font-semibold text-sky-300 uppercase tracking-wider text-[10px]">
              Real-Time / Streaming Deployment Constraints
            </div>
            <p>
              While the front-end (<span className="font-mono text-slate-100">Shi-Tomasi + PyrLK + RANSAC</span>,
              ~210 FPS) is inherently frame-to-frame, two post-processing stages rely on future frames:
            </p>
            <ul className="space-y-0.5 text-slate-300">
              <li>
                • <span className="text-slate-100 font-medium">Symmetric Smoothing:</span>{" "}
                Needs <code className="text-sky-300">[t−r, t+r]</code> lookahead; live streams must use causal
                filters (e.g., Kalman) or an <code className="text-sky-300">r</code>-frame buffer (~233 ms at W=15).
              </li>
              <li>
                • <span className="text-slate-100 font-medium">Global Adaptive Crop:</span>{" "}
                Requires full-video worst-case bounds; streaming must fall back to fixed cropping + clamp/replicate.
              </li>
            </ul>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
