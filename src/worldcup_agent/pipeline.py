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
