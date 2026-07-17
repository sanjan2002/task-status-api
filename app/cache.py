"""
Cache layer abstraction.

Uses an in-memory dict by default so the project runs with zero external
dependencies out of the box. In a real deployment, swap this for redis.asyncio
(see the commented block below) — the interface (connect/get/set/close)
stays identical, which is the point: the rest of the app never needs to change.
"""

import asyncio
from typing import Optional


class RedisCache:
    def __init__(self):
        self._store: dict = {}
        self._lock = asyncio.Lock()
        # Real Redis version would instead do:
        # import redis.asyncio as redis
        # self._client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    async def connect(self):
        # Placeholder for real connection setup (ping, pool init, etc.)
        await asyncio.sleep(0)

    async def get(self, key: str) -> Optional[dict]:
        async with self._lock:
            return self._store.get(key)

    async def set(self, key: str, value: dict, ttl_seconds: int = 300):
        async with self._lock:
            self._store[key] = value
        # Real Redis version: await self._client.set(key, json.dumps(value), ex=ttl_seconds)

    async def close(self):
        await asyncio.sleep(0)
