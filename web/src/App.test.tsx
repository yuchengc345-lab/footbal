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
      explanation: "基準模型先使用球隊實力先驗，再交由戰術調整層修正。",
    },
    adjustments: [
      {
        direction: "decrease",
        magnitude: 0.08,
        confidence: "medium",
        reason: "決賽節奏偏謹慎，降低開局進球期望。",
        evidence: ["手動備註提到決賽可能偏謹慎。"],
      },
    ],
    summary: "Argentina vs France：本場總進球概率分布的峰值約落在 2 球。",
    confidence: "medium",
    key_factors: ["決賽謹慎節奏可能降低開局冒險程度。"],
    risks: ["目前可用公開來源較少。"],
    sources: [
      {
        url: "manual://user-notes",
        title: "手動比賽備註",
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

    await user.type(screen.getByLabelText("球隊 A"), "Argentina");
    await user.type(screen.getByLabelText("球隊 B"), "France");
    await user.type(screen.getByLabelText("比賽日期"), "2026-06-20");
    await user.type(screen.getByLabelText("賽事"), "World Cup");
    await user.type(screen.getByLabelText("手動備註"), "Final could start cautiously.");
    await user.click(screen.getByRole("button", { name: "開始分析" }));

    expect(await screen.findByText("總進球概率")).toBeInTheDocument();
    expect(screen.getByText("2 球")).toBeInTheDocument();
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
    expect(screen.getByText("預期總進球：2.42")).toBeInTheDocument();
    expect(screen.getByText("基準模型先使用球隊實力先驗，再交由戰術調整層修正。")).toBeInTheDocument();
    expect(screen.getByText("降低 · 8.0% · 信心中")).toBeInTheDocument();
    expect(screen.getByText("決賽節奏偏謹慎，降低開局進球期望。")).toBeInTheDocument();
    expect(screen.getByText("手動備註提到決賽可能偏謹慎。")).toBeInTheDocument();
  });
});
