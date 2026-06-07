from datetime import date

from tests.fixtures.source_snippets import ARGENTINA_FRANCE_PREVIEW, SPAIN_GERMANY_PREVIEW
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


def test_negated_injury_report_does_not_create_attacking_penalty():
    facts = extract_facts_from_snippet(
        snippet=SPAIN_GERMANY_PREVIEW,
        source_url="https://example.com/spain-germany-preview",
        team_a="Spain",
        team_b="Germany",
    )

    features = build_features(facts, team_a="Spain", team_b="Germany")

    assert features.lineup_modifier >= 0
    assert "Attacking availability concern may reduce goal expectation." not in features.notes
