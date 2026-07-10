from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum, unique
from typing import Final, Literal, NotRequired, TypeAlias, TypedDict, assert_never


JsonValue: TypeAlias = None | bool | int | float | str | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
RawIntent: TypeAlias = Literal[
    "create_session",
    "submit_answer",
    "menu",
    "done",
    "exit",
    "resolve_conflict",
    "generate_report",
    "ask_follow_up",
    "select_coverage",
]


class RawCommand(TypedDict):
    raw_text: str
    intent: RawIntent
    payload: NotRequired[JsonObject]


@dataclass(frozen=True, slots=True)
class ParseError(Exception):
    detail: str

    def __str__(self) -> str:
        return self.detail


@unique
class _InputKind(StrEnum):
    CREATE_SESSION = "create_session"
    SUBMIT_ANSWER = "submit_answer"
    MENU = "menu"
    DONE = "done"
    EXIT = "exit"
    RESOLVE_CONFLICT = "resolve_conflict"
    GENERATE_REPORT = "generate_report"
    ASK_FOLLOW_UP = "ask_follow_up"
    SELECT_COVERAGE = "select_coverage"


_CONFLICT_CHOICES: Final[dict[str, str]] = {
    "use_resume_fact": "use_resume_fact",
    "/use_resume_fact": "use_resume_fact",
    "use_current_answer": "use_current_answer",
    "/use_current_answer": "use_current_answer",
    "keep_both_with_context": "keep_both_with_context",
    "/keep_both_with_context": "keep_both_with_context",
    "defer_update": "defer_update",
    "/defer_update": "defer_update",
    "以简历为准": "use_resume_fact",
    "以本次回答为准": "use_current_answer",
    "保留两者并标注场景差异": "keep_both_with_context",
    "暂不更新": "defer_update",
    "use resume fact": "use_resume_fact",
    "use job fact": "use_job_fact",
    "use latest answer": "use_current_answer",
}
_REPORT_REQUESTS: Final = frozenset({"generate report", "/report", "report"})
_FOLLOW_UP_REQUESTS: Final = frozenset({"follow_up", "/follow_up", "follow up", "继续追问"})
_COVERAGE_PREFIXES: Final = ("/coverage ", "coverage ", "select_coverage ", "选择考点 ")


def parse_raw_command(raw_text: str, *, submit_answer: bool = False) -> RawCommand:
    """Convert one CLI input into a contract-shaped RawCommand."""
    if raw_text == "":
        raise ParseError("unsupported CLI input: empty text")

    kind = _classify(raw_text, submit_answer)
    match kind:
        case _InputKind.CREATE_SESSION:
            return _create_session(raw_text)
        case _InputKind.SUBMIT_ANSWER:
            return {"raw_text": raw_text, "intent": "submit_answer", "payload": {"answer_text": raw_text}}
        case _InputKind.MENU:
            return {"raw_text": raw_text, "intent": "menu"}
        case _InputKind.DONE:
            return {"raw_text": raw_text, "intent": "done"}
        case _InputKind.EXIT:
            return {"raw_text": raw_text, "intent": "exit"}
        case _InputKind.RESOLVE_CONFLICT:
            return {"raw_text": raw_text, "intent": "resolve_conflict", "payload": {"choice": _CONFLICT_CHOICES[raw_text.strip().lower()]}}
        case _InputKind.GENERATE_REPORT:
            return {"raw_text": raw_text, "intent": "generate_report"}
        case _InputKind.ASK_FOLLOW_UP:
            return {"raw_text": raw_text, "intent": "ask_follow_up", "payload": {"question_mode": "follow_up"}}
        case _InputKind.SELECT_COVERAGE:
            return {"raw_text": raw_text, "intent": "select_coverage", "payload": {"coverage_id": _coverage_id(raw_text), "question_mode": "selected_coverage"}}
        case unreachable:
            assert_never(unreachable)


def _classify(raw_text: str, submit_answer: bool) -> _InputKind:
    stripped = raw_text.strip()
    if stripped == "":
        raise ParseError("unsupported CLI input: blank text")
    if submit_answer or "\n" in raw_text:
        return _InputKind.SUBMIT_ANSWER

    normalized = stripped.lower()
    match normalized:  # noqa: MATCH_OK
        case "/menu":
            return _InputKind.MENU
        case "/done":
            return _InputKind.DONE
        case "/exit":
            return _InputKind.EXIT
        case text if text in _REPORT_REQUESTS:
            return _InputKind.GENERATE_REPORT
        case text if text in _FOLLOW_UP_REQUESTS:
            return _InputKind.ASK_FOLLOW_UP
        case text if _has_coverage_prefix(text):
            return _InputKind.SELECT_COVERAGE
        case text if text in _CONFLICT_CHOICES:
            return _InputKind.RESOLVE_CONFLICT
        case _:
            parts = stripped.split()
            if len(parts) == 3 and parts[0].startswith("resume") and parts[1].startswith("job"):
                return _InputKind.CREATE_SESSION
            raise ParseError(f"unsupported CLI input: {stripped}")


def _create_session(raw_text: str) -> RawCommand:
    resume_id, job_id, persona_id = raw_text.strip().split()
    return {
        "raw_text": raw_text,
        "intent": "create_session",
        "payload": {
            "resume_id": resume_id,
            "job_id": job_id,
            "persona_id": persona_id,
        },
    }


def _has_coverage_prefix(normalized: str) -> bool:
    return any(normalized.startswith(prefix) and normalized.removeprefix(prefix).strip() for prefix in _COVERAGE_PREFIXES)


def _coverage_id(raw_text: str) -> str:
    stripped = raw_text.strip()
    normalized = stripped.lower()
    for prefix in _COVERAGE_PREFIXES:
        if normalized.startswith(prefix):
            return stripped[len(prefix):].strip()
    raise ParseError(f"unsupported coverage selection: {stripped}")
