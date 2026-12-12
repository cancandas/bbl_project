import React, { useState } from "react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide12SmoothingComparison: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const [expIdx, setExpIdx] = useState(0);
  const exp = manifest.experiments[expIdx] || manifest.experiments[0];

  // Identify best smoothness row (excluding Original)
  const validRows = (exp?.metrics || []).filter((r) => r.Window > 0);
  const bestSmooth = validRows.length
    ? Math.min(...validRows.map((r) => Number(r.Traj_Smoothness_Trans_RMS_px)))
    : -1;

  return (
    <SlideLayout
      sectionLabel="11 / Ablation Study"
      title="Comparison of Trajectory Smoothing Methods"
      subtitle="Controlled comparison of No Smoothing, Moving Average, and Gaussian filters across window sizes W ∈ {5, 15, 30}."
    >
      <div className="flex-1 min-h-0 flex flex-col gap-3">
        <div className="flex flex-wrap items-center justify-between gap-2 shrink-0">
          <div className="flex flex-wrap gap-1.5">
            {manifest.experiments.map((item, idx) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setExpIdx(idx)}
                className={`px-3 py-1 rounded text-xs font-medium transition-colors ${
                  expIdx === idx
                    ? "bg-sky-500 text-slate-950 font-semibold"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                {item.title}
              </button>
            ))}
          </div>
          <span className="text-xs font-mono text-slate-400">
            Identical features, PyrLK flow &amp; RANSAC motion reused across all rows
          </span>
        </div>

        <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">
          {/* Metrics Comparison Table */}
          <div className="lg:col-span-7 academic-card rounded-lg p-4 overflow-x-auto flex flex-col justify-between">
            <table className="w-full text-sm text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-700/80 text-slate-300 font-mono text-xs">
                  <th className="py-2.5 px-2">Method</th>
                  <th className="py-2.5 px-2 text-right">IFM (px)</th>
                  <th className="py-2.5 px-2 text-right">Trans RMS</th>
                  <th className="py-2.5 px-2 text-right">Rot RMS</th>
                  <th className="py-2.5 px-2 text-right">Crop Lost</th>
                  <th className="py-2.5 px-2 text-right">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 font-mono text-xs lg:text-sm">
                {(exp?.metrics || []).map((row) => {
                  const isBest =
                    row.Window > 0 && Number(row.Traj_Smoothness_Trans_RMS_px) === bestSmooth;
                  return (
                    <tr
                      key={row.Method}
                      className={
                        isBest
                          ? "bg-emerald-500/10 text-emerald-200"
                          : row.Window === 0
                          ? "bg-rose-500/5 text-slate-300"
                          : "text-slate-200 hover:bg-slate-800/40"
                      }
                    >
                      <td className="py-2.5 px-2 font-sans font-medium">
                        {row.Method}
                        {isBest && (
                          <span className="ml-1.5 text-[11px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300">
                            Smoothest
                          </span>
                        )}
                      </td>
                      <td className="py-2.5 px-2 text-right">{Number(row.InterFrame_Motion_Median_px).toFixed(2)}</td>
                      <td className="py-2.5 px-2 text-right font-semibold">
                        {Number(row.Traj_Smoothness_Trans_RMS_px).toFixed(3)}
                      </td>
                      <td className="py-2.5 px-2 text-right">{Number(row.Traj_Smoothness_Rot_RMS_deg).toFixed(4)}</td>
                      <td className="py-2.5 px-2 text-right">{Number(row.Cropping_Area_Lost_pct).toFixed(1)}%</td>
                      <td className="py-2.5 px-2 text-right">
                        {row.Window === 0 ? "—" : `${Number(row.Total_Time_sec).toFixed(2)}s`}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>

            <div className="mt-3 p-3.5 rounded bg-slate-950/60 border border-slate-800 text-sm text-slate-200 space-y-1.5 leading-relaxed">
              <div>
                <span className="text-sky-300 font-semibold">Gaussian vs. Moving Average:</span>{" "}
                At W=15 and W=30, Gaussian achieves lower acceleration RMS AND less cropping loss than Moving Average by avoiding box-filter side-lobe ringing.
              </div>
              <div>
                <span className="text-amber-300 font-semibold">Window Size Trade-off:</span>{" "}
                W=5 preserves sharp pans (minimal crop) but leaves shake; W=15 balances stability &amp; FOV for real-world scenes; W=30 excels on static hover / synthetic shake.
              </div>
            </div>
          </div>

          {/* Real Trajectory Smoothing Comparison Plot */}
          <div className="lg:col-span-5 academic-card rounded-lg p-2.5 flex flex-col justify-between min-h-0">
            <div className="text-[11px] font-mono uppercase tracking-wider text-slate-400 mb-1.5 shrink-0">
              Trajectory Overlay ({exp?.category})
            </div>
            {exp?.visualizations.smoothing_compare ? (
              <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
                <img
                  src={exp.visualizations.smoothing_compare}
                  alt="Trajectory smoothing comparison plot"
                  className="h-full max-h-[58vh] w-full object-contain rounded bg-white p-1"
                />
              </div>
            ) : (
              <div className="flex-1 flex items-center justify-center text-slate-500 text-xs">
                Plot unavailable
              </div>
            )}
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
