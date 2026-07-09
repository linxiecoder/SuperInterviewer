from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum, unique
from uuid import uuid4

from superinterviewer.runtime.command_router import SessionCommand
from superinterviewer.runtime.commit import JsonValue
from superinterviewer.runtime.state_guard import StateDecision


JsonObject = dict[str, JsonValue]
AgentDraft = JsonObject
ReviewResult = JsonObject


@unique
class ReviewDecision(StrEnum):
    ACCEPTED = "accepted"
    RETRYABLE_ERROR = "retryable_error"
    BLOCKING_ERROR = "blocking_error"


@dataclass(frozen=True, slots=True)
class RuntimeConfigurationError(Exception):
    detail: str

    def __str__(self) -> str:
        return self.detail


def _decision(review: ReviewResult) -> ReviewDecision:
    value = _string(review, "decision", "")
    if value == "accepted":
        return ReviewDecision.ACCEPTED
    if value == "retryable_error":
        return ReviewDecision.RETRYABLE_ERROR
    if value == "blocking_error":
        return ReviewDecision.BLOCKING_ERROR
    raise RuntimeConfigurationError(f"unsupported review decision: {value}")


def _event_type(output_type: str) -> str:
    event_types = {
        "question": "question_created",
        "feedback": "feedback_generated",
        "conflict": "conflict_resolved",
        "next_actions": "next_actions_generated",
        "report": "report_generated",
        "coverage_plan": "coverage_plan_generated",
        "story_card": "story_card_upserted",
    }
    event_type = event_types.get(output_type)
    if event_type is None:
        raise RuntimeConfigurationError(f"unsupported output_type: {output_type}")
    return event_type


def _payload(command: SessionCommand) -> JsonObject:
    payload = command.get("normalized_payload")
    if isinstance(payload, dict):
        return payload
    return {}


def _session_created_payload(command: SessionCommand, session_id: str) -> JsonObject:
    payload = _payload(command)
    created: JsonObject = {
        "session_id": session_id,
        "resume_id": _string(payload, "resume_id", ""),
        "job_id": _string(payload, "job_id", ""),
        "persona_id": _string(payload, "persona_id", ""),
    }
    _copy_optional_string(payload, created, "resume_title")
    _copy_optional_string(payload, created, "job_title")
    _copy_optional_string(payload, created, "material_fragment_cache_path")
    initial_coverage = _items(payload, "initial_coverage")
    if initial_coverage:
        created["initial_coverage"] = initial_coverage
    source_refs = _items(payload, "source_refs")
    if source_refs:
        created["source_refs"] = source_refs
    return created


def _answer_submitted_payload(command: SessionCommand, answer_id: str, current_question_id: str = "question_pending_v1") -> JsonObject:
    payload = _payload(command)
    return {
        "answer_id": answer_id,
        "question_id": _string(payload, "question_id", current_question_id),
        "answer_text": _string(payload, "answer_text", command["raw_text"]),
    }


def _session_ended_payload(command: SessionCommand) -> JsonObject:
    payload = _payload(command)
    return {"reason": _string(payload, "reason", "user_done"), "requested_by": "user"}


def _feedback_payload(content: JsonObject, draft_id: str, review_id: str, answer_id: str) -> JsonObject:
    next_actions = _items(content, "next_actions")
    if not next_actions:
        next_actions = _items(content, "actions")
    return {
        "feedback_id": f"feedback_{uuid4().hex}",
        "answer_id": answer_id,
        "score": _value(content, "score", _value(content, "score_hint", 0)),
        "evidence": _items(content, "evidence"),
        "loss_points": _items(content, "loss_points"),
        "next_actions": next_actions,
        "draft_id": draft_id,
        "review_id": review_id,
    }


def _coverage_payload(content: JsonObject, draft_id: str, review_id: str, source_refs: list[JsonValue]) -> JsonObject:
    coverage = _items(content, "coverage")
    if not coverage:
        coverage = _coverage_from_focus(_items(content, "coverage_focus"), source_refs)
    return {"coverage": coverage, "draft_id": draft_id, "review_id": review_id}


def _question_payload(content: JsonObject, draft_id: str, review_id: str) -> JsonObject:
    return {
        "question_id": _string(content, "question_id", f"question_{uuid4().hex}"),
        "coverage_id": _string(content, "coverage_id", "coverage_001"),
        "question": _string(content, "question", _string(content, "question_text", "请介绍一个你最有代表性的项目。")),
        "rationale": _string(content, "rationale", "基于所选简历和岗位生成首题。"),
        "draft_id": draft_id,
        "review_id": review_id,
    }


def _conflict_payload(content: JsonObject, review_id: str) -> JsonObject:
    return {
        "conflict_id": _string(content, "conflict_id", f"conflict_{uuid4().hex}"),
        "resolution": _string(content, "resolution", "resolved"),
        "impact_summary": _string(content, "impact_summary", "runtime_conflict_resolution"),
        "review_id": review_id,
    }


