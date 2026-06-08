from __future__ import annotations

from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from worldcup_agent.pipeline import analyze_match
from worldcup_agent.schemas import AnalysisRequest, AnalysisResult, SourceRecord


app = FastAPI(title="World Cup Match Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1):\d+$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_RESULTS: dict[str, AnalysisResult] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze-match", response_model=AnalysisResult)
def analyze_match_endpoint(request: AnalysisRequest) -> AnalysisResult:
    sources = _sources_from_request(request)
    result = analyze_match(request, sources)
    _RESULTS[result.analysis_id] = result
    return result


@app.get("/analysis/{analysis_id}", response_model=AnalysisResult)
def get_analysis(analysis_id: str) -> AnalysisResult:
    result = _RESULTS.get(analysis_id)
    if result is None:
        raise HTTPException(status_code=404, detail="analysis not found")
    return result


def _sources_from_request(request: AnalysisRequest) -> list[SourceRecord]:
    now = datetime.now(timezone.utc).isoformat()
    sources: list[SourceRecord] = []
    for index, source_url in enumerate(request.source_urls):
        sources.append(
            SourceRecord(
                url=str(source_url),
                title=f"User supplied source {index + 1}",
                retrieved_at=now,
                source_type="user_supplied",
                summary="User supplied source URL; content retrieval is pending for the MVP.",
                confidence="medium",
            )
        )

    if request.manual_notes:
        sources.append(
            SourceRecord(
                url="manual://user-notes",
                title="Manual match notes",
                retrieved_at=now,
                source_type="manual_notes",
                summary=request.manual_notes,
                confidence="medium",
            )
        )

    if not sources:
        sources.append(
            SourceRecord(
                url="baseline://no-public-source",
                title="Baseline-only analysis",
                retrieved_at=now,
                source_type="fallback",
                summary="No public source or manual note was supplied. Baseline team-strength estimate only.",
                confidence="low",
            )
        )

    return sources
