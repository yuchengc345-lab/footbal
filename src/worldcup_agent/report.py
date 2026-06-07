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
    if (
        features.data_completeness >= 0.75
        and features.source_conflict_level <= 0.2
        and len(sources) >= 2
    ):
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
    peak_goals = max(
        enumerate(adjusted.probabilities.as_list()),
        key=lambda item: item[1],
    )[0]
    summary = (
        f"{request.team_a} vs {request.team_b}: estimated total-goals distribution "
        f"peaks around {peak_goals} goals."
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
