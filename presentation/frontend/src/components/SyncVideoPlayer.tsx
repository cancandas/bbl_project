import React, { useEffect, useRef, useState } from "react";
import { Maximize2, Pause, Play, RotateCcw } from "lucide-react";

interface SyncVideoPlayerProps {
  leftSrc: string | null;
  rightSrc: string | null;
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
  leftLabel = "Original Shaky Video",
  rightLabel = "Stabilized Output Video",
  caption,
  compact = false,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const leftRef = useRef<HTMLVideoElement>(null);
  const rightRef = useRef<HTMLVideoElement>(null);

  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [playbackRate, setPlaybackRate] = useState(1);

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
  }, [leftSrc, rightSrc]);

  useEffect(() => {
    if (leftRef.current) leftRef.current.playbackRate = playbackRate;
    if (rightRef.current) rightRef.current.playbackRate = playbackRate;
  }, [playbackRate]);

  const togglePlay = async () => {
    const l = leftRef.current;
    const r = rightRef.current;
    if (!l || !r) return;

    if (isPlaying) {
      l.pause();
      r.pause();
      setIsPlaying(false);
    } else {
      // Align timestamps before starting
      r.currentTime = l.currentTime;
      try {
        await Promise.all([l.play(), r.play()]);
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
    setCurrentTime(0);
  };

  const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
    const t = parseFloat(e.target.value);
    const l = leftRef.current;
    const r = rightRef.current;
    if (l) l.currentTime = t;
    if (r) r.currentTime = t;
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
    setIsPlaying(false);
  };

  const handleFullscreen = () => {
    const el = containerRef.current;
    if (!el) return;
    if (document.fullscreenElement) {
      document.exitFullscreen().catch(() => {});
    } else {
      el.requestFullscreen().catch(() => {});
    }
  };

  if (!leftSrc || !rightSrc) {
    return (
      <div className="academic-card rounded-lg p-8 text-center text-slate-400">
        Synchronized video files are not available for this sequence.
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      className="academic-card rounded-lg p-3 flex flex-col gap-3 bg-[#091122]"
      onKeyDown={(e) => e.stopPropagation()}
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div className="relative rounded-md overflow-hidden bg-black border border-slate-800">
          <div className="absolute top-2 left-2 z-10 px-2.5 py-0.5 rounded bg-slate-950/80 border border-rose-500/40 text-rose-300 text-xs font-medium tracking-wide">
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
            className={`w-full ${compact ? "max-h-[250px]" : "max-h-[410px]"} object-contain cursor-pointer bg-black`}
          />
        </div>

        <div className="relative rounded-md overflow-hidden bg-black border border-sky-500/30">
          <div className="absolute top-2 left-2 z-10 px-2.5 py-0.5 rounded bg-slate-950/80 border border-emerald-500/40 text-emerald-300 text-xs font-medium tracking-wide">
            {rightLabel}
          </div>
          <video
            ref={rightRef}
            src={rightSrc}
            muted
            playsInline
            preload="auto"
            onClick={togglePlay}
            className={`w-full ${compact ? "max-h-[250px]" : "max-h-[410px]"} object-contain cursor-pointer bg-black`}
          />
        </div>
      </div>

      {/* Synchronized Control Bar */}
      <div className="flex flex-wrap items-center gap-3 px-2 py-1.5 rounded-md bg-slate-950/75 border border-slate-800/90">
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
          title="Fullscreen comparison"
        >
          <Maximize2 className="w-3.5 h-3.5" />
        </button>
      </div>

      {caption && (
        <p className="text-xs text-slate-300/90 px-1 leading-relaxed">{caption}</p>
      )}
    </div>
  );
};
