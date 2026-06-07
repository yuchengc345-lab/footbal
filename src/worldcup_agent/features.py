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
            features.notes.append("Key defender availability concern may increase goal expectation.")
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
