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
