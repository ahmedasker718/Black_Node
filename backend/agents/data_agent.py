from backend.agents.base_agent import BaseAgent

class DataAgent(BaseAgent):
    """
    DataAgent: Analyzes CSV/JSON data, detects anomalies, and suggests models.
    """
    def __init__(self, agent_id: str = "data-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Analyze CSV/JSON, detect anomalies, and suggest models.
        Input: {"data_file": str, "data_type": str}
        Output: {"anomalies": list, "suggested_models": list, "summary": str}
        """
        data_file = task_details.get("data_file", "")
        data_type = task_details.get("data_type", "csv")
        # Placeholder logic
        if data_file:
            anomalies = ["outlier at row 5"]
            suggested_models = ["LinearRegression"]
            summary = f"Analyzed {data_type} file {data_file}, detected anomalies and suggested models."
        else:
            anomalies = []
            suggested_models = []
            summary = "No data file provided."
        return {"anomalies": anomalies, "suggested_models": suggested_models, "summary": summary}
