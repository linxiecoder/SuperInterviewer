from __future__ import annotations

from datetime import UTC, datetime
from typing import Final, Protocol, TypeAlias, assert_never
from uuid import uuid4

from superinterviewer.agents.provider_config import LlmProviderConfig
from superinterviewer.agents.sdk_runner import SdkRunRequest, copy_json_object, json_text
from superinterviewer.agents.skill_contracts import SkillContract
from superinterviewer.context import ContextPack
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue


AgentDraft: TypeAlias = JsonObject
ReviewResult: TypeAlias = JsonObject
ContextInput: TypeAlias = ContextPack | JsonObject
FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))


class TaskLike(Protocol):
    task_id: str
    session_id: str
    agent_id: str
    skill_id: str
    output_type: str
    retry_count: int


def sdk_request(
    agent_name: str,
    prompt: str,
    contract: SkillContract,
    task: TaskLike,
    context: ContextInput,
    model: str | None,
    config: LlmProviderConfig | None,
) -> SdkRunRequest:
    return SdkRunRequest(
        agent_name=agent_name,
        prompt=prompt,
        output_schema=object_field(contract, "output_schema"),
        trace_metadata={
            "task_id": task.task_id,
            "agent_id": agent_name,
            "skill_id": string_field(contract, "skill_id", task.skill_id),
            "source_ref_ids": source_ref_ids(context),
        },
        model=model,
        base_url=None if config is None else config.base_url,
        api_key=None if config is None else config.api_key,
    )


def agent_draft(
    task: TaskLike,
    agent_name: str,
    output_type: str,
    contract: SkillContract,
    content: JsonObject,
    context: ContextInput,
    warnings: list[JsonValue],
) -> AgentDraft:
    return {
        "schema_version": "agent_draft.v1",
        "draft_id": f"draft_{uuid4().hex}",
        "task_id": task.task_id,
        "session_id": task.session_id,
        "agent_id": agent_name,
        "skill_id": string_field(contract, "skill_id", task.skill_id),
        "output_type": output_type,
        "content": content,
        "source_refs": source_refs(content, context, task),
        "confidence": "medium",
        "warnings": warnings,
        "audit_summary": f"{agent_name} real harness called the SDK and applied local validation.",
        "created_at": datetime.now(tz=UTC).isoformat(),
    }


def render_prompt(contract: SkillContract, task: TaskLike, context: ContextInput, extra: JsonObject) -> str:
    payload = prompt_payload(contract, task, context, extra)
    rendered = string_field(contract, "prompt_template", "")
    for key, value in payload.items():
        rendered = rendered.replace("{" + key + "}", json_text(value))
    return f"{rendered}\n\nStructured input JSON:\n{json_text(payload)}"


def prompt_payload(contract: SkillContract, task: TaskLike, context: ContextInput, extra: JsonObject) -> JsonObject:
    summary = {source_type: summary_for(context, source_type) for source_type in ("resume", "job", "answer", "question", "coverage")}
    payload: JsonObject = {
        "agent_task": task_json(task),
        "context_pack": context_dict(context),
        "required_source_refs": object_field(contract, "input_schema").get("required_source_refs"),
        "privacy_scope": object_field(contract, "input_schema").get("privacy_scope"),
        "skill_output_schema": object_field(object_field(contract, "output_schema"), "content_schema"),
        "source_refs": context_source_refs(context),
        "resume_snippet": summary["resume"],
        "job_snippet": summary["job"],
        "answer_text": summary["answer"],
        "question_text": summary["question"],
        "coverage_context": summary["coverage"],
        "persona_id": "default",
        "question_mode": "follow_up" if summary["answer"] else "initial",
        "current_question": summary["question"],
        "current_answer": summary["answer"],
        "current_lifecycle_state": "execution",
        "current_blocking_issue": None,
    }
    payload.update(extra)
    return payload


def task_json(task: TaskLike) -> JsonObject:
    return {
        "task_id": task.task_id,
        "session_id": task.session_id,
        "agent_id": task.agent_id,
        "skill_id": task.skill_id,
        "output_type": task.output_type,
        "retry_count": task.retry_count,
    }


def summary_for(context: ContextInput, source_type: str) -> str:
    summaries = [
        string_field(ref, "summary", "")
        for ref in context_source_refs(context)
        if string_field(ref, "source_type", "") == source_type
    ]
    summaries.extend(
        string_field(fact, "text", "")
        for fact in context_facts(context)
        if string_field(fact, "fact_type", "") == source_type
    )
    return "\n".join(summary for summary in summaries if summary.strip())


