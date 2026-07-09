from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum, unique
from typing import Final, TypeAlias, assert_never

from superinterviewer.context.memory_read_adapter import ContextPlan, MemoryFact, MemorySlice, SourceRef


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

FORBIDDEN_FIELDS: Final = frozenset(("next_action", "transition", "state_change"))
QUESTION_FACT_TYPES: Final = frozenset(("resume", "job", "coverage", "coverage_plan_generated"))
QUESTION_SOURCE_TYPES: Final = frozenset(("resume", "job"))
FEEDBACK_FACT_TYPES: Final = frozenset(("question", "question_created", "answer", "answer_submitted", "coverage"))
FEEDBACK_SOURCE_TYPES: Final = frozenset(("question", "answer", "resume", "job"))
CONFLICT_FACT_TYPES: Final = frozenset(("session_fact", "session_created", "resume", "job", "story_card", "conflict_status"))
CONFLICT_SOURCE_TYPES: Final = frozenset(("session", "resume", "job", "story_card"))
REPORT_FACT_TYPES: Final = frozenset(("session_fact", "feedback", "feedback_generated", "conflict_status", "sample_warning", "report"))
REPORT_SOURCE_TYPES: Final = frozenset(("session", "feedback", "report", "resume", "job"))
STORY_CARD_FACT_TYPES: Final = frozenset(("report_candidate", "report", "session_fact", "question", "conflict_status", "feedback"))
STORY_CARD_SOURCE_TYPES: Final = frozenset(("report", "session", "question", "feedback"))


@unique
class ContextTaskType(StrEnum):
    QUESTION = "question"
    FEEDBACK = "feedback"
    CONFLICT = "conflict"
    REPORT = "report"
    STORY_CARD = "story_card"


@dataclass(frozen=True, slots=True)
class ContextPackBuildError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class SessionStateSummary:
    lifecycle_state: str
    blocking_issue: str | None


@dataclass(frozen=True, slots=True)
class ContextPack:
    task_type: ContextTaskType
    facts: tuple[MemoryFact, ...]
    source_refs: tuple[SourceRef, ...]
    scope_summary: str
    default_review_status: str | None = None

    def to_dict(self) -> JsonObject:
        output: JsonObject = {
            "task_type": self.task_type.value,
            "facts": [fact.to_dict() for fact in self.facts],
            "source_refs": [source_ref.to_dict() for source_ref in self.source_refs],
            "scope_summary": self.scope_summary,
        }
        if self.default_review_status is not None:
            output["default_review_status"] = self.default_review_status
        return output


class ContextPackBuilder:
    def build(
        self,
        plan: ContextPlan,
        memory: MemorySlice,
        *,
        state_summary: SessionStateSummary | None = None,
    ) -> ContextPack:
        task_type = _parse_task_type(plan.task_type)
        _ensure_report_allowed(task_type, state_summary)
        facts = _facts_for_task(task_type, plan, memory)
        _ensure_facts_have_refs(facts)
        _ensure_conflict_facts_are_fragmented(task_type, facts)
        context_pack = ContextPack(
            task_type=task_type,
            facts=facts,
            source_refs=_source_refs_for_facts(memory, facts),
            scope_summary=_scope_summary(plan),
            default_review_status=_default_review_status(task_type),
        )
        _ensure_no_forbidden_fields(context_pack.to_dict(), "context_pack")
        return context_pack


def _parse_task_type(task_type: str) -> ContextTaskType:
    try:
        return ContextTaskType(task_type)
    except ValueError as error:
        raise ContextPackBuildError("task_type", f"unsupported context pack task: {task_type}") from error


def _facts_for_task(task_type: ContextTaskType, plan: ContextPlan, memory: MemorySlice) -> tuple[MemoryFact, ...]:
    match task_type:
        case ContextTaskType.QUESTION:
            return _select_facts(plan, memory, QUESTION_FACT_TYPES, QUESTION_SOURCE_TYPES)
        case ContextTaskType.FEEDBACK:
            return _select_facts(plan, memory, FEEDBACK_FACT_TYPES, FEEDBACK_SOURCE_TYPES)
        case ContextTaskType.CONFLICT:
            return _select_facts(plan, memory, CONFLICT_FACT_TYPES, CONFLICT_SOURCE_TYPES)
        case ContextTaskType.REPORT:
            return _select_facts(plan, memory, REPORT_FACT_TYPES, REPORT_SOURCE_TYPES)
        case ContextTaskType.STORY_CARD:
            return _select_facts(plan, memory, STORY_CARD_FACT_TYPES, STORY_CARD_SOURCE_TYPES)
        case unreachable:
            assert_never(unreachable)


