import React from "react";
import { BookOpen, Database, ExternalLink } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";

const ALGO_REFS = [
  {
    id: 1,
    text: 'Shi, J., & Tomasi, C. (1994). "Good Features to Track." IEEE Conference on Computer Vision and Pattern Recognition (CVPR), pp. 593–600.',
  },
  {
    id: 2,
    text: 'Lucas, B. D., & Kanade, T. (1981). "An Iterative Image Registration Technique with an Application to Stereo Vision." Proc. IJCAI, pp. 674–679.',
  },
  {
    id: 3,
    text: 'Bouguet, J.-Y. (2001). "Pyramidal Implementation of the Affine Lucas Kanade Feature Tracker: Description of the Algorithm." Intel Corporation.',
  },
  {
    id: 4,
    text: 'Fischler, M. A., & Bolles, R. C. (1981). "Random Sample Consensus: A Paradigm for Model Fitting with Applications to Image Analysis and Automated Cartography." Communications of the ACM, 24(6), 381–395.',
  },
  {
    id: 5,
    text: 'Grundmann, M., Kwatra, V., & Essa, I. (2011). "Auto-Directed Video Stabilization with Robust L1 Optimal Camera Paths." IEEE CVPR, pp. 225–232.',
  },
  {
    id: 6,
    text: 'Liu, S., Yuan, L., Tan, P., & Sun, J. (2013). "Bundled Camera Paths for Video Stabilization." ACM Transactions on Graphics (SIGGRAPH), 32(4).',
  },
  {
    id: 7,
    text: 'Wang, Z., Bovik, A. C., Sheikh, H. R., & Simoncelli, E. P. (2004). "Image Quality Assessment: From Error Visibility to Structural Similarity." IEEE Trans. Image Processing, 13(4), 600–612.',
  },
  {
    id: 8,
    text: "OpenCV Documentation — Optical Flow, Feature Detection & Geometric Image Transformations.",
    url: "https://docs.opencv.org/",
  },
];

const DATASET_REFS = [
  {
    id: 1,
    title: "Full-Reference Video Stabilization Dataset (StabFR, 2018)",
    detail:
      'Zhang, L., et al. "Full-Reference Stability Assessment of Digital Video Stabilization Based on Riemannian Metric." Beijing Institute of Technology. Sequences used: walking1, driving1, largeParallax1.',
    url: "https://zhangleibit.github.io/download/stabfr/dataset.html",
  },
  {
    id: 2,
    title: "Deterministic Synthetic Ground-Truth Benchmark (Project-Generated)",
    detail:
      "Border-free 240-frame sequence (760×400 @ 30 FPS, seed=42) derived from a real high-texture StabFR outdoor frame with exact known similarity transformations (src/synthetic_generator.py).",
    url: null,
  },
];

export const Slide17References: React.FC = () => {
  return (
    <SlideLayout
      sectionLabel="15 / Bibliography"
      title="References and Dataset Citations"
      subtitle="Authoritative references for all classical computer vision algorithms and datasets actually used in this project."
    >
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
        {/* Section A: Algorithms */}
        <div className="lg:col-span-7 academic-card rounded-lg p-5 flex flex-col justify-between">
          <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-sky-300 mb-3">
            <BookOpen className="w-4 h-4" />
            A. Algorithm &amp; Method References
          </div>
          <ol className="flex-1 flex flex-col justify-between gap-2 text-sm text-slate-200 leading-relaxed">
            {ALGO_REFS.map((ref) => (
              <li key={ref.id} className="flex gap-2.5">
                <span className="font-mono text-sky-400 shrink-0 font-semibold">[{ref.id}]</span>
                <span>
                  {ref.text}{" "}
                  {ref.url && (
                    <a
                      href={ref.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-sky-400 hover:underline font-mono"
                    >
                      {ref.url} <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  )}
                </span>
              </li>
            ))}
          </ol>
        </div>

        {/* Section B: Datasets */}
        <div className="lg:col-span-5 flex flex-col justify-between gap-4">
          <div className="academic-card rounded-lg p-5 flex-1 flex flex-col justify-center">
            <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-emerald-300 mb-3">
              <Database className="w-4 h-4" />
              B. Datasets Used in Experiments
            </div>
            <div className="space-y-3.5 text-sm text-slate-200 leading-relaxed">
              {DATASET_REFS.map((ds) => (
                <div key={ds.id} className="p-3.5 rounded bg-slate-950/60 border border-slate-800 space-y-1.5">
                  <div className="font-semibold text-slate-100">
                    [{ds.id}] {ds.title}
                  </div>
                  <p className="text-slate-300">{ds.detail}</p>
                  {ds.url && (
                    <a
                      href={ds.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-sky-400 hover:underline font-mono text-xs break-all"
                    >
                      {ds.url} <ExternalLink className="w-3.5 h-3.5 shrink-0" />
                    </a>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="academic-card-accent rounded-lg p-5 text-center">
            <div className="text-base font-semibold text-slate-100">Thank You for Your Attention</div>
            <div className="text-sm text-slate-300 mt-1">
              Questions &amp; Live Demonstration Discussion
            </div>
          </div>
        </div>
      </div>
    </SlideLayout>
  );
};
