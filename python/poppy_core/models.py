"""Shared, provider-neutral task models for POPPY."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4


class AgentKind(str, Enum):
    ANDROID = "android"
    DEVELOPER = "developer"
    RESEARCH = "research"
    GENERAL = "general"


class RiskLevel(str, Enum):
    LOW = "low"
    SENSITIVE = "sensitive"


class TaskStatus(str, Enum):
    PLANNED = "planned"
    AWAITING_CONFIRMATION = "awaiting_confirmation"
    READY = "ready"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class TaskRequest:
    instruction: str
    source: str = "text"
    task_id: str = field(default_factory=lambda: str(uuid4()))
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.instruction.strip():
            raise ValueError("instruction must not be empty")
        if self.source not in {"text", "voice", "api"}:
            raise ValueError("source must be text, voice, or api")


@dataclass(frozen=True)
class PlanStep:
    step_id: str
    description: str
    tool: str
    risk: RiskLevel = RiskLevel.LOW
    requires_confirmation: bool = False


@dataclass(frozen=True)
class TaskPlan:
    task_id: str
    agent: AgentKind
    steps: tuple[PlanStep, ...]
    explanation: str


@dataclass
class TaskRecord:
    request: TaskRequest
    plan: TaskPlan
    status: TaskStatus
    completed_steps: list[str] = field(default_factory=list)
    error: str | None = None
