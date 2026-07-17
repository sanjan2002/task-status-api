# Deploying to Google Cloud Run

These are the exact steps to deploy this service and get real, honest
"deployed on GCP" experience — not just a Dockerfile that's never been run.

## Prerequisites
1. A GCP account (free tier is enough — Cloud Run has a generous always-free quota)
2. `gcloud` CLI installed: https://cloud.google.com/sdk/docs/install
3. A GCP project created (via console.cloud.google.com or `gcloud projects create`)

## Steps

```bash
# 1. Authenticate and set your project
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# 2. Enable required APIs
gcloud services enable run.googleapis.com artifactregistry.googleapis.com

# 3. Build and deploy directly from source (Cloud Run builds the Dockerfile for you)
gcloud run deploy task-status-api \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080

# 4. gcloud will print a live URL when done, e.g.:
# https://task-status-api-xxxxx-uc.a.run.app

# 5. Test it
curl https://task-status-api-xxxxx-uc.a.run.app/health

curl -X POST https://task-status-api-xxxxx-uc.a.run.app/tasks \
  -H "Content-Type: application/json" \
  -d '{"name": "test-task"}'
```

## Optional: add Cloud SQL for persistent storage
The current cache layer is in-memory (resets on restart/redeploy — fine for a
demo, not for production). To make this genuinely production-style:

```bash
gcloud sql instances create task-api-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=us-central1
```

Then swap `app/cache.py`'s in-memory dict for an `asyncpg` connection pool
pointed at the Cloud SQL instance. This is the natural "next step" to mention
in an interview if asked how you'd productionize it further.

## What to say about this in an interview
- Why Cloud Run specifically: serverless, scales to zero, no cluster management
  — appropriate for a small service, unlike GKE which is overkill here.
- Why the in-memory cache is a known limitation: it doesn't survive instance
  restarts or scale across multiple Cloud Run instances; Cloud Memorystore
  (managed Redis) would fix that.
- Why the queue is asyncio.Queue and not real Pub/Sub: for a single-instance
  demo it's sufficient and keeps the project runnable with zero external
  dependencies; the `TaskQueue` class is intentionally shaped so it could be
  swapped for `google-cloud-pubsub` without changing the API layer.
