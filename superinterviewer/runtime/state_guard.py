from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum, unique
from typing import Final, Literal, TypeAlias, assert_never

from superinterviewer.runtime.types import SessionCommand, SessionState


CommandRole: TypeAlias = Literal[
    "create_session_candidate",
    "submit_answer_candidate",
    "read_only_menu",
    "finish_intent",
    "exit_or_resume_display",
    "conflict_resolution_candidate",
    "report_request_candidate",
    "question_request_candidate",
]
LifecycleState: TypeAlias = Literal["in_progress", "pending_report", "completed"]
BlockingIssue: TypeAlias = Literal["fact_conflict"] | None

FACT_CONFLICT: Final = "fact_conflict"


@unique
class StateDecision(StrEnum):
    ALLOWED = "Allowed"
    BLOCKED = "Blocked"
    READ_ONLY = "ReadOnly"


@dataclass(frozen=True, slots=True)
class StateGuardConfigError(Exception):
    field: str
    value: str | None

    def __str__(self) -> str:
        return f"{self.field} has unsupported value {self.value!r}"


class StateGuard:
    @staticmethod
    def evaluate(command: SessionCommand, state: SessionState) -> StateDecision:
        role = _parse_command_role(command.command_role)
        lifecycle_state = _parse_lifecycle_state(state.lifecycle_state)
        blocking_issue = _parse_blocking_issue(state.blocking_issue)

        if role == "exit_or_resume_display":
            return _exit_decision(lifecycle_state)
        if role == "read_only_menu":
            return StateDecision.READ_ONLY
        if role in ("create_session_candidate", "conflict_resolution_candidate"):
            return StateDecision.ALLOWED
        if role in ("submit_answer_candidate", "finish_intent", "question_request_candidate"):
            if _has_fact_conflict(blocking_issue):
                return StateDecision.BLOCKED
            return StateDecision.ALLOWED
        if role == "report_request_candidate":
            if _has_fact_conflict(blocking_issue):
                return StateDecision.BLOCKED
            return _report_decision(lifecycle_state)
        assert_never(role)


def _parse_command_role(value: str) -> CommandRole:
    if value in (
        "create_session_candidate",
        "submit_answer_candidate",
        "read_only_menu",
        "finish_intent",
        "exit_or_resume_display",
        "conflict_resolution_candidate",
        "report_request_candidate",
        "question_request_candidate",
    ):
        return value
    raise StateGuardConfigError(field="command_role", value=value)


def _parse_lifecycle_state(value: str) -> LifecycleState:
    if value in ("in_progress", "pending_report", "completed"):
        return value
    raise StateGuardConfigError(field="lifecycle_state", value=value)


def _parse_blocking_issue(value: str | None) -> BlockingIssue:
    if value is None or value == "fact_conflict":
        return value
    raise StateGuardConfigError(field="blocking_issue", value=value)


def _has_fact_conflict(blocking_issue: BlockingIssue) -> bool:
    match blocking_issue:
        case "fact_conflict":
            return True
        case None:
            return False
        case _ as unreachable:
            assert_never(unreachable)


def _report_decision(lifecycle_state: LifecycleState) -> StateDecision:
    match lifecycle_state:
        case "pending_report":
            return StateDecision.ALLOWED
        case "in_progress" | "completed":
            return StateDecision.BLOCKED
        case _ as unreachable:
            assert_never(unreachable)


def _exit_decision(lifecycle_state: LifecycleState) -> StateDecision:
    match lifecycle_state:
        case "in_progress":
            return StateDecision.ALLOWED
        case "pending_report" | "completed":
            return StateDecision.READ_ONLY
        case _ as unreachable:
            assert_never(unreachable)
