"""Main CLI entry point for Classical Computer Vision-Based Video Stabilization."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from experiments.experiment_1 import run_experiment_1
from experiments.experiment_2 import run_experiment_2
from experiments.experiment_3 import run_experiment_3
from experiments.experiment_4 import run_experiment_4
from src.stabilizer import StabilizerConfig, stabilize_video
from src.video_reader import write_video
from src.visualizer import save_side_by_side_video, save_trajectory_plot


def run_all_experiments() -> None:
    """Execute Experiments 1 through 4 and export a combined summary CSV."""
    df1 = run_experiment_1()
    df2 = run_experiment_2()
    df3 = run_experiment_3()
    df4 = run_experiment_4()

    summary_dir = Path("outputs/metrics")
    summary_dir.mkdir(parents=True, exist_ok=True)
    combined = pd.concat([df1, df2, df3, df4], ignore_index=True)
    combined.to_csv(summary_dir / "all_experiments_summary.csv", index=False)
    print("\n" + "=" * 72)
    print("All 4 experiments completed successfully!")
    print(f"Combined metrics saved to: {summary_dir / 'all_experiments_summary.csv'}")
    print("=" * 72)


def run_single_video(args: argparse.Namespace) -> None:
    """Stabilize a single user-specified video file."""
    cfg = StabilizerConfig(
        smoothing_method=args.method,
        window_size=args.window,
        crop_mode=args.crop_mode,
        fixed_crop_ratio=args.crop_ratio,
        border_mode=args.border_mode,
    )
    res = stabilize_video(args.input, config=cfg)
    out_path = Path(args.output)
    write_video(out_path, res.stabilized_frames, res.metadata.fps)
    print(f"Saved stabilized video to: {out_path}")
    print(f"Crop area lost: {res.crop_area_lost_pct:.2f}% | Time: {res.timings['total_sec']:.2f}s ({res.timings['processing_fps']:.1f} FPS)")

    if args.side_by_side:
        sbs_path = out_path.with_name(out_path.stem + "_side_by_side.mp4")
        save_side_by_side_video(res.original_frames, res.stabilized_frames, res.metadata.fps, sbs_path)
        print(f"Saved side-by-side comparison to: {sbs_path}")

    if args.plot_trajectory:
        traj_path = out_path.with_name(out_path.stem + "_trajectory.png")
        save_trajectory_plot(res.raw_trajectory, res.smoothed_trajectory, res.metadata.fps, traj_path)
        print(f"Saved trajectory plot to: {traj_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Classical Computer Vision-Based Video Stabilization"
    )
    sub = parser.add_subparsers(dest="command")

    p_exp = sub.add_parser("experiments", help="Run academic experiments (1-4 or all)")
    p_exp.add_argument(
        "--only",
        choices=["1", "2", "3", "4", "all"],
        default="all",
        help="Which experiment to run (default: all)",
    )

    p_stab = sub.add_parser("stabilize", help="Stabilize a single video file")
    p_stab.add_argument("--input", required=True, help="Input shaky video path")
    p_stab.add_argument("--output", required=True, help="Output stabilized video path")
    p_stab.add_argument("--method", choices=["none", "moving_average", "gaussian"], default="gaussian")
    p_stab.add_argument("--window", type=int, default=15)
    p_stab.add_argument("--crop-mode", choices=["none", "fixed", "adaptive"], default="adaptive")
    p_stab.add_argument("--crop-ratio", type=float, default=0.05)
    p_stab.add_argument("--border-mode", choices=["black", "replicate"], default="replicate")
    p_stab.add_argument("--side-by-side", action="store_true")
    p_stab.add_argument("--plot-trajectory", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Run the NUS benchmark (Cropping/Distortion/Stability)")
    p_bench.add_argument("--dataset-dir", default="data/nus", help="Folder with one sub-folder per category")
    p_bench.add_argument("--out-dir", default="outputs/metrics/nus")
    p_bench.add_argument("--method", choices=["moving_average", "gaussian"], default="gaussian")
    p_bench.add_argument("--window", type=int, default=15)
    p_bench.add_argument("--crop-mode", choices=["none", "fixed", "adaptive"], default="adaptive")
    p_bench.add_argument("--max-crop-ratio", type=float, default=0.12)
    p_bench.add_argument("--border-mode", choices=["black", "replicate"], default="replicate")
    p_bench.add_argument("--exclude", nargs="*", default=[], help="Skip paths containing these substrings")
    p_bench.add_argument("--limit", type=int, default=None, help="Only the first N videos (quick test)")
    p_bench.add_argument("--workers", type=int, default=1, help="Parallel worker processes")
    p_bench.add_argument("--external", nargs="*", default=[], metavar="NAME=DIR",
                         help="Also score another method's released outputs (same relative paths)")

    args = parser.parse_args()
    if args.command == "stabilize":
        run_single_video(args)
    elif args.command == "benchmark":
        from experiments.benchmark_nus import run_nus_benchmark

        cfg = StabilizerConfig(
            smoothing_method=args.method, window_size=args.window, crop_mode=args.crop_mode,
            max_adaptive_crop_ratio=args.max_crop_ratio, border_mode=args.border_mode,
        )
        run_nus_benchmark(
            dataset_dir=args.dataset_dir, out_dir=args.out_dir, config=cfg,
            exclude=args.exclude, limit=args.limit, workers=args.workers,
            external_methods=dict(e.split("=", 1) for e in args.external),
        )
    else:
        only = getattr(args, "only", "all")
        if only == "1":
            run_experiment_1()
        elif only == "2":
            run_experiment_2()
        elif only == "3":
            run_experiment_3()
        elif only == "4":
            run_experiment_4()
        else:
            run_all_experiments()


if __name__ == "__main__":
    main()
