from backend.agents.base_agent import BaseAgent

class ConfigAgent(BaseAgent):
    """
    ConfigAgent: Generates .env files and secrets templates securely.
    """
    def __init__(self, agent_id: str = "config-agent"):
        super().__init__(agent_id)

    def execute_task(self, task_details: dict) -> dict:
        """
        Generate .env files and secrets templates securely.
        Input: {"secrets": dict}
        Output: {"env_file": str, "summary": str}
        """
        secrets = task_details.get("secrets", {})
        env_lines = [f"{k}={v}" for k, v in secrets.items() if "token" not in k.lower()]
        env_file = "\n".join(env_lines)
        summary = f"Generated .env file with {len(env_lines)} secrets (tokens excluded)."
        return {"env_file": env_file, "summary": summary}
