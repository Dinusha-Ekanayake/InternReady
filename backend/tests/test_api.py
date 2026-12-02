import compat  # noqa: F401
import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def step(answers):
    return client.post("/api/consult/step", json={"answers": answers})


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_empty_answers_ask_for_the_role_first():
    body = step({}).json()
    assert body["status"] == "need_input"
    assert body["question"]["id"] == "C1"
    assert body["result"] is None
    assert {o["id"] for o in body["question"]["options"]} == {"se", "aiml"}


def test_wrong_answer_returns_follow_up_with_reason():
    answers = {
        "C1": "se", "C2": ["coding", "technical"], "C3": 10, "C4": 1.5, "E1": "regular",
        "E2": "no", "E5": ["none"], "E6": "high", "E7": "yes", "SE_OOP_1": "a",
    }
    body = step(answers).json()
    assert body["question"]["id"] == "SE_OOP_2"
    assert body["question"]["is_follow_up"] is True
    assert "CF" in body["question"]["why_asking"]


def test_complete_consultation_returns_a_typed_result(demo_cases):
    response = step(demo_cases["D3"]["answers"])
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "complete"
    result = body["result"]
    assert [p["activity_id"] for p in result["plan"]][0] == "revise_ml_evaluation"
    assert result["plan"][0]["why"]
    assert result["trace"][0]["rule_id"].startswith("CTX")
    assert result["summary"]["total_hours"] == 7.5


@pytest.mark.parametrize(
    "answers",
    [{"NOPE": "x"}, {"C1": "cobol"}, {"C2": "coding"}, {"C1": ["se"]}],
)
def test_invalid_answers_return_422_with_a_clear_message(answers):
    response = step(answers)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], (str, list))


def test_malformed_body_is_rejected():
    assert client.post("/api/consult/step", json={"answers": "nope"}).status_code == 422


def test_demo_cases_endpoint_lists_six_cases():
    body = client.get("/api/demo-cases").json()
    assert [c["id"] for c in body] == ["D1", "D2", "D3", "D4", "D5", "D6"]
    assert all(c["answers"] and c["shows"] for c in body)


def test_every_demo_case_completes_through_the_api():
    for case in client.get("/api/demo-cases").json():
        assert step(case["answers"]).json()["status"] == "complete", case["id"]


def test_knowledge_endpoint_exposes_rules_frames_and_questions():
    body = client.get("/api/knowledge").json()
    assert len(body["rules"]) == 31
    assert {r["review_status"] for r in body["rules"]} == {"draft"}
    assert body["activities"] and body["gaps"] and body["questions"]
    assert body["areas"]["fundamentals"] == "Technical fundamentals"


def test_cors_allows_only_the_vite_dev_origin():
    allowed = client.options(
        "/api/consult/step",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )
    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:5173"
    blocked = client.options(
        "/api/consult/step",
        headers={"Origin": "http://evil.example", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in blocked.headers
