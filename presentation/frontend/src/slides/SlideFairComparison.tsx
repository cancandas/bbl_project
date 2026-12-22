import React, { useState } from "react";
import { Cpu, Scale } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";
import { SyncVideoPlayer } from "../components/SyncVideoPlayer";
import { PresentationManifest } from "../types";

export const SlideFairComparison: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const [seqIdx, setSeqIdx] = useState(0);
  const allExps = manifest.experiments;
  const exp = allExps[seqIdx] || allExps[0];
  const isSynthetic = exp?.id === "exp4_synthetic";
  const fairRows = manifest.fair_comparison || [];
  const synExp = allExps.find((e) => e.id === "exp4_synthetic");
  const synOriginal = synExp?.metrics?.find((m) => m.Method.startsWith("Original"));
  const synOurs = synExp?.metrics?.find((m) => m.Method === synExp.primary_method);
  const accRows = synExp?.motion_accuracy || [];
  const fmt = (v: number | string | null | undefined, d = 2) =>
    typeof v === "number" ? v.toFixed(d) : v ?? "—";

  return (
    <SlideLayout
      sectionLabel="07 / Comparison with Ground Truth"
      title="Shaky Input → Our Output → Ground Truth"
      subtitle={
        isSynthetic
          ? "Synthetic test: a single real frame is shaken with a known motion (±11 px, ±1.6°), so the perfect answer is a completely static frame."
          : "StabFR dual-camera rig: GoPro (shaky) and DJI Osmo (gimbal) filmed the same scene at the same time. Different cameras, so only motion smoothness is compared (not color or sharpness)."
      }
    >
      <div className="flex-1 min-h-0 flex flex-col gap-3">
        {/* Sequence Selector */}
        <div className="flex flex-wrap items-center justify-between gap-2 shrink-0">
          <div className="flex flex-wrap gap-1.5">
            {allExps.map((item, idx) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setSeqIdx(idx)}
                className={`px-3 py-1 rounded text-xs font-medium transition-colors ${
                  seqIdx === idx
                    ? "bg-sky-500 text-slate-950 font-semibold"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                {item.title}
              </button>
            ))}
          </div>
          <span className="text-xs font-mono text-sky-400">
            {isSynthetic
              ? "Known synthetic shake — exact ground truth available"
              : "Same scene & timestamps — evaluated with identical metric pipeline"}
          </span>
        </div>

        {/* Synchronized Side-by-Side: Our Classical Output vs. DJI Osmo Hardware Gimbal */}
        <div className="shrink-0">
          <SyncVideoPlayer
            leftSrc={exp?.videos.original || null}
            midSrc={exp?.videos.gaussian || null}
            rightSrc={exp?.videos.reference || null}
            leftLabel={isSynthetic ? "1. Synthetic Shaky Input" : "1. Shaky Input (GoPro)"}
            midLabel={`2. Our Output (${exp?.primary_method || "Gaussian"})`}
            rightLabel={isSynthetic ? "3. Ground Truth (static frame, no shake)" : "3. Ground Truth (DJI Osmo gimbal)"}
            compact={true}
          />
        </div>

        {/* Bottom Split: Identical-Data Quantitative Table + Hardware & Literature Context */}
        {isSynthetic ? (
        <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">
          <div className="lg:col-span-7 academic-card rounded-lg p-3.5 overflow-x-auto flex flex-col justify-center">
            <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-sky-300 mb-2.5">
              <Scale className="w-4 h-4" />
              Exp 4 — Synthetic Ground-Truth Accuracy
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-slate-950/70 rounded p-3 border border-slate-800">
                <div className="text-xs font-mono text-slate-400">Aligned PSNR</div>
                <div className="text-lg lg:text-xl font-bold text-emerald-300 font-mono">
                  {fmt(synOriginal?.PSNR_dB)} → {fmt(synOurs?.PSNR_dB)} dB
                </div>
                <div className="text-xs text-slate-300">
                  +{(Number(synOurs?.PSNR_dB) - Number(synOriginal?.PSNR_dB)).toFixed(2)} dB gain
                </div>
              </div>
              <div className="bg-slate-950/70 rounded p-3 border border-slate-800">
                <div className="text-xs font-mono text-slate-400">Aligned SSIM</div>
                <div className="text-lg lg:text-xl font-bold text-sky-300 font-mono">
                  {fmt(synOriginal?.SSIM, 3)} → {fmt(synOurs?.SSIM, 3)}
                </div>
                <div className="text-xs text-slate-300">
                  Residual RMSE: {fmt(synOriginal?.Residual_XY_RMSE_px)} → {fmt(synOurs?.Residual_XY_RMSE_px)} px
                </div>
              </div>
            </div>
            <div className="text-[11px] text-slate-400 mt-2">
              Ground truth = the static frame (PSNR identical, SSIM 1.000). Area cropped by our output: {fmt(synOurs?.Cropping_Area_Lost_pct)}%.
            </div>
          </div>

          <div className="lg:col-span-5 academic-card-accent rounded-lg p-3.5 flex flex-col justify-center gap-2 text-xs lg:text-sm text-slate-200 leading-relaxed">
            <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-sky-300">
              <Cpu className="w-4 h-4" />
              What This Test Shows
            </div>
            <div>
              • <span className="font-semibold text-white">Motion estimation accuracy (Stage 1):</span>{" "}
              {accRows.map((r) => `${r.Metric.replace("Inter-frame ", "")}: ${r.MAE.toFixed(3)}`).join("  |  ")}{" "}
              <span className="text-slate-400">(mean absolute error)</span>
            </div>
            <div>
              • <span className="font-semibold text-white">Limit:</span>{" "}
              one flat image with pure 2D shake, exactly what our model assumes. It verifies the pipeline, not parallax handling.

            </div>
          </div>
        </div>
        ) : (
        <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">
          <div className="lg:col-span-7 academic-card rounded-lg p-3.5 overflow-x-auto flex flex-col justify-center">
            <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-sky-300 mb-2">
              <Scale className="w-4 h-4" />
              Shake: Trans. Acceleration RMS (px/f², lower = smoother)
            </div>
            <table className="w-full text-xs lg:text-sm font-mono border-collapse">
              <thead>
                <tr className="border-b border-slate-700 text-slate-400 text-xs">
                  <th className="py-1 px-2 text-left">Sequence</th>
                  <th className="py-1 px-2 text-right">Shaky</th>
                  <th className="py-1 px-2 text-right text-sky-300">Ours</th>
                  <th className="py-1 px-2 text-right text-emerald-300">DJI Ref</th>
                  <th className="py-1 px-2 text-right">FPS</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 text-slate-200">
                {fairRows.map((r) => (
                  <tr key={r.Experiment}>
                    <td className="py-1 px-2 font-sans font-medium whitespace-nowrap">{r.Sequence}</td>
                    <td className="py-1 px-2 text-right text-rose-300">{r.Orig_Smooth_Trans_RMS.toFixed(2)}</td>
                    <td className="py-1 px-2 text-right font-semibold text-sky-300">
                      {r.Ours_Smooth_Trans_RMS.toFixed(2)}
                    </td>
                    <td className="py-1 px-2 text-right font-semibold text-emerald-300">
                      {r.DJI_Osmo_Ref_Smooth_Trans_RMS.toFixed(2)}
                    </td>
                    <td className="py-1 px-2 text-right text-slate-300">{r.Ours_FPS}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="lg:col-span-5 academic-card-accent rounded-lg p-3.5 flex flex-col justify-center gap-2 text-xs lg:text-sm text-slate-200 leading-relaxed">
            <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-sky-300">
              <Cpu className="w-4 h-4" />
              Hardware Solutions &amp; Classical Literature
            </div>
            <div>
              • <span className="font-semibold text-white">Hardware:</span>{" "}
              a 3-axis gimbal (DJI Osmo) cancels shake mechanically, with no crop and no motion blur. GoPro HyperSmooth fuses gyro (IMU) data with electronic stabilization.
            </div>
            <div>
              • <span className="font-semibold text-white">Software:</span>{" "}
              L1-Optimal Paths (2011) and Bundled Paths (2013) handle parallax better at a higher compute cost. Our 4-DOF pipeline runs at <span className="font-mono text-sky-300">~280 FPS</span> on CPU.
            </div>
          </div>
        </div>
        )}
      </div>
    </SlideLayout>
  );
};
