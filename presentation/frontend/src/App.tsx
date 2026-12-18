import React, { useCallback, useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  ChevronLeft,
  ChevronRight,
  LayoutGrid,
  Loader2,
  Maximize,
  Minimize,
  Moon,
  Sun,
  X,
} from "lucide-react";
import { PresentationManifest } from "./types";
import { presentationConfig } from "./presentation.config";

import { Slide01Cover } from "./slides/Slide01Cover";
import { Slide02Problem } from "./slides/Slide02Problem";
import { Slide04Pipeline } from "./slides/Slide04Pipeline";
import { SlideMethod1Tracking } from "./slides/SlideMethod1Tracking";
import { SlideMethod2SmoothingWarping } from "./slides/SlideMethod2SmoothingWarping";
import { Slide10Datasets } from "./slides/Slide10Datasets";
import { Slide11InputVsOutput } from "./slides/Slide11InputVsOutput";
import { Slide13QuantitativeEval } from "./slides/Slide13QuantitativeEval";
import { SlideFairComparison } from "./slides/SlideFairComparison";
import { Slide14Limitations } from "./slides/Slide14Limitations";
import { Slide15ResourcesExperience } from "./slides/Slide15ResourcesExperience";
import { Slide16Conclusion } from "./slides/Slide16Conclusion";
import { Slide17References } from "./slides/Slide17References";
import { Slide18ImplementationCodes } from "./slides/Slide18ImplementationCodes";

const SLIDE_META: Array<{ id: number; title: string; owner?: "can" | "fatihcan" }> = [
  { id: 1, title: "Title / Cover Page", owner: "can" },
  { id: 2, title: "Problem Statement & Importance", owner: "can" },
  { id: 3, title: "Model Scheme & Live Interactive Pipeline", owner: "can" },
  { id: 4, title: "Proposed Approach I: Tracking & RANSAC", owner: "can" },
  { id: 5, title: "Proposed Approach II: Smoothing & Warping", owner: "fatihcan" },
  { id: 6, title: "Datasets & Representative Images", owner: "fatihcan" },
  { id: 7, title: "Visual Results: Input vs. Output", owner: "fatihcan" },
  { id: 8, title: "Quantitative Evaluation", owner: "fatihcan" },
  { id: 9, title: "Fair Comparison: Ours vs. DJI Osmo & Literature", owner: "fatihcan" },
  { id: 10, title: "Challenging Cases & Limitations", owner: "can" },
  { id: 11, title: "Computational Resources & Engineering Experience", owner: "can" },
  { id: 12, title: "Conclusion & Future Improvements", owner: "fatihcan" },
  { id: 13, title: "References & Bibliography" },
  { id: 14, title: "Implementation Codes (Appendix / Q&A)" },
];

const OWNER_LABEL: Record<"can" | "fatihcan", string> = {
  can: "Can Candaş",
  fatihcan: "Fatihcan Uslu",
};

