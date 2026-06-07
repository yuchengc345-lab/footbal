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
