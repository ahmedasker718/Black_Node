import pytest
from backend.agents.generator_agent import GeneratorAgent

def test_generator_basic_api():
    agent = GeneratorAgent()
    result = agent.execute_task({"type": "class", "name": "User", "fields": ["id", "name"], "language": "python"})
    assert isinstance(result, dict)
    assert "generated_code" in result
