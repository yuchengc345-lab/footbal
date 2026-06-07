# World Cup Match Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local API + Web UI MVP that analyzes one football match and returns a traceable total-goals probability distribution for `0`, `1`, `2`, `3`, `4`, and `5+`.

**Architecture:** The backend is a Python FastAPI service with a modular pipeline: schemas, source collection/extraction, feature building, baseline model, constrained LLM adjustments, report composition, and API routes. The frontend is a React/Vite single-page app that submits one match, displays the probability distribution first, and exposes detailed reasoning, sources, risks, and data gaps below.

**Tech Stack:** Python 3.11+, FastAPI, Pydantic v2, pytest, httpx, React, Vite, TypeScript, Vitest.

---

## File Structure

Backend:

- `pyproject.toml` defines Python package metadata and dependencies.
- `src/worldcup_agent/__init__.py` marks the backend package.
- `src/worldcup_agent/schemas.py` owns request, result, source, feature, baseline, and adjustment models.
- `src/worldcup_agent/search.py` owns query generation and the search-provider interface.
- `src/worldcup_agent/extract.py` owns source-snippet to structured-football-fact extraction.
- `src/worldcup_agent/features.py` turns extracted facts into model features.
- `src/worldcup_agent/model.py` owns Poisson baseline, probability normalization, and constrained adjustment application.
- `src/worldcup_agent/report.py` composes the final analysis response.
- `src/worldcup_agent/pipeline.py` orchestrates the end-to-end match analysis.
- `src/worldcup_agent/api.py` exposes FastAPI routes.
- `tests/fixtures/source_snippets.py` stores deterministic source snippets.
- `tests/test_*.py` cover each backend module.

Frontend:

- `web/package.json` defines frontend dependencies and scripts.
- `web/index.html` is the Vite entry HTML.
- `web/src/main.tsx` mounts the app.
- `web/src/App.tsx` owns the single-page match analysis UI.
- `web/src/api.ts` owns the API client.
- `web/src/types.ts` mirrors backend response types.
- `web/src/App.test.tsx` covers form and result rendering.
- `web/src/styles.css` owns the restrained dashboard-like visual styling.

Operations:

- `README.md` explains local setup and run commands.
- `start-api-local.sh` starts the FastAPI app.
- `start-webui-local.sh` starts the Vite app.

---

### Task 1: Backend Project Skeleton And Schemas

**Files:**
- Create: `pyproject.toml`
- Create: `src/worldcup_agent/__init__.py`
- Create: `src/worldcup_agent/schemas.py`
- Create: `tests/test_schemas.py`

- [ ] **Step 1: Create the backend package metadata**

Create `pyproject.toml`:

```toml
[project]
name = "worldcup-agent"
version = "0.1.0"
description = "Local AI agent for football match total-goals analysis"
requires-python = ">=3.11"
dependencies = [
  "fastapi>=0.115.0",
  "httpx>=0.27.0",
  "pydantic>=2.8.0",
  "uvicorn[standard]>=0.30.0"
]

[project.optional-dependencies]
dev = [
  "pytest>=8.2.0",
  "pytest-asyncio>=0.23.0"
]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
```

- [ ] **Step 2: Create the package marker**

Create `src/worldcup_agent/__init__.py`:

```python
"""World Cup match analysis agent."""

__all__ = ["__version__"]

__version__ = "0.1.0"
```

- [ ] **Step 3: Write failing schema tests**

Create `tests/test_schemas.py`:

```python
from datetime import date

import pytest
from pydantic import ValidationError

from worldcup_agent.schemas import (
    AnalysisRequest,
    GoalProbabilities,
    SourceRecord,
)


def test_analysis_request_accepts_minimum_match_input():
    request = AnalysisRequest(
        team_a="Argentina",
        team_b="France",
        match_date=date(2026, 6, 20),
        competition="World Cup",
    )

    assert request.team_a == "Argentina"
    assert request.team_b == "France"
    assert request.source_urls == []
    assert request.manual_notes is None


def test_goal_probabilities_must_sum_to_one():
    probabilities = GoalProbabilities(
        goals_0=0.08,
        goals_1=0.22,
        goals_2=0.29,
        goals_3=0.23,
        goals_4=0.12,
        goals_5_plus=0.06,
    )

    assert probabilities.as_list() == [0.08, 0.22, 0.29, 0.23, 0.12, 0.06]


def test_goal_probabilities_reject_invalid_total():
    with pytest.raises(ValidationError):
        GoalProbabilities(
            goals_0=0.1,
            goals_1=0.2,
            goals_2=0.3,
            goals_3=0.4,
            goals_4=0.1,
            goals_5_plus=0.1,
        )


def test_source_record_requires_url_and_title():
    source = SourceRecord(
        url="https://example.com/preview",
        title="Argentina vs France preview",
        retrieved_at="2026-06-08T10:00:00Z",
        source_type="match_preview",
        summary="Preview discusses likely lineups and tactical tempo.",
        confidence="medium",
    )

    assert source.source_type == "match_preview"
    assert source.confidence == "medium"
```

- [ ] **Step 4: Run tests to verify they fail**

