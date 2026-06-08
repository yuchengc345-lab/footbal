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
        risks.append("目前可用公開來源少於兩個，來源交叉驗證能力有限。")
    if features.data_completeness < 0.6:
        data_gaps.append("陣容、傷停或戰術資訊仍不完整。")

    key_factors = features.notes[:5] or ["本次分析主要由球隊實力基準估計驅動。"]
    peak_goals = max(
        enumerate(adjusted.probabilities.as_list()),
        key=lambda item: item[1],
    )[0]
    summary = (
        f"{request.team_a} vs {request.team_b}：本場總進球概率分布的峰值約落在 "
        f"{peak_goals} 球。"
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
