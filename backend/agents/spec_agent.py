from backend.agents.base_agent import BaseAgent
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)


class SpecAgent(BaseAgent):
    """
    Converts vague user requests into formal specifications, acceptance criteria,
    and use-cases for the Planner Agent.
    """

    def __init__(self, agent_id: str = "spec-agent"):
        super().__init__(agent_id)

    def generate_spec(self, task_details: Dict[str, Any]) -> Dict[str, Any]:
        logging.info(f"SpecAgent generating spec from: {task_details}")
        # Minimal heuristic spec generation using available fields
        title = task_details.get("task_name", "Unnamed Task")
        details = task_details.get("details", {}) or {}

        acceptance_criteria = []
        use_cases = []
        missing_requirements = []

        # If intention suggests auth, add relevant criteria
        intention = task_details.get("intention", {})
        if isinstance(intention, dict) and any("auth" in s.lower() for s in intention.get("suggested_next_steps", [])):
            acceptance_criteria.append("Users can register and login using the chosen auth method")
            acceptance_criteria.append("JWTs (if chosen) are validated and expire appropriately")
            missing_requirements.append("Auth method choice (JWT/session/OAuth)")

        # Use details to craft use cases
        if details.get("path"):
            use_cases.append({"path": details.get("path"), "description": "Apply changes in relevant path"})

        if not acceptance_criteria:
            acceptance_criteria.append("Unit tests pass for modified modules")

        spec = {
            "title": title,
            "acceptance_criteria": acceptance_criteria,
            "use_cases": use_cases,
            "missing_requirements": missing_requirements,
        }
        return spec

    def execute_task(self, task_details: dict) -> dict:
        return self.generate_spec(task_details)
