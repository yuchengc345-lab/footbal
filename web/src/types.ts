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

export type AnalysisResult = {
  analysis_id: string;
  status: string;
  probabilities: GoalProbabilities;
  summary: string;
  confidence: "low" | "medium" | "high";
  key_factors: string[];
  risks: string[];
  sources: SourceRecord[];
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
