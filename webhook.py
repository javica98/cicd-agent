"""
GitHub Webhook Receiver
=======================
FastAPI server that listens for GitHub pull request events and triggers
the code review agent automatically.

Setup:
    1. Install dependencies:
           pip install -r requirements.txt

    2. Configure environment (.env):
           GITHUB_WEBHOOK_SECRET=<secret you set in GitHub>
           ANTHROPIC_API_KEY=<your key>
           GITHUB_TOKEN=<your token>

    3. Run locally:
           uvicorn webhook:app --host 0.0.0.0 --port 8000 --reload

    4. Expose to internet for GitHub (development):
           ngrok http 8000
           # Use the ngrok URL as the webhook URL in GitHub

    5. Register on GitHub:
           Repo -> Settings -> Webhooks -> Add webhook
           Payload URL: https://<your-domain>/github-webhook
           Content type: application/json
           Secret: <same as GITHUB_WEBHOOK_SECRET>
           Events: Pull requests

Endpoints:
    POST /github-webhook    — GitHub event receiver
    GET  /health            — Health check
    GET  /status            — Active reviews status
"""

import asyncio
import hashlib
import hmac
import json
import logging
import os
import time
from contextlib import asynccontextmanager
from typing import Any

import httpx
from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from agent import fetch_pr_diff, review_pr

load_dotenv()

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("webhook")


# ---------------------------------------------------------------------------
# In-memory review tracker (replace with Redis in production)
# ---------------------------------------------------------------------------

