import React from "react";
import { AlertTriangle, Camera, Compass, Eye } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide02Problem: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const walking = manifest.experiments[0];

  return (
    <SlideLayout
      sectionLabel="01 / Motivation"
      title="Problem Definition and Motivation"
      subtitle="Why handheld and mobile video recordings require computational motion compensation."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Left Column: Problem Context */}
        <div className="lg:col-span-5 flex flex-col justify-between gap-3">
          <div className="academic-card-accent rounded-lg p-4">
            <div className="text-xs font-mono uppercase tracking-widest text-sky-300 mb-1.5">
              Core Problem Statement
            </div>
            <p className="text-base lg:text-lg font-medium text-slate-100 leading-relaxed italic">
              &ldquo;How can classical computer vision techniques estimate and compensate for unwanted
              camera motion to produce visually stable videos?&rdquo;
            </p>
          </div>

          <div className="flex-1 flex flex-col justify-between gap-2.5">
            {[
              {
                icon: Camera,
                title: "Unwanted Handheld & Vehicle Shake",
                desc: "Footsteps, hand tremors, and road vibrations inject high-frequency translational (dx, dy) and rotational (dθ) jitter.",
              },
              {
                icon: Eye,
                title: "Perceptual Discomfort & Degradation",
                desc: "Unstable framing induces viewer fatigue, degrades visual clarity, and hurts downstream vision tasks.",
              },
              {
                icon: Compass,
                title: "Separating Intent from Jitter",
                desc: "Stabilization must suppress rapid unwanted shake while faithfully preserving intentional slow camera pans.",
              },
              {
                icon: AlertTriangle,
                title: "Strict Classical Constraint",
                desc: "No deep learning or learned optical flow — purely interpretable, mathematically transparent geometry and signal processing.",
              },
            ].map((item) => (
              <div key={item.title} className="academic-card rounded-lg p-3.5 flex items-start gap-3 flex-1">
                <item.icon className="w-5 h-5 text-sky-400 mt-0.5 shrink-0" />
                <div>
                  <div className="text-sm lg:text-[15px] font-semibold text-slate-100">{item.title}</div>
                  <div className="text-sm text-slate-300 mt-1 leading-relaxed">{item.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Right Column: Real Project Visual Evidence */}
        <div className="lg:col-span-7 academic-card rounded-lg p-3 flex flex-col justify-between min-h-0">
          <div className="flex items-center justify-between mb-2 shrink-0">
            <span className="text-xs font-mono uppercase tracking-wider text-sky-300">
              Real Project Example — StabFR Walking #1
            </span>
            <span className="text-[11px] font-mono text-emerald-300">
              Acceleration RMS: 5.93 → 0.50 px/f² (−91.7%)
            </span>
          </div>
          {walking?.visualizations.four_panel ? (
            <div className="flex-1 min-h-0 flex items-center justify-center overflow-hidden">
              <img
                src={walking.visualizations.four_panel}
                alt="Four-panel overview of shaky input, optical flow, trajectory smoothing, and stabilized output"
                className="h-full max-h-[62vh] w-full object-contain rounded bg-slate-950/60 border border-slate-800"
              />
            </div>
          ) : (
            <div className="flex-1 flex items-center justify-center text-slate-500 text-sm">
              Visualization unavailable
            </div>
          )}
          <p className="text-sm text-slate-300 mt-2 leading-relaxed shrink-0">
            Top-left vs. bottom-right illustrates a real shaky frame before and after compensating a
            −20 px vertical footstep jolt, while preserving the park walkway composition.
          </p>
        </div>
      </div>
    </SlideLayout>
  );
};
