import "@testing-library/jest-dom/vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { analyzeMatch } from "./api";
import { App } from "./App";

vi.mock("./api", () => ({
  analyzeMatch: vi.fn(async () => ({
    analysis_id: "analysis-1",
    status: "completed",
    match: {
      team_a: "Argentina",
      team_b: "France",
      match_date: "2026-06-20",
      competition: "World Cup",
      market_line: null,
      source_urls: [],
      manual_notes: "Final could start cautiously.",
    },
    probabilities: {
      goals_0: 0.08,
      goals_1: 0.22,
      goals_2: 0.29,
      goals_3: 0.23,
      goals_4: 0.12,
      goals_5_plus: 0.06,
    },
    baseline: {
      expected_total_goals: 2.42,
      probabilities: {
        goals_0: 0.09,
        goals_1: 0.21,
        goals_2: 0.28,
        goals_3: 0.24,
        goals_4: 0.12,
        goals_5_plus: 0.06,
      },
      explanation: "Baseline uses team-strength priors before tactical adjustments.",
    },
    adjustments: [
      {
        direction: "decrease",
        magnitude: 0.08,
        confidence: "medium",
        reason: "Cautious final tempo lowers the early goal expectation.",
        evidence: ["Manual notes mention a cautious final."],
      },
    ],
    summary: "Argentina vs France: estimated total-goals distribution peaks around 2 goals.",
    confidence: "medium",
    key_factors: ["Cautious final may reduce early risk-taking."],
    risks: ["Only one public source was available."],
    sources: [
      {
        url: "manual://user-notes",
        title: "Manual match notes",
        summary: "notes",
        confidence: "medium",
      },
    ],
    data_gaps: [],
  })),
}));

describe("App", () => {
  it("submits match input and renders probability distribution", async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.type(screen.getByLabelText("Team A"), "Argentina");
    await user.type(screen.getByLabelText("Team B"), "France");
    await user.type(screen.getByLabelText("Match date"), "2026-06-20");
    await user.type(screen.getByLabelText("Competition"), "World Cup");
    await user.type(screen.getByLabelText("Manual notes"), "Final could start cautiously.");
    await user.click(screen.getByRole("button", { name: "Analyze match" }));

    expect(await screen.findByText("總進球概率")).toBeInTheDocument();
    expect(screen.getByText("2 goals")).toBeInTheDocument();
    expect(screen.getByText("29.0%")).toBeInTheDocument();
    expect(analyzeMatch).toHaveBeenCalledWith({
      team_a: "Argentina",
      team_b: "France",
      match_date: "2026-06-20",
      competition: "World Cup",
      manual_notes: "Final could start cautiously.",
    });
    expect(screen.getByText("模型推理")).toBeInTheDocument();
    expect(screen.getByText("Argentina vs France")).toBeInTheDocument();
    expect(screen.getByText("Expected total goals: 2.42")).toBeInTheDocument();
    expect(screen.getByText("Baseline uses team-strength priors before tactical adjustments.")).toBeInTheDocument();
    expect(screen.getByText("decrease · 8.0% · medium")).toBeInTheDocument();
    expect(screen.getByText("Cautious final tempo lowers the early goal expectation.")).toBeInTheDocument();
    expect(screen.getByText("Manual notes mention a cautious final.")).toBeInTheDocument();
  });
});
