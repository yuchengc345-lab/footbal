from fastapi.testclient import TestClient

from worldcup_agent.api import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_cors_allows_vite_fallback_localhost_origin():
    response = client.options(
        "/analyze-match",
        headers={
            "Origin": "http://localhost:5174",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5174"


def test_cors_allows_127_local_vite_origin():
    response = client.options(
        "/analyze-match",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"


def test_analyze_match_endpoint_returns_probabilities():
    response = client.post(
        "/analyze-match",
        json={
            "team_a": "Argentina",
            "team_b": "France",
            "match_date": "2026-06-20",
            "competition": "World Cup",
            "manual_notes": "France may miss a starting central defender. Final could start cautiously.",
        },
    )

    body = response.json()
    assert response.status_code == 200
    assert body["analysis_id"]
    assert body["status"] == "completed"
    assert "goals_2" in body["probabilities"]
    assert body["sources"]


def test_get_analysis_returns_stored_result():
    create_response = client.post(
        "/analyze-match",
        json={
            "team_a": "Spain",
            "team_b": "Germany",
            "match_date": "2026-06-21",
            "competition": "World Cup",
            "manual_notes": "Spain likely control possession with slower tempo.",
        },
    )
    analysis_id = create_response.json()["analysis_id"]

    response = client.get(f"/analysis/{analysis_id}")

    assert response.status_code == 200
    assert response.json()["analysis_id"] == analysis_id


def test_analyze_match_keeps_manual_notes_out_of_url_source_summaries():
    manual_notes = "France may miss a starting central defender. Final could start cautiously."

    response = client.post(
        "/analyze-match",
        json={
            "team_a": "Argentina",
            "team_b": "France",
            "match_date": "2026-06-20",
            "competition": "World Cup",
            "source_urls": [
                "https://example.com/argentina-france-preview",
                "https://example.com/france-team-news",
            ],
            "manual_notes": manual_notes,
        },
    )

    body = response.json()
    sources = body["sources"]
    manual_sources = [source for source in sources if source["source_type"] == "manual_notes"]
    url_sources = [source for source in sources if source["source_type"] == "user_supplied"]

    assert response.status_code == 200
    assert len(manual_sources) == 1
    assert len(url_sources) == 2
    assert manual_sources[0]["summary"] == manual_notes
    for source in url_sources:
        assert source["summary"] != manual_notes
        assert "central defender" not in source["summary"]
        assert "cautiously" not in source["summary"]
    assert (
        body["key_factors"].count(
            "Key defender availability concern may increase goal expectation."
        )
        == 1
    )
    assert body["key_factors"].count("Cautious or slower tempo signal reduces goal expectation.") == 1


def test_get_analysis_returns_404_for_unknown_analysis_id():
    response = client.get("/analysis/missing-analysis-id-for-test")

    assert response.status_code == 404
    assert response.json() == {"detail": "analysis not found"}


def test_analyze_match_uses_fallback_source_without_urls_or_manual_notes():
    response = client.post(
        "/analyze-match",
        json={
            "team_a": "Brazil",
            "team_b": "England",
            "match_date": "2026-06-22",
            "competition": "World Cup",
        },
    )

    sources = response.json()["sources"]
    assert response.status_code == 200
    assert len(sources) == 1
    assert sources[0]["source_type"] == "fallback"
    assert sources[0]["url"] == "baseline://no-public-source"