def _conflict_detected_payload(content: JsonObject, draft_id: str, review_id: str) -> JsonObject:
    first_conflict = _first_object(_items(content, "conflicts"))
    return {
        "conflict_id": _string(first_conflict, "conflict_id", _string(content, "conflict_id", f"conflict_{uuid4().hex}")),
        "evidence": _conflict_evidence(content, first_conflict),
        "options": _conflict_options(content, first_conflict),
        "impact_summary": _string(first_conflict, "impact_summary", _string(content, "impact_summary", "runtime_conflict_detected")),
        "draft_id": draft_id,
        "review_id": review_id,
    }


def _report_payload(content: JsonObject, draft_id: str, review_id: str, session_id: str) -> JsonObject:
    return {
        "report_id": _string(content, "report_id", f"report_{uuid4().hex}"),
        "path": _string(content, "path", f"sessions/{session_id}/report.md"),
        "draft_id": draft_id,
        "review_id": review_id,
        "sample_limitations": _sample_limitations(content),
    }


def _sample_limitations(content: JsonObject) -> list[JsonValue]:
    value = content.get("sample_limitations")
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    return []


def _actions(decision: StateDecision) -> list[JsonObject]:
    if decision is StateDecision.ALLOWED:
        return [
            {"action": "answer", "label": "answer", "reason": "runtime_allowed"},
            {"action": "end_session", "label": "end_session", "reason": None},
        ]
    if decision is StateDecision.BLOCKED:
        return [
            {"action": "view_evidence", "label": "view_evidence", "reason": "runtime_blocked"},
            {"action": "handle_conflict", "label": "handle_conflict", "reason": None},
        ]
    if decision is StateDecision.READ_ONLY:
        return [{"action": "exit", "label": "exit", "reason": "runtime_read_only"}]
    raise RuntimeConfigurationError(f"unsupported state decision: {decision}")


def _menu_actions(lifecycle_state: str | None, blocking_issue: str | None) -> list[JsonObject]:
    if blocking_issue == "fact_conflict":
        return _named_actions(("handle_conflict", "view_evidence", "end_session"))
    match lifecycle_state:  # noqa: MATCH_OK
        case None:
            return _named_actions(("view_history", "view_story_library", "exit"))
        case "in_progress":
            return _named_actions(
                ("answer", "follow_up", "repeat_answer", "select_coverage", "end_session", "exit")
            )
        case "pending_report":
            return _named_actions(("view_history", "generate_report", "exit"))
        case "completed":
            return _named_actions(("view_report", "deposit_story", "view_story_library", "exit"))
        case _:
            raise RuntimeConfigurationError(f"unsupported lifecycle_state for menu: {lifecycle_state}")


def _named_actions(action_names: tuple[str, ...]) -> list[JsonObject]:
    return [{"action": action_name, "label": action_name, "reason": None} for action_name in action_names]


def _next(decision: StateDecision) -> list[JsonObject]:
    if decision is StateDecision.ALLOWED:
        return [{"action": "follow_up", "reason": "runtime_allowed"}]
    if decision in (StateDecision.BLOCKED, StateDecision.READ_ONLY):
        return [{"action": "end_session", "reason": "runtime_not_allowed"}]
    raise RuntimeConfigurationError(f"unsupported state decision: {decision}")


def _feedback(draft: AgentDraft | None, refs: list[JsonValue]) -> JsonObject:
    has_feedback = draft is not None and _string(draft, "output_type", "") == "feedback"
    return {"has_feedback": has_feedback, "score": None, "reference_answer_available": False, "source_refs": refs if has_feedback else []}


def _string(data: JsonObject, field: str, fallback: str) -> str:
    value = data.get(field)
    if isinstance(value, str) and value:
        return value
    return fallback


def _obj(data: JsonObject, field: str) -> JsonObject:
    value = data.get(field)
    if isinstance(value, dict):
        return value
    return {}


def _items(data: JsonObject, field: str) -> list[JsonValue]:
    value = data.get(field)
    if isinstance(value, list):
        return value
    return []


def _first_object(items: list[JsonValue]) -> JsonObject:
    for item in items:
        if isinstance(item, dict):
            return item
    return {}


def _coverage_from_focus(items: list[JsonValue], source_refs: list[JsonValue]) -> list[JsonValue]:
    names = [item for item in items if isinstance(item, str) and item]
    if not names:
        names = ["综合项目经验"]
    weight = round(1 / len(names), 2)
    return [
        {
            "coverage_id": f"coverage_{index}",
            "name": name,
            "weight": weight,
            "status": "new",
            "evidence_refs": source_refs,
        }
        for index, name in enumerate(names, start=1)
    ]


def _conflict_evidence(content: JsonObject, conflict: JsonObject) -> list[JsonValue]:
    evidence = _items(conflict, "evidence")
    if evidence:
        return evidence
    collected: list[JsonValue] = []
    for item in _items(content, "conflict_items"):
        item_object = item if isinstance(item, dict) else {}
        collected.extend(_items(item_object, "evidence_refs"))
    return collected


def _conflict_options(content: JsonObject, conflict: JsonObject) -> list[JsonValue]:
    options = _items(conflict, "options")
    if options:
        return options
    return _items(content, "resolution_options")


def _value(data: JsonObject, field: str, fallback: JsonValue) -> JsonValue:
    if field in data:
        return data[field]
    return fallback


def _copy_optional_string(source: JsonObject, target: JsonObject, field: str) -> None:
    value = source.get(field)
    if isinstance(value, str) and value:
        target[field] = value
