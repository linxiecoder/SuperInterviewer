from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Final, Sequence, assert_never

from superinterviewer.storage.event_validation import JsonObject, JsonValue
from superinterviewer.storage.session_store import read_events_for_session
from superinterviewer.storage.state_rebuilder import SessionStateSnapshot, rebuild_session_state


FORBIDDEN_FIELDS: Final = frozenset(("next_action", "transition", "state_change"))
SOURCE_REF_FIELDS: Final = frozenset(("source_type", "source_id", "path", "span", "summary"))
ALLOWED_SOURCE_TYPES: Final = frozenset(
    ("resume", "job", "session", "question", "answer", "feedback", "report", "story_card", "tool_result")
)


@dataclass(frozen=True, slots=True)
class InvalidContextPlanError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class MemorySliceContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class SourceSpan:
    start: int
    end: int

    def to_dict(self) -> JsonObject:
        return {"start": self.start, "end": self.end}


@dataclass(frozen=True, slots=True)
class SourceRef:
    source_type: str
    source_id: str
    path: str
    span: SourceSpan
    summary: str

    def to_dict(self) -> JsonObject:
        return {
            "source_type": self.source_type,
            "source_id": self.source_id,
            "path": self.path,
            "span": self.span.to_dict(),
            "summary": self.summary,
        }


@dataclass(frozen=True, slots=True)
class MemoryFact:
    fact_id: str
    fact_type: str
    text: str
    source_refs: tuple[SourceRef, ...]
    privacy_class: str

    def to_dict(self) -> JsonObject:
        return {
            "fact_id": self.fact_id,
            "fact_type": self.fact_type,
            "text": self.text,
            "source_refs": [source_ref.to_dict() for source_ref in self.source_refs],
            "privacy_class": self.privacy_class,
        }


@dataclass(frozen=True, slots=True)
class MemorySlice:
    facts: tuple[MemoryFact, ...]
    source_refs: tuple[SourceRef, ...]
    summaries: tuple[str, ...]
    replay_data: tuple[JsonObject, ...]
    privacy_class: str

    def to_dict(self) -> JsonObject:
        return {
            "facts": [fact.to_dict() for fact in self.facts],
            "source_refs": [source_ref.to_dict() for source_ref in self.source_refs],
            "summaries": list(self.summaries),
            "replay_data": list(self.replay_data),
            "privacy_class": self.privacy_class,
        }


@dataclass(frozen=True, slots=True)
class ContextScope:
    current_question_id: str | None = None
    current_answer_id: str | None = None
    include_full_session: bool = False

    def has_selection(self) -> bool:
        return self.include_full_session or self.current_question_id is not None or self.current_answer_id is not None


@dataclass(frozen=True, slots=True)
class ContextPlan:
    session_id: str
    task_type: str
    scope: ContextScope
    source_ref_policy: str


class MemoryReadAdapter:
    def __init__(self, workspace_root: str | Path) -> None:
        self._workspace_root = Path(workspace_root)

    def read_state(self, session_id: str) -> SessionStateSnapshot:
        snapshot = rebuild_session_state(read_events_for_session(self._workspace_root, session_id))
        _ensure_no_forbidden_fields(snapshot.to_dict(), "state")
        return snapshot

    def read_events(self, session_id: str, after_sequence: int | None = None) -> list[JsonObject]:
        events = sorted(read_events_for_session(self._workspace_root, session_id), key=_sequence)
        filtered = [event for event in events if after_sequence is None or _sequence(event) > after_sequence]
        _ensure_no_forbidden_fields(filtered, "events")
        return filtered

    def read_for_context(self, plan: ContextPlan) -> MemorySlice:
        _validate_plan(plan)
        events = tuple(event for event in self.read_events(plan.session_id) if _event_in_scope(event, plan.scope))
        facts = tuple(_fact_from_event(event) for event in events)
        source_refs = _unique_source_refs(facts)
        memory_slice = MemorySlice(
            facts=facts,
            source_refs=source_refs,
            summaries=tuple(fact.text for fact in facts),
            replay_data=events,
            privacy_class=_slice_privacy(facts),
        )
        _ensure_no_forbidden_fields(memory_slice.to_dict(), "memory_slice")
        return memory_slice


def _validate_plan(plan: ContextPlan) -> None:
    _require_text("session_id", plan.session_id)
    _require_text("task_type", plan.task_type)
    if plan.source_ref_policy != "required":
        raise InvalidContextPlanError("source_ref_policy", "must be required")
    _optional_scope_text("scope.current_question_id", plan.scope.current_question_id)
    _optional_scope_text("scope.current_answer_id", plan.scope.current_answer_id)
    if not plan.scope.has_selection():
        raise InvalidContextPlanError("scope", "must select a scope or explicitly include full session")


def _event_in_scope(event: JsonObject, scope: ContextScope) -> bool:
    if scope.include_full_session:
        return True
    payload = _object(event, "payload")
    question_id = _optional_text(payload, "question_id")
    answer_id = _optional_text(payload, "answer_id")
    return (scope.current_question_id is not None and question_id == scope.current_question_id) or (
        scope.current_answer_id is not None and answer_id == scope.current_answer_id
    )


