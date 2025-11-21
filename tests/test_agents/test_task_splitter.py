import pytest
from backend.agents.task_splitter_agent import TaskSplitterAgent

def test_task_splitter_basic_api():
    agent = TaskSplitterAgent()
    result = agent.execute_task({"task": "Build login feature"})
    assert isinstance(result, dict)
    assert "subtasks" in result
