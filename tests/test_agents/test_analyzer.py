import pytest
from backend.agents.analyzer_agent import AnalyzerAgent

def test_analyzer_basic_api():
    agent = AnalyzerAgent()
    result = agent.execute_task({"folder_path": "backend/"})
    assert isinstance(result, dict)
