import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide13QuantitativeEval: React.FC<{
  manifest: PresentationManifest;
  isLight?: boolean;
}> = ({ manifest, isLight = false }) => {
  // Build real chart data from manifest CSV metrics (Original vs MA vs Gaussian at primary window)
  const chartData = manifest.experiments.map((exp) => {
    const targetW = exp.id === "exp4_synthetic" ? 30 : 15;
    const orig = exp.metrics.find((m) => m.Window === 0);
    const ma = exp.metrics.find((m) => m.Method.startsWith("Moving Average") && m.Window === targetW);
    const gauss = exp.metrics.find((m) => m.Method.startsWith("Gaussian") && m.Window === targetW);
    return {
      name: exp.category.replace("Controlled ", "").replace("Challenging ", ""),
      Original: Number(orig?.Traj_Smoothness_Trans_RMS_px ?? 0),
      "Moving Avg": Number(ma?.Traj_Smoothness_Trans_RMS_px ?? 0),
      Gaussian: Number(gauss?.Traj_Smoothness_Trans_RMS_px ?? 0),
    };
  });

  const ifmData = manifest.experiments.map((exp) => {
    const targetW = exp.id === "exp4_synthetic" ? 30 : 15;
    const orig = exp.metrics.find((m) => m.Window === 0);
    const ma = exp.metrics.find((m) => m.Method.startsWith("Moving Average") && m.Window === targetW);
    const gauss = exp.metrics.find((m) => m.Method.startsWith("Gaussian") && m.Window === targetW);
    return {
      name: exp.category.replace("Controlled ", "").replace("Challenging ", ""),
      Original: Number(orig?.InterFrame_Motion_Median_px ?? 0),
      "Moving Avg": Number(ma?.InterFrame_Motion_Median_px ?? 0),
      Gaussian: Number(gauss?.InterFrame_Motion_Median_px ?? 0),
    };
  });

  const syn = manifest.experiments.find((e) => e.id === "exp4_synthetic");
  const synOrig = syn?.metrics.find((m) => m.Window === 0);
  const synGauss = syn?.metrics.find((m) => m.Method === "Gaussian (W=30)");
  const accRows = syn?.motion_accuracy || [];

  return (
    <SlideLayout
      sectionLabel="08 / Quantitative Evaluation"
      title="Quantitative Evaluation Across All Four Experiments"
      subtitle="Actual measurements exported from outputs/metrics/ CSV logs (lower acceleration & motion = smoother trajectory)."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Left Charts */}
        <div className="lg:col-span-7 flex flex-col gap-3.5 min-h-0">
          <div className="flex-1 min-h-0 academic-card rounded-lg p-3.5 flex flex-col">
            <div className="flex items-center justify-between mb-2 shrink-0">
              <span className="text-sm font-semibold text-slate-100">
                Trajectory Acceleration RMS (px/frame² — Lower is Smoother)
              </span>
              <span className="text-xs font-mono text-sky-400">W=15 (Real) / W=30 (Synthetic)</span>
            </div>
            <div className="flex-1 min-h-[160px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 5, right: 12, left: -12, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke={isLight ? "#cbd5e1" : "#1e293b"} />
                  <XAxis dataKey="name" tick={{ fill: isLight ? "#334155" : "#94a3b8", fontSize: 11 }} />
                  <YAxis tick={{ fill: isLight ? "#334155" : "#94a3b8", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: isLight ? "#ffffff" : "#0f172a",
                      border: isLight ? "1px solid #cbd5e1" : "1px solid #334155",
                      color: isLight ? "#0f172a" : "#f1f5f9",
                      borderRadius: "6px",
                      fontSize: "12px",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: "11px" }} />
                  <Bar dataKey="Original" fill="#fb7185" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="Moving Avg" fill="#38bdf8" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="Gaussian" fill="#34d399" radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="flex-1 min-h-0 academic-card rounded-lg p-3.5 flex flex-col">
            <div className="flex items-center justify-between mb-2 shrink-0">
              <span className="text-sm font-semibold text-slate-100">
                Inter-Frame Background Displacement (Median px/frame)
              </span>
              <span className="text-xs font-mono text-slate-400">
                Driving retains ~3 px forward motion
              </span>
            </div>
            <div className="flex-1 min-h-[150px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={ifmData} margin={{ top: 5, right: 12, left: -12, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke={isLight ? "#cbd5e1" : "#1e293b"} />
                  <XAxis dataKey="name" tick={{ fill: isLight ? "#334155" : "#94a3b8", fontSize: 11 }} />
                  <YAxis tick={{ fill: isLight ? "#334155" : "#94a3b8", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: isLight ? "#ffffff" : "#0f172a",
                      border: isLight ? "1px solid #cbd5e1" : "1px solid #334155",
                      color: isLight ? "#0f172a" : "#f1f5f9",
                      borderRadius: "6px",
                      fontSize: "12px",
                    }}
                  />
                  <Bar dataKey="Original" fill="#fb7185" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="Moving Avg" fill="#38bdf8" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="Gaussian" fill="#34d399" radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Right Synthetic Ground-Truth & PSNR/SSIM Panel */}
        <div className="lg:col-span-5 flex flex-col justify-between gap-3.5">
          <div className="academic-card-accent rounded-lg p-4 flex-1 flex flex-col justify-center">
            <div className="text-xs font-mono uppercase tracking-wider text-sky-300 mb-2.5">
              Exp 4 — Synthetic Ground-Truth Accuracy
            </div>
            <div className="grid grid-cols-2 gap-3 mb-3.5">
              <div className="bg-slate-950/70 rounded p-3 border border-slate-800">
                <div className="text-xs font-mono text-slate-400">Aligned PSNR</div>
                <div className="text-lg lg:text-xl font-bold text-emerald-300 font-mono">
                  {synOrig?.PSNR_dB} → {synGauss?.PSNR_dB} dB
                </div>
                <div className="text-xs text-slate-300">+9.74 dB gain</div>
              </div>
              <div className="bg-slate-950/70 rounded p-3 border border-slate-800">
                <div className="text-xs font-mono text-slate-400">Aligned SSIM</div>
                <div className="text-lg lg:text-xl font-bold text-sky-300 font-mono">
                  {Number(synOrig?.SSIM).toFixed(3)} → {Number(synGauss?.SSIM).toFixed(3)}
                </div>
                <div className="text-xs text-slate-300">Residual RMSE: 6.27 → 0.87 px</div>
              </div>
            </div>

            <div className="text-xs font-mono text-slate-300 mb-1.5">
              Inter-Frame Motion Estimation Error vs. Known GT:
            </div>
            <table className="w-full text-sm font-mono border-collapse">
              <thead>
                <tr className="border-b border-slate-700 text-slate-400 text-xs">
                  <th className="py-1.5 text-left">Parameter</th>
                  <th className="py-1.5 text-right">MAE</th>
                  <th className="py-1.5 text-right">RMSE</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 text-slate-200">
                {accRows.map((r) => (
                  <tr key={r.Metric}>
                    <td className="py-2 font-sans text-sm">{r.Metric}</td>
                    <td className="py-2 text-right text-sky-300">{r.MAE.toFixed(4)}</td>
                    <td className="py-2 text-right text-emerald-300">{r.RMSE.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="academic-card rounded-lg p-4 text-sm text-slate-200 space-y-2 leading-relaxed">
            <div className="font-semibold text-amber-300">Methodological Note on PSNR &amp; SSIM</div>
            <p>
              PSNR and SSIM are reference-based spatial fidelity metrics—not standalone measures of
              temporal stability. On real-world StabFR sequences (Exp 1–3), reference videos have
              different crops/trajectories, so PSNR/SSIM are honestly reported as{" "}
              <span className="font-mono text-white">N/A</span>.
            </p>
            <p className="text-slate-300">
              Runtime: <span className="font-mono text-sky-300">280–375 FPS</span> on CPU (~2.7–3.5 ms/frame).
            </p>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
