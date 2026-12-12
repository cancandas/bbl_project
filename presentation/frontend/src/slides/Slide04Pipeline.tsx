import React from "react";
import { SlideLayout } from "../components/SlideLayout";
import { PipelineDiagram } from "../components/PipelineDiagram";
import { PresentationManifest } from "../types";

export const Slide04Pipeline: React.FC<{ manifest: PresentationManifest }> = ({ manifest }) => {
  return (
    <SlideLayout
      sectionLabel="03 / Interactive Pipeline & Live Demo"
      title="Step-by-Step Stabilization Pipeline & Live Execution"
      subtitle="Step through all 11 stages to inspect each real intermediate output — or upload a new shaky video live."
    >
      <div className="flex-1 min-h-0 flex flex-col">
        <PipelineDiagram defaultDemo={manifest.default_pipeline_demo || null} />
      </div>
    </SlideLayout>
  );
};
