from __future__ import annotations

from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from worldcup_agent.pipeline import analyze_match
from worldcup_agent.schemas import AnalysisRequest, AnalysisResult, SourceRecord


app = FastAPI(title="世界杯比賽分析 Agent")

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
        raise HTTPException(status_code=404, detail="找不到分析結果")
    return result


def _sources_from_request(request: AnalysisRequest) -> list[SourceRecord]:
    now = datetime.now(timezone.utc).isoformat()
    sources: list[SourceRecord] = []
    for index, source_url in enumerate(request.source_urls):
        sources.append(
            SourceRecord(
                url=str(source_url),
                title=f"使用者提供來源 {index + 1}",
                retrieved_at=now,
                source_type="user_supplied",
                summary="使用者提供的來源網址；MVP 階段尚未自動抓取正文內容。",
                confidence="medium",
            )
        )

    if request.manual_notes:
        sources.append(
            SourceRecord(
                url="manual://user-notes",
                title="手動比賽備註",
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
                title="僅基準模型分析",
                retrieved_at=now,
                source_type="fallback",
                summary="尚未提供公開來源或手動備註，因此僅使用球隊實力基準估計。",
                confidence="low",
            )
        )

    return sources
