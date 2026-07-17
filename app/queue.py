"""
Message-driven processing layer.

Simulates a Pub/Sub-style publish/subscribe pattern using asyncio.Queue:
- `publish()` is the producer side (would be a Pub/Sub topic.publish() call in GCP)
- `run_worker()` is the consumer side (would be a Pub/Sub subscriber pull loop)

This keeps request handling (create_task) fast and non-blocking, while actual
task processing happens asynchronously in the background — the same shape as
a real message-driven architecture, just without the external broker.
"""

import asyncio
import logging

logger = logging.getLogger("task_api")


class TaskQueue:
    def __init__(self):
        self._queue: asyncio.Queue = asyncio.Queue()

    async def publish(self, task: dict):
        await self._queue.put(task)

    async def run_worker(self):
        """Long-running consumer loop — analogous to a Pub/Sub subscriber."""
        while True:
            task = await self._queue.get()
            try:
                await self._process(task)
            except Exception as e:
                logger.error(f"Task {task.get('task_id')} failed: {e}")
            finally:
                self._queue.task_done()

    async def _process(self, task: dict):
        # Simulated processing latency — replace with real work
        # (e.g. calling an ML model, writing to Cloud SQL, etc.)
        await asyncio.sleep(2)
        task["status"] = "completed"
        logger.info(f"Task {task['task_id']} completed")