export default function App() {
  const [slideIdx, setSlideIdx] = useState(0);
  const [direction, setDirection] = useState(1);
  const [overviewOpen, setOverviewOpen] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [theme, setTheme] = useState<"light" | "dark">(() => {
    const params = new URLSearchParams(window.location.search);
    return params.get("theme") === "dark" ? "dark" : "light";
  });
  const [manifest, setManifest] = useState<PresentationManifest | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  const totalSlides = SLIDE_META.length;

  useEffect(() => {
    fetch("/api/manifest")
      .then((res) => {
        if (!res.ok) throw new Error("Failed to fetch project manifest from backend.");
        return res.json();
      })
      .then((data: PresentationManifest) => setManifest(data))
      .catch((err) => setLoadError(err.message));
  }, []);

  const goTo = useCallback(
    (nextIdx: number) => {
      const clamped = Math.max(0, Math.min(totalSlides - 1, nextIdx));
      if (clamped === slideIdx) return;
      setDirection(clamped > slideIdx ? 1 : -1);
      setSlideIdx(clamped);
    },
    [slideIdx, totalSlides]
  );

  const nextSlide = useCallback(() => goTo(slideIdx + 1), [goTo, slideIdx]);
  const prevSlide = useCallback(() => goTo(slideIdx - 1), [goTo, slideIdx]);

  const toggleFullscreen = useCallback(() => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(() => {});
    } else {
      document.exitFullscreen().catch(() => {});
    }
  }, []);

  useEffect(() => {
    const onFsChange = () => setIsFullscreen(Boolean(document.fullscreenElement));
    document.addEventListener("fullscreenchange", onFsChange);
    return () => document.removeEventListener("fullscreenchange", onFsChange);
  }, []);

  // Keyboard shortcuts (safely ignored when interacting with inputs, sliders, or videos)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target) {
        const tag = target.tagName.toLowerCase();
        if (["input", "textarea", "select", "video"].includes(tag) || target.isContentEditable) {
          return;
        }
      }

      if (e.key === "ArrowRight" || (e.key === " " && !overviewOpen)) {
        e.preventDefault();
        nextSlide();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        prevSlide();
      } else if (e.key === "Home") {
        e.preventDefault();
        goTo(0);
      } else if (e.key === "End") {
        e.preventDefault();
        goTo(totalSlides - 1);
      } else if (e.key.toLowerCase() === "f" && !e.ctrlKey && !e.metaKey) {
        e.preventDefault();
        toggleFullscreen();
      } else if (e.key === "Escape" && overviewOpen) {
        setOverviewOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [goTo, nextSlide, overviewOpen, prevSlide, toggleFullscreen, totalSlides]);

  const renderSlide = () => {
    if (!manifest) return null;
    switch (slideIdx) {
      case 0:
        return <Slide01Cover isLight={theme === "light"} />;
      case 1:
        return <Slide02Problem manifest={manifest} />;
      case 2:
        return <Slide04Pipeline manifest={manifest} />;
      case 3:
        return <SlideMethod1Tracking manifest={manifest} />;
      case 4:
        return <SlideMethod2SmoothingWarping manifest={manifest} />;
      case 5:
        return <Slide10Datasets manifest={manifest} />;
      case 6:
        return <Slide11InputVsOutput manifest={manifest} />;
      case 7:
        return <Slide13QuantitativeEval manifest={manifest} isLight={theme === "light"} />;
      case 8:
        return <SlideFairComparison manifest={manifest} />;
      case 9:
        return <Slide14Limitations manifest={manifest} />;
      case 10:
        return <Slide15ResourcesExperience />;
      case 11:
        return <Slide16Conclusion />;
      case 12:
        return <Slide17References />;
      case 13:
        return <Slide18ImplementationCodes manifest={manifest} />;
      default:
        return null;
    }
  };

  const progressPct = ((slideIdx + 1) / totalSlides) * 100;

  return (
    <div
      className={`h-screen w-screen flex flex-col slide-surface overflow-hidden select-none ${
        theme === "light" ? "theme-light" : ""
      }`}
    >
      {/* Thin Top Progress Bar */}
      <div className="h-1 w-full bg-slate-900 shrink-0">
        <div
          className="h-full bg-gradient-to-r from-sky-500 to-emerald-400 transition-all duration-300"
          style={{ width: `${progressPct}%` }}
        />
      </div>

      {/* Main Slide Stage */}
      <main className="flex-1 min-h-0 relative overflow-hidden">
        {SLIDE_META[slideIdx].owner && (
          <div
            className={`pointer-events-none absolute top-3 right-5 z-40 inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-[11px] font-bold tracking-wide shadow-lg ${
              SLIDE_META[slideIdx].owner === "can"
                ? "border-sky-300/80 bg-sky-500/95 text-slate-950"
                : "border-amber-400/80 bg-amber-500/95 text-slate-950"
            }`}
          >
            <span className="h-2 w-2 rounded-full bg-slate-950" />
            {OWNER_LABEL[SLIDE_META[slideIdx].owner!]}
          </div>
        )}
        {loadError ? (
          <div className="h-full flex flex-col items-center justify-center p-8 text-center">
            <div className="text-rose-400 font-semibold text-lg mb-2">Backend Connection Error</div>
            <p className="text-sm text-slate-400 max-w-md">{loadError}</p>
            <p className="text-xs font-mono text-slate-500 mt-3">
              Start backend: .\.venv\Scripts\python.exe -m uvicorn presentation.backend.app:app --port 8000
            </p>
          </div>
        ) : !manifest ? (
          <div className="h-full flex items-center justify-center gap-3 text-slate-400 text-sm">
            <Loader2 className="w-5 h-5 animate-spin text-sky-400" />
            Loading project datasets, figures, and metrics...
          </div>
        ) : (
          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={slideIdx}
              initial={{ opacity: 0, x: direction * 24 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -direction * 24 }}
              transition={{ duration: 0.22, ease: "easeOut" }}
              className="h-full w-full"
            >
              {renderSlide()}
            </motion.div>
          </AnimatePresence>
        )}
      </main>

      {/* Bottom Presentation Control Bar */}
      <footer className="shrink-0 h-12 px-6 bg-slate-950/90 border-t border-slate-800/80 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3 min-w-0">
          <button
            type="button"
            onClick={() => setOverviewOpen(true)}
            className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded bg-slate-900 hover:bg-slate-800 border border-slate-800 text-xs text-slate-300 transition-colors"
            title="Open slide overview"
          >
            <LayoutGrid className="w-3.5 h-3.5 text-sky-400" />
            <span className="hidden sm:inline">Slides</span>
          </button>
          <span className="text-xs text-slate-400 truncate hidden md:inline">
            {presentationConfig.courseCode} &nbsp;•&nbsp; {SLIDE_META[slideIdx].title}
          </span>
          {SLIDE_META[slideIdx].owner && (
            <span
              className={`hidden sm:inline-flex items-center rounded border px-2 py-0.5 text-[10px] font-semibold tracking-wide shrink-0 ${
                SLIDE_META[slideIdx].owner === "can"
                  ? "border-sky-400/60 bg-sky-500/20 text-sky-300"
                  : "border-amber-400/60 bg-amber-500/20 text-amber-300"
              }`}
            >
              {OWNER_LABEL[SLIDE_META[slideIdx].owner!]}
            </span>
          )}
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={prevSlide}
            disabled={slideIdx === 0}
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-slate-900 hover:bg-slate-800 disabled:opacity-35 border border-slate-800 text-xs text-slate-200 transition-colors"
          >
            <ChevronLeft className="w-4 h-4" /> Prev
          </button>

          <span className="font-mono text-xs text-slate-300 px-2 tabular-nums">
            <span className="text-sky-400 font-semibold">{String(slideIdx + 1).padStart(2, "0")}</span>
            {" / "}
            {String(totalSlides).padStart(2, "0")}
          </span>

          <button
            type="button"
            onClick={nextSlide}
            disabled={slideIdx === totalSlides - 1}
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-sky-500 hover:bg-sky-400 disabled:opacity-35 text-slate-950 font-semibold text-xs transition-colors"
          >
            Next <ChevronRight className="w-4 h-4" />
          </button>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setTheme((t) => (t === "light" ? "dark" : "light"))}
            className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded bg-slate-900 hover:bg-slate-800 border border-slate-800 text-xs text-slate-300 transition-colors"
            title="Switch Light / Dark theme"
          >
            {theme === "light" ? (
              <>
                <Moon className="w-3.5 h-3.5 text-sky-400" />
                <span>Dark</span>
              </>
            ) : (
              <>
                <Sun className="w-3.5 h-3.5 text-amber-300" />
                <span>Light</span>
              </>
            )}
          </button>
          <span className="hidden lg:inline text-[11px] font-mono text-slate-500">
            ← → Navigate • F Fullscreen
          </span>
          <button
            type="button"
            onClick={toggleFullscreen}
            className="p-1.5 rounded bg-slate-900 hover:bg-slate-800 border border-slate-800 text-slate-300 transition-colors"
            title="Toggle fullscreen (F)"
          >
            {isFullscreen ? <Minimize className="w-4 h-4" /> : <Maximize className="w-4 h-4" />}
          </button>
        </div>
      </footer>

      {/* Slide Overview Navigation Drawer */}
      <AnimatePresence>
        {overviewOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 bg-slate-950/85 backdrop-blur-sm flex items-center justify-center p-6"
            onClick={() => setOverviewOpen(false)}
          >
            <motion.div
              initial={{ scale: 0.96, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.96, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
              className="academic-card rounded-xl max-w-4xl w-full max-h-[82vh] flex flex-col overflow-hidden"
            >
              <div className="px-5 py-3.5 border-b border-slate-800 flex items-center justify-between">
                <div>
                  <h2 className="text-sm font-semibold text-slate-100">Slide Overview (14 Slides • ~10–12 min)</h2>
                  <p className="text-xs text-slate-400">Jump directly to any presentation slide</p>
                </div>
                <button
                  type="button"
                  onClick={() => setOverviewOpen(false)}
                  className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-100"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
              <div className="p-4 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5 overflow-y-auto">
                {SLIDE_META.map((s, i) => (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => {
                      goTo(i);
                      setOverviewOpen(false);
                    }}
                    className={`text-left p-3 rounded-lg border transition-all ${
                      i === slideIdx
                        ? "bg-sky-500/15 border-sky-400 text-sky-100"
                        : s.owner === "can"
                        ? theme === "light"
                          ? "bg-sky-500/10 border-sky-500/60 hover:border-sky-600 text-sky-950"
                          : "bg-sky-500/10 border-sky-500/50 hover:border-sky-400 text-sky-100"
                        : s.owner === "fatihcan"
                        ? theme === "light"
                          ? "bg-amber-500/15 border-amber-500/70 hover:border-amber-600 text-amber-950"
                          : "bg-amber-500/10 border-amber-500/50 hover:border-amber-400 text-amber-100"
                        : "bg-slate-900/70 border-slate-800 hover:border-slate-600 text-slate-300"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2 mb-0.5">
                      <div className="font-mono text-[10px] text-sky-400">
                        SLIDE {String(s.id).padStart(2, "0")}
                      </div>
                      {s.owner && (
                        <span
                          className={`rounded px-1.5 py-0.5 text-[9px] font-bold tracking-wide text-slate-950 ${
                            s.owner === "can" ? "bg-sky-400" : "bg-amber-500/90"
                          }`}
                        >
                          {OWNER_LABEL[s.owner]}
                        </span>
                      )}
                    </div>
                    <div className="text-xs font-medium">{s.title}</div>
                  </button>
                ))}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
