import logging
from typing import Dict, Any

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class ExtensionsAgent(BaseAgent):
    """
    ExtensionsAgent: helper for VS Code extension integration tasks.
    This is a lightweight local helper that prepares actionable payloads
    the extension can consume (commands, snippets, notifications).
    """

    def __init__(self, agent_id: str = "extensions-agent"):
        super().__init__(agent_id)

    def register_command(self, command_id: str, title: str) -> Dict[str, Any]:
        # For prototype we return a simple manifest object the extension can use
        cmd = {"command": command_id, "title": title}
        logging.info(f"ExtensionsAgent register_command: {cmd}")
        return {"registered": True, "command": cmd}

    def show_quick_pick(self, items: list, place_holder: str = '') -> Dict[str, Any]:
        # This function returns a payload that the frontend (extension) should render.
        return {"type": "quick_pick", "items": items, "place_holder": place_holder}

    def execute_task(self, task_details: dict) -> dict:
        action = task_details.get('action')
        if action == 'register_command':
            return self.register_command(task_details.get('id'), task_details.get('title'))
        if action == 'quick_pick':
            return self.show_quick_pick(task_details.get('items', []), task_details.get('place_holder', ''))
        return {"error": "unknown_action"}
