import type { AnalysisResult, AnalyzeMatchPayload } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:8000";

export async function analyzeMatch(payload: AnalyzeMatchPayload): Promise<AnalysisResult> {
  const response = await fetch(`${API_BASE}/analyze-match`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`Analysis failed with status ${response.status}`);
  }

  return response.json();
}
