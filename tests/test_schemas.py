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


def test_goal_probabilities_reject_negative_bucket_even_when_total_is_one():
    with pytest.raises(ValidationError) as exc_info:
        GoalProbabilities(
            goals_0=-0.1,
            goals_1=0.3,
            goals_2=0.2,
            goals_3=0.2,
            goals_4=0.2,
            goals_5_plus=0.2,
        )

    assert ("goals_0",) in {error["loc"] for error in exc_info.value.errors()}


def test_goal_probabilities_reject_bucket_above_one_even_when_total_is_one():
    with pytest.raises(ValidationError) as exc_info:
        GoalProbabilities(
            goals_0=1.1,
            goals_1=-0.1,
            goals_2=0.0,
            goals_3=0.0,
            goals_4=0.0,
            goals_5_plus=0.0,
        )

    assert ("goals_0",) in {error["loc"] for error in exc_info.value.errors()}


@pytest.mark.parametrize("field_name", ["team_a", "team_b", "competition"])
def test_analysis_request_rejects_whitespace_only_required_text(field_name):
    payload = {
        "team_a": "Argentina",
        "team_b": "France",
        "match_date": date(2026, 6, 20),
        "competition": "World Cup",
    }
    payload[field_name] = "   "

    with pytest.raises(ValidationError):
        AnalysisRequest(**payload)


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
