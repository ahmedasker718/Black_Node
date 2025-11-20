from fastapi.testclient import TestClient
from backend.app import app


def test_planner_endpoint_returns_plan():
    client = TestClient(app)
    payload = {
        "intent": {"suggested_next_steps": ["Add authentication strategy (JWT/session)"]},
        "spec": {"title": "Create login API"},
        "context": {"language": "python"},
    }
    resp = client.post("/planner", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "plan" in data
    assert isinstance(data["plan"], dict)
    assert "steps" in data["plan"]
    # Ensure the auth flow includes a security review or description mentioning security
    steps = data["plan"]["steps"]
    assert any(s.get("step") == "security_review" for s in steps) or any(
        "security" in (s.get("description", "").lower()) for s in steps
    )
