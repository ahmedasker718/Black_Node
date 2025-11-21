from backend.agents.base_agent import BaseAgent

class MetricAgent(BaseAgent):
    """
    MetricAgent: Calculates accuracy and success/failure ratios for patches and models.
    """
    def __init__(self, agent_id: str = "metric-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Calculate accuracy and success/failure ratios.
        Input: {"results": list}
        Output: {"accuracy": float, "success_ratio": float, "summary": str}
        """
        results = task_details.get("results", [])
        # Placeholder logic
        total = len(results)
        success = sum(1 for r in results if r.get("success", False))
        accuracy = success / total if total else 0.0
        success_ratio = accuracy
        summary = f"Calculated accuracy: {accuracy}, success ratio: {success_ratio}."
        return {"accuracy": accuracy, "success_ratio": success_ratio, "summary": summary}