Run:

```bash
pytest tests/test_schemas.py -v
```

Expected: FAIL with `ModuleNotFoundError` or missing model classes.

- [ ] **Step 5: Implement schemas**

Create `src/worldcup_agent/schemas.py`:

```python
from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator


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

    @field_validator("team_a", "team_b", "competition")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class GoalProbabilities(BaseModel):
    goals_0: float
    goals_1: float
    goals_2: float
    goals_3: float
    goals_4: float
    goals_5_plus: float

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
```

- [ ] **Step 6: Run schema tests**

Run:

```bash
pytest tests/test_schemas.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit**

```bash
git add pyproject.toml src/worldcup_agent/__init__.py src/worldcup_agent/schemas.py tests/test_schemas.py
git commit -m "feat: add backend schemas"
```

---

### Task 2: Deterministic Baseline Goal Model

**Files:**
- Create: `src/worldcup_agent/model.py`
- Create: `tests/test_model.py`

- [ ] **Step 1: Write failing baseline tests**

Create `tests/test_model.py`:

```python
import pytest

from worldcup_agent.model import (
    apply_adjustments,
    build_baseline_distribution,
    poisson_total_goals,
)
from worldcup_agent.schemas import AdjustmentItem, MatchFeatures


def test_poisson_total_goals_returns_six_buckets_that_sum_to_one():
    probabilities = poisson_total_goals(2.4)

    assert len(probabilities) == 6
    assert sum(probabilities) == pytest.approx(1.0)
    assert probabilities[2] > probabilities[0]


def test_baseline_distribution_uses_feature_modifiers():
    features = MatchFeatures(
        attack_strength_a=1.2,
        attack_strength_b=1.1,
        defense_strength_a=0.95,
        defense_strength_b=1.05,
        tempo_modifier=0.1,
        lineup_modifier=-0.05,
        competition_modifier=-0.05,
        data_completeness=0.8,
    )

    baseline = build_baseline_distribution(features)

    assert 1.8 <= baseline.expected_total_goals <= 3.2
    assert sum(baseline.probabilities.as_list()) == pytest.approx(1.0)
    assert "Poisson-style" in baseline.explanation


def test_apply_adjustments_caps_total_shift():
    features = MatchFeatures()
    baseline = build_baseline_distribution(features)
    adjustments = [
        AdjustmentItem(
            direction="increase",
            magnitude=0.35,
            reason="Aggressive tactical matchup",
            evidence=["source-a"],
            confidence="medium",
        ),
        AdjustmentItem(
            direction="increase",
            magnitude=0.35,
            reason="Key defender missing",
            evidence=["source-b"],
            confidence="high",
        ),
    ]

    adjusted = apply_adjustments(baseline, adjustments, max_total_shift=0.45)

    assert adjusted.expected_total_goals == pytest.approx(
        baseline.expected_total_goals + 0.45
    )
    assert sum(adjusted.probabilities.as_list()) == pytest.approx(1.0)
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
pytest tests/test_model.py -v
```

Expected: FAIL because `worldcup_agent.model` does not exist.

- [ ] **Step 3: Implement the baseline model**

Create `src/worldcup_agent/model.py`:

```python
from __future__ import annotations

import math

from worldcup_agent.schemas import AdjustmentItem, BaselineResult, GoalProbabilities, MatchFeatures


def poisson_total_goals(expected_goals: float) -> list[float]:
    expected_goals = max(0.2, min(expected_goals, 5.5))
    buckets = []
    for goals in range(5):
        probability = math.exp(-expected_goals) * (expected_goals**goals) / math.factorial(goals)
        buckets.append(probability)
    buckets.append(max(0.0, 1.0 - sum(buckets)))
    return _normalize(buckets)


def build_baseline_distribution(features: MatchFeatures) -> BaselineResult:
    base_total = 2.35
    attacking_component = ((features.attack_strength_a + features.attack_strength_b) / 2.0 - 1.0) * 0.8
    defensive_component = ((features.defense_strength_a + features.defense_strength_b) / 2.0 - 1.0) * 0.5
    expected_total = (
        base_total
        + attacking_component
        + defensive_component
        + features.tempo_modifier
        + features.lineup_modifier
        + features.competition_modifier
    )
    expected_total = max(0.8, min(expected_total, 4.2))
    probabilities = _to_goal_probabilities(poisson_total_goals(expected_total))
    return BaselineResult(
        expected_total_goals=round(expected_total, 3),
        probabilities=probabilities,
        explanation=(
            "Poisson-style baseline using team strength, tempo, lineup, "
            "and competition modifiers."
        ),
    )


def apply_adjustments(
    baseline: BaselineResult,
    adjustments: list[AdjustmentItem],
    max_total_shift: float = 0.45,
) -> BaselineResult:
    raw_shift = 0.0
    for adjustment in adjustments:
        if adjustment.direction == "increase":
            raw_shift += adjustment.magnitude
        elif adjustment.direction == "decrease":
            raw_shift -= adjustment.magnitude

    capped_shift = max(-max_total_shift, min(max_total_shift, raw_shift))
    adjusted_expected = max(0.8, min(4.2, baseline.expected_total_goals + capped_shift))
    return BaselineResult(
        expected_total_goals=round(adjusted_expected, 3),
        probabilities=_to_goal_probabilities(poisson_total_goals(adjusted_expected)),
        explanation=f"{baseline.explanation} Adjusted by {capped_shift:+.3f} goals.",
    )


