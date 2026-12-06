"""Execution policy. This layer gates sensitive side effects before tools run."""
from .models import PlanStep


def requires_user_confirmation(step: PlanStep) -> bool:
    return step.requires_confirmation


def can_auto_execute(step: PlanStep, *, permission_granted: bool) -> bool:
    if not permission_granted:
        return False
    return not requires_user_confirmation(step)
