from fastapi.testclient import TestClient

from worldcup_agent.api import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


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
