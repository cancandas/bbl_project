import React from "react";

interface SlideLayoutProps {
  sectionLabel: string;
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}

export const SlideLayout: React.FC<SlideLayoutProps> = ({
  sectionLabel,
  title,
  subtitle,
  children,
}) => {
  return (
    <div className="h-full w-full flex flex-col px-8 lg:px-14 pt-6 pb-4 overflow-hidden">
      <header className="shrink-0 mb-4 border-b border-slate-800/80 pb-3 flex items-end justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono uppercase tracking-[0.22em] text-sky-400/90 mb-1">
            {sectionLabel}
          </div>
          <h1 className="text-2xl lg:text-3xl font-bold tracking-tight text-slate-50 leading-tight">
            {title}
          </h1>
          {subtitle && (
            <p className="text-sm text-slate-400 mt-1 max-w-4xl">{subtitle}</p>
          )}
        </div>
      </header>
      <div className="flex-1 min-h-0 flex flex-col overflow-y-auto pr-1">
        {children}
      </div>
    </div>
  );
};
