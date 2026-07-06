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


_CONFLICT_CHOICES: Final[dict[str, str]] = {
    "use resume fact": "use_resume_fact",
    "use job fact": "use_job_fact",
    "use latest answer": "use_latest_answer",
}
_REPORT_REQUESTS: Final = frozenset({"generate report", "/report", "report"})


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
