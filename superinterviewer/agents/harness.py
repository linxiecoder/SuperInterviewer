from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final, Protocol, TypeAlias, assert_never
from uuid import uuid4

from superinterviewer.context import ContextPack
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue
from superinterviewer.skills.enforcement import SkillContractEnforcer
from superinterviewer.skills.loader import SkillLoader


AgentDraft: TypeAlias = JsonObject
SkillContract: TypeAlias = JsonObject
ReviewResult: TypeAlias = JsonObject
FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))
SKILL_CONTENT_DIR: Final = Path(__file__).resolve().parents[1] / "skills" / "fixtures" / "skill_content"


class AgentTask(Protocol):
    task_id: str
    session_id: str
    agent_id: str
    skill_id: str
    output_type: str
    retry_count: int


class AgentHarness(Protocol):
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft: ...


@dataclass(frozen=True, slots=True)
class AgentHarnessContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class SdkRunRequest:
    agent_name: str
    prompt: str
    output_schema: JsonObject
    trace_metadata: JsonObject
    model: str | None = None
    tracing_disabled: bool = True
    session_enabled: bool = False
    tool_calls_enabled: bool = False
    handoff_enabled: bool = False


class SdkRunner(Protocol):
    def run(self, request: SdkRunRequest) -> JsonObject: ...


class SkillContractLoader(Protocol):
    def load(self, skill_id: str) -> SkillContract: ...


class _ContractJsonSkillLoader(SkillLoader):
    def __init__(self, contract_path: Path) -> None:
        super().__init__(contract_path.parent)
        self._contract_path = contract_path

    def _contracts(self) -> list[JsonObject]:
        with self._contract_path.open("r", encoding="utf-8") as handle:
            value = json.load(handle)
        match value:
            case dict() as data:
                return [data]
            case None | bool() | int() | float() | str() | list():
                return []
            case unreachable:
                assert_never(unreachable)


class AuthoritativeSkillContractLoader:
    def __init__(self, skill_content_dir: Path = SKILL_CONTENT_DIR) -> None:
        self._skill_content_dir = skill_content_dir

    def load(self, skill_id: str) -> SkillContract:
        return _ContractJsonSkillLoader(self._skill_content_dir / skill_id / "contract.json").load(skill_id)


class OpenAIAgentsSdkRunner:
    def run(self, request: SdkRunRequest) -> JsonObject:
        from agents import Agent, RunConfig, Runner
        from pydantic import BaseModel, ConfigDict

        class StructuredOutput(BaseModel):
            model_config = ConfigDict(frozen=True)
            content: dict[str, JsonValue]

        agent = (
            Agent(name=request.agent_name, instructions=request.prompt, output_type=StructuredOutput)
            if request.model is None
            else Agent(name=request.agent_name, instructions=request.prompt, model=request.model, output_type=StructuredOutput)
        )
        output = Runner.run_sync(agent, request.prompt, run_config=RunConfig(tracing_disabled=request.tracing_disabled)).final_output
        return _copy_json_object(output.content) if isinstance(output, StructuredOutput) else _parse_sdk_output(output)


class _BaseAgentRealHarness:
    agent_name: str
    skill_id: str
    output_type: str

    def __init__(self, sdk_runner: SdkRunner | None = None, contract_loader: SkillContractLoader | None = None, model: str | None = None) -> None:
        self._sdk_runner = sdk_runner or OpenAIAgentsSdkRunner()
        self._contract_loader = contract_loader or AuthoritativeSkillContractLoader()
        self._model = model

    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft:
        contract = self._contract_loader.load(self.skill_id)
        content = self._sdk_runner.run(_sdk_request(self.agent_name, _render_prompt(contract, task, context, {}), contract, task, context, self._model))
        warnings: list[JsonValue] = []
        if _contains_forbidden_field(content):
            content = {"rejected_model_output": True, "reason": "forbidden_model_output"}
            warnings.append("retryable_error:forbidden_model_output")
        draft = _agent_draft(task, self.agent_name, self.output_type, contract, content, context, warnings)
        result = SkillContractEnforcer.check_output_schema(draft, contract)
        if not result.allowed:
            draft["warnings"] = warnings + [f"{result.signal or 'retryable_error'}:{result.reason or 'output_schema_mismatch'}"]
        return draft


class PlannerAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "PlannerAgent", "coverage_plan_v1", "coverage_plan"


class WriterAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "WriterAgent", "question_generation_v1", "question"


class EvaluatorAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "EvaluatorAgent", "backend_feedback_v1", "feedback"


@dataclass(frozen=True, slots=True)
class _DraftTask:
    task_id: str
    session_id: str
    agent_id: str = "ReviewerAgent"
    skill_id: str = "review_contract_v1"
    output_type: str = "unknown"
    retry_count: int = 0


class ReviewerAgentRealHarness:
    def __init__(self, sdk_runner: SdkRunner | None = None, contract_loader: SkillContractLoader | None = None, model: str | None = None) -> None:
        self._sdk_runner = sdk_runner or OpenAIAgentsSdkRunner()
        self._contract_loader = contract_loader or AuthoritativeSkillContractLoader()
        self._model = model

    def review(self, draft: AgentDraft, context: ContextPack, skill: SkillContract) -> ReviewResult:
        contract = self._contract_loader.load("review_contract_v1")
        task = _DraftTask(_string_field(draft, "task_id", "task_unknown"), _string_field(draft, "session_id", "session_unknown"), output_type=_string_field(draft, "output_type", "unknown"))
        prompt = _render_prompt(contract, task, context, {"draft_content": draft, "output_type": task.output_type})
        result = self._sdk_runner.run(_sdk_request("ReviewerAgent", prompt, contract, task, context, self._model))
        if _contains_forbidden_field(result):
            return _retryable_review_result(draft, "forbidden_model_output")
        schema = SkillContractEnforcer.check_output_schema({"content": result}, contract)
        if not schema.allowed:
            return _retryable_review_result(draft, schema.reason or "output_schema_mismatch")
        return result


def _sdk_request(agent_name: str, prompt: str, contract: SkillContract, task: AgentTask, context: ContextPack, model: str | None) -> SdkRunRequest:
    return SdkRunRequest(
        agent_name=agent_name,
        prompt=prompt,
        output_schema=_object_field(contract, "output_schema"),
        trace_metadata={"task_id": task.task_id, "agent_id": agent_name, "skill_id": _string_field(contract, "skill_id", task.skill_id), "source_ref_ids": [ref.source_id for ref in context.source_refs]},
        model=model,
    )


def _agent_draft(task: AgentTask, agent_name: str, output_type: str, contract: SkillContract, content: JsonObject, context: ContextPack, warnings: list[JsonValue]) -> AgentDraft:
    return {
        "schema_version": "agent_draft.v1", "draft_id": f"draft_{uuid4().hex}", "task_id": task.task_id,
        "session_id": task.session_id, "agent_id": agent_name, "skill_id": _string_field(contract, "skill_id", task.skill_id),
        "output_type": output_type, "content": content, "source_refs": _source_refs(content, context), "confidence": "medium", "warnings": warnings,
        "audit_summary": f"{agent_name} real harness 调用 OpenAI Agents SDK，并在返回后执行本地 schema/禁用字段校验。",
        "created_at": datetime.now(tz=UTC).isoformat(),
    }


def _render_prompt(contract: SkillContract, task: AgentTask, context: ContextPack, extra: JsonObject) -> str:
    payload = _prompt_payload(contract, task, context, extra)
    rendered = _string_field(contract, "prompt_template", "")
    for key, value in payload.items():
        rendered = rendered.replace("{" + key + "}", _json_text(value))
    return f"{rendered}\n\n结构化输入 JSON：\n{_json_text(payload)}"


