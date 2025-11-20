from backend.agents.base_agent import BaseAgent
import logging
from typing import Dict, Any, List, Optional

logging.basicConfig(level=logging.INFO)


class PlannerAgent(BaseAgent):
    """
    Planner Agent: turns intentions and specs into ordered plans (steps).
    Now supports querying AnalyzerAgent (Neo4j) for dependency/context info.
    """

    def __init__(self, agent_id: str = "planner-agent", analyzer_agent: Optional[Any] = None):
        super().__init__(agent_id)
        self.analyzer_agent = analyzer_agent

    def query_dependencies(self, symbol: str, file: str = None) -> List[str]:
        """Query AnalyzerAgent (Neo4j) for functions/classes that depend on a given symbol."""
        if not self.analyzer_agent:
            logging.warning("No AnalyzerAgent attached; returning empty dependencies.")
            return []
        try:
            return self.analyzer_agent.get_dependents(symbol, file)
        except Exception as e:
            logging.error(f"AnalyzerAgent query failed: {e}")
            return []

    def create_plan(self, spec: Dict[str, Any], intention: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        logging.info("PlannerAgent creating plan from spec and intention")
        if context is None:
            context = {}

        title = spec.get("title", intention.get("intent", "task"))
        steps = []

        # Example: if context requests dependency info, query AnalyzerAgent
        dependency_query = context.get("dependency_query") if context else None
        dependencies = []
        if dependency_query:
            symbol = dependency_query.get("symbol")
            file = dependency_query.get("file")
            dependencies = self.query_dependencies(symbol, file)

        if dependencies:
            steps.append({
                "step": "analyze_dependencies",
                "description": f"Analyze dependencies for {symbol}: {dependencies}",
            })

        # Simple heuristic: if auth-related, include auth flow
        if (isinstance(title, str) and ("auth" in title.lower() or "login" in title.lower())) or any(
            "auth" in s.lower() for s in intention.get("suggested_next_steps", [])
        ):
            steps += [
                {"step": "design_auth_schema", "description": "Decide JWT vs sessions, DB schema for users"},
                {"step": "implement_endpoints", "description": "Implement login/register endpoints"},
                {"step": "add_tests", "description": "Add unit/integration tests for auth"},
                {"step": "security_review", "description": "Run security checks and harden"},
            ]
        else:
            steps += [
                {"step": "analyze_scope", "description": "Analyze project and locate integration points"},
                {"step": "implement_changes", "description": "Apply code changes"},
                {"step": "test_and_review", "description": "Run tests and review results"},
            ]

        plan = {"title": title, "steps": steps, "priority": "normal"}
        return plan

    def execute_task(self, task_details: dict) -> dict:
        spec = task_details.get("spec", {})
        intent = task_details.get("intention", {})
        return self.create_plan(spec, intent, task_details.get("details"))
