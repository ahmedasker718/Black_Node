import pytest
from backend.agents.router_agent import RouterAgent

def test_router_basic_api():
    agent = RouterAgent()
    result = agent.execute_task({"task_type": "bug"})
    assert isinstance(result, dict)
    assert "selected_agent" in result
