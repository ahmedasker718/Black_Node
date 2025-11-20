from abc import ABC, abstractmethod

class BaseAgent(ABC):
    """
    Abstract base class for all BlackNode agents.
    """

    def __init__(self, agent_id: str):
        self.agent_id = agent_id

    @abstractmethod
    def execute_task(self, task_details: dict) -> dict:
        """
        Execute a task assigned to the agent.

        :param task_details: A dictionary containing the details of the task.
        :return: A dictionary with the result of the task execution.
        """
        pass

    def get_status(self) -> dict:
        """
        Get the current status of the agent.

        :return: A dictionary with the agent's status.
        """
        return {"agent_id": self.agent_id, "status": "running"}

