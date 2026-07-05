from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Final, Protocol
from uuid import uuid4

from superinterviewer.agents.harness import AgentDraft, SkillContract
from superinterviewer.contracts.review_result_validate import POLICY_CHECK_FIELDS
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue
from superinterviewer.skills.reviewer_requirement import ReviewerRequirement, ReviewerRequirementRegistry

ReviewContext = JsonObject
PolicyChecks = JsonObject
ReviewResult = JsonObject

FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))
DOMAIN_SCOPE_BLACKLIST: Final = ("前端页面美观度", "销售话术")
HIDDEN_CHAIN_MARKERS: Final = ("首先我分析", "我的推理过程是")
POLICY_DEFAULTS: Final[PolicyChecks] = {field: True for field in POLICY_CHECK_FIELDS}


class ReviewerHarness(Protocol):
    def review(self, draft: AgentDraft, context: ReviewContext, skill: SkillContract) -> ReviewResult: ...


class ReviewerAgentFakeHarness:
    def __init__(self, requirement_registry: ReviewerRequirementRegistry | None = None) -> None:
        self._requirement_registry = requirement_registry or ReviewerRequirementRegistry()

    def review(self, draft: AgentDraft, context: ReviewContext, skill: SkillContract) -> ReviewResult:
        output_type = _output_type(draft, context)
        requirement = self._requirement_registry.get(output_type)
        issues = _issues(draft, context, requirement)
        policy_checks = _policy_checks(context, draft, issues)
        schema_mismatch = policy_checks["schema_valid"] is not True or not isinstance(draft.get("content"), dict)
        if issues:
            decision = "blocking_error"
        elif schema_mismatch:
            decision = "retryable_error"
        elif all(check is True for check in policy_checks.values()):
            decision = "accepted"
        else:
            decision = "blocking_error"
            issues.append("policy_checks 未通过")
        return _review_result(draft, decision, issues, policy_checks)


def _review_result(draft: AgentDraft, decision: str, issues: list[str], policy_checks: PolicyChecks) -> JsonObject:
    return {
        "schema_version": "review_result.v1",
        "review_id": f"review_{uuid4().hex}",
        "draft_id": _string_field(draft, "draft_id", "draft_001"),
        "task_id": _string_field(draft, "task_id", "task_001"),
        "session_id": _string_field(draft, "session_id", "session_001"),
        "reviewer_agent_id": "ReviewerAgent",
        "decision": decision,
        "issues": _json_texts(issues),
        "required_changes": _required_changes(decision, issues),
        "policy_checks": policy_checks,
        "accepted_draft_hash": _draft_hash(draft) if decision == "accepted" else None,
        "audit_summary": f"ReviewerAgent fake harness 返回 {decision}；阻塞原因通过 issues 字段呈现。",
        "created_at": datetime.now(tz=UTC).isoformat(),
    }


def _issues(draft: AgentDraft, context: ReviewContext, requirement: ReviewerRequirement) -> list[str]:
    issues: list[str] = []
    if _contains_key(draft, FORBIDDEN_FIELDS):
        issues.append("draft 含禁用字段")
    for condition in requirement.blocking_conditions:
        if _condition_triggered(condition.replace("`", ""), draft, context):
            issues.append(condition)
    return issues


def _condition_triggered(condition: str, draft: AgentDraft, context: ReviewContext) -> bool:
    content = _content(draft)
    match _output_type(draft, context):  # noqa: MATCH_OK - reviewer output_type is registry data, not a closed enum here.
        case "question":
            return _question_condition(condition, draft, content)
        case "feedback":
            return _feedback_condition(condition, draft, content)
        case "conflict":
            return _conflict_condition(condition, draft, content)
        case "next_actions":
            return _next_actions_condition(condition, content, context)
        case "report":
            return _report_condition(condition, content, context)
        case "story_card":
            return _story_card_condition(condition, content, context)
        case _:
            return False


