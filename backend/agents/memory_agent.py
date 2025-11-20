import time
import json
import os
from typing import Dict, Any
import threading
import logging

from backend.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)


class MemoryAgent(BaseAgent):
    """
    MemoryAgent holds Project Memory and User Memory for the session.

    - Project Memory: tracks files touched, recent diffs, recent errors, coding patterns.
    - User Memory: per-user preferences, explanation style, detail level.

    This is an in-memory agent with optional persistent snapshot to disk.
    """

    def __init__(self, agent_id: str = "memory-agent", persist_path: str = '/tmp/blacknode_memory.json'):
        super().__init__(agent_id)
        self._lock = threading.Lock()
        self.persist_path = persist_path
        # structure
        self.state: Dict[str, Any] = {
            'sessions': {},  # session_id -> session data
            'users': {},     # user_id -> preferences
        }
        # load if exists
        try:
            if os.path.exists(self.persist_path):
                with open(self.persist_path, 'r', encoding='utf-8') as f:
                    self.state = json.load(f)
        except Exception:
            logging.info('MemoryAgent: no prior snapshot')

    def snapshot(self):
        try:
            os.makedirs(os.path.dirname(self.persist_path), exist_ok=True)
            with open(self.persist_path, 'w', encoding='utf-8') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            logging.warning(f"MemoryAgent snapshot failed: {e}")

    # Project Memory utilities
    def touch_file(self, session_id: str, path: str, diff_summary: str = ''):
        with self._lock:
            sess = self.state['sessions'].setdefault(session_id, {'touched_files': {}, 'events': []})
            sess['touched_files'][path] = {'last_touched': time.time(), 'diff': diff_summary}
            sess['events'].append({'type': 'file.touch', 'path': path, 'ts': time.time()})
        self.snapshot()
        return {'ok': True}

    def record_error(self, session_id: str, path: str, error: str):
        with self._lock:
            sess = self.state['sessions'].setdefault(session_id, {'touched_files': {}, 'events': []})
            sess['events'].append({'type': 'error', 'path': path, 'error': error, 'ts': time.time()})
        self.snapshot()
        return {'ok': True}

    # User Memory utilities
    def set_user_pref(self, user_id: str, prefs: Dict[str, Any]):
        with self._lock:
            self.state['users'].setdefault(user_id, {}).update(prefs)
        self.snapshot()
        return {'ok': True}

    def get_user_pref(self, user_id: str) -> Dict[str, Any]:
        return self.state['users'].get(user_id, {})

    def get_session_snapshot(self, session_id: str) -> Dict[str, Any]:
        return self.state['sessions'].get(session_id, {})

    def execute_task(self, task_details: dict) -> dict:
        action = task_details.get('action')
        if action == 'touch_file':
            return self.touch_file(task_details.get('session_id', 'anon'), task_details.get('path', ''), task_details.get('diff', ''))
        if action == 'record_error':
            return self.record_error(task_details.get('session_id', 'anon'), task_details.get('path', ''), task_details.get('error', ''))
        if action == 'set_user_pref':
            return self.set_user_pref(task_details.get('user_id', 'anon'), task_details.get('prefs', {}))
        if action == 'get_session':
            return self.get_session_snapshot(task_details.get('session_id', 'anon'))
        if action == 'get_user':
            return self.get_user_pref(task_details.get('user_id', 'anon'))
        return {'error': 'unknown_action'}
