from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Final, assert_never
from uuid import uuid4

from superinterviewer.agents.harness import AgentDraft, AgentTask, SkillContract
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue


FORBIDDEN_FIELDS: Final = frozenset(
    ("coverage_status_update", "next_state", "state_change", "transition", "commit_intent", "event_type")
)
CHAIN_OF_THOUGHT_MARKERS: Final = ("首先", "然后", "我认为", "我的推理是")
QUESTION_PLACEHOLDER_WARNING: Final = "ContextPack 未提供当前题目片段 ID，使用占位引用"
ANSWER_PLACEHOLDER_WARNING: Final = "ContextPack 未提供当前回答片段 ID，使用占位引用"
COVERAGE_PLACEHOLDER_WARNING: Final = "ContextPack 未提供考点 ID，使用占位考点 ID"
COVERAGE_NAMES: Final = {
    "coverage_distributed_systems": "分布式系统设计",
    "coverage_database_storage": "数据库与存储",
    "coverage_concurrency_performance": "并发与性能",
    "coverage_architecture_tradeoffs": "系统架构与技术选型",
}


@dataclass(frozen=True, slots=True)
class AgentHarnessContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class SourceSelection:
    source_id: str
    source_ref: SourceRef
    warning: str | None = None


@dataclass(frozen=True, slots=True)
class CoverageSelection:
    coverage_id: str
    name: str
    source_ref: SourceRef
    warning: str | None = None


class EvaluatorAgentFakeHarness:
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft:
        question = _question_selection(context)
        answer = _answer_selection(context)
        coverage = _coverage_selection(context)
        source_refs = _source_refs(question.source_ref, answer.source_ref, coverage.source_ref)
        warnings = _warnings(question.warning, answer.warning, coverage.warning)
        content: JsonObject = {
            "question_id": question.source_id,
            "coverage_id": coverage.coverage_id,
            "score": {
                "level": "medium",
                "value": 0.6,
                "dimension": "后端/服务端软件工程",
            },
            "evidence_based_comments": _evidence_based_comments(answer.source_id, coverage.name),
            "weak_points": _weak_points(),
            "improvement_suggestions": _improvement_suggestions(coverage.name),
            "source_refs": _json_list(source_refs),
        }
        draft: AgentDraft = {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{uuid4().hex}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": "EvaluatorAgent",
            "skill_id": _skill_id(skill),
            "output_type": "feedback",
            "content": content,
            "source_refs": _json_list(source_refs),
            "confidence": "medium",
            "warnings": list(warnings),
            "audit_summary": "此为 EvaluatorAgent fake harness 固定输出，未调用真实模型评分；占位评分，非真实模型判断。",
            "created_at": datetime.now(tz=UTC).isoformat(),
        }
        _ensure_no_forbidden_fields(draft, "agent_draft")
        _ensure_no_chain_of_thought_text(draft, "agent_draft")
        return draft


def _question_selection(context: ContextPack) -> SourceSelection:
    for fact in context.facts:
        if fact.fact_type in {"question", "question_created"} and fact.fact_id.strip() != "":
            for source_ref in fact.source_refs:
                if source_ref.source_type == "question":
                    return SourceSelection(source_id=source_ref.source_id, source_ref=source_ref)
            return SourceSelection(source_id=fact.fact_id, source_ref=_placeholder_question_source_ref(fact.fact_id))
    for source_ref in _candidate_refs(context):
        if source_ref.source_type == "question" and not source_ref.source_id.startswith("coverage_"):
            return SourceSelection(source_id=source_ref.source_id, source_ref=source_ref)
    return SourceSelection(
        source_id="question_placeholder",
        source_ref=_placeholder_question_source_ref("question_placeholder"),
        warning=QUESTION_PLACEHOLDER_WARNING,
    )


