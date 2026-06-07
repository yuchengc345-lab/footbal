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
    assert result.probabilities == result.baseline.probabilities
    assert result.sources[0].url == "https://example.com/argentina-france-preview"
    assert result.key_factors
    assert result.adjustments
    assert all(adjustment.magnitude == 0.0 for adjustment in result.adjustments)
