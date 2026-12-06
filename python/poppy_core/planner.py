"""Conservative deterministic planner; cloud/local LLM planners can implement this interface later."""
from __future__ import annotations

import re
from .models import AgentKind, PlanStep, RiskLevel, TaskPlan, TaskRequest


SENSITIVE_PATTERNS = (
    r"\b(send|text|message)\b",
    r"\b(call|dial|answer)\b",
    r"\b(pay|purchase|buy|order)\b",
    r"\b(delete|remove|erase|uninstall)\b",
    r"\b(password|security|account settings|share .*private)\b",
)


def classify_agent(instruction: str) -> AgentKind:
    text = instruction.lower()
    if any(word in text for word in ("apk", "android app", "build", "compile", "code", "debug", "program")):
        return AgentKind.DEVELOPER
    if any(word in text for word in ("open ", "tap ", "scroll", "settings", "wifi", "wi-fi", "app")):
        return AgentKind.ANDROID
    if any(word in text for word in ("research", "find sources", "documentation", "compare")):
        return AgentKind.RESEARCH
    return AgentKind.GENERAL


def is_sensitive(instruction: str) -> bool:
    text = instruction.lower()
    return any(re.search(pattern, text) for pattern in SENSITIVE_PATTERNS)


def build_plan(request: TaskRequest) -> TaskPlan:
    agent = classify_agent(request.instruction)
    sensitive = is_sensitive(request.instruction)
    risk = RiskLevel.SENSITIVE if sensitive else RiskLevel.LOW
    steps = (
        PlanStep("understand", "Validate the request and required permissions", "policy.check"),
        PlanStep("execute", request.instruction.strip(), f"{agent.value}.dispatch", risk, sensitive),
        PlanStep("verify", "Verify the outcome and report evidence", "task.verify"),
    )
    return TaskPlan(
        task_id=request.task_id,
        agent=agent,
        steps=steps,
        explanation=f"Routed to {agent.value} agent; " + ("user confirmation is required before the action." if sensitive else "eligible for policy-controlled execution."),
    )