def _normalize(values: list[float]) -> list[float]:
    total = sum(values)
    if total <= 0:
        return [1.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    normalized = [value / total for value in values]
    normalized[-1] += 1.0 - sum(normalized)
    return normalized


def _to_goal_probabilities(values: list[float]) -> GoalProbabilities:
    rounded = [round(value, 6) for value in values]
    rounded[-1] = round(1.0 - sum(rounded[:-1]), 6)
    return GoalProbabilities(
        goals_0=rounded[0],
        goals_1=rounded[1],
        goals_2=rounded[2],
        goals_3=rounded[3],
        goals_4=rounded[4],
        goals_5_plus=rounded[5],
    )
```

- [ ] **Step 4: Run model tests**

Run:

```bash
pytest tests/test_model.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/worldcup_agent/model.py tests/test_model.py
git commit -m "feat: add deterministic goal baseline"
```

---

### Task 3: Source Collection, Extraction, And Feature Building

**Files:**
- Create: `src/worldcup_agent/search.py`
- Create: `src/worldcup_agent/extract.py`
- Create: `src/worldcup_agent/features.py`
- Create: `tests/fixtures/source_snippets.py`
- Create: `tests/test_sources_and_features.py`

- [ ] **Step 1: Write deterministic fixture snippets**

Create `tests/fixtures/source_snippets.py`:

```python
ARGENTINA_FRANCE_PREVIEW = """
Argentina vs France preview: Argentina are expected to start Messi and Alvarez in attack.
France may miss a starting central defender through injury, which could weaken their defensive line.
Both teams have strong attacking form, but the final is expected to start cautiously.
"""

SPAIN_GERMANY_PREVIEW = """
Spain vs Germany tactical preview: Spain are likely to control possession with a slower tempo.
Germany's wide press can create transition chances. No major attacking injuries are reported.
"""
```

- [ ] **Step 2: Write failing source and feature tests**

Create `tests/test_sources_and_features.py`:

```python
from datetime import date

from tests.fixtures.source_snippets import ARGENTINA_FRANCE_PREVIEW
from worldcup_agent.extract import extract_facts_from_snippet
from worldcup_agent.features import build_features
from worldcup_agent.schemas import AnalysisRequest
from worldcup_agent.search import build_search_queries


def test_build_search_queries_include_lineup_injury_and_preview_terms():
    request = AnalysisRequest(
        team_a="Argentina",
        team_b="France",
        match_date=date(2026, 6, 20),
        competition="World Cup",
    )

    queries = build_search_queries(request)

    assert "Argentina France predicted lineup" in queries
    assert "Argentina injury news" in queries
    assert "France injury news" in queries
    assert "Argentina France match preview" in queries


def test_extract_facts_from_snippet_preserves_source_url():
    facts = extract_facts_from_snippet(
        snippet=ARGENTINA_FRANCE_PREVIEW,
        source_url="https://example.com/argentina-france-preview",
        team_a="Argentina",
        team_b="France",
    )

    descriptions = [fact.description for fact in facts]
    assert any("central defender" in description for description in descriptions)
    assert all(fact.source_url == "https://example.com/argentina-france-preview" for fact in facts)


def test_build_features_reflects_injury_and_cautious_final():
    facts = extract_facts_from_snippet(
        snippet=ARGENTINA_FRANCE_PREVIEW,
        source_url="https://example.com/argentina-france-preview",
        team_a="Argentina",
        team_b="France",
    )

    features = build_features(facts, team_a="Argentina", team_b="France")

    assert features.lineup_modifier > 0
    assert features.competition_modifier < 0
    assert features.data_completeness >= 0.5
    assert any("defender" in note for note in features.notes)
```

- [ ] **Step 3: Run tests to verify they fail**

Run:

```bash
pytest tests/test_sources_and_features.py -v
```

Expected: FAIL because source and feature modules do not exist.

- [ ] **Step 4: Implement search query generation**

Create `src/worldcup_agent/search.py`:

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from worldcup_agent.schemas import AnalysisRequest, SourceRecord


class SearchProvider(Protocol):
    def search(self, query: str, limit: int = 5) -> list[SourceRecord]:
        """Return public search results for a query."""


@dataclass
class StaticSearchProvider:
    sources: list[SourceRecord]

    def search(self, query: str, limit: int = 5) -> list[SourceRecord]:
        return self.sources[:limit]


def build_search_queries(request: AnalysisRequest) -> list[str]:
    teams = f"{request.team_a} {request.team_b}"
    return [
        f"{teams} predicted lineup",
        f"{request.team_a} injury news",
        f"{request.team_b} injury news",
        f"{teams} match preview",
        f"{teams} probable XI",
        f"{teams} tactical preview",
    ]
```

- [ ] **Step 5: Implement snippet extraction**

Create `src/worldcup_agent/extract.py`:

```python
from __future__ import annotations

from worldcup_agent.schemas import FootballFact


def extract_facts_from_snippet(
    snippet: str,
    source_url: str,
    team_a: str,
    team_b: str,
) -> list[FootballFact]:
    text = " ".join(snippet.split())
    lower = text.lower()
    facts: list[FootballFact] = []

    if "expected to start" in lower or "likely" in lower or "probable" in lower:
        facts.append(
            FootballFact(
                fact_type="likely_lineup",
                team=None,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    if "injury" in lower or "miss" in lower or "injuries" in lower:
        team = team_b if team_b.lower() in lower else None
        facts.append(
            FootballFact(
                fact_type="injury",
                team=team,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    if "cautious" in lower or "slow" in lower or "tempo" in lower:
        facts.append(
            FootballFact(
                fact_type="tempo",
                team=None,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    if "final" in lower or "knockout" in lower:
        facts.append(
            FootballFact(
                fact_type="competition_stage",
                team=None,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    if "tactical" in lower or "press" in lower or "possession" in lower:
        facts.append(
            FootballFact(
                fact_type="tactical_setup",
                team=None,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    return facts
```

- [ ] **Step 6: Implement feature building**

Create `src/worldcup_agent/features.py`:

```python
from __future__ import annotations

from worldcup_agent.schemas import FootballFact, MatchFeatures


def build_features(
    facts: list[FootballFact],
    team_a: str,
    team_b: str,
) -> MatchFeatures:
    features = MatchFeatures()
    source_urls = {fact.source_url for fact in facts}

    for fact in facts:
        description = fact.description.lower()
        if fact.fact_type == "injury" and ("defender" in description or "defensive" in description):
            features.lineup_modifier += 0.12
            features.notes.append("Key defensive availability concern may increase goal expectation.")
        elif fact.fact_type == "injury" and ("striker" in description or "attack" in description):
            features.lineup_modifier -= 0.10
            features.notes.append("Attacking availability concern may reduce goal expectation.")

        if fact.fact_type == "tempo" and ("cautious" in description or "slow" in description):
            features.tempo_modifier -= 0.10
            features.notes.append("Cautious or slower tempo signal reduces goal expectation.")

        if fact.fact_type == "competition_stage" and ("final" in description or "knockout" in description):
            features.competition_modifier -= 0.08
            features.notes.append("High-pressure stage may reduce early risk-taking.")

        if fact.fact_type == "tactical_setup" and ("transition" in description or "press" in description):
            features.tempo_modifier += 0.08
            features.notes.append("Pressing or transition threat may increase chance volume.")

    features.data_completeness = min(1.0, 0.35 + len(source_urls) * 0.25 + len(facts) * 0.05)
    features.source_conflict_level = 0.0
    return features
```

- [ ] **Step 7: Run source and feature tests**

Run:

```bash
pytest tests/test_sources_and_features.py -v
```

Expected: PASS.

- [ ] **Step 8: Commit**

```bash
git add src/worldcup_agent/search.py src/worldcup_agent/extract.py src/worldcup_agent/features.py tests/fixtures/source_snippets.py tests/test_sources_and_features.py
git commit -m "feat: add source and feature pipeline"
```

---

### Task 4: Report Composition And Pipeline Orchestration

**Files:**
- Create: `src/worldcup_agent/report.py`
- Create: `src/worldcup_agent/pipeline.py`
- Create: `tests/test_pipeline.py`

- [ ] **Step 1: Write failing pipeline test**

Create `tests/test_pipeline.py`:

```python
from datetime import date

from tests.fixtures.source_snippets import ARGENTINA_FRANCE_PREVIEW
from worldcup_agent.pipeline import analyze_match
from worldcup_agent.schemas import AnalysisRequest, SourceRecord


def test_analyze_match_returns_traceable_probability_distribution():
    request = AnalysisRequest(
        team_a="Argentina",
        team_b="France",
        match_date=date(2026, 6, 20),
        competition="World Cup",
    )
    sources = [
        SourceRecord(
            url="https://example.com/argentina-france-preview",
            title="Argentina vs France preview",
            retrieved_at="2026-06-08T10:00:00Z",
            source_type="match_preview",
            summary=ARGENTINA_FRANCE_PREVIEW,
            confidence="medium",
        )
    ]

    result = analyze_match(request, sources)

    assert result.status == "completed"
    assert result.analysis_id
    assert sum(result.probabilities.as_list()) == 1.0
    assert result.sources[0].url == "https://example.com/argentina-france-preview"
    assert result.key_factors
    assert result.adjustments
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
pytest tests/test_pipeline.py -v
```

Expected: FAIL because `worldcup_agent.pipeline` does not exist.

- [ ] **Step 3: Implement report composition**

Create `src/worldcup_agent/report.py`:

```python
from __future__ import annotations

from worldcup_agent.schemas import (
    AdjustmentItem,
    AnalysisRequest,
    AnalysisResult,
    BaselineResult,
    MatchFeatures,
    SourceRecord,
)


def infer_confidence(features: MatchFeatures, sources: list[SourceRecord]) -> str:
    if features.data_completeness >= 0.75 and features.source_conflict_level <= 0.2 and len(sources) >= 2:
        return "high"
    if features.data_completeness >= 0.5 and features.source_conflict_level <= 0.4:
        return "medium"
    return "low"


def compose_report(
    analysis_id: str,
    request: AnalysisRequest,
    baseline: BaselineResult,
    adjusted: BaselineResult,
    adjustments: list[AdjustmentItem],
    features: MatchFeatures,
    sources: list[SourceRecord],
) -> AnalysisResult:
    confidence = infer_confidence(features, sources)
    risks = []
    data_gaps = []
    if len(sources) < 2:
        risks.append("Only one public source was available, so source cross-validation is limited.")
    if features.data_completeness < 0.6:
        data_gaps.append("Lineup, injury, or tactical information is incomplete.")

    key_factors = features.notes[:5] or ["Baseline team-strength estimate drives this analysis."]
    summary = (
        f"{request.team_a} vs {request.team_b}: estimated total-goals distribution "
        f"peaks around {max(enumerate(adjusted.probabilities.as_list()), key=lambda item: item[1])[0]} goals."
    )
    return AnalysisResult(
        analysis_id=analysis_id,
        status="completed",
        match=request,
        probabilities=adjusted.probabilities,
        summary=summary,
        confidence=confidence,
        key_factors=key_factors,
        risks=risks,
        sources=sources,
        baseline=baseline,
        adjustments=adjustments,
        data_gaps=data_gaps,
    )
```

- [ ] **Step 4: Implement pipeline orchestration**

Create `src/worldcup_agent/pipeline.py`:

```python
from __future__ import annotations

from uuid import uuid4

from worldcup_agent.extract import extract_facts_from_snippet
from worldcup_agent.features import build_features
from worldcup_agent.model import apply_adjustments, build_baseline_distribution
from worldcup_agent.report import compose_report
from worldcup_agent.schemas import AdjustmentItem, AnalysisRequest, AnalysisResult, SourceRecord


def analyze_match(request: AnalysisRequest, sources: list[SourceRecord]) -> AnalysisResult:
    facts = []
    for source in sources:
        facts.extend(
            extract_facts_from_snippet(
                snippet=source.summary,
                source_url=source.url,
                team_a=request.team_a,
                team_b=request.team_b,
            )
        )

    features = build_features(facts, team_a=request.team_a, team_b=request.team_b)
    baseline = build_baseline_distribution(features)
    adjustments = _build_adjustments_from_features(features)
    adjusted = apply_adjustments(baseline, adjustments)

    return compose_report(
        analysis_id=str(uuid4()),
        request=request,
        baseline=baseline,
        adjusted=adjusted,
        adjustments=adjustments,
        features=features,
        sources=sources,
    )


def _build_adjustments_from_features(features) -> list[AdjustmentItem]:
    adjustments: list[AdjustmentItem] = []
    for note in features.notes:
        lower = note.lower()
        if "increase" in lower:
            adjustments.append(
                AdjustmentItem(
                    direction="increase",
                    magnitude=0.08,
                    reason=note,
                    evidence=[note],
                    confidence="medium",
                )
            )
        elif "reduce" in lower:
            adjustments.append(
                AdjustmentItem(
                    direction="decrease",
                    magnitude=0.06,
                    reason=note,
                    evidence=[note],
                    confidence="medium",
                )
            )

    if not adjustments:
        adjustments.append(
            AdjustmentItem(
                direction="reshape",
                magnitude=0.0,
                reason="No strong lineup or tactical adjustment identified.",
                evidence=[],
                confidence="low",
            )
        )
    return adjustments
```

- [ ] **Step 5: Run pipeline test**

Run:

```bash
pytest tests/test_pipeline.py -v
```

Expected: PASS.

- [ ] **Step 6: Run backend test suite**

Run:

```bash
pytest tests -v
```

Expected: PASS.

- [ ] **Step 7: Commit**

```bash
git add src/worldcup_agent/report.py src/worldcup_agent/pipeline.py tests/test_pipeline.py
git commit -m "feat: compose match analysis reports"
```

---

### Task 5: FastAPI Endpoints

**Files:**
- Create: `src/worldcup_agent/api.py`
- Create: `tests/test_api.py`

- [ ] **Step 1: Write failing API tests**

Create `tests/test_api.py`:

```python
from fastapi.testclient import TestClient

from worldcup_agent.api import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_match_endpoint_returns_probabilities():
    response = client.post(
        "/analyze-match",
        json={
            "team_a": "Argentina",
            "team_b": "France",
            "match_date": "2026-06-20",
            "competition": "World Cup",
            "manual_notes": "France may miss a starting central defender. Final could start cautiously.",
        },
    )

    body = response.json()
    assert response.status_code == 200
    assert body["analysis_id"]
    assert body["status"] == "completed"
    assert "goals_2" in body["probabilities"]
    assert body["sources"]


def test_get_analysis_returns_stored_result():
    create_response = client.post(
        "/analyze-match",
        json={
            "team_a": "Spain",
            "team_b": "Germany",
            "match_date": "2026-06-21",
            "competition": "World Cup",
            "manual_notes": "Spain likely control possession with slower tempo.",
        },
    )
    analysis_id = create_response.json()["analysis_id"]

    response = client.get(f"/analysis/{analysis_id}")

    assert response.status_code == 200
    assert response.json()["analysis_id"] == analysis_id
```

- [ ] **Step 2: Run API tests to verify they fail**

Run:

```bash
pytest tests/test_api.py -v
```

Expected: FAIL because `worldcup_agent.api` does not exist.

- [ ] **Step 3: Implement FastAPI app**

Create `src/worldcup_agent/api.py`:

```python
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from worldcup_agent.pipeline import analyze_match
from worldcup_agent.schemas import AnalysisRequest, AnalysisResult, SourceRecord


app = FastAPI(title="World Cup Match Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_RESULTS: dict[str, AnalysisResult] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze-match", response_model=AnalysisResult)
def analyze_match_endpoint(request: AnalysisRequest) -> AnalysisResult:
    sources = _sources_from_request(request)
    result = analyze_match(request, sources)
    _RESULTS[result.analysis_id] = result
    return result


@app.get("/analysis/{analysis_id}", response_model=AnalysisResult)
def get_analysis(analysis_id: str) -> AnalysisResult:
    result = _RESULTS.get(analysis_id)
    if result is None:
        raise HTTPException(status_code=404, detail="analysis not found")
    return result


def _sources_from_request(request: AnalysisRequest) -> list[SourceRecord]:
    now = datetime.now(timezone.utc).isoformat()
    sources: list[SourceRecord] = []
    for index, source_url in enumerate(request.source_urls):
        sources.append(
            SourceRecord(
                url=str(source_url),
                title=f"User supplied source {index + 1}",
                retrieved_at=now,
                source_type="user_supplied",
                summary=request.manual_notes or "User supplied source URL without manual notes.",
                confidence="medium",
            )
        )

    if request.manual_notes:
        sources.append(
            SourceRecord(
                url="manual://user-notes",
                title="Manual match notes",
                retrieved_at=now,
                source_type="manual_notes",
                summary=request.manual_notes,
                confidence="medium",
            )
        )

    if not sources:
        sources.append(
            SourceRecord(
                url="baseline://no-public-source",
                title="Baseline-only analysis",
                retrieved_at=now,
                source_type="fallback",
                summary="No public source or manual note was supplied. Baseline team-strength estimate only.",
                confidence="low",
            )
        )

    return sources
```

- [ ] **Step 4: Run API tests**

Run:

```bash
pytest tests/test_api.py -v
```

Expected: PASS.

- [ ] **Step 5: Run full backend tests**

Run:

```bash
pytest tests -v
```

Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add src/worldcup_agent/api.py tests/test_api.py
git commit -m "feat: expose match analysis API"
```

---

### Task 6: Local Web UI

**Files:**
- Create: `web/package.json`
- Create: `web/index.html`
- Create: `web/src/main.tsx`
- Create: `web/src/App.tsx`
- Create: `web/src/api.ts`
- Create: `web/src/types.ts`
- Create: `web/src/styles.css`
- Create: `web/src/App.test.tsx`

- [ ] **Step 1: Create frontend package metadata**

Create `web/package.json`:

```json
{
  "name": "worldcup-agent-web",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite --host 127.0.0.1 --port 5173",
    "build": "tsc && vite build",
    "test": "vitest run"
  },
  "dependencies": {
    "@vitejs/plugin-react": "^4.3.0",
    "vite": "^5.4.0",
    "typescript": "^5.5.0",
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "lucide-react": "^0.468.0"
  },
  "devDependencies": {
    "@testing-library/jest-dom": "^6.4.0",
    "@testing-library/react": "^16.0.0",
    "@testing-library/user-event": "^14.5.0",
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "jsdom": "^25.0.0",
    "vitest": "^2.0.0"
  }
}
```

- [ ] **Step 2: Create Vite HTML and mount file**

Create `web/index.html`:

```html
<!doctype html>
<html lang="zh-Hant">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>世界杯進球數分析 Agent</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

