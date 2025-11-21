from backend.agents.base_agent import BaseAgent

class ReportAgent(BaseAgent):
    """
    ReportAgent: Generates PDF/HTML reports and summarizes agent results.
    """
    def __init__(self, agent_id: str = "report-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Generate PDF/HTML report and summarize agent results.
        Input: {"results": list, "format": str}
        Output: {"report": str, "summary": str}
        """
        results = task_details.get("results", [])
        format_ = task_details.get("format", "pdf")
        # Placeholder logic
        report = f"Report ({format_}):\n" + "\n".join([str(r) for r in results])
        summary = f"Generated {format_} report summarizing {len(results)} agent results."
        return {"report": report, "summary": summary}
