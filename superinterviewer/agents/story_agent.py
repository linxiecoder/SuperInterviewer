from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Final, assert_never
from uuid import uuid4

from superinterviewer.agents.harness import AgentDraft, AgentTask, SkillContract
from superinterviewer.context import ContextPack, SourceRef, SourceSpan
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue

FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))
NO_SESSION_WARNING: Final = "ContextPack 未提供来源会话 ID"
NO_QUESTION_WARNING: Final = "ContextPack 未提供来源题号"


@dataclass(frozen=True, slots=True)
class AgentHarnessContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class StorySources:
    session_id: str
    question_ids: tuple[str, ...]
    source_refs: tuple[JsonObject, ...]
    has_session_ref: bool
    has_question_ref: bool


class StoryAgentFakeHarness:
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft:
        sources = _story_sources(context)
        primary_coverage_id = _primary_coverage_id(context)
        content: JsonObject = {
            "unreviewed": True,
            "review_status": "unreviewed",
            "source_session_id": sources.session_id,
            "source_question_id": sources.question_ids[0],
            "source_question_ids": _json_text_list(sources.question_ids),
            "conflict_status": "resolved_or_none",
            "merge_suggestion": None,
            "project_context": _project_context(context),
            "theme": "系统拆分故事卡片草稿",
            "primary_coverage_id": primary_coverage_id,
            "secondary_coverage_ids": _json_text_list(_secondary_coverage_ids(context, primary_coverage_id)),
            "source_refs": _json_list(sources.source_refs),
        }
        draft: AgentDraft = {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{uuid4().hex}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": "StoryAgent",
            "skill_id": _skill_id(skill),
            "output_type": "story_card",
            "content": content,
            "source_refs": _json_list(sources.source_refs),
            "confidence": "medium",
            "warnings": _warnings(sources),
            "audit_summary": "此为 StoryAgent fake harness 固定输出，未调用真实模型生成故事卡片；不写可信故事视图。",
            "created_at": datetime.now(tz=UTC).isoformat(),
        }
        _ensure_no_forbidden_fields(draft, "agent_draft")
        return draft


def _story_sources(context: ContextPack) -> StorySources:
    refs = _context_source_refs(context)
    has_session_ref = any(ref.source_type == "session" for ref in refs)
    has_question_ref = any(ref.source_type == "question" for ref in refs)
    session_id = _first_source_id(refs, "session", "session_placeholder")
    question_ids = _source_ids(refs, "question") or ("question_placeholder",)
    source_refs = _source_ref_dicts(refs) if refs else _placeholder_source_refs()
    return StorySources(
        session_id=session_id,
        question_ids=question_ids,
        source_refs=source_refs,
        has_session_ref=has_session_ref,
        has_question_ref=has_question_ref,
    )


def _context_source_refs(context: ContextPack) -> tuple[SourceRef, ...]:
    if context.source_refs:
        return context.source_refs
    return tuple(source_ref for fact in context.facts for source_ref in fact.source_refs)


def _source_ids(source_refs: tuple[SourceRef, ...], source_type: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(ref.source_id for ref in source_refs if ref.source_type == source_type and ref.source_id.strip()))


def _first_source_id(source_refs: tuple[SourceRef, ...], source_type: str, fallback: str) -> str:
    for source_id in _source_ids(source_refs, source_type):
        return source_id
    return fallback


def _project_context(context: ContextPack) -> str:
    for fact in context.facts:
        if fact.text.strip():
            return fact.text
    return "fake harness 占位项目背景，等待用户确认后才可进入可信故事视图。"


def _primary_coverage_id(context: ContextPack) -> str:
    coverage_ids = _coverage_ids(context)
    return coverage_ids[0] if coverage_ids else "coverage_placeholder"


def _secondary_coverage_ids(context: ContextPack, primary_coverage_id: str) -> tuple[str, ...]:
    return tuple(coverage_id for coverage_id in _coverage_ids(context) if coverage_id != primary_coverage_id)


def _coverage_ids(context: ContextPack) -> tuple[str, ...]:
    coverage_ids: list[str] = []
    for fact in context.facts:
        if fact.fact_type == "coverage" and fact.fact_id.strip():
            coverage_ids.append(fact.fact_id)
        coverage_ids.extend(ref.source_id for ref in fact.source_refs if ref.source_id.startswith("coverage_"))
    return tuple(dict.fromkeys(coverage_ids))


def _source_ref_dicts(source_refs: tuple[SourceRef, ...]) -> tuple[JsonObject, ...]:
    refs_by_id: dict[str, JsonObject] = {}
    for source_ref in source_refs:
        refs_by_id.setdefault(source_ref.source_id, source_ref.to_dict())
    return tuple(refs_by_id.values())


def _placeholder_source_refs() -> tuple[JsonObject, ...]:
    return (
        _placeholder_source_ref("session", "session_placeholder", NO_SESSION_WARNING).to_dict(),
        _placeholder_source_ref("question", "question_placeholder", NO_QUESTION_WARNING).to_dict(),
    )


def _placeholder_source_ref(source_type: str, source_id: str, summary: str) -> SourceRef:
    return SourceRef(
        source_type=source_type,
        source_id=source_id,
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=summary,
    )


def _warnings(sources: StorySources) -> list[JsonValue]:
    warnings: list[JsonValue] = []
    if not sources.has_session_ref:
        warnings.append(NO_SESSION_WARNING)
    if not sources.has_question_ref:
        warnings.append(NO_QUESTION_WARNING)
    return warnings


def _json_list(items: tuple[JsonObject, ...]) -> list[JsonValue]:
    return [item for item in items]


def _json_text_list(items: tuple[str, ...]) -> list[JsonValue]:
    return [item for item in items]


def _skill_id(skill: SkillContract) -> str:
    value = skill.get("skill_id")
    match value:
        case str() as text if text:
            return text
        case None | bool() | int() | float() | list() | dict() | str() as unexpected:
            raise AgentHarnessContractError("skill_id", f"must be a non-empty string: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def _ensure_no_forbidden_fields(value: JsonValue, path: str) -> None:
    match value:
        case dict() as data:
            for key, child in data.items():
                child_path = f"{path}.{key}"
                if key in FORBIDDEN_FIELDS:
                    raise AgentHarnessContractError(child_path, "flow-control fields are forbidden in AgentDraft")
                _ensure_no_forbidden_fields(child, child_path)
        case list() as items:
            for index, item in enumerate(items):
                _ensure_no_forbidden_fields(item, f"{path}[{index}]")
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


__all__ = ("StoryAgentFakeHarness",)