def _select_facts(
    plan: ContextPlan,
    memory: MemorySlice,
    fact_types: frozenset[str],
    source_types: frozenset[str],
) -> tuple[MemoryFact, ...]:
    return tuple(
        fact for fact in memory.facts if _fact_is_in_task(fact, fact_types, source_types) and _fact_matches_scope(plan, fact)
    )


def _fact_is_in_task(fact: MemoryFact, fact_types: frozenset[str], source_types: frozenset[str]) -> bool:
    return fact.fact_type in fact_types or any(source_ref.source_type in source_types for source_ref in fact.source_refs)


def _fact_matches_scope(plan: ContextPlan, fact: MemoryFact) -> bool:
    question_ids = _source_ids(fact, "question")
    answer_ids = _source_ids(fact, "answer")
    question_matches = not question_ids or plan.scope.current_question_id is None or plan.scope.current_question_id in question_ids
    answer_matches = not answer_ids or plan.scope.current_answer_id is None or plan.scope.current_answer_id in answer_ids
    return question_matches and answer_matches


def _source_ids(fact: MemoryFact, source_type: str) -> frozenset[str]:
    return frozenset(source_ref.source_id for source_ref in fact.source_refs if source_ref.source_type == source_type)


def _source_refs_for_facts(memory: MemorySlice, facts: tuple[MemoryFact, ...]) -> tuple[SourceRef, ...]:
    selected_keys = frozenset(_source_ref_key(source_ref) for fact in facts for source_ref in fact.source_refs)
    ordered = tuple(source_ref for source_ref in memory.source_refs if _source_ref_key(source_ref) in selected_keys)
    ordered_keys = frozenset(_source_ref_key(source_ref) for source_ref in ordered)
    missing = tuple(source_ref for fact in facts for source_ref in fact.source_refs if _source_ref_key(source_ref) not in ordered_keys)
    return ordered + missing


def _source_ref_key(source_ref: SourceRef) -> tuple[str, str, str, int, int, str]:
    return (
        source_ref.source_type,
        source_ref.source_id,
        source_ref.path,
        source_ref.span.start,
        source_ref.span.end,
        source_ref.summary,
    )


def _ensure_facts_have_refs(facts: tuple[MemoryFact, ...]) -> None:
    for fact in facts:
        if not fact.source_refs:
            raise ContextPackBuildError("source_refs", f"fact {fact.fact_id} has no source_refs")


def _ensure_conflict_facts_are_fragmented(task_type: ContextTaskType, facts: tuple[MemoryFact, ...]) -> None:
    if task_type is not ContextTaskType.CONFLICT:
        return
    for fact in facts:
        for source_ref in fact.source_refs:
            if source_ref.summary.strip() == "" or source_ref.span.end < source_ref.span.start:
                raise ContextPackBuildError("conflict", f"fact {fact.fact_id} is not fragmented")


def _ensure_report_allowed(task_type: ContextTaskType, state_summary: SessionStateSummary | None) -> None:
    if task_type is not ContextTaskType.REPORT:
        return
    if state_summary is None:
        raise ContextPackBuildError("state_summary", "report context requires explicit state summary")
    if state_summary.lifecycle_state != "pending_report":
        raise ContextPackBuildError("lifecycle_state", "report context requires pending_report")
    if state_summary.blocking_issue is not None:
        raise ContextPackBuildError("blocking_issue", "report context requires no blocking issue")


def _default_review_status(task_type: ContextTaskType) -> str | None:
    match task_type:
        case ContextTaskType.STORY_CARD:
            return "unreviewed"
        case ContextTaskType.QUESTION | ContextTaskType.FEEDBACK | ContextTaskType.CONFLICT | ContextTaskType.REPORT:
            return None
        case unreachable:
            assert_never(unreachable)


def _scope_summary(plan: ContextPlan) -> str:
    return (
        f"session_id={plan.session_id}; "
        f"current_question_id={plan.scope.current_question_id}; "
        f"current_answer_id={plan.scope.current_answer_id}; "
        f"include_full_session={plan.scope.include_full_session}"
    )


def _ensure_no_forbidden_fields(value: JsonValue | list[JsonObject], path: str) -> None:
    match value:
        case dict() as data:
            for key, child in data.items():
                child_path = f"{path}.{key}"
                if key in FORBIDDEN_FIELDS:
                    raise ContextPackBuildError(child_path, "flow-control fields are forbidden in context packs")
                _ensure_no_forbidden_fields(child, child_path)
        case list() as items:
            for index, item in enumerate(items):
                _ensure_no_forbidden_fields(item, f"{path}[{index}]")
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)