Create `web/src/main.tsx`:

```tsx
import React from "react";
import ReactDOM from "react-dom/client";
import { App } from "./App";
import "./styles.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
```

- [ ] **Step 3: Create frontend types**

Create `web/src/types.ts`:

```ts
export type GoalProbabilities = {
  goals_0: number;
  goals_1: number;
  goals_2: number;
  goals_3: number;
  goals_4: number;
  goals_5_plus: number;
};

export type AnalysisResult = {
  analysis_id: string;
  status: string;
  probabilities: GoalProbabilities;
  summary: string;
  confidence: "low" | "medium" | "high";
  key_factors: string[];
  risks: string[];
  sources: Array<{ url: string; title: string; summary: string; confidence: string }>;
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
```

- [ ] **Step 4: Create API client**

Create `web/src/api.ts`:

```ts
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
```

- [ ] **Step 5: Write failing UI test**

Create `web/src/App.test.tsx`:

```tsx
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
    sources: [{ url: "manual://user-notes", title: "Manual match notes", summary: "notes", confidence: "medium" }],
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
```

- [ ] **Step 6: Implement UI**

Create `web/src/App.tsx`:

```tsx
import { Activity, AlertTriangle, FileText } from "lucide-react";
import { FormEvent, useState } from "react";
import { analyzeMatch } from "./api";
import type { AnalysisResult } from "./types";

const buckets: Array<[keyof AnalysisResult["probabilities"], string]> = [
  ["goals_0", "0 goals"],
  ["goals_1", "1 goal"],
  ["goals_2", "2 goals"],
  ["goals_3", "3 goals"],
  ["goals_4", "4 goals"],
  ["goals_5_plus", "5+ goals"],
];

export function App() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setLoading(true);
    setError(null);
    try {
      const analysis = await analyzeMatch({
        team_a: String(form.get("team_a")),
        team_b: String(form.get("team_b")),
        match_date: String(form.get("match_date")),
        competition: String(form.get("competition")),
        manual_notes: String(form.get("manual_notes") || ""),
      });
      setResult(analysis);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="input-band">
        <div>
          <h1>世界杯進球數分析 Agent</h1>
          <p>單場賽前分析，輸出 0/1/2/3/4/5+ 總進球概率。</p>
        </div>
        <form onSubmit={onSubmit} className="match-form">
          <label>
            Team A
            <input name="team_a" required />
          </label>
          <label>
            Team B
            <input name="team_b" required />
          </label>
          <label>
            Match date
            <input name="match_date" required type="date" />
          </label>
          <label>
            Competition
            <input name="competition" required />
          </label>
          <label className="notes">
            Manual notes
            <textarea name="manual_notes" />
          </label>
          <button type="submit" disabled={loading}>
            <Activity size={18} />
            {loading ? "Analyzing..." : "Analyze match"}
          </button>
        </form>
      </section>

      {error && <div className="error">{error}</div>}

      {result && (
        <section className="result-grid">
          <div className="summary-panel">
            <h2>總進球概率</h2>
            <p>{result.summary}</p>
            <span className={`confidence confidence-${result.confidence}`}>Confidence: {result.confidence}</span>
          </div>
          <div className="probability-panel">
            {buckets.map(([key, label]) => (
              <div className="probability-row" key={key}>
                <span>{label}</span>
                <div className="bar-track">
                  <div className="bar-fill" style={{ width: `${result.probabilities[key] * 100}%` }} />
                </div>
                <strong>{(result.probabilities[key] * 100).toFixed(1)}%</strong>
              </div>
            ))}
          </div>
          <details open>
            <summary><FileText size={18} /> 關鍵因素</summary>
            <ul>{result.key_factors.map((factor) => <li key={factor}>{factor}</li>)}</ul>
          </details>
          <details>
            <summary><AlertTriangle size={18} /> 風險與資料缺口</summary>
            <ul>{[...result.risks, ...result.data_gaps].map((risk) => <li key={risk}>{risk}</li>)}</ul>
          </details>
          <details>
            <summary><FileText size={18} /> 來源</summary>
            <ul>{result.sources.map((source) => <li key={source.url}>{source.title} - {source.confidence}</li>)}</ul>
          </details>
        </section>
      )}
    </main>
  );
}
```

