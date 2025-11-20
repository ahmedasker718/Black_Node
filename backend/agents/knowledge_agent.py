import logging
from typing import Dict, Any

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class KnowledgeAgent(BaseAgent):
    """
    KnowledgeAgent: abstracts web / external knowledge queries.
    Currently a stub that documents required integrations (Search API, StackOverflow, etc.)
    """

    def __init__(self, agent_id: str = "knowledge-agent"):
        super().__init__(agent_id)

    def web_search(self, query: str) -> Dict[str, Any]:
        return {"error": "not_configured", "note": "Configure an external search API (SerpAPI/HackerNews/StackOverflow) and provide API key."}

    def execute_task(self, task_details: dict) -> dict:
        return self.web_search(task_details.get('query', ''))
