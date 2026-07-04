from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Final, assert_never
from uuid import uuid4

from superinterviewer.agents.harness import AgentDraft, AgentTask, SkillContract
from superinterviewer.context import ContextPack, SourceRef, SourceSpan
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue


FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))
PLACEHOLDER_WARNING: Final = "ContextPack 未提供片段 ID，使用占位引用"
COVERAGE_ITEMS: Final = (
    ("coverage_distributed_systems", "分布式系统设计", 0.30),
    ("coverage_database_storage", "数据库与存储", 0.25),
    ("coverage_concurrency_performance", "并发与性能", 0.25),
    ("coverage_architecture_tradeoffs", "系统架构与技术选型", 0.20),
)


@dataclass(frozen=True, slots=True)
class AgentHarnessContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


class PlannerAgentFakeHarness:
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft:
        source_refs, warnings = _source_refs(context)
        content: JsonObject = {"coverage": _coverage(source_refs)}
        draft: AgentDraft = {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{uuid4().hex}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": "PlannerAgent",
            "skill_id": _skill_id(skill),
            "output_type": "coverage_plan",
            "content": content,
            "source_refs": _json_list(source_refs),
            "confidence": "medium",
            "warnings": list(warnings),
            "audit_summary": "此为 fake harness 固定输出，未调用真实模型。",
            "created_at": datetime.now(tz=UTC).isoformat(),
        }
        _ensure_no_forbidden_fields(draft, "agent_draft")
        return draft


def _coverage(source_refs: tuple[JsonObject, ...]) -> list[JsonValue]:
    coverage: list[JsonValue] = []
    for coverage_id, name, weight in COVERAGE_ITEMS:
        coverage.append(
            {
                "coverage_id": coverage_id,
                "name": name,
                "weight": weight,
                "rationale": f"{name}覆盖后端/服务端工程岗位中的核心技术信号（fake harness 占位理由）。",
                "initial_status": "not_started",
                "source_refs": _json_list(source_refs),
            }
        )
    return coverage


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


def _source_refs(context: ContextPack) -> tuple[tuple[JsonObject, ...], tuple[str, ...]]:
    if context.source_refs:
        return tuple(source_ref.to_dict() for source_ref in context.source_refs), ()
    return (_placeholder_source_ref().to_dict(),), (PLACEHOLDER_WARNING,)


def _placeholder_source_ref() -> SourceRef:
    return SourceRef(
        source_type="resume",
        source_id="resume_snippet_placeholder",
        path="context/placeholder",
        span=SourceSpan(start=0, end=0),
        summary=PLACEHOLDER_WARNING,
    )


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
