from fastapi.testclient import TestClient

from backend.main import app


def _watering_route_methods():
    schema = app.openapi()
    paths = schema.get("paths", {})
    result = {}
    for path, methods in paths.items():
        if path.startswith("/assessments/watering"):
            result[path] = tuple(sorted(m.upper() for m in methods.keys() if m != "parameters"))
    return result


def test_main_mounts_canonical_watering_routes():
    assert _watering_route_methods() == {
        "/assessments/watering": ("POST",),
        "/assessments/watering/questions": ("GET",),
    }
    # Ensure the old inline route is not duplicated.
    assert len([p for p in app.openapi()["paths"] if p == "/assessments/watering"]) == 1


client = TestClient(app)


def test_watering_questions_schema_available_on_main_app():
    response = client.get("/assessments/watering/questions")
    assert response.status_code == 200
    body = response.json()
    assert body["module"] == "watering"
    assert body["rule_version"] == "2.0.0"
    assert body["requires_expert_review"] is True
    assert body["review_status"] == "draft_pending_expert_review"
    assert len(body["questions"]) == 19
    assert body["questions"][0]["code"] == "C01"
    assert body["questions"][-1]["code"] == "W15"
    assert body["questions"][-1]["multiple"] is True
    assert body["conditional_visibility"] == {
        "W05": {"when": {"W04": ["mild", "severe"]}},
        "W07": {"when": {"C02": ["open_field", "soil_container"]}},
        "W14": {
            "when": {
                "W01": ["dry"],
                "W06": ["within_24_hours", "one_to_two_days"],
            }
        },
    }


def test_watering_assessment_wr05_known_case_wrapped_response():
    response = client.post(
        "/assessments/watering",
        json={
            "answers": {
                "C01": "tomato",
                "C02": "open_field",
                "W01": "dry",
                "W02": "below_surface_near_roots",
                "W03": "normal",
                "W04": "no",
            }
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["module"] == "watering"
    assert body["rule_version"] == "2.0.0"
    assert body["requires_expert_review"] is True
    assert body["result"]["status_id"] == "WR05"
    assert body["result"]["rule_version"] == "2.0.0"
    assert body["result"]["next_steps"][0]["id"] == "WR05.S1"


def test_watering_assessment_wr02_excess_moisture_safety_rule():
    response = client.post(
        "/assessments/watering",
        json={
            "answers": {
                "C01": "tomato",
                "C02": "open_field",
                "W01": "very_wet_saturated",
                "W02": "surface_only",
                "W03": "normal",
                "W04": "mild",
            }
        },
    )
    assert response.status_code == 200
    result = response.json()["result"]
    assert result["status_id"] == "WR02"
    assert result["next_steps"][0]["text"] == "Do not add water for now."


def test_missing_answers_reported_not_fabricated_on_main_app():
    response = client.post("/assessments/watering", json={"answers": {}})
    assert response.status_code == 200
    result = response.json()["result"]
    assert result["status_id"] == "WR01"
    assert result["missing_or_conflicting_fields"]
    assert any(issue["code"] == "MISSING" for issue in result["validation_issues"])


def test_invalid_answer_non_strict_returns_200_with_issue():
    response = client.post(
        "/assessments/watering",
        json={"answers": {"W01": "banana"}},
    )
    assert response.status_code == 200
    result = response.json()["result"]
    assert any(issue["code"] == "INVALID_VALUE" for issue in result["validation_issues"])


def test_invalid_answer_strict_returns_422_on_main_app():
    response = client.post(
        "/assessments/watering",
        json={"strict": True, "answers": {"W01": "banana"}},
    )
    assert response.status_code == 422
    assert response.json()["detail"]["issues"][0]["code"] == "INVALID_VALUE"


def test_knowledge_base_failure_returns_503(monkeypatch):
    from backend import watering_api
    from backend.agriedge.knowledge import KnowledgeError

    def broken_load_knowledge():
        raise KnowledgeError("broken")

    monkeypatch.setattr(watering_api, "load_knowledge", broken_load_knowledge)
    response = client.post("/assessments/watering", json={"answers": {}})
    assert response.status_code == 503
    assert response.json()["detail"] == "Watering knowledge base is unavailable or invalid."
