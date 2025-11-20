import subprocess
import logging
from typing import Dict, Any, List

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class GitAgent(BaseAgent):
    """
    GitAgent: thin wrapper around local git for common operations.
    """

    def __init__(self, agent_id: str = "git-agent", repo_path: str = '.'):
        super().__init__(agent_id)
        self.repo_path = repo_path

    def _run(self, args: List[str]) -> Dict[str, Any]:
        try:
            out = subprocess.check_output(['git'] + args, cwd=self.repo_path, stderr=subprocess.STDOUT, text=True)
            return {"ok": True, "output": out}
        except subprocess.CalledProcessError as e:
            return {"ok": False, "output": e.output}

    def status(self) -> Dict[str, Any]:
        return self._run(['status', '--porcelain'])

    def commit(self, message: str) -> Dict[str, Any]:
        self._run(['add', '.'])
        return self._run(['commit', '-m', message])

    def create_branch(self, name: str) -> Dict[str, Any]:
        return self._run(['checkout', '-b', name])

    def list_branches(self) -> Dict[str, Any]:
        return self._run(['branch', '--list'])

    def execute_task(self, task_details: dict) -> dict:
        action = task_details.get('action')
        if action == 'status':
            return self.status()
        if action == 'commit':
            return self.commit(task_details.get('message', 'auto commit'))
        if action == 'branch':
            return self.create_branch(task_details.get('name', 'feature'))
        return {"error": "unknown_action"}
