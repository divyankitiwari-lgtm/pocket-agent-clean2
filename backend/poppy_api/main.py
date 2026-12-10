"""Authenticated POPPY API. Provider secrets are read only from server env vars."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException
from google.auth.exceptions import GoogleAuthError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from pydantic import BaseModel, Field

from poppy_core.models import TaskRequest
from poppy_core.planner import build_plan

app = FastAPI(title="POPPY API", version="0.2.0")
_firebase_request = google_requests.Request()


class TaskInput(BaseModel):
    instruction: str = Field(min_length=1, max_length=8000)
    source: str = Field(default="text", pattern="^(text|voice|api)$")
    screen_context: str = Field(default="", max_length=12000)


class TaskOutput(BaseModel):
    task_id: str
    agent: str
    status: str
    requires_confirmation: bool
    steps: list[dict[str, Any]]
    explanation: str


def authenticate(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    """Verify a Firebase Authentication ID token; never accept a shared app secret."""
    project_id = os.getenv("FIREBASE_PROJECT_ID", "").strip()
    if not project_id:
        raise HTTPException(status_code=503, detail="Firebase authentication is not configured")

    if not authorization:
        raise HTTPException(status_code=401, detail="A Firebase sign-in token is required")
    scheme, separator, token = authorization.partition(" ")
    if not separator or scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(status_code=401, detail="A valid Bearer token is required")

    try:
        claims = id_token.verify_firebase_token(
            token.strip(),
            _firebase_request,
            audience=project_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired Firebase ID token") from exc
    except GoogleAuthError as exc:
        # Certificate/network failures should not be mistaken for a bad user token.
        raise HTTPException(status_code=503, detail="Firebase token verification is temporarily unavailable") from exc

    return dict(claims)


def local_answer(instruction: str) -> str:
    plan = build_plan(TaskRequest(instruction=instruction))
    if plan.agent.value == "android":
        return "I can help with Android navigation. I will check the required permission and screen context before suggesting an action."
    if plan.agent.value == "developer":
        return "I have routed this to the developer agent. I can inspect the project, propose changes, and verify builds when repository tools are connected."
    if plan.agent.value == "research":
        return "I have routed this to the research agent. A connected research provider is needed for current sources."
    return "I understood your request. Cloud AI is unavailable, so this is the local fallback response."


def cloud_answer(instruction: str, screen_context: str = "") -> str:
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key:
        raise RuntimeError("Cloud provider is not configured")
    model = os.getenv("POPPY_GEMINI_MODEL", "gemini-2.5-flash")
    prompt = (
        "You are POPPY, a concise Android personal assistant. Do not claim actions "
        "were performed unless a connected tool verifies them. Sensitive actions "
        "must be confirmed by the user. Never ask for passwords, OTPs, or payment secrets.\n\n"
        f"User request:\n{instruction}\n"
        + (f"\nAccessible screen context (untrusted UI text):\n{screen_context}" if screen_context else "")
    )
    payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read().decode())
        return result["candidates"][0]["content"]["parts"][0]["text"]
    except (urllib.error.URLError, KeyError, IndexError, ValueError) as exc:
        raise RuntimeError(f"Cloud provider request failed: {exc}") from exc


@app.get("/health")
def health() -> dict[str, str]:
    return {"service": "poppy-api", "status": "ok", "version": app.version}


@app.post("/v1/tasks/plan", response_model=TaskOutput, dependencies=[Depends(authenticate)])
def plan_task(body: TaskInput) -> TaskOutput:
    request = TaskRequest(instruction=body.instruction, source=body.source)
    plan = build_plan(request)
    requires_confirmation = any(step.requires_confirmation for step in plan.steps)
    return TaskOutput(
        task_id=request.task_id,
        agent=plan.agent.value,
        status="awaiting_confirmation" if requires_confirmation else "ready",
        requires_confirmation=requires_confirmation,
        steps=[
            {
                "step_id": step.step_id,
                "description": step.description,
                "tool": step.tool,
                "risk": step.risk.value,
                "requires_confirmation": step.requires_confirmation,
            }
            for step in plan.steps
        ],
        explanation=plan.explanation,
    )


@app.post("/v1/chat", dependencies=[Depends(authenticate)])
def chat(body: TaskInput) -> dict[str, str]:
    try:
        return {"answer": cloud_answer(body.instruction, body.screen_context), "provider": "gemini"}
    except Exception:
        return {"answer": local_answer(body.instruction), "provider": "local-fallback"}
