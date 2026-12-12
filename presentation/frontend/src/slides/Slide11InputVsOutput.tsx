import React, { useState } from "react";
import { SlideLayout } from "../components/SlideLayout";
import { SyncVideoPlayer } from "../components/SyncVideoPlayer";
import { PresentationManifest } from "../types";

export const Slide11InputVsOutput: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  const [expIdx, setExpIdx] = useState(0);
  const [method, setMethod] = useState<"gaussian" | "moving_average">("gaussian");

  const exp = manifest.experiments[expIdx] || manifest.experiments[0];
  const rightSrc = method === "gaussian" ? exp?.videos.gaussian : exp?.videos.moving_average;
  const rightLabel =
    method === "gaussian"
      ? `Stabilized — ${exp?.primary_method || "Gaussian"}`
      : `Stabilized — Moving Average (${exp?.id === "exp4_synthetic" ? "W=30" : "W=15"})`;

  return (
    <SlideLayout
      sectionLabel="10 / Visual Demonstration"
      title="Experimental Results: Synchronized Input vs. Output"
      subtitle="Frame-synchronized playback comparing actual shaky input sequences against classical stabilized outputs."
    >
      <div className="flex flex-col gap-3 my-auto">
        {/* Sequence & Filter Selector */}
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap gap-1.5">
            {manifest.experiments.map((item, idx) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setExpIdx(idx)}
                className={`px-3 py-1.5 rounded text-xs font-medium transition-colors ${
                  expIdx === idx
                    ? "bg-sky-500 text-slate-950 font-semibold"
                    : "bg-slate-800/90 text-slate-300 hover:bg-slate-700"
                }`}
              >
                {item.title}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-1.5 bg-slate-900/90 p-1 rounded border border-slate-800">
            <button
              type="button"
              onClick={() => setMethod("gaussian")}
              className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                method === "gaussian" ? "bg-emerald-500 text-slate-950" : "text-slate-300 hover:text-white"
              }`}
            >
              Gaussian
            </button>
            <button
              type="button"
              onClick={() => setMethod("moving_average")}
              className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                method === "moving_average" ? "bg-emerald-500 text-slate-950" : "text-slate-300 hover:text-white"
              }`}
            >
              Moving Average
            </button>
          </div>
        </div>

        <SyncVideoPlayer
          leftSrc={exp?.videos.original || null}
          rightSrc={rightSrc || null}
          leftLabel={`Original Shaky (${exp?.category || ""})`}
          rightLabel={rightLabel}
          caption={exp?.caption}
        />
      </div>
    </SlideLayout>
  );
};
