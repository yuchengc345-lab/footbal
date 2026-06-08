export type GoalProbabilities = {
  goals_0: number;
  goals_1: number;
  goals_2: number;
  goals_3: number;
  goals_4: number;
  goals_5_plus: number;
};

export type SourceRecord = {
  url: string;
  title: string;
  retrieved_at?: string;
  source_type?: string;
  summary: string;
  confidence: string;
};

export type AnalysisRequest = {
  team_a: string;
  team_b: string;
  match_date: string;
  competition: string;
  market_line?: number | null;
  source_urls?: string[];
  manual_notes?: string | null;
};

export type BaselineResult = {
  expected_total_goals: number;
  probabilities: GoalProbabilities;
  explanation: string;
};

export type AdjustmentItem = {
  direction: "increase" | "decrease" | "reshape";
  magnitude: number;
  reason: string;
  evidence: string[];
  confidence: "low" | "medium" | "high";
};

export type AnalysisResult = {
  analysis_id: string;
  status: string;
  match: AnalysisRequest;
  probabilities: GoalProbabilities;
  summary: string;
  confidence: "low" | "medium" | "high";
  key_factors: string[];
  risks: string[];
  sources: SourceRecord[];
  baseline: BaselineResult;
  adjustments: AdjustmentItem[];
  data_gaps: string[];
};

export type AnalyzeMatchPayload = {
  team_a: string;
  team_b: string;
  match_date: string;
  competition: string;
  market_line?: number;
  manual_notes?: string;
};
