import logging
from typing import Dict, Any, List

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class OptimizerAgent(BaseAgent):
    """
    OptimizerAgent: provides lightweight refactor and performance suggestions
    based on simple heuristics and the project graph produced by AnalyzerAgent.
    """

    def __init__(self, agent_id: str = "optimizer-agent"):
        super().__init__(agent_id)

    def suggest(self, project_graph: Dict[str, Any]) -> Dict[str, Any]:
        suggestions: List[Dict[str, Any]] = []
        # Simple heuristic: large files (>500 lines) may be candidates for refactor
        for f in project_graph.get('files', []):
            try:
                with open(f, 'r', encoding='utf-8') as fh:
                    lines = fh.readlines()
                if len(lines) > 500:
                    suggestions.append({"file": f, "reason": "file_too_large", "lines": len(lines)})
            except Exception:
                continue

        return {"suggestions": suggestions}

    def execute_task(self, task_details: dict) -> dict:
        pg = task_details.get('project_graph', {})
        return self.suggest(pg)
