from __future__ import annotations

import re

from worldcup_agent.schemas import FootballFact


_NEGATED_INJURY_PATTERNS = (
    re.compile(r"\bno\s+major\b.{0,40}\binjur(?:y|ies)\b"),
    re.compile(r"\bno\b.{0,60}\binjur(?:y|ies)\b.{0,30}\bare reported\b"),
    re.compile(r"\bno\b.{0,40}\binjury concerns?\b"),
)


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

    if ("injury" in lower or "miss" in lower or "injuries" in lower) and not _has_negated_injury_signal(lower):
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


def _has_negated_injury_signal(text: str) -> bool:
    return any(pattern.search(text) for pattern in _NEGATED_INJURY_PATTERNS)
