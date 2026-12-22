import React from "react";
import { Cpu, Layers, Wrench } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";

const EXPERIENCES = [
  {
    title: "1. Rotation–Translation Coupling in OpenCV",
    problem:
      "cv2.estimateAffinePartial2D() defines rotation about top-left (0, 0), coupling small rotations with large apparent shifts.",
    solution:
      "Decoupled (dx_c, dy_c, Δθ) around the frame center (W/2, H/2) in src/motion_estimator.py so smoothing rotation never causes drift.",
  },
  {
    title: "2. Boundary Lag & Overshoot in Trajectory Filtering",
    problem:
      "Standard zero-padding or mirror-padding distorts linear camera pans near the start and end of a clip.",
    solution:
      "Implemented bias-free symmetric radius truncation kₜ = min(r, t, N−1−t) in src/smoothing.py.",
  },
  {
    title: "3. Synthetic Anchor-Frame PSNR = ∞ Edge Case",
    problem:
      "Frame 0 has zero ground-truth shake (MSE = 0 → PSNR = ∞), causing mean PSNR to become infinite.",
    solution:
      "Excluded anchor frame 0 and evaluated PSNR/SSIM strictly on the valid overlapping interior region (12% margin) in src/evaluator.py.",
  },
  {
    title: "4. HTML5 Browser Video Codec Compatibility",
    problem:
      "OpenCV's default mp4v codec is not natively playable in Chrome/Edge HTML5 <video> elements.",
    solution:
      "Integrated bundled imageio-ffmpeg H.264 (yuv420p, +faststart) transcoding for both pre-computed and live-uploaded videos.",
  },
  {
    title: "5. Extreme Shake Cropping Protection",
    problem:
      "Unconstrained adaptive cropping can discard >40% of image area due to a single abrupt camera jolt.",
    solution:
      "Capped adaptive cropping at 12% per side with BORDER_REPLICATE fallback to preserve usable field of view.",
  },
];

export const Slide15ResourcesExperience: React.FC = () => {
  return (
    <SlideLayout
      sectionLabel="10 / Engineering & Implementation Details"
      title="Computational Resources and Coding Experience"
      subtitle="Hardware/software environment used for development and key engineering challenges solved by the team."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Left: Computational Resources & Software Stack */}
        <div className="lg:col-span-5 flex flex-col justify-between gap-3.5">
          <div className="academic-card rounded-lg p-4 space-y-2.5 flex-1 flex flex-col justify-center">
            <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-sky-300">
              <Cpu className="w-4 h-4" />
              Computational Hardware (CPU-Only)
            </div>
            <div className="space-y-1.5 text-sm text-slate-200">
              <div className="flex justify-between border-b border-slate-800/70 pb-1">
                <span className="text-slate-400">Processor</span>
                <span className="font-mono font-medium">Intel Core i7-12700 (12C / 20T)</span>
              </div>
              <div className="flex justify-between border-b border-slate-800/70 pb-1">
                <span className="text-slate-400">Memory (RAM)</span>
                <span className="font-mono font-medium">32 GB (31.7 GB usable)</span>
              </div>
              <div className="flex justify-between border-b border-slate-800/70 pb-1">
                <span className="text-slate-400">Operating System</span>
                <span className="font-mono font-medium">Windows 11 Pro (64-bit)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">GPU / Accelerator</span>
                <span className="font-mono text-emerald-300 font-semibold">None required (100% CPU)</span>
              </div>
            </div>
          </div>

          <div className="academic-card rounded-lg p-4 space-y-2.5 flex-1 flex flex-col justify-center">
            <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-sky-300">
              <Layers className="w-4 h-4" />
              Software &amp; Architecture Stack
            </div>
            <ul className="space-y-1.5 text-sm text-slate-200 leading-relaxed">
              <li>
                • <span className="font-semibold text-white">Core CV Pipeline:</span>{" "}
                <span className="font-mono">Python 3.10.11, OpenCV 5.1.0, NumPy 2.2.6</span>
              </li>
              <li>
                • <span className="font-semibold text-white">Evaluation &amp; Plotting:</span>{" "}
                <span className="font-mono">scikit-image 0.25, pandas 2.3, Matplotlib 3.10</span>
              </li>
              <li>
                • <span className="font-semibold text-white">Interactive Demo:</span>{" "}
                <span className="font-mono">FastAPI + Uvicorn + React/TypeScript + FFmpeg</span>
              </li>
              <li>
                • <span className="font-semibold text-white">Modularity:</span> 6 core stabilization
                modules under <code className="text-sky-300">src/</code> + 4 reproducible scripts under{" "}
                <code className="text-sky-300">experiments/</code>.
              </li>
            </ul>
          </div>

          <div className="academic-card-accent rounded-lg p-4 text-sm text-slate-200 leading-relaxed">
            <span className="text-sky-300 font-semibold">Measured Efficiency:</span> Streamlined
            pipeline executes at{" "}
            <span className="font-mono font-semibold text-emerald-300">~280–290 FPS</span>{" "}
            (3.5 ms/frame) on StabFR real-world footage and up to{" "}
            <span className="font-mono font-semibold text-emerald-300">375 FPS</span> (2.7 ms/frame)
            on 760×400 synthetic video; smoothing takes &lt;0.1% of runtime.
          </div>
        </div>

        {/* Right: Real Coding & Engineering Challenges Experienced */}
        <div className="lg:col-span-7 academic-card rounded-lg p-4 flex flex-col justify-between gap-2.5">
          <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-amber-300 shrink-0">
            <Wrench className="w-4 h-4" />
            Real Engineering &amp; Coding Challenges Solved
          </div>
          <div className="flex-1 flex flex-col justify-between gap-2.5">
            {EXPERIENCES.map((item) => (
              <div
                key={item.title}
                className="p-3 rounded-md bg-slate-950/60 border border-slate-800 flex-1 flex flex-col justify-center"
              >
                <div className="text-sm font-semibold text-slate-100">{item.title}</div>
                <div className="text-xs lg:text-sm text-slate-300 mt-1 leading-relaxed">
                  <span className="text-rose-300 font-medium">Issue:</span> {item.problem}{" "}
                  <span className="text-emerald-300 font-medium">Fix:</span> {item.solution}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
