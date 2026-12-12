import React from "react";
import { Database, ExternalLink } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide10Datasets: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  return (
    <SlideLayout
      sectionLabel="09 / Experimental Setup"
      title="Datasets and Experimental Configuration"
      subtitle="Only datasets and sequences actually executed and measured in the completed project are listed below."
    >
      <div className="flex-1 min-h-0 flex flex-col justify-between gap-4">
        {/* 4 Actual Experimental Sequences with Real Thumbnails */}
        <div className="flex-1 min-h-0 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 items-stretch">
          {manifest.experiments.map((exp) => (
            <div key={exp.id} className="academic-card rounded-lg overflow-hidden flex flex-col">
              <div className="h-40 bg-slate-950 relative overflow-hidden border-b border-slate-800 shrink-0">
                {exp.thumbnail ? (
                  <img
                    src={exp.thumbnail}
                    alt={exp.title}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="h-full flex items-center justify-center text-sm text-slate-500">
                    No preview
                  </div>
                )}
                <div className="absolute bottom-2 left-2 px-2.5 py-0.5 rounded bg-slate-950/85 border border-sky-500/30 text-xs font-mono text-sky-300">
                  {exp.category}
                </div>
              </div>
              <div className="p-4 flex-1 flex flex-col justify-between gap-2.5">
                <div>
                  <div className="text-sm lg:text-base font-semibold text-slate-100">{exp.title}</div>
                  <div className="text-xs text-sky-400 font-mono mt-0.5">{exp.dataset}</div>
                  <p className="text-sm text-slate-300 mt-2 leading-relaxed">
                    {exp.description}
                  </p>
                </div>
                {exp.video_meta.available && (
                  <div className="pt-2.5 border-t border-slate-800/80 font-mono text-xs text-slate-200 flex justify-between">
                    <span>
                      {exp.video_meta.width}×{exp.video_meta.height}
                    </span>
                    <span>{exp.video_meta.fps} FPS</span>
                    <span>{exp.video_meta.frame_count}f ({exp.video_meta.duration_sec}s)</span>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* Source & Setup Summary Bar */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 shrink-0">
          <div className="lg:col-span-7 academic-card rounded-lg p-4 flex flex-col justify-between gap-2">
            <div className="flex items-center gap-2 text-sm font-semibold text-sky-300 uppercase tracking-wider">
              <Database className="w-4 h-4" />
              Verified Data Sources Used
            </div>
            <div className="text-sm text-slate-200 space-y-1.5 leading-relaxed">
              <div>
                <span className="font-semibold text-white">1. Full-Reference Video Stabilization Dataset (StabFR, 2018):</span>{" "}
                3 real-world sequences (Walking #1, Driving #1, Large Parallax #1; 1,700 total frames).{" "}
                <a
                  href="https://zhangleibit.github.io/download/stabfr/dataset.html"
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-sky-400 hover:underline"
                >
                  Dataset Page <ExternalLink className="w-3.5 h-3.5" />
                </a>
              </div>
              <div>
                <span className="font-semibold text-white">2. Deterministic Synthetic Benchmark (seed=42):</span>{" "}
                240-frame border-free sequence with known ground-truth translation (±11 px) &amp; rotation (±1.6°) for exact motion accuracy, PSNR, and SSIM.
              </div>
            </div>
          </div>

          <div className="lg:col-span-5 academic-card-accent rounded-lg p-4 text-sm text-slate-200 space-y-1.5 flex flex-col justify-center">
            <div className="font-semibold text-sky-300 uppercase tracking-wider text-xs mb-0.5">
              Controlled Front-End Settings
            </div>
            <div>• Shi-Tomasi: <span className="font-mono text-white">300 pts, q=0.01, d=20px</span></div>
            <div>• PyrLK Flow: <span className="font-mono text-white">3 levels, 21×21, FB ≤ 1.5px</span></div>
            <div>• RANSAC: <span className="font-mono text-white">4-DOF similarity, ε=3.0px, 99%</span></div>
            <div>• Software: <span className="font-mono text-white">Python 3.10, OpenCV 5.1, CPU</span></div>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