def _fact_from_event(event: JsonObject) -> MemoryFact:
    source_refs = _source_refs_from_event(event)
    if not source_refs:
        raise MemorySliceContractError("source_refs", "each fact must have at least one SourceRef")
    return MemoryFact(
        fact_id=_text(event, "event_id"),
        fact_type=_text(event, "event_type"),
        text=_fact_text(event),
        source_refs=source_refs,
        privacy_class=_text(event, "privacy_class"),
    )


def _source_refs_from_event(event: JsonObject) -> tuple[SourceRef, ...]:
    value = event.get("source_refs")
    match value:
        case list() as items:
            return tuple(_source_ref_from_json(item) for item in items)
        case unreachable:
            raise MemorySliceContractError("source_refs", f"must be a list: {unreachable!r}")
            assert_never(unreachable)


def _source_ref_from_json(value: JsonValue) -> SourceRef:
    match value:
        case dict() as data:
            if set(data) != SOURCE_REF_FIELDS:
                raise MemorySliceContractError("source_refs", "must match the 5-field SourceRef contract")
            source_type = _text(data, "source_type")
            if source_type not in ALLOWED_SOURCE_TYPES:
                raise MemorySliceContractError("source_type", "is not allowed")
            return SourceRef(
                source_type=source_type,
                source_id=_text(data, "source_id"),
                path=_text(data, "path"),
                span=_span_from_json(data.get("span")),
                summary=_text(data, "summary"),
            )
        case unreachable:
            raise MemorySliceContractError("source_refs", f"entry must be an object: {unreachable!r}")
            assert_never(unreachable)


def _span_from_json(value: JsonValue | None) -> SourceSpan:
    match value:
        case dict() as data:
            return SourceSpan(start=_int(data, "start"), end=_int(data, "end"))
        case unreachable:
            raise MemorySliceContractError("span", f"must be an object: {unreachable!r}")
            assert_never(unreachable)


def _unique_source_refs(facts: Sequence[MemoryFact]) -> tuple[SourceRef, ...]:
    refs_by_key: dict[tuple[str, str, str, int, int, str], SourceRef] = {}
    for fact in facts:
        for source_ref in fact.source_refs:
            refs_by_key.setdefault(_source_ref_key(source_ref), source_ref)
    return tuple(refs_by_key.values())


def _source_ref_key(source_ref: SourceRef) -> tuple[str, str, str, int, int, str]:
    span = source_ref.span
    return (source_ref.source_type, source_ref.source_id, source_ref.path, span.start, span.end, source_ref.summary)


def _fact_text(event: JsonObject) -> str:
    payload = _object(event, "payload")
    for field in ("question", "answer_text", "impact_summary", "audit_summary"):
        value = _optional_text(payload, field) or _optional_text(event, field)
        if value is not None:
            return value
    return f"{_text(event, 'event_type')}:{_text(event, 'event_id')}"


def _slice_privacy(facts: Sequence[MemoryFact]) -> str:
    classes = {fact.privacy_class for fact in facts}
    if len(classes) == 1:
        return next(iter(classes))
    if "sensitive" in classes:
        return "sensitive"
    return "private"


def _ensure_no_forbidden_fields(value: JsonValue | list[JsonObject], path: str) -> None:
    match value:
        case dict() as data:
            for key, child in data.items():
                child_path = f"{path}.{key}"
                if key in FORBIDDEN_FIELDS:
                    raise MemorySliceContractError(child_path, "flow-control fields are forbidden in memory reads")
                _ensure_no_forbidden_fields(child, child_path)
        case list() as items:
            for index, item in enumerate(items):
                _ensure_no_forbidden_fields(item, f"{path}[{index}]")
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


def _object(data: JsonObject, field: str) -> JsonObject:
    value = data.get(field)
    match value:
        case dict() as child:
            return child
        case unreachable:
            raise MemorySliceContractError(field, f"must be an object: {unreachable!r}")
            assert_never(unreachable)


def _text(data: JsonObject, field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or value == "":
        raise MemorySliceContractError(field, "must be a non-empty string")
    return value


def _optional_text(data: JsonObject, field: str) -> str | None:
    value = data.get(field)
    if isinstance(value, str):
        return value
    return None


def _require_text(field: str, value: str) -> None:
    if value.strip() == "":
        raise InvalidContextPlanError(field, "must be a non-empty string")


def _optional_scope_text(field: str, value: str | None) -> None:
    if value is not None and value.strip() == "":
        raise InvalidContextPlanError(field, "must be a non-empty string when provided")


def _int(data: JsonObject, field: str) -> int:
    value = data.get(field)
    if not isinstance(value, int) or isinstance(value, bool):
        raise MemorySliceContractError(field, "must be an integer")
    return value


def _sequence(event: JsonObject) -> int:
    return _int(event, "sequence")
