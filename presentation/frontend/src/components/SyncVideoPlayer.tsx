import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Maximize2, Minimize2, Pause, Play, RotateCcw } from "lucide-react";

interface SyncVideoPlayerProps {
  leftSrc: string | null;
  rightSrc: string | null;
  midSrc?: string | null;
  midLabel?: string;
  leftLabel?: string;
  rightLabel?: string;
  caption?: string;
  compact?: boolean;
}

function formatTime(sec: number): string {
  if (!Number.isFinite(sec) || sec < 0) return "00:00.0";
  const mins = Math.floor(sec / 60);
  const rem = sec % 60;
  return `${String(mins).padStart(2, "0")}:${rem < 10 ? "0" : ""}${rem.toFixed(1)}`;
}

export const SyncVideoPlayer: React.FC<SyncVideoPlayerProps> = ({
  leftSrc,
  rightSrc,
  midSrc = null,
  midLabel = "Our Stabilized Output",
  leftLabel = "Original Shaky Video",
  rightLabel = "Stabilized Output Video",
  caption,
  compact = false,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const leftRef = useRef<HTMLVideoElement>(null);
  const rightRef = useRef<HTMLVideoElement>(null);
  const midRef = useRef<HTMLVideoElement>(null);
  const hasMid = !!midSrc;

  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [playbackRate, setPlaybackRate] = useState(1);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [isTheaterFallback, setIsTheaterFallback] = useState(false);
  const isExpanded = isFullscreen || isTheaterFallback;

  // Track fullscreen state specifically for this player container
  useEffect(() => {
    const onFsChange = () => {
      const active = document.fullscreenElement === containerRef.current;
      setIsFullscreen(active);
      if (active) setIsTheaterFallback(false);
    };
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === "Escape") setIsTheaterFallback(false);
    };
    document.addEventListener("fullscreenchange", onFsChange);
    window.addEventListener("keydown", onEsc);
    return () => {
      document.removeEventListener("fullscreenchange", onFsChange);
      window.removeEventListener("keydown", onEsc);
    };
  }, []);

  // Reset playback state when sources change
  useEffect(() => {
    setIsPlaying(false);
    setCurrentTime(0);
    setDuration(0);
    if (leftRef.current) {
      leftRef.current.pause();
      leftRef.current.currentTime = 0;
      leftRef.current.playbackRate = playbackRate;
    }
    if (rightRef.current) {
      rightRef.current.pause();
      rightRef.current.currentTime = 0;
      rightRef.current.playbackRate = playbackRate;
    }
    if (midRef.current) {
      midRef.current.pause();
      midRef.current.currentTime = 0;
      midRef.current.playbackRate = playbackRate;
    }
  }, [leftSrc, rightSrc, midSrc]);

  useEffect(() => {
    if (leftRef.current) leftRef.current.playbackRate = playbackRate;
    if (rightRef.current) rightRef.current.playbackRate = playbackRate;
    if (midRef.current) midRef.current.playbackRate = playbackRate;
  }, [playbackRate]);

  const togglePlay = async () => {
    const l = leftRef.current;
    const r = rightRef.current;
    if (!l || !r) return;

    const m = midRef.current;
    if (isPlaying) {
      l.pause();
      r.pause();
      m?.pause();
      setIsPlaying(false);
    } else {
      r.currentTime = l.currentTime;
      if (m) m.currentTime = l.currentTime;
      try {
        await Promise.all([l.play(), r.play(), ...(m ? [m.play()] : [])]);
        setIsPlaying(true);
      } catch {
        setIsPlaying(false);
      }
    }
  };

  const handleRestart = () => {
    const l = leftRef.current;
    const r = rightRef.current;
    if (!l || !r) return;
    l.currentTime = 0;
    r.currentTime = 0;
    if (midRef.current) midRef.current.currentTime = 0;
    setCurrentTime(0);
  };

  const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
    const t = parseFloat(e.target.value);
    const l = leftRef.current;
    const r = rightRef.current;
    if (l) l.currentTime = t;
    if (r) r.currentTime = t;
    if (midRef.current) midRef.current.currentTime = t;
    setCurrentTime(t);
  };

  const handleTimeUpdate = () => {
    const l = leftRef.current;
    const r = rightRef.current;
    if (!l) return;
    setCurrentTime(l.currentTime);
    if (r && Math.abs(l.currentTime - r.currentTime) > 0.06) {
      r.currentTime = l.currentTime;
    }
    const m = midRef.current;
    if (m && Math.abs(l.currentTime - m.currentTime) > 0.06) {
      m.currentTime = l.currentTime;
    }
  };

  const handleLoadedMetadata = () => {
    const l = leftRef.current;
    if (l && Number.isFinite(l.duration)) {
      setDuration(l.duration);
    }
  };

  const handleEnded = () => {
    if (leftRef.current) leftRef.current.pause();
    if (rightRef.current) rightRef.current.pause();
    if (midRef.current) midRef.current.pause();
    setIsPlaying(false);
  };

  const handleFullscreen = () => {
    const el = containerRef.current;
    if (!el) return;
    if (document.fullscreenElement === el) {
      document.exitFullscreen().catch(() => {});
      setIsTheaterFallback(false);
      return;
    }
    if (isTheaterFallback) {
      setIsTheaterFallback(false);
      return;
    }
    if (!document.fullscreenEnabled || typeof el.requestFullscreen !== "function") {
      setIsTheaterFallback(true);
      return;
    }
    try {
      const p = el.requestFullscreen();
      if (p && typeof p.catch === "function") {
        p.catch(() => setIsTheaterFallback(true));
      }
      // If native fullscreen does not activate within 120ms (e.g. embedded webview), fall back
      window.setTimeout(() => {
        if (document.fullscreenElement !== el) {
          setIsTheaterFallback(true);
        }
      }, 120);
    } catch {
      setIsTheaterFallback(true);
    }
  };

  if (!leftSrc || !rightSrc) {
    return (
      <div className="academic-card rounded-lg p-8 text-center text-slate-400">
        Synchronized video files are not available for this sequence.
      </div>
    );
  }

  const videoHeightClass = isExpanded
    ? "max-h-[calc(100vh-48px)] w-full h-full"
    : compact
    ? "max-h-[38vh] min-h-[200px] w-full"
    : "max-h-[58vh] min-h-[260px] w-full";

  const playerContent = (
    <div
      ref={containerRef}
      className={
        isExpanded
          ? "fixed inset-0 z-[9999] w-screen h-screen bg-black flex flex-col justify-between overflow-hidden"
          : "academic-card rounded-lg overflow-hidden flex flex-col bg-[#091122]"
      }
      onKeyDown={(e) => e.stopPropagation()}
    >
      {/* Side-by-Side Gapless Video Container (Centered in Fullscreen) */}
      <div
        className={
          isExpanded
            ? "video-stage-dark flex-1 min-h-0 w-full flex items-center justify-center bg-black"
            : "video-stage-dark w-full bg-black"
        }
      >
        <div className={`grid ${hasMid ? "grid-cols-3" : "grid-cols-2"} gap-0 w-full items-center justify-center`}>
          <div className="relative bg-black overflow-hidden">
            <div className="absolute top-2 left-2 z-10 px-2.5 py-0.5 rounded bg-slate-950/80 border border-rose-500/40 text-rose-300 text-xs font-medium tracking-wide pointer-events-none">
              {leftLabel}
            </div>
            <video
              ref={leftRef}
              src={leftSrc}
              muted
              playsInline
              preload="auto"
              onTimeUpdate={handleTimeUpdate}
              onLoadedMetadata={handleLoadedMetadata}
              onEnded={handleEnded}
              onClick={togglePlay}
              className={`${videoHeightClass} object-contain cursor-pointer bg-black block`}
            />
          </div>

          {hasMid && (
            <div className="relative bg-black overflow-hidden border-l border-slate-800/80">
              <div className="absolute top-2 left-2 z-10 px-2.5 py-0.5 rounded bg-slate-950/80 border border-sky-500/40 text-sky-300 text-xs font-medium tracking-wide pointer-events-none">
                {midLabel}
              </div>
              <video
                ref={midRef}
                src={midSrc as string}
                muted
                playsInline
                preload="auto"
                onClick={togglePlay}
                className={`${videoHeightClass} object-contain cursor-pointer bg-black block`}
              />
            </div>
          )}

          <div className="relative bg-black overflow-hidden border-l border-slate-800/80">
            <div className="absolute top-2 left-2 z-10 px-2.5 py-0.5 rounded bg-slate-950/80 border border-emerald-500/40 text-emerald-300 text-xs font-medium tracking-wide pointer-events-none">
              {rightLabel}
            </div>
            <video
              ref={rightRef}
              src={rightSrc}
              muted
              playsInline
              preload="auto"
              onClick={togglePlay}
              className={`${videoHeightClass} object-contain cursor-pointer bg-black block`}
            />
          </div>
        </div>
      </div>

      {/* Synchronized Control Bar */}
      <div className="shrink-0 flex flex-wrap items-center gap-3 px-3 py-1.5 bg-slate-950/95 border-t border-slate-800/90">
        <button
          type="button"
          onClick={togglePlay}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-xs transition-colors"
        >
          {isPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
          {isPlaying ? "Pause" : "Play Sync"}
        </button>

        <button
          type="button"
          onClick={handleRestart}
          title="Restart from 00:00"
          className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 transition-colors"
        >
          <RotateCcw className="w-3.5 h-3.5" />
        </button>

        <input
          type="range"
          min={0}
          max={duration || 1}
          step={0.033}
          value={currentTime}
          onChange={handleSeek}
          aria-label="Synchronized video timeline"
          className="flex-1 min-w-[140px] accent-sky-400 cursor-pointer h-1.5"
        />

        <span className="font-mono text-xs text-slate-300 tabular-nums">
          {formatTime(currentTime)} / {formatTime(duration)}
        </span>

        <button
          type="button"
          onClick={() => setPlaybackRate((r) => (r === 1 ? 0.5 : 1))}
          className="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs font-mono text-sky-300 transition-colors"
          title="Toggle slow motion"
        >
          {playbackRate}x
        </button>

        <button
          type="button"
          onClick={handleFullscreen}
          className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 transition-colors"
          title={isExpanded ? "Exit fullscreen" : "Fullscreen videos"}
        >
          {isExpanded ? <Minimize2 className="w-3.5 h-3.5" /> : <Maximize2 className="w-3.5 h-3.5" />}
        </button>
      </div>

      {!isExpanded && caption && (
        <p className="text-xs text-slate-300/90 px-3 py-1.5 bg-slate-950/60 border-t border-slate-800/60 leading-relaxed">
          {caption}
        </p>
      )}
    </div>
  );

  if (isTheaterFallback && typeof document !== "undefined") {
    return createPortal(playerContent, document.body);
  }

  return playerContent;
};
