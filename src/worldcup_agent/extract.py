from __future__ import annotations

from worldcup_agent.schemas import FootballFact


def extract_facts_from_snippet(
    snippet: str,
    source_url: str,
    team_a: str,
    team_b: str,
) -> list[FootballFact]:
    text = " ".join(snippet.split())
    lower = text.lower()
    facts: list[FootballFact] = []

    if "expected to start" in lower or "likely" in lower or "probable" in lower:
        facts.append(
            FootballFact(
                fact_type="likely_lineup",
                team=None,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    if "injury" in lower or "miss" in lower or "injuries" in lower:
        team = team_b if team_b.lower() in lower else None
        facts.append(
            FootballFact(
                fact_type="injury",
                team=team,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    if "cautious" in lower or "slow" in lower or "tempo" in lower:
        facts.append(
            FootballFact(
                fact_type="tempo",
                team=None,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    if "final" in lower or "knockout" in lower:
        facts.append(
            FootballFact(
                fact_type="competition_stage",
                team=None,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    if "tactical" in lower or "press" in lower or "possession" in lower:
        facts.append(
            FootballFact(
                fact_type="tactical_setup",
                team=None,
                description=text,
                source_url=source_url,
                confidence="medium",
            )
        )

    return facts
