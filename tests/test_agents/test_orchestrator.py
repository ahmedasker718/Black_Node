import pytest
from backend.agents.orchestrator_agent import OrchestratorAgent

def test_orchestrator_basic_api():
    agent = OrchestratorAgent()
    result = agent.execute_task({"steps": ["analyze", "fix", "test"]})
    assert isinstance(result, dict)
    assert "pipeline_result" in result