def source_refs(content: JsonObject, context: ContextInput, task: TaskLike) -> list[JsonValue]:
    match content.get("source_refs"):
        case list() as refs if refs:
            return [complete_source_ref(ref, task) for ref in refs]
        case None | bool() | int() | float() | str() | dict():
            return context_source_refs(context)
        case unreachable:
            assert_never(unreachable)


def complete_source_ref(value: JsonValue, task: TaskLike) -> JsonObject:
    match value:
        case dict() as data:
            source_type = string_field(data, "source_type", "session")
            source_id = string_field(data, "source_id", f"source_{task.task_id}")
            span = data.get("span")
            return {
                "source_type": source_type,
                "source_id": source_id,
                "path": string_field(data, "path", f"sessions/{task.session_id}/{source_type}/{source_id}"),
                "span": span if isinstance(span, dict) else {"start": 0, "end": 1},
                "summary": string_field(data, "summary", f"{source_type}:{source_id}"),
            }
        case None | bool() | int() | float() | str() | list():
            return {
                "source_type": "session",
                "source_id": f"source_{task.task_id}",
                "path": f"sessions/{task.session_id}/source",
                "span": {"start": 0, "end": 1},
                "summary": "model source reference",
            }
        case unreachable:
            assert_never(unreachable)


def context_dict(context: ContextInput) -> JsonObject:
    match context:
        case ContextPack() as pack:
            return pack.to_dict()
        case dict() as data:
            return copy_json_object(data)
        case unreachable:
            assert_never(unreachable)


def context_source_refs(context: ContextInput) -> list[JsonValue]:
    match context:
        case ContextPack() as pack:
            return [ref.to_dict() for ref in pack.source_refs]
        case dict() as data:
            refs = data.get("source_refs")
            if isinstance(refs, list):
                return refs
            pack = data.get("context_pack")
            if isinstance(pack, dict) and isinstance(pack.get("source_refs"), list):
                return pack["source_refs"]
            return []
        case unreachable:
            assert_never(unreachable)


def context_facts(context: ContextInput) -> list[JsonValue]:
    match context:
        case ContextPack() as pack:
            return [fact.to_dict() for fact in pack.facts]
        case dict() as data:
            facts = data.get("facts")
            if isinstance(facts, list):
                return facts
            pack = data.get("context_pack")
            if isinstance(pack, dict) and isinstance(pack.get("facts"), list):
                return pack["facts"]
            return []
        case unreachable:
            assert_never(unreachable)


def source_ref_ids(context: ContextInput) -> list[JsonValue]:
    return [string_field(ref, "source_id", "") for ref in context_source_refs(context)]


def contains_forbidden_field(value: JsonValue) -> bool:
    match value:
        case dict() as data:
            return any(key in FORBIDDEN_FIELDS or contains_forbidden_field(child) for key, child in data.items())
        case list() as items:
            return any(contains_forbidden_field(item) for item in items)
        case None | bool() | int() | float() | str():
            return False
        case unreachable:
            assert_never(unreachable)


def retryable_review_result(draft: AgentDraft, reason: str) -> ReviewResult:
    return {
        "schema_version": "review_result.v1",
        "review_id": f"review_{uuid4().hex}",
        "draft_id": string_field(draft, "draft_id", "draft_unknown"),
        "task_id": string_field(draft, "task_id", "task_unknown"),
        "session_id": string_field(draft, "session_id", "session_unknown"),
        "reviewer_agent_id": "ReviewerAgent",
        "decision": "retryable_error",
        "issues": [reason],
        "required_changes": ["Regenerate a review_contract_v1 ReviewResult without control fields."],
        "policy_checks": {
            "schema_valid": False,
            "source_refs_valid": True,
            "privacy_valid": True,
            "state_valid": True,
            "domain_scope_valid": True,
            "no_hidden_chain_of_thought": True,
        },
        "accepted_draft_hash": None,
        "audit_summary": f"ReviewerAgent real harness rejected SDK output: {reason}",
        "created_at": datetime.now(tz=UTC).isoformat(),
    }


def object_field(data: JsonObject, field: str) -> JsonObject:
    match data.get(field):
        case dict() as value:
            return value
        case None | bool() | int() | float() | str() | list() as unexpected:
            raise ValueError(f"{field} must be an object: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def string_field(data: JsonObject, field: str, fallback: str) -> str:
    match data.get(field):
        case str() as text if text:
            return text
        case None | bool() | int() | float() | list() | dict() | str():
            return fallback
        case unreachable:
            assert_never(unreachable)
