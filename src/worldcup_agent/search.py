from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from worldcup_agent.schemas import AnalysisRequest, SourceRecord


class SearchProvider(Protocol):
    def search(self, query: str, limit: int = 5) -> list[SourceRecord]:
        """Return public search results for a query."""


@dataclass
class StaticSearchProvider:
    sources: list[SourceRecord]

    def search(self, query: str, limit: int = 5) -> list[SourceRecord]:
        return self.sources[:limit]


def build_search_queries(request: AnalysisRequest) -> list[str]:
    teams = f"{request.team_a} {request.team_b}"
    return [
        f"{teams} predicted lineup",
        f"{request.team_a} injury news",
        f"{request.team_b} injury news",
        f"{teams} match preview",
        f"{teams} probable XI",
        f"{teams} tactical preview",
    ]
