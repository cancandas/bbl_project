import React from "react";
import { motion } from "framer-motion";
import { Calendar, GraduationCap, Users } from "lucide-react";
import { presentationConfig } from "../presentation.config";
import { CoverVisual } from "../components/CoverVisual";

export const Slide01Cover: React.FC<{ isLight?: boolean }> = ({ isLight = false }) => {
  return (
    <div className="h-full w-full flex flex-col justify-between px-10 lg:px-16 py-10 relative overflow-hidden">
      {/* Top Academic Affiliation Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div className="flex items-center gap-2.5 text-sky-400">
          <GraduationCap className="w-5 h-5" />
          <span className="text-sm font-mono uppercase tracking-[0.18em]">
            {presentationConfig.universityName} &nbsp;•&nbsp; {presentationConfig.departmentName}
          </span>
        </div>
        <div className="text-sm font-mono text-slate-300">
          {presentationConfig.courseCode} — {presentationConfig.courseName}
        </div>
      </div>

      {/* Main Title & Abstract Visual */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center my-auto py-6">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45 }}
          className="lg:col-span-7 space-y-5"
        >
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-sky-500/10 border border-sky-400/30 text-sky-300 text-xs font-mono tracking-wider uppercase">
            Classical Computer Vision Project Presentation
          </div>

          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight text-slate-50 leading-[1.12]">
            {presentationConfig.projectTitle}
          </h1>

          <p className="text-lg lg:text-xl text-sky-300/90 font-light tracking-wide">
            {presentationConfig.projectSubtitle}
          </p>

          <p className="text-base text-slate-300 max-w-2xl leading-relaxed">
            A purely classical, non-deep-learning digital video stabilization pipeline combining
            Shi-Tomasi corner detection, Pyramidal Lucas-Kanade optical flow, RANSAC similarity
            estimation, and low-pass trajectory smoothing — evaluated on real-world and synthetic benchmarks.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.55, delay: 0.1 }}
          className="lg:col-span-5 academic-card rounded-xl p-5"
        >
          <CoverVisual isLight={isLight} />
        </motion.div>
      </div>

      {/* Bottom Presenter & Date Metadata */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 border-t border-slate-800/80 pt-5">
        <div className="flex items-start gap-3">
          <Users className="w-5 h-5 text-sky-400 mt-0.5 shrink-0" />
          <div>
            <div className="text-xs font-mono uppercase tracking-widest text-slate-400">Project Members</div>
            <div className="text-base font-medium text-slate-100 mt-0.5">{presentationConfig.student1Name}</div>
            <div className="text-base font-medium text-slate-100">{presentationConfig.student2Name}</div>
          </div>
        </div>

        <div className="flex items-start gap-3">
          <GraduationCap className="w-5 h-5 text-sky-400 mt-0.5 shrink-0" />
          <div>
            <div className="text-xs font-mono uppercase tracking-widest text-slate-400">Course</div>
            <div className="text-base font-medium text-slate-100 mt-0.5">{presentationConfig.courseCode}</div>
            <div className="text-sm text-slate-300">{presentationConfig.courseName}</div>
          </div>
        </div>

        <div className="flex items-start gap-3 sm:justify-end">
          <Calendar className="w-5 h-5 text-sky-400 mt-0.5 shrink-0" />
          <div>
            <div className="text-xs font-mono uppercase tracking-widest text-slate-400">Presentation Date</div>
            <div className="text-base font-medium text-slate-100 mt-0.5">{presentationConfig.presentationDate}</div>
            <div className="text-sm text-slate-400 font-mono">Python • OpenCV • NumPy</div>
          </div>
        </div>
      </div>
    </div>
  );
};