def _answer_selection(context: ContextPack) -> SourceSelection:
    for source_ref in _candidate_refs(context):
        if source_ref.source_type == "answer":
            return SourceSelection(source_id=source_ref.source_id, source_ref=source_ref)
    return SourceSelection(
        source_id="answer_placeholder",
        source_ref=_placeholder_answer_source_ref(),
        warning=ANSWER_PLACEHOLDER_WARNING,
    )


def _coverage_selection(context: ContextPack) -> CoverageSelection:
    for fact in context.facts:
        if fact.fact_type == "coverage" and fact.fact_id.strip() != "":
            return CoverageSelection(
                coverage_id=fact.fact_id,
                name=_coverage_name(fact.fact_id, fact.text),
                source_ref=_coverage_source_ref(fact),
            )
    for source_ref in _candidate_refs(context):
        if source_ref.source_id.startswith("coverage_"):
            return CoverageSelection(
                coverage_id=source_ref.source_id,
                name=_coverage_name(source_ref.source_id, source_ref.summary),
                source_ref=source_ref,
            )
    return CoverageSelection(
        coverage_id="coverage_placeholder",
        name="后端工程能力",
        source_ref=_placeholder_coverage_source_ref(),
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


def _coverage_source_ref(fact: MemoryFact) -> SourceRef:
    for source_ref in fact.source_refs:
        return source_ref
    return _placeholder_coverage_source_ref()


def _candidate_refs(context: ContextPack) -> tuple[SourceRef, ...]:
    if context.source_refs:
        return context.source_refs
    return tuple(source_ref for fact in context.facts for source_ref in fact.source_refs)


def _placeholder_question_source_ref(source_id: str) -> SourceRef:
    return SourceRef(
        source_type="question",
        source_id=source_id,
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=QUESTION_PLACEHOLDER_WARNING,
    )


def _placeholder_answer_source_ref() -> SourceRef:
    return SourceRef(
        source_type="answer",
        source_id="answer_placeholder",
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=ANSWER_PLACEHOLDER_WARNING,
    )


def _placeholder_coverage_source_ref() -> SourceRef:
    return SourceRef(
        source_type="question",
        source_id="coverage_placeholder",
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=COVERAGE_PLACEHOLDER_WARNING,
    )


def _source_refs(*refs: SourceRef) -> tuple[JsonObject, ...]:
    refs_by_id: dict[str, JsonObject] = {}
    for source_ref in refs:
        refs_by_id.setdefault(source_ref.source_id, source_ref.to_dict())
    return tuple(refs_by_id.values())


def _evidence_based_comments(answer_ref_id: str, coverage_name: str) -> list[JsonValue]:
    return [
        {
            "comment": f"当前回答片段 {answer_ref_id} 展示了对{coverage_name}的基本理解，可作为后端工程评分占位证据。",
            "source_ref_ids": [answer_ref_id],
        },
        {
            "comment": f"当前回答片段 {answer_ref_id} 仍可补充边界条件、故障处理和验证方式。",
            "source_ref_ids": [answer_ref_id],
        },
    ]


def _weak_points() -> list[JsonValue]:
    return ["后端方案中的异常处理、容量边界和验证证据仍可补充。"]


def _improvement_suggestions(coverage_name: str) -> list[JsonValue]:
    return [f"围绕{coverage_name}补充服务降级、数据一致性或性能验证的可观察证据。"]


def _warnings(*warnings: str | None) -> tuple[str, ...]:
    return tuple(warning for warning in warnings if warning is not None)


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


def _ensure_no_chain_of_thought_text(value: JsonValue, path: str) -> None:
    match value:
        case dict() as data:
            for key, child in data.items():
                _ensure_no_chain_of_thought_text(child, f"{path}.{key}")
        case list() as items:
            for index, item in enumerate(items):
                _ensure_no_chain_of_thought_text(item, f"{path}[{index}]")
        case str() as text:
            for marker in CHAIN_OF_THOUGHT_MARKERS:
                if marker in text:
                    raise AgentHarnessContractError(path, "chain-of-thought markers are forbidden in AgentDraft")
        case None | bool() | int() | float():
            return
        case unreachable:
            assert_never(unreachable)
