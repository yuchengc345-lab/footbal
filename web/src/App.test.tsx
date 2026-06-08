import "@testing-library/jest-dom/vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { App } from "./App";

vi.mock("./api", () => ({
  analyzeMatch: vi.fn(async () => ({
    analysis_id: "analysis-1",
    status: "completed",
    probabilities: {
      goals_0: 0.08,
      goals_1: 0.22,
      goals_2: 0.29,
      goals_3: 0.23,
      goals_4: 0.12,
      goals_5_plus: 0.06,
    },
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
    await user.click(screen.getByRole("button", { name: "Analyze match" }));

    expect(await screen.findByText("總進球概率")).toBeInTheDocument();
    expect(screen.getByText("2 goals")).toBeInTheDocument();
    expect(screen.getByText("29.0%")).toBeInTheDocument();
  });
});
