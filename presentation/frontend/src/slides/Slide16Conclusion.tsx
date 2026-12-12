import React from "react";
import { CheckCircle2, Sparkles } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";

export const Slide16Conclusion: React.FC = () => {
  return (
    <SlideLayout
      sectionLabel="14 / Synthesis"
      title="Conclusion and Future Improvements"
      subtitle="Answering the research question with quantitative evidence and classical extensions."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
        <div className="lg:col-span-7 flex flex-col justify-between gap-4">
          <div className="academic-card-accent rounded-lg p-5 flex-1 flex flex-col justify-center">
            <div className="text-xs font-mono uppercase tracking-widest text-sky-300 mb-2">
              Answer to the Research Question
            </div>
            <p className="text-base lg:text-lg text-slate-100 leading-relaxed">
              <span className="font-semibold text-emerald-300">Yes.</span> Purely classical computer
              vision (Shi-Tomasi + Pyramidal Lucas-Kanade + RANSAC 4-DOF similarity + Gaussian
              smoothing) accurately recovers camera motion to{" "}
              <span className="font-mono text-sky-300">0.03–0.04 px RMSE</span>, removes{" "}
              <span className="font-mono text-emerald-300">81%–97%</span> of unwanted translational
              acceleration, boosts synthetic PSNR by <span className="font-mono text-emerald-300">+9.74 dB</span>,
              and executes at <span className="font-mono text-sky-300">&gt;200 FPS</span> on CPU.
            </p>
          </div>

          <div className="academic-card rounded-lg p-5 space-y-3 flex-1 flex flex-col justify-center">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-100 flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-400" />
              Key Experimental Conclusions
            </h3>
            <ul className="space-y-2.5 text-sm lg:text-[15px] text-slate-200 leading-relaxed">
              <li>
                • <span className="text-white font-semibold">Best Smoothing Method:</span>{" "}
                Gaussian smoothing outperformed Moving Average across all 4 experiments—delivering
                lower acceleration RMS and smaller cropping loss at W=15 (real scenes) and W=30 (synthetic).
              </li>
              <li>
                • <span className="text-white font-semibold">Intentional Motion Preserved:</span>{" "}
                On Driving #1, road vibration fell 96.7% while preserving &gt;800 px of forward turning motion.
              </li>
              <li>
                • <span className="text-white font-semibold">Primary Limitation:</span>{" "}
                Single global 2D models cannot eliminate local wobble in strong 3D parallax scenes (Exp 3).
              </li>
            </ul>
          </div>
        </div>

        <div className="lg:col-span-5 academic-card rounded-lg p-5 flex flex-col justify-between">
          <div className="flex-1 flex flex-col justify-between">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-sky-300 flex items-center gap-2 mb-3">
              <Sparkles className="w-5 h-5" />
              Classical Future Improvements
            </h3>
            <div className="flex-1 flex flex-col justify-between gap-2.5 text-sm">
              {[
                {
                  t: "Spatially Varying Mesh Warps (Bundled Paths)",
                  d: "Divide frames into a 4×4 or 8×8 grid of local homographies to handle strong 3D depth parallax.",
                },
                {
                  t: "L1-Optimal Camera Path Planning",
                  d: "Use linear programming to synthesize tripod-like static segments and constant-velocity pans within strict crop bounds.",
                },
                {
                  t: "Causal Kalman Filtering",
                  d: "Enable zero-latency online stabilization for live camera streams without future-frame lookahead.",
                },
                {
                  t: "Rolling-Shutter & Deblur Compensation",
                  d: "Model row-dependent CMOS scanline motion and selective frame sharpening for heavily shaken shots.",
                },
              ].map((item) => (
                <div key={item.t} className="p-3.5 rounded bg-slate-950/60 border border-slate-800 flex-1 flex flex-col justify-center">
                  <div className="font-semibold text-slate-100">{item.t}</div>
                  <div className="text-slate-300 mt-1 leading-relaxed">{item.d}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