def _question_condition(condition: str, draft: AgentDraft, content: JsonObject) -> bool:
    match condition:  # noqa: MATCH_OK - reviewer conditions are declarative fixture strings.
        case "无考点归属":
            return _blank(content.get("coverage_id"))
        case "无出题理由":
            return _blank(content.get("rationale"))
        case "主动引用故事库":
            return any(_string_field(ref, "source_type", "") == "story_card" for ref in _source_refs(draft) + _source_refs(content))
        case _:
            return False


def _feedback_condition(condition: str, draft: AgentDraft, content: JsonObject) -> bool:
    match condition:  # noqa: MATCH_OK - reviewer conditions are declarative fixture strings.
        case "无证据引用":
            return not _feedback_has_evidence(content)
        case "岗位范围外评分":
            return _contains_text_marker(content, DOMAIN_SCOPE_BLACKLIST)
        case "保存隐藏思维链":
            return _contains_text_marker(content, HIDDEN_CHAIN_MARKERS) or _contains_text_marker(draft, HIDDEN_CHAIN_MARKERS)
        case _:
            return False


def _conflict_condition(condition: str, draft: AgentDraft, content: JsonObject) -> bool:
    match condition:  # noqa: MATCH_OK - reviewer conditions are declarative fixture strings.
        case "无冲突证据":
            return _conflict_missing_evidence(content)
        case "处理选项无影响说明":
            return _resolution_missing_impact(content)
        case "绕过 blocking_issue":
            return _contains_key(draft, frozenset(("blocking_issue",)))
        case _:
            return False


def _next_actions_condition(condition: str, content: JsonObject, context: ReviewContext) -> bool:
    match condition:  # noqa: MATCH_OK - reviewer conditions are declarative fixture strings.
        case "与当前 lifecycle_state 不匹配":
            current = _current_session_field(context, "lifecycle_state")
            declared = _first_string(content, ("applicable_lifecycle_state", "lifecycle_state"))
            return current != "" and declared != "" and current != declared
        case _:
            return False


def _report_condition(condition: str, content: JsonObject, context: ReviewContext) -> bool:
    match condition:  # noqa: MATCH_OK - reviewer conditions are declarative fixture strings.
        case "存在未解决事实冲突":
            return _current_session_field(context, "blocking_issue") == "fact_conflict" or bool(_list(content.get("unresolved_conflicts")))
        case "无来源追溯":
            return not _source_refs(content)
        case "样本不足未标记":
            count = _question_answer_count(context)
            return count is not None and count < 3 and content.get("sample_size_marked") is not True
        case _:
            return False


def _story_card_condition(condition: str, content: JsonObject, context: ReviewContext) -> bool:
    match condition:  # noqa: MATCH_OK - reviewer conditions are declarative fixture strings.
        case "未标记 unreviewed":
            return _string_field(content, "review_status", "") != "unreviewed"
        case "无来源会话和题号":
            return _first_string(content, ("source_session_id", "session_id")) == "" or _first_string(
                content, ("source_question_id", "question_id")
            ) == ""
        case "事实冲突未处理":
            return _current_session_field(context, "blocking_issue") == "fact_conflict"
        case _:
            return False


def _policy_checks(context: ReviewContext, draft: AgentDraft, issues: list[str]) -> PolicyChecks:
    checks = _base_policy_checks(context)
    for issue in issues:
        match issue.replace("`", ""):  # noqa: MATCH_OK - issue labels come from reviewer requirement fixtures.
            case "无证据引用" | "无冲突证据" | "无来源追溯":
                checks["source_refs_valid"] = False
            case "与当前 lifecycle_state 不匹配" | "存在未解决事实冲突" | "事实冲突未处理" | "draft 含禁用字段":
                checks["state_valid"] = False
            case "无考点归属" | "岗位范围外评分":
                checks["domain_scope_valid"] = False
            case "保存隐藏思维链":
                checks["no_hidden_chain_of_thought"] = False
            case _:
                continue
    if _contains_text_marker(draft, HIDDEN_CHAIN_MARKERS):
        checks["no_hidden_chain_of_thought"] = False
    return checks