- [ ] **Step 7: Implement styling**

Create `web/src/styles.css`:

```css
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background: #f5f7f8;
  color: #182026;
}
.app-shell { min-height: 100vh; }
.input-band {
  display: grid;
  grid-template-columns: minmax(280px, 0.8fr) minmax(420px, 1.2fr);
  gap: 32px;
  padding: 40px;
  background: #e9eff1;
  border-bottom: 1px solid #d3dde1;
}
h1 { margin: 0 0 12px; font-size: 32px; letter-spacing: 0; }
h2 { margin: 0 0 12px; font-size: 22px; letter-spacing: 0; }
p { line-height: 1.6; }
.match-form {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}
label {
  display: grid;
  gap: 6px;
  font-size: 13px;
  font-weight: 700;
}
input, textarea {
  width: 100%;
  border: 1px solid #bac7cc;
  border-radius: 6px;
  padding: 10px 12px;
  font: inherit;
  background: #fff;
}
textarea { min-height: 92px; resize: vertical; }
.notes { grid-column: 1 / -1; }
button {
  grid-column: 1 / -1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border: 0;
  border-radius: 6px;
  padding: 12px 16px;
  background: #1f6f62;
  color: #fff;
  font-weight: 800;
  cursor: pointer;
}
button:disabled { opacity: 0.65; cursor: wait; }
.error {
  margin: 24px 40px 0;
  padding: 12px 14px;
  border-left: 4px solid #b42318;
  background: #fff1f0;
}
.result-grid {
  display: grid;
  grid-template-columns: minmax(280px, 0.7fr) minmax(420px, 1.3fr);
  gap: 20px;
  padding: 28px 40px 48px;
}
.summary-panel, .probability-panel, details {
  background: #fff;
  border: 1px solid #dbe3e6;
  border-radius: 8px;
  padding: 18px;
}
.confidence {
  display: inline-block;
  margin-top: 8px;
  padding: 4px 8px;
  border-radius: 4px;
  background: #eef4f2;
  color: #1f6f62;
  font-size: 12px;
  font-weight: 800;
}
.probability-row {
  display: grid;
  grid-template-columns: 70px 1fr 56px;
  gap: 12px;
  align-items: center;
  min-height: 34px;
}
.bar-track {
  height: 10px;
  border-radius: 999px;
  background: #e4eaed;
  overflow: hidden;
}
.bar-fill {
  height: 100%;
  background: #cc8a2b;
}
details { grid-column: 1 / -1; }
summary {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-weight: 800;
}
li { margin: 8px 0; line-height: 1.5; }
@media (max-width: 860px) {
  .input-band, .result-grid { grid-template-columns: 1fr; padding: 24px; }
  .match-form { grid-template-columns: 1fr; }
}
```

