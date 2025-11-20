from backend.agents.base_agent import BaseAgent
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)


class IntentionAgent(BaseAgent):
    """
    Agent that deeply analyzes user intent, infers missing details, and
    produces structured intention objects for the Planner Agent.
    """

    def __init__(self, agent_id: str = "intention-agent"):
        super().__init__(agent_id)

    def analyze_intent(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Return a structured intent analysis that leverages provided context.

        The context may include keys such as:
          - project_graph_snapshot: small summary or list of important files
          - language: project language (python, js, etc.)
          - past_user_habits: list of previous actions
          - complexity: estimated complexity (small|medium|large)

        This implementation uses simple heuristics for prototyping.
        """
        if context is None:
            context = {}

        logging.info(f"IntentionAgent analyzing input: {user_input} with context keys: {list(context.keys())}")

        # Derive a short intent token
        intent = user_input.strip().split()[0] if user_input.strip() else "unknown"

        analysis = {
            "intent": intent,
            "reason": f"Derived from user input: '{user_input}'",
            "constraints": [],
            "missing_info": [],
            "suggested_next_steps": [],
            "context_summary": {},
        }

        # Context-aware enrichment
        lang = context.get("language") or (context.get("details", {}).get("language") if context.get("details") else None)
        if lang:
            analysis["context_summary"]["language"] = lang

        project_snapshot = context.get("project_graph_snapshot")
        if project_snapshot:
            analysis["context_summary"]["project_snapshot_count"] = len(project_snapshot) if hasattr(project_snapshot, "__len__") else 1

        # Heuristics for missing info and suggestions
        lowered = user_input.lower()
        if "auth" in lowered or "login" in lowered or "jwt" in lowered:
            analysis["suggested_next_steps"].append("Add authentication strategy (JWT/session)")
            analysis["missing_info"].append("Which auth method? (JWT/session/OAuth)")
            # Recommend security checks if project is large
            if context.get("complexity") == "large":
                analysis["suggested_next_steps"].append("Schedule security review and secret-scanning")

        if "performance" in lowered or "optimi" in lowered:
            analysis["suggested_next_steps"].append("Run profiler and identify bottlenecks")
            if lang:
                analysis["suggested_next_steps"].append(f"Consider {lang}-specific profiling tools")

        # If past user habits indicate preference, add to constraints
        past = context.get("past_user_habits") or []
        if past:
            analysis["constraints"].append({"user_habits_preview": past[:3]})

        return analysis

    def execute_task(self, task_details: dict) -> dict:
        # Provide backward-compatible hook to satisfy BaseAgent
        user_input = task_details.get("task_name") or task_details.get("details", {}).get("text", "")
        return self.analyze_intent(user_input, task_details.get("details"))
