export interface VideoMeta {
  available: boolean;
  width?: number;
  height?: number;
  fps?: number;
  frame_count?: number;
  duration_sec?: number;
}

export interface MetricRow {
  Experiment: string;
  Method: string;
  Window: number;
  InterFrame_Motion_Median_px: number;
  InterFrame_Motion_Mean_px?: number | null;
  Traj_Smoothness_Trans_RMS_px: number;
  Traj_Smoothness_Rot_RMS_deg: number;
  Obs_Traj_Smoothness_Trans_RMS_px?: number | null;
  PSNR_dB: number | string;
  SSIM: number | string;
  Cropping_Area_Lost_pct: number;
  Total_Time_sec: number;
  Time_per_Frame_ms: number;
  Processing_FPS?: number | string | null;
  Mean_RANSAC_Inlier_Ratio_pct?: number | null;
  Residual_XY_RMSE_px?: number | null;
  Residual_Rot_RMSE_deg?: number | null;
}

export interface ParallaxModelRow {
  Model: string;
  Mean_Inlier_Ratio_pct: number;
  Min_Inlier_Ratio_pct: number;
  Std_Inlier_Ratio_pct: number;
  Cropping_Area_Lost_pct: number;
}

export interface MotionAccuracyRow {
  Metric: string;
  MAE: number;
  RMSE: number;
}

export interface ExperimentData {
  id: string;
  title: string;
  category: string;
  dataset: string;
  description: string;
  caption: string;
  primary_method: string;
  video_meta: VideoMeta;
  videos: {
    original: string | null;
    gaussian: string | null;
    moving_average: string | null;
    reference?: string | null;
  };
  visualizations: Record<string, string | null>;
  thumbnail: string | null;
  metrics: MetricRow[];
  parallax_model_comparison?: ParallaxModelRow[];
  motion_accuracy?: MotionAccuracyRow[];
}

export interface StageOutputsPayload {
  rep_frame_idx: number;
  detected_count: number;
  tracked_count: number;
  inlier_count: number;
  inlier_ratio_pct: number;
  corr_dx_px: number;
  corr_dy_px: number;
  corr_da_deg: number;
  crop_area_lost_pct: number;
  images: Record<string, string>;
}

export interface ImplementationCodeFile {
  filename: string;
  path: string;
  summary: string;
  code: string;
}

export interface FairComparisonRow {
  Experiment: string;
  Sequence: string;
  Orig_IFM_px: number;
  Ours_IFM_px: number;
  DJI_Osmo_Ref_IFM_px: number;
  Orig_Smooth_Trans_RMS: number;
  Ours_Smooth_Trans_RMS: number;
  DJI_Osmo_Ref_Smooth_Trans_RMS: number;
  Orig_Smooth_Rot_RMS: number;
  Ours_Smooth_Rot_RMS: number;
  DJI_Osmo_Ref_Smooth_Rot_RMS: number;
  Ours_Crop_Lost_pct: number;
  Ours_FPS: number;
}

export interface NusComparisonRow {
  method: string;
  type: string;
  cropping_ratio: number;
  distortion: number;
  stability: number;
  source: string;
}

export interface NusCategoryRow {
  method: string;
  category: string;
  cropping_ratio: number;
  distortion: number;
  stability: number;
  videos: number;
}

export interface PresentationManifest {
  experiments: ExperimentData[];
  nus?: { comparison: NusComparisonRow[]; by_category: NusCategoryRow[] };
  fair_comparison?: FairComparisonRow[];
  default_pipeline_demo?: LiveStabilizeResponse | null;
  implementation_codes?: ImplementationCodeFile[];
  extras: {
    slide05_grayscale_vs_corners: string | null;
    slide09_warp_and_crop: string | null;
  };
}

export interface LiveStabilizeResponse {
  job_id: string;
  original_url: string;
  stabilized_url: string;
  download_url: string;
  trajectory_plot_url?: string;
  metadata: {
    filename: string;
    width: number;
    height: number;
    fps: number;
    frame_count: number;
    duration_sec: number;
  };
  metrics: {
    raw_smoothness_rms: number;
    stabilized_smoothness_rms: number;
    smoothness_improvement_pct: number;
    crop_area_lost_pct: number;
    processing_time_sec: number;
    processing_fps: number;
  };
  stages?: StageOutputsPayload;
}