- [ ] **Step 8: Run frontend tests**

Run:

```bash
cd web
npm install
npm test
```

Expected: PASS.

- [ ] **Step 9: Build frontend**

Run:

```bash
cd web
npm run build
```

Expected: PASS and `web/dist` created.

- [ ] **Step 10: Commit**

```bash
git add web
git commit -m "feat: add match analysis web UI"
```

---

### Task 7: Local Run Scripts, README, And End-To-End Verification

**Files:**
- Create: `start-api-local.sh`
- Create: `start-webui-local.sh`
- Create: `README.md`

- [ ] **Step 1: Create API start script**

Create `start-api-local.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail

python3 -m uvicorn worldcup_agent.api:app --app-dir src --host 127.0.0.1 --port 8000
```

- [ ] **Step 2: Create Web UI start script**

Create `start-webui-local.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail

cd web
npm run dev
```

- [ ] **Step 3: Make scripts executable**

Run:

```bash
chmod +x start-api-local.sh start-webui-local.sh
```

Expected: command exits with status 0.

- [ ] **Step 4: Create README**

Create `README.md`:

```markdown
# World Cup Match Analysis Agent

Local API + Web UI for single-match football total-goals analysis.

## What It Does

- Accepts two teams, match date, competition, and optional manual notes.
- Produces total-goals probabilities for `0`, `1`, `2`, `3`, `4`, and `5+`.
- Shows summary, confidence, key factors, risks, data gaps, and sources.
- Uses a modular backend pipeline designed for public-source extraction and future search integration.

## Backend

Install dependencies:

```bash
python3 -m pip install -e ".[dev]"
```

Run tests:

```bash
pytest tests -v
```

Start API:

```bash
./start-api-local.sh
```

Health check:

```bash
curl -sS http://127.0.0.1:8000/health
```

## Frontend

Install dependencies:

```bash
cd web
npm install
```

Run tests:

```bash
cd web
npm test
```

Start Web UI:

```bash
./start-webui-local.sh
```

Open:

```text
http://127.0.0.1:5173
```
```

