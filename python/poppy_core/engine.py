"""Milestone 1 orchestration engine; tool execution is intentionally adapter-driven."""
from __future__ import annotations

from .models import TaskRecord, TaskRequest, TaskStatus
from .planner import build_plan


class PoppyEngine:
    def __init__(self) -> None:
        self._tasks: dict[str, TaskRecord] = {}

    def submit(self, request: TaskRequest) -> TaskRecord:
        plan = build_plan(request)
        needs_confirmation = any(step.requires_confirmation for step in plan.steps)
        status = TaskStatus.AWAITING_CONFIRMATION if needs_confirmation else TaskStatus.READY
        record = TaskRecord(request=request, plan=plan, status=status)
        self._tasks[request.task_id] = record
        return record

    def get(self, task_id: str) -> TaskRecord:
        try:
            return self._tasks[task_id]
        except KeyError as exc:
            raise KeyError(f"unknown task: {task_id}") from exc

    def confirm(self, task_id: str) -> TaskRecord:
        record = self.get(task_id)
        if record.status is not TaskStatus.AWAITING_CONFIRMATION:
            raise ValueError("task is not awaiting confirmation")
        record.status = TaskStatus.READY
        return record

    def pause(self, task_id: str) -> TaskRecord:
        record = self.get(task_id)
        if record.status not in {TaskStatus.READY, TaskStatus.RUNNING}:
            raise ValueError("only ready or running tasks can be paused")
        record.status = TaskStatus.PAUSED
        return record

    def cancel(self, task_id: str) -> TaskRecord:
        record = self.get(task_id)
        if record.status in {TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED}:
            raise ValueError("terminal task cannot be cancelled")
        record.status = TaskStatus.CANCELLED
        return record

    def mark_running(self, task_id: str) -> TaskRecord:
        record = self.get(task_id)
        if record.status is not TaskStatus.READY:
            raise ValueError("task must be ready before execution")
        record.status = TaskStatus.RUNNING
        return record

    def mark_completed(self, task_id: str) -> TaskRecord:
        record = self.get(task_id)
        if record.status is not TaskStatus.RUNNING:
            raise ValueError("only running tasks can complete")
        record.status = TaskStatus.COMPLETED
        return record
