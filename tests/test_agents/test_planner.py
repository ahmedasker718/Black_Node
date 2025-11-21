import pytest
from backend.agents.planner_agent import PlannerAgent

def test_planner_basic_api():
    agent = PlannerAgent()
    result = agent.execute_task({"goal": "add login system", "project_state": {}})
    assert isinstance(result, dict)
    assert "Checklist" in result or "steps" in result

def test_planner_feature_decomposition():
    agent = PlannerAgent()
    result = agent.create_plan({"title": "login system"}, {"intent": "add login"})
    assert isinstance(result, dict)
    assert "steps" in result
