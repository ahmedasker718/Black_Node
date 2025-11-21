from backend.agents.base_agent import BaseAgent

class DocAgent(BaseAgent):
    """
    DocAgent: Generates documentation from code, understanding intent.
    """
    def __init__(self, agent_id: str = "doc-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Generate documentation from code and intent.
        Input: {"code": str, "intent": str, "language": str}
        Output: {"documentation": str, "summary": str}
        """
        code = task_details.get("code", "")
        intent = task_details.get("intent", "")
        language = task_details.get("language", "python")
        # Placeholder logic: generate a simple docstring
        if code:
            doc = f""""""
            {intent if intent else 'Auto-generated documentation.'}
            """"""
            summary = f"Generated documentation for code in {language}."
        else:
            doc = ""
            summary = "No code provided for documentation."
        return {"documentation": doc, "summary": summary}
