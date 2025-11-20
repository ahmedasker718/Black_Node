"""
Smart caching manager with Hot / Warm / Cold tiers.

This is a lightweight, process-local cache manager useful for the
Analyzer/Graph prefetching. It uses simple LRU heuristics and promotions.
"""
import time
import threading
from collections import OrderedDict
from typing import Any, List


class TieredCache:
    def __init__(self, capacity: int = 200):
        self._data = OrderedDict()
        self.capacity = capacity
        self.lock = threading.Lock()

    def get(self, key: str):
        with self.lock:
            val = self._data.pop(key, None)
            if val is None:
                return None
            # move to end as recently used
            self._data[key] = val
            return val

    def put(self, key: str, value: Any):
        with self.lock:
            if key in self._data:
                self._data.pop(key)
            self._data[key] = {'value': value, 'ts': time.time()}
            # evict oldest
            while len(self._data) > self.capacity:
                self._data.popitem(last=False)

    def has(self, key: str) -> bool:
        with self.lock:
            return key in self._data

    def keys(self) -> List[str]:
        with self.lock:
            return list(self._data.keys())


class CacheManager:
    """Three-tier cache: hot, warm, cold.

    - hot: small, frequently accessed (session hotfiles)
    - warm: related to current task
    - cold: fallback LRU for rest
    """

    def __init__(self, hot_capacity=50, warm_capacity=200, cold_capacity=2000):
        self.hot = TieredCache(hot_capacity)
        self.warm = TieredCache(warm_capacity)
        self.cold = TieredCache(cold_capacity)

    def get(self, key: str):
        # check hot -> warm -> cold, promote on hit
        v = self.hot.get(key)
        if v is not None:
            return v['value']
        v = self.warm.get(key)
        if v is not None:
            # promote to hot
            self.hot.put(key, v['value'])
            return v['value']
        v = self.cold.get(key)
        if v is not None:
            # promote to warm
            self.warm.put(key, v['value'])
            return v['value']
        return None

    def put_hot(self, key: str, value: Any):
        self.hot.put(key, value)

    def put_warm(self, key: str, value: Any):
        self.warm.put(key, value)

    def put_cold(self, key: str, value: Any):
        self.cold.put(key, value)

    def prefetch(self, paths: List[str]):
        """Prefetch placeholder: in real system, would dispatch analyzer partials.
        Here we simulate by marking keys in warm cache with timestamp placeholder.
        """
        for p in paths:
            if not self.warm.has(p):
                self.warm.put(p, {'prefetched': True, 'ts': time.time()})
