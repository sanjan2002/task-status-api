# Async Task Status API

A small backend service demonstrating async Python, a message-driven
processing pattern, and cloud-native deployment practices.

## What it does
- Accepts a task via `POST /tasks`, returns immediately with a `queued`
  status (non-blocking), and processes the task asynchronously in the
  background — the same request/response shape you'd get from a real
  Pub/Sub-backed system.
- `GET /tasks/{id}` reads status from a cache layer, simulating a
  read-heavy endpoint pattern.
- Includes a basic sliding-window rate limiter as request middleware.
- Fully async (`async def` routes, `asyncio.Queue`, `asyncio.Lock`) —
  no blocking calls in the request path.

## Why I built it this way
I wanted a small project that actually exercises the concepts I list on my
resume rather than just naming them: async/await, message-driven
architecture, caching, rate limiting, and containerized cloud deployment.
Each module has a comment explaining the design tradeoff and what a real
production version would add (see `DEPLOY.md` for the Cloud Run + Cloud SQL
path).

## Project structure
```
app/
  main.py          — FastAPI routes, middleware, app lifecycle
  cache.py         — async cache abstraction (in-memory; swap-in-ready for Redis)
  queue.py         — publish/consume pattern simulating Pub/Sub
  rate_limiter.py  — sliding-window rate limiter
tests/
  test_main.py     — endpoint tests, including rate-limit behavior
Dockerfile         — container build, Cloud Run-ready (reads $PORT)
DEPLOY.md          — step-by-step GCP Cloud Run deployment guide
```

## Running locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# then visit http://localhost:8000/docs for interactive API docs
```

## Running tests
```bash
pytest tests/ -v
```

## Running with Docker
```bash
docker build -t task-status-api .
docker run -p 8080:8080 task-status-api
```

## Deploying to GCP Cloud Run
See [DEPLOY.md](./DEPLOY.md) for the full walkthrough.

## Known limitations (intentional, for a small demo project)
- Cache and queue are in-memory, so state doesn't survive a restart or scale
  across multiple instances. A production version would use Cloud
  Memorystore (Redis) and Cloud Pub/Sub — the code is structured so both
  swaps are isolated to `cache.py` and `queue.py` without touching the API layer.
- No auth on endpoints — out of scope for this demo, would add before any
  real deployment.
