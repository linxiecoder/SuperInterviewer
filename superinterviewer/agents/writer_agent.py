from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum, unique
from typing import Final, assert_never
from uuid import uuid4

from superinterviewer.agents.harness import AgentDraft, AgentTask, SkillContract
from superinterviewer.context import ContextPack, SourceRef, SourceSpan
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue


FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))
ALLOWED_SOURCE_TYPES: Final = frozenset(("resume", "job", "answer"))
INITIAL_SOURCE_TYPES: Final = frozenset(("resume", "job"))
FOLLOW_UP_SOURCE_TYPES: Final = frozenset(("answer",))
COVERAGE_PLACEHOLDER_WARNING: Final = "ContextPack 未提供考点 ID，使用占位考点 ID"
INITIAL_SOURCE_PLACEHOLDER_WARNING: Final = "ContextPack 未提供简历/岗位片段 ID，使用占位引用"
ANSWER_PLACEHOLDER_WARNING: Final = "ContextPack 未提供当前回答片段 ID，使用占位引用"
COVERAGE_NAMES: Final = {
    "coverage_distributed_systems": "分布式系统设计",
    "coverage_database_storage": "数据库与存储",
    "coverage_concurrency_performance": "并发与性能",
    "coverage_architecture_tradeoffs": "系统架构与技术选型",
}


@unique
class QuestionMode(StrEnum):
    INITIAL = "initial"
    FOLLOW_UP = "follow_up"


@dataclass(frozen=True, slots=True)
class AgentHarnessContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class CoverageSelection:
    coverage_id: str
    name: str
    warning: str | None = None


@dataclass(frozen=True, slots=True)
class SourceSelection:
    refs: tuple[JsonObject, ...]
    warnings: tuple[str, ...]


class WriterAgentFakeHarness:
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft:
        mode = _question_mode(context)
        coverage = _coverage_selection(context)
        sources = _source_selection(context, mode)
        warnings = _warnings(coverage, sources)
        content: JsonObject = {
            "question_mode": mode.value,
            "question_text": _question_text(mode, coverage.name),
            "coverage_id": coverage.coverage_id,
            "rationale": f"{coverage.name}用于验证问题生成闭环（fake harness 占位理由，非真实模型推理）。",
            "source_refs": _json_list(sources.refs),
            "reference_answer_draft": _reference_answer_draft(mode),
        }
        draft: AgentDraft = {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{uuid4().hex}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": "WriterAgent",
            "skill_id": _skill_id(skill),
            "output_type": "question",
            "content": content,
            "source_refs": _json_list(sources.refs),
            "confidence": "medium",
            "warnings": list(warnings),
            "audit_summary": "此为 WriterAgent fake harness 固定输出，未调用真实模型。",
            "created_at": datetime.now(tz=UTC).isoformat(),
        }
        _ensure_no_forbidden_fields(draft, "agent_draft")
        return draft


def _question_mode(context: ContextPack) -> QuestionMode:
    if any(fact.fact_type == "answer" for fact in context.facts):
        return QuestionMode.FOLLOW_UP
    if any(source_ref.source_type == "answer" for source_ref in _candidate_refs(context)):
        return QuestionMode.FOLLOW_UP
    return QuestionMode.INITIAL


def _coverage_selection(context: ContextPack) -> CoverageSelection:
    for fact in context.facts:
        if fact.fact_type == "coverage" and fact.fact_id.strip() != "":
            return CoverageSelection(coverage_id=fact.fact_id, name=_coverage_name(fact.fact_id, fact.text))
    for source_ref in _candidate_refs(context):
        if source_ref.source_id.startswith("coverage_"):
            return CoverageSelection(coverage_id=source_ref.source_id, name=_coverage_name(source_ref.source_id, source_ref.summary))
    return CoverageSelection(
        coverage_id="coverage_placeholder",
        name="后端工程能力",
        warning=COVERAGE_PLACEHOLDER_WARNING,
    )


def _coverage_name(coverage_id: str, fallback: str) -> str:
    match COVERAGE_NAMES.get(coverage_id):
        case str() as name:
            return name
        case None:
            stripped = fallback.strip()
            return stripped if stripped else coverage_id
        case unreachable:
            assert_never(unreachable)


def _source_selection(context: ContextPack, mode: QuestionMode) -> SourceSelection:
    refs = tuple(source_ref.to_dict() for source_ref in _candidate_refs(context) if source_ref.source_type in _allowed_source_types(mode))
    if refs:
        return SourceSelection(refs=refs, warnings=())
    match mode:
        case QuestionMode.INITIAL:
            return SourceSelection(refs=(_placeholder_resume_source_ref().to_dict(),), warnings=(INITIAL_SOURCE_PLACEHOLDER_WARNING,))
        case QuestionMode.FOLLOW_UP:
            return SourceSelection(refs=(_placeholder_answer_source_ref().to_dict(),), warnings=(ANSWER_PLACEHOLDER_WARNING,))
        case unreachable:
            assert_never(unreachable)


def _allowed_source_types(mode: QuestionMode) -> frozenset[str]:
    match mode:
        case QuestionMode.INITIAL:
            return INITIAL_SOURCE_TYPES
        case QuestionMode.FOLLOW_UP:
            return FOLLOW_UP_SOURCE_TYPES
        case unreachable:
            assert_never(unreachable)


def _candidate_refs(context: ContextPack) -> tuple[SourceRef, ...]:
    if context.source_refs:
        return context.source_refs
    return tuple(source_ref for fact in context.facts for source_ref in fact.source_refs)


def _placeholder_resume_source_ref() -> SourceRef:
    return SourceRef(
        source_type="resume",
        source_id="resume_snippet_placeholder",
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=INITIAL_SOURCE_PLACEHOLDER_WARNING,
    )


def _placeholder_answer_source_ref() -> SourceRef:
    return SourceRef(
        source_type="answer",
        source_id="answer_placeholder",
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=ANSWER_PLACEHOLDER_WARNING,
    )


def _question_text(mode: QuestionMode, coverage_name: str) -> str:
    match mode:
        case QuestionMode.INITIAL:
            return f"请描述你在{coverage_name}方面的一次实际处理经验？"
        case QuestionMode.FOLLOW_UP:
            return "你刚才提到的做法，能否说明具体的边界情况处理？"
        case unreachable:
            assert_never(unreachable)


def _reference_answer_draft(mode: QuestionMode) -> str:
    match mode:
        case QuestionMode.INITIAL:
            return "占位短答：说明场景、动作与结果。"
        case QuestionMode.FOLLOW_UP:
            return "占位短答：补充边界、取舍与验证。"
        case unreachable:
            assert_never(unreachable)


def _warnings(coverage: CoverageSelection, sources: SourceSelection) -> tuple[str, ...]:
    warnings = list(sources.warnings)
    if coverage.warning is not None:
        warnings.append(coverage.warning)
    return tuple(warnings)


def _json_list(items: tuple[JsonObject, ...]) -> list[JsonValue]:
    values: list[JsonValue] = []
    for item in items:
        values.append(item)
    return values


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
