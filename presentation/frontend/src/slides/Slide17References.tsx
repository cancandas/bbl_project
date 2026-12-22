import React from "react";
import { BookOpen, Database, ExternalLink } from "lucide-react";
import { SlideLayout } from "../components/SlideLayout";

const ALGO_REFS = [
  {
    id: 1,
    text: 'Shi, J., & Tomasi, C. (1994). "Good Features to Track." IEEE CVPR.',
  },
  {
    id: 2,
    text: 'Lucas, B. D., & Kanade, T. (1981). "An Iterative Image Registration Technique with an Application to Stereo Vision." Proc. IJCAI.',
  },
  {
    id: 3,
    text: 'Bouguet, J.-Y. (2001). "Pyramidal Implementation of the Affine Lucas Kanade Feature Tracker: Description of the Algorithm." Intel.',
  },
  {
    id: 4,
    text: 'Fischler, M. A., & Bolles, R. C. (1981). "Random Sample Consensus: A Paradigm for Model Fitting with Applications to Image Analysis and Automated Cartography." Communications of the ACM, 24(6).',
  },
  {
    id: 5,
    text: 'Grundmann, M., Kwatra, V., & Essa, I. (2011). "Auto-Directed Video Stabilization with Robust L1 Optimal Camera Paths." IEEE CVPR.',
  },
  {
    id: 6,
    text: 'Liu, S., Yuan, L., Tan, P., & Sun, J. (2013). "Bundled Camera Paths for Video Stabilization." ACM Transactions on Graphics (SIGGRAPH), 32(4).',
  },
  {
    id: 7,
    text: 'Wang, Z., Bovik, A. C., Sheikh, H. R., & Simoncelli, E. P. (2004). "Image Quality Assessment: From Error Visibility to Structural Similarity." IEEE Trans. Image Processing, 13(4).',
  },
  {
    id: 8,
    text: 'Choi, J., & Kweon, I. S. (2020). "Deep Iterative Frame Interpolation for Full-frame Video Stabilization." ACM Transactions on Graphics, 39(1). (metric protocol)',
  },
  {
    id: 9,
    text: 'Liu, Y.-L., Lai, W.-S., Yang, M.-H., Chuang, Y.-Y., & Huang, J.-B. (2021). "Hybrid Neural Fusion for Full-frame Video Stabilization." IEEE ICCV, Table 2. (published NUS results)',
    url: "https://arxiv.org/abs/2102.06205",
  },
  {
    id: 10,
    text: "OpenCV Documentation — Optical Flow, Feature Detection & Geometric Image Transformations.",
    url: "https://docs.opencv.org/",
  },
];

const DATASET_REFS = [
  {
    id: 1,
    title: "Full-Reference Video Stabilization Dataset (StabFR, 2018)",
    detail:
      'Zhang, L., et al. (Beijing Institute of Technology). Sequences: walking1, driving1, largeParallax1.',
    url: "https://zhangleibit.github.io/download/stabfr/dataset.html",
  },
  {
    id: 2,
    title: "Deterministic Synthetic Ground-Truth Benchmark (Project-Generated)",
    detail:
      "240 frames (760×400, seed=42) from one real StabFR frame with known similarity shake (src/synthetic_generator.py).",
    url: null,
  },
  {
    id: 3,
    title: "NUS Video Stabilization Dataset (Liu et al., SIGGRAPH 2013)",
    detail:
      "144 handheld videos, 6 categories, no ground truth (reference-free evaluation).",
    url: "http://liushuaicheng.org/SIGGRAPH2013/database.html",
  },
];

export const Slide17References: React.FC = () => {
  return (
    <SlideLayout
      sectionLabel="12 / Bibliography"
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
          <ol className="flex-1 flex flex-col justify-between gap-1 text-[11.5px] text-slate-200 leading-tight">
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
          <div className="academic-card rounded-lg p-4 flex-1 flex flex-col justify-center">
            <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-emerald-300 mb-2">
              <Database className="w-4 h-4" />
              B. Datasets Used in Experiments
            </div>
            <div className="space-y-2 text-[12px] text-slate-200 leading-snug">
              {DATASET_REFS.map((ds) => (
                <div key={ds.id} className="p-2.5 rounded bg-slate-950/60 border border-slate-800 space-y-0.5">
                  <div className="font-semibold text-slate-100">
                    [{ds.id}] {ds.title}
                  </div>
                  <p className="text-slate-300">{ds.detail}</p>
                  {ds.url && (
                    <a
                      href={ds.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-sky-400 hover:underline font-mono text-[11px] break-all"
                    >
                      {ds.url} <ExternalLink className="w-3.5 h-3.5 shrink-0" />
                    </a>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="academic-card-accent rounded-lg p-3 text-center">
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
