import React from "react";
import { BarChart3 } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";
import { NusCategoryRow, NusComparisonRow, PresentationManifest } from "../types";

type MetricKey = "cropping_ratio" | "distortion" | "stability";
const METRICS: Array<{ key: MetricKey; short: string }> = [
  { key: "cropping_ratio", short: "Cropping" },
  { key: "distortion", short: "Distortion" },
  { key: "stability", short: "Stability" },
];

const r2 = (v: number) => Math.round(v * 100) / 100;
const CATEGORY_ORDER = ["Regular", "QuickRotation", "Zooming", "Parallax", "Crowd", "Running"];

export const SlideNusBenchmark: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const rows: NusComparisonRow[] = manifest.nus?.comparison || [];
  const cats: NusCategoryRow[] = manifest.nus?.by_category || [];

  const ours = rows.find((r) => r.method.startsWith("Ours"));
  const input = rows.find((r) => r.method.startsWith("Unstabilized"));
  const methods = rows.filter((r) => r !== input).sort((a, b) => b.stability - a.stability);
  const best = (k: MetricKey) => Math.max(...methods.map((m) => r2(m[k])));
  // Rank among the 8 methods on values rounded to 2 decimals (ties share a rank).
  const rank = (k: MetricKey) =>
    ours ? 1 + methods.filter((m) => r2(m[k]) > r2(ours[k])).length : 0;

  const oursCats = CATEGORY_ORDER.map((c) => ({
    cat: c,
    o: cats.find((x) => x.category === c && x.method.startsWith("ours")),
    i: cats.find((x) => x.category === c && x.method === "input"),
  })).filter((x) => x.o && x.i);

  const shortName = (m: string) => {
    if (m.startsWith("Ours")) return "Ours (classical 2D)";
    if (m.startsWith("Bundled")) return "Bundled Paths (Liu 2013)";
    if (m.startsWith("Adobe")) return "Adobe Warp Stabilizer";
    return m.replace(/\s*\(ref\. \[18\] in FuSta\)/, "");
  };

  return (
    <SlideLayout
      sectionLabel="08 / Large-Scale Evaluation — NUS Benchmark"
      title="NUS Benchmark: 144 Real Videos vs. Published Methods"
      subtitle="Reference-free metrics (DIFRINT protocol), higher is better. Other methods' values are quoted from FuSta (ICCV 2021, Table 2)."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Left: comparison table */}
        <div className="lg:col-span-7 academic-card rounded-lg p-3.5 flex flex-col justify-center gap-2 min-h-0">
          <div className="flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-sky-300">
            <BarChart3 className="w-4 h-4" />
            NUS average over all videos
          </div>
          <table className="w-full text-xs lg:text-sm font-mono border-collapse">
            <thead>
              <tr className="border-b border-slate-700 text-slate-400 text-xs">
                <th className="py-1.5 px-2 text-left">Method</th>
                {METRICS.map((m) => (
                  <th key={m.key} className="py-1.5 px-2 text-right">
                    {m.short}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70 text-slate-200">
              {methods.map((m) => {
                const isOurs = m === ours;
                return (
                  <tr key={m.method} className={isOurs ? "bg-sky-500/15" : ""}>
                    <td className={`py-1 px-2 font-sans ${isOurs ? "font-bold text-sky-300" : ""}`}>
                      {shortName(m.method)}
                      <span className="block text-[10px] font-mono font-normal text-slate-400">{m.type}</span>
                    </td>
                    {METRICS.map((k) => (
                      <td
                        key={k.key}
                        className={`py-1 px-2 text-right ${
                          r2(m[k.key]) === best(k.key) ? "text-emerald-300 font-semibold" : ""
                        } ${isOurs ? "font-bold" : ""}`}
                      >
                        {m[k.key].toFixed(2)}
                      </td>
                    ))}
                  </tr>
                );
              })}
              {input && (
                <tr className="text-slate-400">
                  <td className="py-1 px-2 font-sans italic">Unstabilized input (reference)</td>
                  {METRICS.map((k) => (
                    <td key={k.key} className="py-1 px-2 text-right">
                      {input[k.key].toFixed(2)}
                    </td>
                  ))}
                </tr>
              )}
            </tbody>
          </table>
          <div className="text-[11px] text-slate-400 leading-snug">
            Cropping: frame kept. Distortion: 1 = no stretching. Stability: motion smoothness. Green = best.
          </div>
          <div className="text-[10px] text-slate-400 leading-snug border-t border-slate-700/60 pt-1.5 space-y-0.5">
            <div>
              <span className="font-semibold">Sources:</span> Others' numbers: FuSta (Liu et al., ICCV 2021), Table 2, arxiv.org/abs/2102.06205
            </div>
            <div>
              Data: NUS (Liu et al., SIGGRAPH 2013), authors' official release: liushuaicheng.org/SIGGRAPH2013/database.html — all 144 videos. Metric check: re-measuring Bundled's released outputs gives C 0.84, S 0.89 (published: 0.84, 0.89)
            </div>
          </div>
        </div>

        {/* Right: rank chips + category table + honest notes */}
        <div className="lg:col-span-5 flex flex-col gap-3 min-h-0">
          <div className="grid grid-cols-3 gap-2">
            {METRICS.map((k) => (
              <div key={k.key} className="academic-card-accent rounded-lg p-2.5 text-center">
                <div className="text-[11px] font-mono text-slate-400">{k.short}</div>
                <div className="text-xl font-bold font-mono text-sky-300">
                  {rank(k.key)}
                  <span className="text-sm text-slate-400"> / {methods.length}</span>
                </div>
                <div className="text-[11px] text-slate-300">our rank</div>
              </div>
            ))}
          </div>

          <div className="academic-card rounded-lg p-3 flex-1 min-h-0 flex flex-col justify-center">
            <div className="text-xs font-mono uppercase tracking-wider text-sky-300 mb-1.5">
              Ours by category — Stability
            </div>
            <table className="w-full text-xs lg:text-sm font-mono border-collapse">
              <thead>
                <tr className="border-b border-slate-700 text-slate-400 text-xs">
                  <th className="py-1 px-1.5 text-left">Category</th>
                  <th className="py-1 px-1.5 text-right">Videos</th>
                  <th className="py-1 px-1.5 text-right">Input</th>
                  <th className="py-1 px-1.5 text-right text-sky-300">Ours</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 text-slate-200">
                {oursCats.map(({ cat, o, i }) => (
                  <tr key={cat}>
                    <td className="py-1 px-1.5 font-sans">{cat}</td>
                    <td className="py-1 px-1.5 text-right text-slate-400">{o!.videos}</td>
                    <td className="py-1 px-1.5 text-right text-slate-400">{i!.stability.toFixed(2)}</td>
                    <td className="py-1 px-1.5 text-right font-semibold text-sky-300">{o!.stability.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="academic-card rounded-lg p-3 text-[11px] lg:text-xs text-slate-200 leading-relaxed space-y-1">
            <div>
              • <span className="font-semibold text-white">Distortion ≈ 1.00 is by design:</span> we only shift and rotate (no bending), so this metric cannot penalize us.
            </div>
            <div>
              • <span className="font-semibold text-white">Cropping:</span> we crop and rescale; DIFRINT and FuSta are full-frame (1.00).
            </div>
            <div>
              • <span className="font-semibold text-white">Stability gain is modest</span> (input {input?.stability.toFixed(2)} → ours {ours?.stability.toFixed(2)}): classical 2D smoothing, no deep learning.
            </div>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
