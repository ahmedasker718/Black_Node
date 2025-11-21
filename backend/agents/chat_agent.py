from backend.agents.base_agent import BaseAgent

class ChatAgent(BaseAgent):
    """
    ChatAgent: Manages chat sessions and routes to the correct agent.
    """
    def __init__(self, agent_id: str = "chat-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Manage chat sessions and route to correct agent.
        Input: {"message": str}
        Output: {"chat_result": str, "routed_agent": str, "summary": str}
        """
        message = task_details.get("message", "")
        # Placeholder logic
        if "bug" in message:
            routed_agent = "FixerAgent"
        elif "feature" in message:
            routed_agent = "PlannerAgent"
        else:
            routed_agent = "RouterAgent"
        chat_result = f"Message routed to {routed_agent}"
        summary = f"Chat message processed and routed to {routed_agent}."
        return {"chat_result": chat_result, "routed_agent": routed_agent, "summary": summary}
