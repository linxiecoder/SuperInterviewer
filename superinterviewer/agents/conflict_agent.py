from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Final, assert_never
from uuid import uuid4

from superinterviewer.agents.harness import AgentDraft, AgentTask, SkillContract
from superinterviewer.context import ContextPack, SourceRef, SourceSpan
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue


FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))
BLOCKING_SEMANTIC_FIELDS: Final = frozenset(
    ("blocking_issue", "blocking_flag", "set_blocking", "set_blocking_issue", "fact_conflict_flag")
)
NO_CONFLICT_WARNING: Final = "fake harness 未执行真实冲突检测，此为占位空结果"
CONFLICT_PLACEHOLDER_WARNING: Final = "ContextPack 未提供冲突片段 ID，使用占位引用"


@dataclass(frozen=True, slots=True)
class AgentHarnessContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


class ConflictAgentFakeHarness:
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft:
        source_refs = _source_refs(context)
        has_conflict_signal = _has_conflict_signal(context)
        content: JsonObject = {
            "conflict_items": _conflict_items(source_refs) if has_conflict_signal else [],
            "resolution_options": _resolution_options() if has_conflict_signal else [],
            "source_refs": _json_list(_source_ref_dicts(source_refs)),
        }
        draft: AgentDraft = {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{uuid4().hex}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": "ConflictAgent",
            "skill_id": _skill_id(skill),
            "output_type": "conflict",
            "content": content,
            "source_refs": _json_list(_source_ref_dicts(source_refs)),
            "confidence": "medium",
            "warnings": [] if has_conflict_signal else [NO_CONFLICT_WARNING],
            "audit_summary": "此为 ConflictAgent fake harness 固定输出，未调用真实模型，也不设置或清理冲突阻塞状态。",
            "created_at": datetime.now(tz=UTC).isoformat(),
        }
        _ensure_no_forbidden_fields(draft, "agent_draft")
        return draft


def _has_conflict_signal(context: ContextPack) -> bool:
    return any(fact.fact_type == "conflict_status" for fact in context.facts)


def _source_refs(context: ContextPack) -> tuple[SourceRef, ...]:
    refs = context.source_refs or tuple(source_ref for fact in context.facts for source_ref in fact.source_refs)
    if refs:
        return refs
    return (_placeholder_conflict_source_ref(),)


def _placeholder_conflict_source_ref() -> SourceRef:
    return SourceRef(
        source_type="session",
        source_id="conflict_context_placeholder",
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=CONFLICT_PLACEHOLDER_WARNING,
    )


def _source_ref_dicts(source_refs: tuple[SourceRef, ...]) -> tuple[JsonObject, ...]:
    refs_by_id: dict[str, JsonObject] = {}
    for source_ref in source_refs:
        refs_by_id.setdefault(source_ref.source_id, source_ref.to_dict())
    return tuple(refs_by_id.values())


def _conflict_items(source_refs: tuple[SourceRef, ...]) -> list[JsonValue]:
    evidence_refs = _source_ref_dicts(source_refs)
    first_ref = evidence_refs[0]
    return [
        {
            "conflict_id": "conflict_fake_001",
            "description": f"ContextPack 中存在冲突信号片段 {first_ref['source_id']}，fake harness 生成待审查冲突候选。",
            "evidence_refs": _json_list(evidence_refs),
        }
    ]


def _resolution_options() -> list[JsonValue]:
    return [
        {
            "option_id": "keep_latest_answer",
            "description": "以最新回答为准，并保留旧事实作为审查证据。",
            "impact_summary": "选择该选项将标记冲突已有候选处理方向，但不会自动恢复或覆盖原有回答内容。",
        },
        {
            "option_id": "request_user_clarification",
            "description": "标记为需要用户澄清后再继续。",
            "impact_summary": "选择该选项将要求后续审查或 Runtime 决策收窄会话动作，不由 Agent 自行改变流程状态。",
        },
    ]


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
                normalized_key = key.lower()
                if key in FORBIDDEN_FIELDS or normalized_key in BLOCKING_SEMANTIC_FIELDS:
                    raise AgentHarnessContractError(child_path, "flow-control and blocking fields are forbidden")
                _ensure_no_forbidden_fields(child, child_path)
        case list() as items:
            for index, item in enumerate(items):
                _ensure_no_forbidden_fields(item, f"{path}[{index}]")
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)
