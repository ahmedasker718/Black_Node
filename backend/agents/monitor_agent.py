from backend.agents.base_agent import BaseAgent

class MonitorAgent(BaseAgent):
    """
    MonitorAgent: Tracks errors and latency, simulates crashes and captures them.
    """
    def __init__(self, agent_id: str = "monitor-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Track errors and latency, simulate crash capture.
        Input: {"events": list}
        Output: {"errors": list, "latency": float, "crash_captured": bool, "summary": str}
        """
        events = task_details.get("events", [])
        # Placeholder logic
        errors = [e for e in events if e.get("type") == "error"]
        latency = 0.1 * len(events)
        crash_captured = any(e.get("type") == "crash" for e in events)
        summary = f"Tracked {len(errors)} errors, latency: {latency}, crash captured: {crash_captured}."
        return {"errors": errors, "latency": latency, "crash_captured": crash_captured, "summary": summary}
