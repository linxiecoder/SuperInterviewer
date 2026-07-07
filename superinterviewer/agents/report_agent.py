from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Final, assert_never
from uuid import uuid4

from superinterviewer.agents.harness import AgentDraft, AgentTask, SkillContract
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue

FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))
FLOW_SEMANTIC_FIELDS: Final = frozenset(("lifecycle_state", "report_generated", "generated_event_id", "report_id"))
CHAIN_OF_THOUGHT_MARKERS: Final = ("首先", "然后", "我认为", "我的推理是")
NO_SOURCE_WARNING: Final = "ContextPack 未提供报告来源片段，使用占位引用"
SAMPLE_LIMIT_WARNING: Final = "样本不足已标记，report 仅可作为 fake harness 占位草稿"
FEEDBACK_FACT_TYPES: Final = frozenset(("feedback", "feedback_generated"))


@dataclass(frozen=True, slots=True)
class AgentHarnessContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class ReportQuestionRecord:
    question_id: str
    answer_id: str
    feedback_id: str
    coverage_ids: tuple[str, ...]
    source_refs: tuple[JsonObject, ...]


class ReportAgentFakeHarness:
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft:
        records = _question_records(context)
        coverage_ids = _coverage_ids(context)
        source_refs = _source_refs(context, records)
        limitations = _sample_limitations(_evaluated_question_count(context), len(coverage_ids))
        content: JsonObject = {
            "summary": "fake harness 占位报告摘要：基于已完成点评生成一次性报告草稿，非真实模型结论。",
            "coverage_summary": _coverage_summary(coverage_ids),
            "weak_points": ["后端方案的边界条件、故障恢复和验证证据仍可继续补充。"],
            "improvement_directions": ["下一轮围绕证据链、容量边界和异常处理补充可观察案例。"],
            "next_session_suggestions": ["继续使用相同岗位范围，优先复练本报告标记的薄弱项。"],
            "story_candidates": _story_candidates(records),
            "question_details": _question_details(records, coverage_ids),
            "conflict_records": _conflict_records(context),
            "sample_limitations": limitations,
            "sample_size_marked": True,
            "source_refs": _json_list(source_refs),
        }
        draft: AgentDraft = {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{uuid4().hex}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": "ReportAgent",
            "skill_id": _skill_id(skill),
            "output_type": "report",
            "content": content,
            "source_refs": _json_list(source_refs),
            "confidence": "medium",
            "warnings": _warnings(limitations, source_refs),
            "audit_summary": "此为 ReportAgent fake harness 固定输出，未调用真实模型生成报告；不提交事件，不设置完成状态。",
            "created_at": datetime.now(tz=UTC).isoformat(),
        }
        _ensure_no_forbidden_fields(draft, "agent_draft")
        _ensure_no_chain_of_thought_text(draft, "agent_draft")
        return draft


def _question_records(context: ContextPack) -> tuple[ReportQuestionRecord, ...]:
    records: list[ReportQuestionRecord] = []
    for fact in context.facts:
        if _is_feedback_fact(fact):
            records.append(_record_from_fact(fact, len(records) + 1))
    return tuple(records) if records else (_placeholder_record(),)


def _is_feedback_fact(fact: MemoryFact) -> bool:
    return fact.fact_type in FEEDBACK_FACT_TYPES or any(ref.source_type == "feedback" for ref in fact.source_refs)


def _record_from_fact(fact: MemoryFact, index: int) -> ReportQuestionRecord:
    refs = _source_ref_dicts(fact.source_refs or (_placeholder_feedback_source_ref(index),))
    return ReportQuestionRecord(
        question_id=_first_source_id(fact.source_refs, "question", f"question_{index:03d}"),
        answer_id=_first_source_id(fact.source_refs, "answer", f"answer_{index:03d}"),
        feedback_id=_first_source_id(fact.source_refs, "feedback", fact.fact_id),
        coverage_ids=_coverage_ids_from_refs(fact.source_refs),
        source_refs=refs,
    )


def _placeholder_record() -> ReportQuestionRecord:
    source_ref = _placeholder_feedback_source_ref(1)
    return ReportQuestionRecord(
        question_id="question_placeholder",
        answer_id="answer_placeholder",
        feedback_id="feedback_placeholder",
        coverage_ids=(),
        source_refs=(source_ref.to_dict(),),
    )


def _coverage_ids(context: ContextPack) -> tuple[str, ...]:
    coverage_ids: list[str] = []
    for fact in context.facts:
        if fact.fact_type == "coverage" and fact.fact_id.strip():
            coverage_ids.append(fact.fact_id)
        coverage_ids.extend(_coverage_ids_from_refs(fact.source_refs))
    return tuple(dict.fromkeys(coverage_ids))


