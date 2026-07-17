"""
Async Task Status API
----------------------
A small backend service demonstrating:
- Async/await FastAPI route handlers
- Redis-backed caching for read-heavy endpoints
- A simple message-driven background worker pattern (simulating Pub/Sub)
- Basic rate limiting middleware
- Structured logging for observability

Designed as a portfolio piece aligned with backend engineering practices:
async Python, message-driven architecture, and cloud-native deployment (GCP Cloud Run).
"""

import asyncio
import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.cache import RedisCache
from app.queue import TaskQueue
from app.rate_limiter import RateLimiter

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("task_api")

cache = RedisCache()
queue = TaskQueue()
rate_limiter = RateLimiter(max_requests=20, window_seconds=60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: connect to cache and start the background worker
    await cache.connect()
    worker_task = asyncio.create_task(queue.run_worker())
    logger.info("Background worker started")
    yield
    # Shutdown: cancel worker and close connections
    worker_task.cancel()
    await cache.close()
    logger.info("Shutdown complete")


app = FastAPI(title="Task Status API", lifespan=lifespan)


class TaskCreateRequest(BaseModel):
    name: str
    payload: Optional[dict] = None


class TaskResponse(BaseModel):
    task_id: str
    status: str
    name: str


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    if not rate_limiter.allow(client_ip):
        return JSONResponse(status_code=429, content={"detail": "Too many requests"})
    response = await call_next(request)
    return response


@app.post("/tasks", response_model=TaskResponse, status_code=202)
async def create_task(req: TaskCreateRequest):
    """
    Creates a task and publishes it to the async processing queue.
    Returns immediately with status 'queued' rather than blocking on processing —
    mirrors a real message-driven architecture (e.g. Pub/Sub -> worker).
    """
    task_id = str(uuid.uuid4())
    task = {"task_id": task_id, "name": req.name, "payload": req.payload, "status": "queued"}

    await cache.set(task_id, task)
    await queue.publish(task)

    logger.info(f"Task {task_id} created and queued")
    return TaskResponse(task_id=task_id, status="queued", name=req.name)


@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task_status(task_id: str):
    """
    Reads task status. Checks cache first (fast path); this is the
    read-heavy endpoint the caching layer is designed to protect.
    """
    task = await cache.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse(task_id=task["task_id"], status=task["status"], name=task["name"])


@app.get("/health")
async def health_check():
    """Basic liveness/readiness probe for Cloud Run / Kubernetes."""
    return {"status": "ok", "timestamp": time.time()}
