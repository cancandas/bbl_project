import React, { useState } from "react";
import { Cpu, Scale } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";
import { SyncVideoPlayer } from "../components/SyncVideoPlayer";
import { PresentationManifest } from "../types";

export const SlideFairComparison: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const [seqIdx, setSeqIdx] = useState(0);
  const realExps = manifest.experiments.slice(0, 3);
  const exp = realExps[seqIdx] || realExps[0];
  const fairRows = manifest.fair_comparison || [];

  return (
    <SlideLayout
      sectionLabel="09 / Fair Comparison — Hardware & Literature"
      title="Fair Comparison: Our Classical CV vs. Hardware Gimbal (DJI Osmo) & Literature"
      subtitle="Identical StabFR dual-camera rig sequences (GoPro shaky input vs. synchronized DJI Osmo 3-axis gimbal ground truth)."
    >
      <div className="flex-1 min-h-0 flex flex-col gap-3">
        {/* Sequence Selector */}
        <div className="flex flex-wrap items-center justify-between gap-2 shrink-0">
          <div className="flex flex-wrap gap-1.5">
            {realExps.map((item, idx) => (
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
            Same scene &amp; timestamps — evaluated with identical metric pipeline
          </span>
        </div>

        {/* Synchronized Side-by-Side: Our Classical Output vs. DJI Osmo Hardware Gimbal */}
        <div className="shrink-0">
          <SyncVideoPlayer
            leftSrc={exp?.videos.gaussian || null}
            rightSrc={exp?.videos.reference || null}
            leftLabel={`Our Classical CV Output (Gaussian W=15)`}
            rightLabel={`Hardware Gimbal Ref (DJI Osmo — StabFR GT)`}
            compact={true}
          />
        </div>

        {/* Bottom Split: Identical-Data Quantitative Table + Hardware & Literature Context */}
        <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">
          <div className="lg:col-span-7 academic-card rounded-lg p-3.5 overflow-x-auto flex flex-col justify-center">
            <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-sky-300 mb-2">
              <Scale className="w-4 h-4" />
              Identical Test Data Comparison — Trans. Acceleration RMS (px/f², Lower = Smoother)
            </div>
            <table className="w-full text-xs lg:text-sm font-mono border-collapse">
              <thead>
                <tr className="border-b border-slate-700 text-slate-400 text-xs">
                  <th className="py-1.5 px-2 text-left">StabFR Sequence</th>
                  <th className="py-1.5 px-2 text-right">Shaky (GoPro)</th>
                  <th className="py-1.5 px-2 text-right text-sky-300">Ours (CPU)</th>
                  <th className="py-1.5 px-2 text-right text-emerald-300">DJI Osmo Ref</th>
                  <th className="py-1.5 px-2 text-right">Ours Speed</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 text-slate-200">
                {fairRows.map((r) => (
                  <tr key={r.Experiment}>
                    <td className="py-1.5 px-2 font-sans font-medium">{r.Sequence}</td>
                    <td className="py-1.5 px-2 text-right text-rose-300">{r.Orig_Smooth_Trans_RMS.toFixed(2)}</td>
                    <td className="py-1.5 px-2 text-right font-semibold text-sky-300">
                      {r.Ours_Smooth_Trans_RMS.toFixed(2)}
                    </td>
                    <td className="py-1.5 px-2 text-right font-semibold text-emerald-300">
                      {r.DJI_Osmo_Ref_Smooth_Trans_RMS.toFixed(2)}
                    </td>
                    <td className="py-1.5 px-2 text-right text-slate-300">{r.Ours_FPS} FPS</td>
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
              • <span className="font-semibold text-white">Hardware (DJI Osmo / Osmo Pocket 3 &amp; GoPro HyperSmooth):</span>{" "}
              3-axis brushless gimbals (Osmo) cancel shake mechanically with zero FOV crop &amp; no motion blur; GoPro HyperSmooth fuses IMU gyro data with wide-angle EIS.
            </div>
            <div>
              • <span className="font-semibold text-white">Software Literature:</span>{" "}
              L1-Optimal Paths (Grundmann 2011) &amp; Bundled Mesh Paths (Liu 2013) handle parallax better at higher compute cost, whereas our 4-DOF pipeline runs at <span className="font-mono text-sky-300">~290 FPS</span> on any post-captured video with zero extra hardware.
            </div>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