def _prompt_payload(contract: SkillContract, task: AgentTask, context: ContextPack, extra: JsonObject) -> JsonObject:
    summary = {source_type: _summary_for(context, source_type) for source_type in ("resume", "job", "answer", "question", "coverage")}
    payload: JsonObject = {
        "agent_task": _task_json(task), "context_pack": context.to_dict(),
        "required_source_refs": _object_field(contract, "input_schema").get("required_source_refs"), "privacy_scope": _object_field(contract, "input_schema").get("privacy_scope"),
        "skill_output_schema": _object_field(_object_field(contract, "output_schema"), "content_schema"),
        "source_refs": [ref.to_dict() for ref in context.source_refs],
        "resume_snippet": summary["resume"], "job_snippet": summary["job"], "answer_text": summary["answer"],
        "question_text": summary["question"], "coverage_context": summary["coverage"], "persona_id": "default",
        "question_mode": "follow_up" if summary["answer"] else "initial", "current_question": summary["question"],
        "current_answer": summary["answer"], "current_lifecycle_state": "execution", "current_blocking_issue": None,
    }
    payload.update(extra)
    return payload


def _task_json(task: AgentTask) -> JsonObject:
    return {"task_id": task.task_id, "session_id": task.session_id, "agent_id": task.agent_id, "skill_id": task.skill_id, "output_type": task.output_type, "retry_count": task.retry_count}


def _summary_for(context: ContextPack, source_type: str) -> str:
    summaries = [ref.summary for ref in context.source_refs if ref.source_type == source_type]
    summaries.extend(fact.text for fact in context.facts if fact.fact_type == source_type)
    return "\n".join(summary for summary in summaries if summary.strip())


def _source_refs(content: JsonObject, context: ContextPack) -> list[JsonValue]:
    match content.get("source_refs"):
        case list() as refs:
            return refs
        case None | bool() | int() | float() | str() | dict():
            return [ref.to_dict() for ref in context.source_refs]
        case unreachable:
            assert_never(unreachable)


def _contains_forbidden_field(value: JsonValue) -> bool:
    match value:
        case dict() as data:
            return any(key in FORBIDDEN_FIELDS or _contains_forbidden_field(child) for key, child in data.items())
        case list() as items:
            return any(_contains_forbidden_field(item) for item in items)
        case None | bool() | int() | float() | str():
            return False
        case unreachable:
            assert_never(unreachable)


def _retryable_review_result(draft: AgentDraft, reason: str) -> ReviewResult:
    return {
        "schema_version": "review_result.v1", "review_id": f"review_{uuid4().hex}", "draft_id": _string_field(draft, "draft_id", "draft_unknown"),
        "task_id": _string_field(draft, "task_id", "task_unknown"), "session_id": _string_field(draft, "session_id", "session_unknown"),
        "reviewer_agent_id": "ReviewerAgent", "decision": "retryable_error", "issues": [reason],
        "required_changes": ["重新生成符合 review_contract_v1 schema 且不含控制字段的 ReviewResult。"],
        "policy_checks": {"schema_valid": False, "source_refs_valid": True, "privacy_valid": True, "state_valid": True, "domain_scope_valid": True, "no_hidden_chain_of_thought": True},
        "accepted_draft_hash": None, "audit_summary": f"ReviewerAgent real harness 拒绝 SDK 输出：{reason}", "created_at": datetime.now(tz=UTC).isoformat(),
    }


def _parse_sdk_output(value: JsonValue) -> JsonObject:
    match value:
        case dict() as data:
            return _copy_json_object(data)
        case str() as text:
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                return {"raw_text": text}
            return _parse_sdk_output(parsed)
        case None | bool() | int() | float() | list() as unexpected:
            return {"raw_output": _json_text(unexpected)}
        case unreachable:
            assert_never(unreachable)


def _copy_json_object(value: JsonObject) -> JsonObject:
    return json.loads(_json_text(value))


def _object_field(data: JsonObject, field: str) -> JsonObject:
    match data.get(field):
        case dict() as value:
            return value
        case None | bool() | int() | float() | str() | list() as unexpected:
            raise AgentHarnessContractError(field, f"must be an object: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def _string_field(data: JsonObject, field: str, fallback: str) -> str:
    match data.get(field):
        case str() as text if text:
            return text
        case None | bool() | int() | float() | list() | dict() | str():
            return fallback
        case unreachable:
            assert_never(unreachable)


def _json_text(value: JsonValue) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)
