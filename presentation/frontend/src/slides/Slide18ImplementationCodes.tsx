import React, { useState } from "react";
import { Check, Code2, Copy } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";
import { PresentationManifest } from "../types";

export const Slide18ImplementationCodes: React.FC<{ manifest: PresentationManifest }> = ({
  manifest,
}) => {
  const files = manifest.implementation_codes || [];
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [copied, setCopied] = useState(false);

  const activeFile = files[selectedIdx] || null;
  const lines = activeFile ? activeFile.code.split("\n") : [];

  const handleCopy = async () => {
    if (!activeFile) return;
    try {
      await navigator.clipboard.writeText(activeFile.code);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  return (
    <SlideLayout
      sectionLabel="13 / Appendix — Implementation Codes"
      title="Implementation Codes (Core Classical CV Modules)"
      subtitle="Live source code loaded directly from the project's src/ modules for technical review and Q&A."
    >
      <div
        className="flex-1 min-h-0 flex flex-col gap-3"
        onKeyDown={(e) => e.stopPropagation()}
      >
        {/* Module Tab Strip */}
        <div className="flex flex-wrap items-center justify-between gap-2 shrink-0">
          <div className="flex flex-wrap gap-1.5">
            {files.map((f, idx) => (
              <button
                key={f.filename}
                type="button"
                onClick={() => {
                  setSelectedIdx(idx);
                  setCopied(false);
                }}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded font-mono text-xs transition-colors border ${
                  idx === selectedIdx
                    ? "bg-sky-500 border-sky-400 text-slate-950 font-semibold"
                    : "bg-slate-800/90 border-slate-700 text-slate-300 hover:bg-slate-700"
                }`}
              >
                <Code2 className="w-3.5 h-3.5" />
                {f.filename}
              </button>
            ))}
          </div>

          {activeFile && (
            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs text-slate-200 transition-colors"
            >
              {copied ? (
                <>
                  <Check className="w-3.5 h-3.5 text-emerald-400" /> Copied
                </>
              ) : (
                <>
                  <Copy className="w-3.5 h-3.5 text-sky-400" /> Copy Module
                </>
              )}
            </button>
          )}
        </div>

        {/* Summary Banner + Scrollable Line-Numbered Code Panel */}
        {activeFile ? (
          <div className="flex-1 min-h-0 academic-card rounded-lg overflow-hidden flex flex-col">
            <div className="px-4 py-2.5 bg-slate-950/80 border-b border-slate-800 flex flex-wrap items-center justify-between gap-2 shrink-0">
              <div className="flex items-center gap-2.5">
                <span className="font-mono text-xs font-semibold text-sky-400">
                  {activeFile.path}
                </span>
                <span className="text-xs text-slate-400">•</span>
                <span className="text-sm text-slate-200">{activeFile.summary}</span>
              </div>
              <span className="font-mono text-xs text-slate-400">{lines.length} lines</span>
            </div>

            <div className="code-viewer-surface flex-1 min-h-0 overflow-auto bg-[#0b1120] p-4 font-mono text-xs lg:text-[13px] leading-relaxed select-text">
              <table className="w-full border-collapse">
                <tbody>
                  {lines.map((line, idx) => (
                    <tr key={idx} className="hover:bg-slate-800/40">
                      <td className="pr-4 text-right select-none text-slate-500 w-10 align-top">
                        {idx + 1}
                      </td>
                      <td className="text-slate-100 whitespace-pre">{line || " "}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ) : (
          <div className="flex-1 academic-card rounded-lg flex items-center justify-center text-sm text-slate-400">
            Source code modules could not be loaded from backend manifest.
          </div>
        )}
      </div>
    </SlideLayout>
  );
};