- [ ] **Step 5: Run backend tests**

Run:

```bash
pytest tests -v
```

Expected: PASS.

- [ ] **Step 6: Run frontend tests and build**

Run:

```bash
cd web
npm test
npm run build
```

Expected: PASS.

- [ ] **Step 7: Start API and verify health**

Run in one terminal:

```bash
./start-api-local.sh
```

Run in another terminal:

```bash
curl -sS http://127.0.0.1:8000/health
```

Expected:

```json
{"status":"ok"}
```

- [ ] **Step 8: Start Web UI and inspect in browser**

Run:

```bash
./start-webui-local.sh
```

Open `http://127.0.0.1:5173`. Submit:

- Team A: `Argentina`
- Team B: `France`
- Match date: `2026-06-20`
- Competition: `World Cup`
- Manual notes: `France may miss a starting central defender. Final could start cautiously.`

Expected: the page displays a total-goals probability chart, summary, confidence label, key factors, risks, and sources.

- [ ] **Step 9: Commit**

```bash
git add README.md start-api-local.sh start-webui-local.sh
git commit -m "docs: add local run instructions"
```

---

## Final Verification

Run all automated checks:

```bash
pytest tests -v
cd web
npm test
npm run build
```

Expected: all commands pass.

Then run both local servers and verify:

```bash
./start-api-local.sh
./start-webui-local.sh
curl -sS http://127.0.0.1:8000/health
```

Expected: API health returns `{"status":"ok"}` and the Web UI can submit a match and render probabilities.

## Spec Coverage Self-Review

- Single-match World Cup-first flow: covered by Tasks 4, 5, and 6.
- Public-source and manual-source strategy: covered by Tasks 3 and 5.
- Total-goals distribution: covered by Tasks 1 and 2.
- Hybrid model with constrained adjustments: covered by Tasks 2 and 4.
- API + Web UI: covered by Tasks 5 and 6.
- Traceable sources, confidence, risks, and data gaps: covered by Tasks 1, 4, 5, and 6.
- Tests and fixture-based determinism: covered across Tasks 1 through 7.
