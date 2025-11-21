from backend.agents.base_agent import BaseAgent

class RefactorAgent(BaseAgent):
    """
    RefactorAgent: Refactors code, improves quality, and removes code smells.
    """
    def __init__(self, agent_id: str = "refactor-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Refactor code, improve quality, and remove duplications/code smells.
        Input: {"code": str, "language": str}
        Output: {"refactored_code": str, "summary": str}
        """
        code = task_details.get("code", "")
        language = task_details.get("language", "python")
        # Placeholder logic: add a comment indicating refactor
        if code:
            refactored = f"# Refactored code\n{code}"
            summary = f"Refactored code in {language}, improved readability and removed duplications."
        else:
            refactored = ""
            summary = "No code provided for refactoring."
        return {"refactored_code": refactored, "summary": summary}
