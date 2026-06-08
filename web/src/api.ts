import type { AnalysisResult, AnalyzeMatchPayload } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:8000";

export async function analyzeMatch(payload: AnalyzeMatchPayload): Promise<AnalysisResult> {
  const response = await fetch(`${API_BASE}/analyze-match`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(await getErrorMessage(response));
  }

  return response.json();
}

async function getErrorMessage(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown };
    if (typeof body.detail === "string") {
      return body.detail;
    }

    if (Array.isArray(body.detail)) {
      const messages = body.detail
        .map((item) => {
          if (typeof item === "string") {
            return item;
          }
          if (item && typeof item === "object" && "msg" in item) {
            return String(item.msg);
          }
          return null;
        })
        .filter(Boolean)
        .join("; ");
      if (messages) {
        return messages;
      }
    }
  } catch {
    // Fall through to the status-based message.
  }

  return `Analysis failed with status ${response.status}`;
}
