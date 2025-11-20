from backend.agents.base_agent import BaseAgent
import logging
from backend.mq import MessageQueue
import uuid
import time
from typing import Any, Dict

logging.basicConfig(level=logging.INFO)


class CoreAgent(BaseAgent):
    """
    The BlackNode Core agent, responsible for coordinating other agents.
    """

    def __init__(self, agent_id: str = "blacknode-core", rabbitmq_host: str = 'localhost'):
        super().__init__(agent_id)
        self.rabbitmq_host = rabbitmq_host
        self.mq = MessageQueue(host=self.rabbitmq_host, queue='task_queue')

    def execute_task(self, task_details: dict) -> dict:
        """
        Receives a task, logs it, and publishes to RabbitMQ via the MessageQueue wrapper.

        Returns a dictionary with publish status and any error message.
        """
        logging.info(f"CoreAgent received task: {task_details}")

        # Build a typed message envelope with metadata
        envelope: Dict[str, Any] = {
            "id": str(uuid.uuid4()),
            "type": "task.execute",
            "origin": self.agent_id,
            "priority": task_details.get("priority", "normal"),
            "timestamp": int(time.time()),
            "ttl": task_details.get("ttl", 3600),
            "trace_id": str(uuid.uuid4()),
            "payload": task_details,
        }

        # Simple routing heuristic to select a target agent for the consumer
        task_name = (task_details.get("task_name") or "").lower()
        spec_title = ""
        if isinstance(task_details.get("spec"), dict):
            spec_title = (task_details["spec"].get("title") or "").lower()

        target = "core"
        if "plan" in task_name or "login" in task_name or "auth" in task_name or "planner" in spec_title:
            target = "planner"
        elif "test" in task_name or "tests" in str(task_details.get("details", {})).lower():
            target = "testing"
        elif "devops" in task_name or task_details.get("details", {}).get("ci_platform"):
            target = "devops"

        envelope["target"] = target

        success, error = self.mq.publish(envelope)

        result = {
            "status": "task_received",
            "published": success,
            "error": error,
            "envelope": envelope,
        }

        return result

