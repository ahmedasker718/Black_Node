import logging
from typing import Dict, Any

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class ArchitectAgent(BaseAgent):
    """
    ArchitectAgent: turns specs and project graph into a high-level plan and
    an ordered list of actionable tasks. Keeps responses predictable and
    concise for the user.
    """

    def __init__(self, agent_id: str = "architect-agent"):
        super().__init__(agent_id)

    def propose(self, spec: Dict[str, Any], project_graph: Dict[str, Any]) -> Dict[str, Any]:
        title = spec.get('title', 'proposal')
        # simple deterministic plan based on spec length
        steps = []
        steps.append({"step": "analyze", "desc": "Run AnalyzerAgent and locate affected modules"})
        steps.append({"step": "specify", "desc": "Finalize acceptance criteria and edge-cases"})
        steps.append({"step": "implement", "desc": "Apply focused code changes in target files"})
        steps.append({"step": "test", "desc": "Run unit/integration tests for modified areas"})
        return {"title": title, "steps": steps}

    def execute_task(self, task_details: dict) -> dict:
        return self.propose(task_details.get('spec', {}), task_details.get('project_graph', {}))
