"""
Lightweight Real-Time Awareness Layer (server-side helper).

This module provides an `AwarenessLayer` class to accept editor events
from the extension (via WebSocket or HTTP) and forward them to other
components (MemoryAgent, Cache prefetch, Analyzer triggers).

This is a minimal, framework-agnostic skeleton: integrate into your
API gateway or a small Flask/FastAPI app later.
"""
import json
import time
import logging
from typing import Callable, Dict, Any

from backend.agents.memory_agent import MemoryAgent
from backend.cache import CacheManager

logging.basicConfig(level=logging.INFO)


class AwarenessLayer:
    def __init__(self, memory: MemoryAgent = None, cache: CacheManager = None):
        self.memory = memory or MemoryAgent()
        self.cache = cache or CacheManager()
        # simple subscribers: event_type -> callable(event)
        self.subscribers = {}

    def subscribe(self, event_type: str, cb: Callable[[Dict[str, Any]], None]):
        self.subscribers.setdefault(event_type, []).append(cb)

    def handle_event(self, evt: Dict[str, Any]):
        """Process an incoming event dict from the extension.

        Expected envelope: {id, type, payload, session_id, timestamp}
        """
        etype = evt.get('type')
        payload = evt.get('payload', {})
        session_id = evt.get('session_id', 'anon')

        logging.info(f"AwarenessLayer: event {etype} for session {session_id}")

        # persist to session memory for quick retrieval
        if etype in ('file.open', 'file.save', 'file.touch'):
            path = payload.get('path')
            diff = payload.get('diffSummary', payload.get('diff', ''))
            self.memory.touch_file(session_id, path, diff)
            # prefetch graph chunks
            try:
                self.cache.prefetch([path])
            except Exception:
                logging.debug('cache prefetch failed')

        if etype == 'test.failed':
            self.memory.record_error(session_id, payload.get('path', ''), payload.get('error', ''))

        # notify subscribers
        for cb in self.subscribers.get(etype, []):
            try:
                cb(evt)
            except Exception as e:
                logging.warning(f"subscriber failed: {e}")

        return {'ok': True}
