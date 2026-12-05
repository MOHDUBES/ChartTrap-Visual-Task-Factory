export type { ThemeId } from "@/lib/themes";

export interface ModelPredictionSummary {
  answer: string;
  is_correct: boolean;
}

export interface DifficultyKnobs {
  truncated_y_axis: boolean;
  log_scale: boolean;
  dual_axis: boolean;
  rotated_labels: boolean;
  similar_palette: boolean;
  far_legend: boolean;
  gridlines_on: boolean;
  data_labels_on: boolean;
  noise_blur_jpeg: boolean;
  small_font: boolean;
  num_series: number;
  difficulty_score: number;
  difficulty_tier: "easy" | "medium" | "hard";
}

export interface VerificationRecord {
  sufficiency_passed: boolean;
  sufficiency_reasons: string[];
  ambiguity_passed: boolean;
  ambiguity_reasons: string[];
  spec_rederivation_passed: boolean;
  spec_rederivation_value: number | string | string[] | null;
  pixel_check_applicable: boolean;
  pixel_check_passed: boolean | null;
  pixel_check_measured_error_rel: number | null;
  pixel_check_details: string;
}

export interface TaskItem {
  id: string;
  image_path: string;
  domain: string;
  chart_type: string;
  question_type: string;
  question: string;
  answer: number | string | string[];
  answer_display: string;
  answer_type: "numeric" | "string" | "rank_list";
  tolerance: number;
  knobs: DifficultyKnobs;
  active_traps: string[];
  visual_trap_note: string;
  verification: VerificationRecord;
  model_predictions: Record<string, ModelPredictionSummary>;
}

export interface FailureCase {
  id: string;
  image_path: string;
  chart_type: string;
  question_type: string;
  question: string;
  gold_answer: string;
  difficulty_tier: string;
  active_traps: string[];
  visual_trap_note: string;
  miss_count: number;
  model_predictions: Record<string, ModelPredictionSummary>;
}

export interface LeaderboardRow {
  model: string;
  provider: string;
  is_dry_run: boolean;
  n: number;
  correct: number;
  accuracy: number;
  ci_low: number;
  ci_high: number;
  avg_latency_ms: number;
  total_tokens: number;
  cost_usd: number;
}

export interface GroupStat {
  n: number;
  correct: number;
  accuracy: number;
  ci_low: number;
  ci_high: number;
}

export interface KnobStat {
  on_n: number;
  on_accuracy: number;
  on_ci_low: number;
  on_ci_high: number;
  off_n: number;
  off_accuracy: number;
  delta: number;
}

export interface ResultsPayload {
  meta: {
    total_tasks: number;
    models: string[];
    is_dry_run: boolean;
    chart_types: string[];
    question_types: string[];
  };
  validation: {
    seed: number;
    target_n: number;
    attempted: number;
    accepted: number;
    rejected: number;
    pass_rate_pct: number;
    rejection_reasons: Record<string, number>;
    spot_check_csv: string;
    pixel_checked_count: number;
    pixel_passed_count: number;
    validated_tasks: number;
    spec_rederivation_passed: number;
  };
  leaderboard: LeaderboardRow[];
  by_chart_type: Record<string, Record<string, GroupStat>>;
  by_question_type: Record<string, Record<string, GroupStat>>;
  by_knob: Record<string, Record<string, KnobStat>>;
  by_tier: Record<string, Record<string, GroupStat>>;
  failure_gallery: FailureCase[];
  tasks: TaskItem[];
}
