from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Final, Protocol
from uuid import uuid4

from superinterviewer.agents.harness import AgentDraft, SkillContract
from tests.support.agents.reviewer_json import (
    _blank,
    _contains_key,
    _contains_text_marker,
    _content,
    _current_session_field,
    _first_string,
    _list,
    _object,
    _output_type,
    _question_answer_count,
    _source_refs,
    _string_field,
)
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
DRAFT_IDENTITY_FIELDS: Final = ("draft_id", "task_id", "session_id")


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
        if schema_mismatch:
            policy_checks["schema_valid"] = False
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
        "required_changes": _required_changes(decision, issues, policy_checks),
        "policy_checks": policy_checks,
        "accepted_draft_hash": _draft_hash(draft) if decision == "accepted" else None,
        "audit_summary": f"ReviewerAgent fake harness 返回 {decision}；阻塞原因通过 issues 字段呈现。",
        "created_at": datetime.now(tz=UTC).isoformat(),
    }


def _issues(draft: AgentDraft, context: ReviewContext, requirement: ReviewerRequirement) -> list[str]:
    issues: list[str] = []
    if _contains_key(draft, FORBIDDEN_FIELDS):
        issues.append("draft 含禁用字段")
    if any(_blank(draft.get(field)) for field in DRAFT_IDENTITY_FIELDS):
        issues.append("draft 缺少必需标识")
    if _contains_text_marker(draft, HIDDEN_CHAIN_MARKERS):
        issues.append("保存隐藏思维链")
    for condition in requirement.blocking_conditions:
        label = condition.replace("`", "")
        if _condition_triggered(label, draft, context) and label not in issues:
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
    if comments:
        return all(bool(_source_refs(_object(comment))) for comment in comments)
    dimensions = _list(content.get("dimensions"))
    if not dimensions:
        return False
    if not _source_refs(content):
        return False
    for item in dimensions:
        dimension = _object(item)
        rationale = _string_field(dimension, "rationale", "")
        if "回答中缺失" in rationale:
            continue
        if not _list(dimension.get("evidence")) and _blank(rationale):
            return False
    return True


def _conflict_missing_evidence(content: JsonObject) -> bool:
    items = _list(content.get("conflict_items"))
    if not items:
        return not _source_refs(content)
    return any(not _source_refs(_object(item), "evidence_refs") for item in items)


def _resolution_missing_impact(content: JsonObject) -> bool:
    options = _list(content.get("resolution_options")) or _list(content.get("options"))
    return not options or any(_blank(_object(option).get("impact_summary", _object(option).get("impact"))) for option in options)


def _draft_hash(draft: AgentDraft) -> str:
    payload = json.dumps(draft, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return f"sha256:{hashlib.sha256(payload.encode('utf-8')).hexdigest()}"


def _required_changes(decision: str, issues: list[str], policy_checks: PolicyChecks) -> list[JsonValue]:
    changes: list[JsonValue] = []
    if decision == "retryable_error" or policy_checks["schema_valid"] is not True:
        changes.append("重新生成符合 Skill output_schema 的 content")
    if decision != "retryable_error":
        changes.extend(f"修正审查阻塞条件：{issue}" for issue in issues)
    return changes


def _json_texts(texts: list[str]) -> list[JsonValue]:
    return [text for text in texts]
