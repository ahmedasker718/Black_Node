from backend.agents.base_agent import BaseAgent

class ValidationAgent(BaseAgent):
    """
    ValidationAgent: Validates outputs and ensures patches do not break tests.
    """
    def __init__(self, agent_id: str = "validation-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Validate outputs and ensure patches do not break tests.
        Input: {"patch": str, "test_results": list}
        Output: {"is_valid": bool, "summary": str}
        """
        patch = task_details.get("patch", "")
        test_results = task_details.get("test_results", [])
        # Placeholder logic
        is_valid = all(r.get("passed", True) for r in test_results)
        summary = f"Patch validation: {'valid' if is_valid else 'invalid'}."
        return {"is_valid": is_valid, "summary": summary}
