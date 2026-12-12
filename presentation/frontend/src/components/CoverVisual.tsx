import React from "react";
import { motion } from "framer-motion";

/**
 * Minimalist technical SVG illustration of shaky vs. smoothed camera trajectory
 * and optical flow vectors for the academic cover slide.
 */
export const CoverVisual: React.FC<{ isLight?: boolean }> = ({ isLight = false }) => {
  const shakyPath =
    "M 20 155 L 48 112 L 74 172 L 102 98 L 130 162 L 158 104 L 188 150 L 218 82 L 248 136 L 278 72 L 308 118 L 338 58 L 368 102 L 398 48 L 428 84 L 460 44";
  const smoothPath =
    "M 20 148 C 110 142, 180 124, 250 105 C 320 86, 390 66, 460 54";

  const flowVectors = [
    { x: 65, y: 55, dx: 22, dy: -10 },
    { x: 145, y: 42, dx: 24, dy: -11 },
    { x: 230, y: 38, dx: 21, dy: -9 },
    { x: 315, y: 28, dx: 23, dy: -10 },
    { x: 95, y: 190, dx: 20, dy: -9 },
    { x: 205, y: 185, dx: 23, dy: -11 },
    { x: 335, y: 165, dx: 22, dy: -10 },
    { x: 405, y: 142, dx: 20, dy: -8 },
  ];

  return (
    <div className="relative w-full h-full flex items-center justify-center">
      <svg
        viewBox="0 0 480 230"
        className="w-full max-w-[520px] h-auto drop-shadow-[0_0_30px_rgba(14,165,233,0.12)]"
        aria-label="Abstract camera motion stabilization diagram"
      >
        <defs>
          <linearGradient id="smoothGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#38bdf8" />
            <stop offset="100%" stopColor="#34d399" />
          </linearGradient>
        </defs>

        {/* Subtle coordinate grid */}
        {[40, 85, 130, 175].map((y) => (
          <line key={y} x1="16" y1={y} x2="464" y2={y} stroke={isLight ? "#cbd5e1" : "#1e293b"} strokeWidth="1" strokeDasharray="3 4" />
        ))}
        {[80, 160, 240, 320, 400].map((x) => (
          <line key={x} x1={x} y1="16" x2={x} y2="210" stroke={isLight ? "#cbd5e1" : "#1e293b"} strokeWidth="1" strokeDasharray="3 4" />
        ))}

        {/* Optical flow corner vectors */}
        {flowVectors.map((v, i) => (
          <g key={i} opacity={0.75}>
            <circle cx={v.x} cy={v.y} r="2.5" fill={isLight ? "#0284c7" : "#38bdf8"} />
            <line
              x1={v.x}
              y1={v.y}
              x2={v.x + v.dx}
              y2={v.y + v.dy}
              stroke={isLight ? "#0284c7" : "#38bdf8"}
              strokeWidth="1.2"
              strokeOpacity="0.65"
            />
          </g>
        ))}

        {/* Raw shaky trajectory */}
        <motion.path
          d={shakyPath}
          fill="none"
          stroke="#fb7185"
          strokeWidth="1.8"
          strokeOpacity="0.7"
          strokeDasharray="4 3"
          initial={{ opacity: 0 }}
          animate={{ opacity: 0.75 }}
          transition={{ duration: 0.9, ease: "easeOut" }}
        />

        {/* Smoothed camera trajectory */}
        <motion.path
          d={smoothPath}
          fill="none"
          stroke="url(#smoothGrad)"
          strokeWidth="3.2"
          strokeLinecap="round"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1.1, delay: 0.25, ease: "easeInOut" }}
        />

        {/* Legend labels */}
        <g transform="translate(24, 212)">
          <line x1="0" y1="0" x2="18" y2="0" stroke={isLight ? "#e11d48" : "#fb7185"} strokeWidth="2" strokeDasharray="4 2" />
          <text x="24" y="4" fill={isLight ? "#475569" : "#94a3b8"} fontSize="10" fontFamily="JetBrains Mono, monospace">
            Raw Shaky Path P(t)
          </text>
          <line x1="175" y1="0" x2="195" y2="0" stroke={isLight ? "#0284c7" : "#38bdf8"} strokeWidth="3" />
          <text x="202" y="4" fill={isLight ? "#0f172a" : "#e2e8f0"} fontSize="10" fontFamily="JetBrains Mono, monospace">
            Smoothed Trajectory P̃(t)
          </text>
        </g>
      </svg>
    </div>
  );
};
