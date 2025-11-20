import ast
import logging
import traceback
from typing import Dict, Any

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class DebuggerAgent(BaseAgent):
    """
    DebuggerAgent: lightweight static checks and traceback parsing helper.
    """

    def __init__(self, agent_id: str = "debugger-agent"):
        super().__init__(agent_id)

    def check_syntax(self, file_path: str) -> Dict[str, Any]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                src = f.read()
            compile(src, file_path, 'exec')
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def analyze_traceback(self, trace: str) -> Dict[str, Any]:
        # Attempt to extract the most relevant frame and message
        try:
            tb_lines = trace.strip().splitlines()
            # last non-empty line likely the exception message
            last = next((l for l in reversed(tb_lines) if l.strip()), '')
            return {"summary": last, "frames": tb_lines}
        except Exception:
            return {"summary": "unparseable_traceback", "frames": []}

    def execute_task(self, task_details: dict) -> dict:
        mode = task_details.get('mode')
        if mode == 'syntax_check':
            path = task_details.get('file_path')
            return self.check_syntax(path)
        elif mode == 'analyze_trace':
            trace = task_details.get('trace', '')
            return self.analyze_traceback(trace)
        else:
            return {"error": "unknown_mode"}
