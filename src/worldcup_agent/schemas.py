from __future__ import annotations

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator


Probability = Annotated[float, Field(ge=0.0, le=1.0)]
Confidence = Literal["low", "medium", "high"]
AnalysisStatus = Literal["completed", "baseline_only", "failed"]
FactType = Literal[
    "likely_lineup",
    "confirmed_lineup",
    "injury",
    "suspension",
    "recent_form",
    "tactical_setup",
    "tempo",
    "rotation",
    "competition_stage",
    "weather",
    "venue",
]


class AnalysisRequest(BaseModel):
    team_a: str = Field(min_length=1)
    team_b: str = Field(min_length=1)
    match_date: date
    competition: str = Field(min_length=1)
    market_line: float | None = None
    source_urls: list[HttpUrl] = Field(default_factory=list)
    manual_notes: str | None = None

    @field_validator("team_a", "team_b", "competition", mode="before")
    @classmethod
    def strip_text(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class GoalProbabilities(BaseModel):
    goals_0: Probability
    goals_1: Probability
    goals_2: Probability
    goals_3: Probability
    goals_4: Probability
    goals_5_plus: Probability

    @model_validator(mode="after")
    def validate_total(self) -> "GoalProbabilities":
        total = sum(self.as_list())
        if abs(total - 1.0) > 0.001:
            raise ValueError(f"goal probabilities must sum to 1.0, got {total:.4f}")
        return self

    def as_list(self) -> list[float]:
        return [
            self.goals_0,
            self.goals_1,
            self.goals_2,
            self.goals_3,
            self.goals_4,
            self.goals_5_plus,
        ]


class SourceRecord(BaseModel):
    url: str
    title: str
    retrieved_at: str
    source_type: str
    summary: str
    confidence: Confidence


class FootballFact(BaseModel):
    fact_type: FactType
    team: str | None = None
    description: str
    source_url: str
    confidence: Confidence


class MatchFeatures(BaseModel):
    attack_strength_a: float = 1.0
    attack_strength_b: float = 1.0
    defense_strength_a: float = 1.0
    defense_strength_b: float = 1.0
    tempo_modifier: float = 0.0
    lineup_modifier: float = 0.0
    competition_modifier: float = 0.0
    data_completeness: float = 0.5
    source_conflict_level: float = 0.0
    notes: list[str] = Field(default_factory=list)


class BaselineResult(BaseModel):
    expected_total_goals: float
    probabilities: GoalProbabilities
    explanation: str


class AdjustmentItem(BaseModel):
    direction: Literal["increase", "decrease", "reshape"]
    magnitude: float = Field(ge=0.0, le=0.35)
    reason: str
    evidence: list[str] = Field(default_factory=list)
    confidence: Confidence


class AnalysisResult(BaseModel):
    analysis_id: str
    status: AnalysisStatus
    match: AnalysisRequest
    probabilities: GoalProbabilities
    summary: str
    confidence: Confidence
    key_factors: list[str]
    risks: list[str]
    sources: list[SourceRecord]
    baseline: BaselineResult
    adjustments: list[AdjustmentItem]
    data_gaps: list[str]