class ReviewTracker:
    """Track active and completed reviews to avoid duplicate processing."""

    def __init__(self) -> None:
        self._active: dict[str, float] = {}    # key -> start_time
        self._completed: dict[str, dict] = {}  # key -> result summary

    def key(self, repo: str, pr_number: int, head_sha: str) -> str:
        return f"{repo}#{pr_number}@{head_sha}"

    def is_active(self, repo: str, pr_number: int, head_sha: str) -> bool:
        return self.key(repo, pr_number, head_sha) in self._active

    def start(self, repo: str, pr_number: int, head_sha: str) -> None:
        self._active[self.key(repo, pr_number, head_sha)] = time.time()

    def finish(
        self, repo: str, pr_number: int, head_sha: str, verdict: str
    ) -> None:
        k = self.key(repo, pr_number, head_sha)
        elapsed = time.time() - self._active.pop(k, time.time())
        self._completed[k] = {
            "repo": repo,
            "pr": pr_number,
            "sha": head_sha,
            "verdict": verdict,
            "elapsed_seconds": round(elapsed, 1),
            "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        # Keep only the last 100 completed reviews
        if len(self._completed) > 100:
            oldest = next(iter(self._completed))
            del self._completed[oldest]

    def status(self) -> dict:
        return {
            "active_reviews": len(self._active),
            "active": [
                {"key": k, "running_seconds": round(time.time() - t, 1)}
                for k, t in self._active.items()
            ],
            "recent_completed": list(self._completed.values())[-10:],
        }


tracker = ReviewTracker()


# ---------------------------------------------------------------------------
# Signature verification
# ---------------------------------------------------------------------------

def verify_github_signature(payload: bytes, signature_header: str | None) -> bool:
    """
    Verify that the request came from GitHub using HMAC-SHA256.
    https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries
    """
    secret = os.getenv("GITHUB_WEBHOOK_SECRET")
    if not secret:
        log.warning("GITHUB_WEBHOOK_SECRET not set — skipping signature verification")
        return True  # Allow in development; set secret in production

    if not signature_header or not signature_header.startswith("sha256="):
        return False

    expected = hmac.new(
        secret.encode("utf-8"),
        msg=payload,
        digestmod=hashlib.sha256,
    ).hexdigest()

    received = signature_header[len("sha256="):]
    return hmac.compare_digest(expected, received)


# ---------------------------------------------------------------------------
# Background review task
# ---------------------------------------------------------------------------

async def run_review_background(
    repo: str,
    pr_number: int,
    head_sha: str,
    pr_title: str,
) -> None:
    """Run the full review pipeline in the background."""
    log.info("Review started  repo=%s pr=%d sha=%s", repo, pr_number, head_sha[:8])
    tracker.start(repo, pr_number, head_sha)

    try:
        diff = await fetch_pr_diff(repo, pr_number)

        if not diff.strip():
            log.info("PR #%d has empty diff — skipping review", pr_number)
            tracker.finish(repo, pr_number, head_sha, "SKIP")
            return

        result = await review_pr(
            diff=diff,
            repo=repo,
            pr_number=pr_number,
        )
        tracker.finish(repo, pr_number, head_sha, result.verdict)
        log.info(
            "Review finished repo=%s pr=%d verdict=%s",
            repo, pr_number, result.verdict,
        )

    except httpx.HTTPStatusError as exc:
        log.error("GitHub API error: %s", exc)
        tracker.finish(repo, pr_number, head_sha, "ERROR")
    except Exception as exc:
        log.exception("Unexpected error during review of %s#%d: %s", repo, pr_number, exc)
        tracker.finish(repo, pr_number, head_sha, "ERROR")


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("CI/CD Code Review Webhook starting up")
    yield
    log.info("CI/CD Code Review Webhook shutting down")


app = FastAPI(
    title="CI/CD Code Review Webhook",
    description="Receives GitHub PR events and triggers automated code review",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health_check() -> dict:
    """Simple health check endpoint."""
    return {"status": "ok"}


@app.get("/status")
async def review_status() -> dict:
    """Return the status of active and recent reviews."""
    return tracker.status()


@app.post("/github-webhook")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
) -> Response:
    """
    Receive a GitHub webhook event and trigger a code review for PR events.

    GitHub sends events for many action types. We act on:
    - pull_request.opened       — new PR created
    - pull_request.synchronize  — new commit pushed to existing PR
    - pull_request.reopened     — closed PR reopened

    All other events receive a 200 OK but are ignored.
    """
    # Read raw body before parsing (needed for HMAC verification)
    body = await request.body()

    # Verify signature
    signature = request.headers.get("X-Hub-Signature-256")
    if not verify_github_signature(body, signature):
        log.warning("Invalid webhook signature — rejecting request")
        raise HTTPException(status_code=401, detail="Invalid signature")

    # Parse event type
    event_type = request.headers.get("X-GitHub-Event", "unknown")
    delivery_id = request.headers.get("X-GitHub-Delivery", "unknown")

    log.info("Received event=%s delivery=%s", event_type, delivery_id)

    # Only handle pull_request events
    if event_type != "pull_request":
        return JSONResponse(
            status_code=200,
            content={"message": f"Event '{event_type}' ignored"},
        )

    # Parse payload
    try:
        payload: dict[str, Any] = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    action = payload.get("action")
    pr = payload.get("pull_request", {})
    repo = payload.get("repository", {}).get("full_name", "")
    pr_number = pr.get("number")
    head_sha = pr.get("head", {}).get("sha", "")
    pr_title = pr.get("title", "")
    is_draft = pr.get("draft", False)

    # Only review on relevant actions
    if action not in ("opened", "synchronize", "reopened"):
        return JSONResponse(
            status_code=200,
            content={"message": f"Action '{action}' ignored"},
        )

    # Skip draft PRs
    if is_draft:
        log.info("PR #%d is a draft — skipping review", pr_number)
        return JSONResponse(
            status_code=200,
            content={"message": "Draft PR ignored"},
        )

    # Validate required fields
    if not repo or not pr_number or not head_sha:
        raise HTTPException(
            status_code=400,
            detail="Missing required fields: repo, pr_number, or head_sha",
        )

    # Deduplicate: skip if this exact commit is already being reviewed
    if tracker.is_active(repo, pr_number, head_sha):
        log.info(
            "Review already in progress for %s#%d@%s — skipping duplicate",
            repo, pr_number, head_sha[:8],
        )
        return JSONResponse(
            status_code=200,
            content={"message": "Review already in progress for this commit"},
        )

    log.info(
        "Queuing review: repo=%s pr=%d action=%s title=%r",
        repo, pr_number, action, pr_title,
    )

    # Run review in background so we can return 200 immediately
    # (GitHub expects a response within 10 seconds)
    background_tasks.add_task(
        run_review_background,
        repo=repo,
        pr_number=pr_number,
        head_sha=head_sha,
        pr_title=pr_title,
    )

    return JSONResponse(
        status_code=202,
        content={
            "message": "Review queued",
            "repo": repo,
            "pr": pr_number,
            "sha": head_sha[:8],
        },
    )


# ---------------------------------------------------------------------------
# Dev entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "webhook:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=os.getenv("DEBUG", "false").lower() == "true",
        log_level="info",
    )
