from backend.agents.base_agent import BaseAgent

class TrainingDataAgent(BaseAgent):
    """
    TrainingDataAgent: Cleans datasets and removes duplicates for training.
    """
    def __init__(self, agent_id: str = "training-data-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Clean dataset and remove duplicates.
        Input: {"dataset": list}
        Output: {"cleaned_data": list, "summary": str}
        """
        dataset = task_details.get("dataset", [])
        # Placeholder logic
        cleaned_data = list(dict.fromkeys(dataset))
        summary = f"Cleaned dataset, removed duplicates. Original: {len(dataset)}, Cleaned: {len(cleaned_data)}."
        return {"cleaned_data": cleaned_data, "summary": summary}