def _coverage_ids_from_refs(source_refs: tuple[SourceRef, ...]) -> tuple[str, ...]:
    return tuple(ref.source_id for ref in source_refs if ref.source_id.startswith("coverage_"))


def _evaluated_question_count(context: ContextPack) -> int:
    return sum(1 for fact in context.facts if _is_feedback_fact(fact))


def _sample_limitations(evaluated_count: int, coverage_count: int) -> JsonObject:
    reasons: list[JsonValue] = []
    if evaluated_count < 3:
        reasons.append("完成点评题目少于 3 道")
    if coverage_count < 2:
        reasons.append("考点覆盖少于 2 个")
    return {
        "is_limited": bool(reasons),
        "evaluated_question_count": evaluated_count,
        "coverage_count": coverage_count,
        "reasons": reasons,
    }


def _coverage_summary(coverage_ids: tuple[str, ...]) -> JsonObject:
    display_ids: list[JsonValue] = [coverage_id for coverage_id in coverage_ids] if coverage_ids else ["coverage_placeholder"]
    return {
        "covered_count": len(coverage_ids),
        "coverage_ids": display_ids,
        "summary": "fake harness 占位考点覆盖摘要。",
    }


def _question_details(records: tuple[ReportQuestionRecord, ...], coverage_ids: tuple[str, ...]) -> list[JsonValue]:
    details: list[JsonValue] = []
    for record in records:
        details.append(
            {
                "question_id": record.question_id,
                "answer_id": record.answer_id,
                "feedback_id": record.feedback_id,
                "coverage_ids": _json_text_list(coverage_ids or ("coverage_placeholder",)),
                "score_summary": "fake harness 占位评分摘要。",
                "detail_summary": "此题详情来自 ContextPack 的题目/回答/点评来源引用。",
                "source_refs": _json_list(record.source_refs),
            }
        )
    return details


def _story_candidates(records: tuple[ReportQuestionRecord, ...]) -> list[JsonValue]:
    return [
        {
            "candidate_id": f"story_candidate_{index}",
            "source_question_id": record.question_id,
            "summary": "可沉淀为 STAR 故事候选，需后续审查确认。",
            "source_refs": _json_list(record.source_refs),
        }
        for index, record in enumerate(records, start=1)
    ]


def _conflict_records(context: ContextPack) -> list[JsonValue]:
    records: list[JsonValue] = []
    for fact in context.facts:
        if fact.fact_type == "conflict_status":
            refs = _source_ref_dicts(fact.source_refs or (_placeholder_session_source_ref(fact.fact_id),))
            records.append(
                {
                    "conflict_id": fact.fact_id,
                    "status": "resolved",
                    "resolution_summary": "ReportAgent 假设 ContextPack 已在 blocking_issue=null 前置下构建。",
                    "source_refs": _json_list(refs),
                }
            )
    return records


def _source_refs(context: ContextPack, records: tuple[ReportQuestionRecord, ...]) -> tuple[JsonObject, ...]:
    refs = context.source_refs or tuple(ref for fact in context.facts for ref in fact.source_refs)
    if refs:
        return _source_ref_dicts(refs)
    return tuple(ref for record in records for ref in record.source_refs) or (_placeholder_feedback_source_ref(1).to_dict(),)


def _source_ref_dicts(source_refs: tuple[SourceRef, ...]) -> tuple[JsonObject, ...]:
    refs_by_id: dict[str, JsonObject] = {}
    for source_ref in source_refs:
        refs_by_id.setdefault(source_ref.source_id, source_ref.to_dict())
    return tuple(refs_by_id.values())


def _first_source_id(source_refs: tuple[SourceRef, ...], source_type: str, fallback: str) -> str:
    for source_ref in source_refs:
        if source_ref.source_type == source_type:
            return source_ref.source_id
    return fallback


def _placeholder_feedback_source_ref(index: int) -> SourceRef:
    return SourceRef(
        source_type="feedback",
        source_id=f"feedback_placeholder_{index:03d}",
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=NO_SOURCE_WARNING,
    )


def _placeholder_session_source_ref(source_id: str) -> SourceRef:
    return SourceRef(
        source_type="session",
        source_id=source_id if source_id.strip() else "conflict_placeholder",
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary="已解决冲突占位引用",
    )


def _warnings(limitations: JsonObject, source_refs: tuple[JsonObject, ...]) -> list[JsonValue]:
    warnings: list[JsonValue] = []
    if limitations.get("is_limited") is True:
        warnings.append(SAMPLE_LIMIT_WARNING)
    if not source_refs:
        warnings.append(NO_SOURCE_WARNING)
    return warnings


def _json_list(items: tuple[JsonObject, ...]) -> list[JsonValue]:
    values: list[JsonValue] = []
    for item in items:
        values.append(item)
    return values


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
                if key in FORBIDDEN_FIELDS or key.lower() in FLOW_SEMANTIC_FIELDS:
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