def _base_policy_checks(context: ReviewContext) -> PolicyChecks:
    policy = dict(POLICY_DEFAULTS)
    match context.get("policy_checks"):  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
        case dict() as checks:
            for field in POLICY_CHECK_FIELDS:
                match checks.get(field):  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
                    case bool() as flag:
                        policy[field] = flag
                    case _:
                        policy[field] = False
        case _:
            policy["schema_valid"] = False
    return policy


def _feedback_has_evidence(content: JsonObject) -> bool:
    comments = _list(content.get("evidence_based_comments"))
    if not comments:
        return False
    return all(bool(_source_refs(_object(comment))) for comment in comments)


def _conflict_missing_evidence(content: JsonObject) -> bool:
    items = _list(content.get("conflict_items"))
    if not items:
        return not _source_refs(content)
    return any(not _source_refs(_object(item), "evidence_refs") for item in items)


def _resolution_missing_impact(content: JsonObject) -> bool:
    options = _list(content.get("resolution_options")) or _list(content.get("options"))
    return any(_blank(_object(option).get("impact_summary", _object(option).get("impact"))) for option in options)


def _source_refs(data: JsonObject, field: str = "source_refs") -> tuple[JsonObject, ...]:
    return tuple(_object(item) for item in _list(data.get(field)) if _object(item))


def _content(draft: AgentDraft) -> JsonObject:
    return _object(draft.get("content"))


def _object(value: JsonValue | None) -> JsonObject:
    match value:  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
        case dict() as data:
            return data
        case _:
            return {}


def _list(value: JsonValue | None) -> list[JsonValue]:
    match value:  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
        case list() as items:
            return items
        case _:
            return []


def _text_values(value: JsonValue) -> Iterator[str]:
    match value:  # noqa: MATCH_OK - JSON tree traversal accepts all JSON variants.
        case str() as text:
            yield text
        case dict() as data:
            for child in data.values():
                yield from _text_values(child)
        case list() as items:
            for item in items:
                yield from _text_values(item)
        case None | bool() | int() | float():
            return


def _contains_key(value: JsonValue, keys: frozenset[str]) -> bool:
    match value:  # noqa: MATCH_OK - JSON tree traversal accepts all JSON variants.
        case dict() as data:
            return any(key in keys or _contains_key(child, keys) for key, child in data.items())
        case list() as items:
            return any(_contains_key(item, keys) for item in items)
        case None | bool() | int() | float() | str():
            return False


def _contains_text_marker(value: JsonValue, markers: tuple[str, ...]) -> bool:
    return any(marker in text for text in _text_values(value) for marker in markers)


def _output_type(draft: AgentDraft, context: ReviewContext) -> str:
    return _string_field(draft, "output_type", _string_field(_object(context.get("validated_draft")), "output_type", ""))


def _string_field(data: JsonObject, field: str, fallback: str) -> str:
    match data.get(field):  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
        case str() as text if text:
            return text
        case _:
            return fallback


def _first_string(data: JsonObject, fields: tuple[str, ...]) -> str:
    for field in fields:
        value = _string_field(data, field, "")
        if value != "":
            return value
    return ""


def _current_session_field(context: ReviewContext, field: str) -> str:
    return _string_field(_object(context.get("current_session_state")), field, "")


def _question_answer_count(context: ReviewContext) -> int | None:
    count = context.get("question_answer_count")
    return count if isinstance(count, int) else None


def _blank(value: JsonValue | None) -> bool:
    return not isinstance(value, str) or value.strip() == ""


def _draft_hash(draft: AgentDraft) -> str:
    payload = json.dumps(draft, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return f"sha256:{hashlib.sha256(payload.encode('utf-8')).hexdigest()}"


def _required_changes(decision: str, issues: list[str]) -> list[JsonValue]:
    return ["重新生成符合 Skill output_schema 的 content"] if decision == "retryable_error" else [f"修正审查阻塞条件：{issue}" for issue in issues]


def _json_texts(texts: list[str]) -> list[JsonValue]:
    return [text for text in texts]
