import pytest
from backend.agents.fixer_agent import FixerAgent

def test_fixer_basic_api():
    agent = FixerAgent()
    result = agent.execute_task({"error": "NameError", "file": "main.py", "code": "print(x)"})
    assert isinstance(result, dict)
    assert "patch" in result
    assert "summary" in result
