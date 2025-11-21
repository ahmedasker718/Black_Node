from backend.agents.base_agent import BaseAgent

class RouterAgent(BaseAgent):
    """
    RouterAgent: Selects the appropriate agent for a given input or task.
    """
    def __init__(self, agent_id: str = "router-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Select appropriate agent for input/task.
        Input: {"task_type": str}
        Output: {"selected_agent": str, "summary": str}
        """
        task_type = task_details.get("task_type", "")
        # Placeholder logic
        agent_map = {
            "bug": "FixerAgent",
            "feature": "PlannerAgent",
            "test": "TestingAgent"
        }
        selected_agent = agent_map.get(task_type, "UnknownAgent")
        summary = f"Selected agent: {selected_agent} for task type: {task_type}."
        return {"selected_agent": selected_agent, "summary": summary}
