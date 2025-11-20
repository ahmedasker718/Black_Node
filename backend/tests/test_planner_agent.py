from backend.agents.planner_agent import PlannerAgent


def test_planner_auth_flow():
    pa = PlannerAgent()
    spec = {"title": "Create login API"}
    intent = {"suggested_next_steps": ["Add authentication strategy (JWT/session)"]}
    plan = pa.create_plan(spec, intent, {})
    assert isinstance(plan, dict)
    assert "steps" in plan
    # auth flow should include security_review step
    assert any(s["step"] == "security_review" for s in plan["steps"]) or any("security" in s["description"].lower() for s in plan["steps"])


def test_planner_generic_flow():
    pa = PlannerAgent()
    spec = {"title": "Simple change"}
    intent = {"suggested_next_steps": []}
    plan = pa.create_plan(spec, intent, {})
    assert plan["title"] == "Simple change"
    assert len(plan["steps"]) >= 1
