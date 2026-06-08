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
            features.notes.append("關鍵後衛出場狀態存在疑慮，可能提高進球期望。")
        elif fact.fact_type == "injury" and ("striker" in description or "attack" in description):
            features.lineup_modifier -= 0.10
            features.notes.append("進攻球員出場狀態存在疑慮，可能降低進球期望。")

        if fact.fact_type == "tempo" and ("cautious" in description or "slow" in description):
            features.tempo_modifier -= 0.10
            features.notes.append("謹慎或偏慢的比賽節奏訊號，會降低進球期望。")

        if fact.fact_type == "competition_stage" and ("final" in description or "knockout" in description):
            features.competition_modifier -= 0.08
            features.notes.append("高壓淘汰賽或決賽情境，可能降低開局冒險程度。")

        if fact.fact_type == "tactical_setup" and ("transition" in description or "press" in description):
            features.tempo_modifier += 0.08
            features.notes.append("壓迫與轉換威脅可能增加機會產量。")

    features.data_completeness = min(1.0, 0.35 + len(source_urls) * 0.25 + len(facts) * 0.05)
    features.source_conflict_level = 0.0
    return features
