export type ProviderName = "minimax" | "qwen" | "mock";

export interface ProviderMeta {
  key: ProviderName;
  label: string;
  supports_vision: boolean;
  default_model: string;
  configured: boolean;
}

export interface TaskItem {
  parent_goal: string;
  task_name: string;
  execution_date: string;
  acceptance_criteria: string;
  task_type: "strategic" | "routine";
}

export interface TaskGenerationResponse {
  provider: ProviderName;
  model: string;
  source_mode: string;
  strategy_summary: string;
  tasks: TaskItem[];
}

export interface VerificationResult {
  task_name: string;
  status: "completed" | "blocked" | "delayed" | "pending";
  evidence_verified: boolean;
  quality_level: "excellent" | "standard" | "substandard";
  feedback: string;
  next_action?: string | null;
  task_type: "strategic" | "routine";
}

export interface ReportSubmissionResponse {
  provider: ProviderName;
  model: string;
  blocking_issue?: string | null;
  blocking_reason?: string | null;
  parsed_summary: string;
  results: VerificationResult[];
}

export interface TaskScore {
  task_name: string;
  value_score: number;
  strategy_factor: number;
  quality_factor: number;
  timeliness_factor: number;
  diagnosis: string;
}

export interface LeaderboardEntry {
  rank: number;
  employee_name: string;
  role: string;
  total_score: number;
  diagnosis_tag: string;
  highlights: string;
}

export interface ScoreboardResponse {
  rules: {
    baseline_score: number;
    weights: {
      strategy_weight: number;
      quality_weight: number;
      timeliness_weight: number;
    };
    strategy_factors: Record<string, number>;
    quality_factors: Record<string, number>;
    timeliness_factors: Record<string, number>;
  };
  task_scores: TaskScore[];
  leaderboard: LeaderboardEntry[];
}

