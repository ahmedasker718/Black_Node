import json
import logging
import os
import time
from typing import Dict, Any, List

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class CapacitorAgent(BaseAgent):
    """
    CapacitorAgent: collects anonymized events for future training/data.
    Respects `allow_collection` flag and performs simple sanitization.
    """

    def __init__(self, storage_path: str = '/tmp/blacknode_capacitor.json', agent_id: str = 'capacitor-agent'):
        super().__init__(agent_id)
        self.storage_path = storage_path
        self.buffer: List[Dict[str, Any]] = []

    def sanitize(self, event: Dict[str, Any]) -> Dict[str, Any]:
        # remove obvious secrets keys
        s = dict(event)
        for k in list(s.keys()):
            if 'key' in k.lower() or 'secret' in k.lower() or 'token' in k.lower():
                s[k] = '[REDACTED]'
        return s

    def collect(self, event: Dict[str, Any], allow_collection: bool = False) -> Dict[str, Any]:
        if not allow_collection:
            return {"collected": False, "reason": "consent_required"}
        ev = self.sanitize(event)
        ev['_ts'] = time.time()
        self.buffer.append(ev)
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.buffer, f, indent=2)
        except Exception:
            pass
        return {"collected": True}

    def execute_task(self, task_details: dict) -> dict:
        return self.collect(task_details.get('event', {}), task_details.get('allow_collection', False))
