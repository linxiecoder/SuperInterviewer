from __future__ import annotations

from types import NoneType
from typing import Protocol, TypeAlias

JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]


class AgentTask(Protocol):
    task_id: str
    session_id: str
    agent_id: str
    skill_id: str
    output_type: str
    retry_count: int


class FakeAgentHarness:
    # ponytail: temporary fake for Story 1-5 integration tests; replace when Story 3-1..3-5 lands.
    def run(self, task: AgentTask, context: JsonObject, skill: JsonObject) -> JsonObject:
        return {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{task.task_id}_{task.retry_count}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": task.agent_id,
            "skill_id": task.skill_id,
            "output_type": task.output_type,
            "content": _content_for(task.output_type),
            "source_refs": [_source_ref(task)],
            "confidence": "medium",
            "warnings": [],
            "audit_summary": "fake_harness_summary",
            "created_at": "2026-07-04T01:00:00+08:00",
        }


class FakeReviewerHarness:
    # ponytail: temporary fake for Story 1-5 integration tests; replace when Story 3-5 lands.
    def review(self, draft: JsonObject, context: JsonObject, skill: JsonObject) -> JsonObject:
        return {
            "schema_version": "review_result.v1",
            "review_id": f"review_{_string_field(draft, 'draft_id', 'draft_001')}",
            "draft_id": _string_field(draft, "draft_id", "draft_001"),
            "task_id": _string_field(draft, "task_id", "task_001"),
            "session_id": _string_field(draft, "session_id", "session_001"),
            "reviewer_agent_id": "ReviewerAgent",
            "decision": "accepted",
            "issues": [],
            "required_changes": [],
            "policy_checks": {
                "schema_valid": True,
                "source_refs_valid": True,
                "privacy_valid": True,
                "state_valid": True,
                "domain_scope_valid": True,
                "no_hidden_chain_of_thought": True,
            },
            "accepted_draft_hash": "sha256:fake-accepted",
            "audit_summary": "fake_review_summary",
            "created_at": "2026-07-04T01:00:00+08:00",
        }


def _content_for(output_type: str) -> JsonObject:
    refs = [
        {
            "source_type": "question",
            "source_id": "question_001",
            "path": "sessions/session_001/question",
            "span": {"start": 0, "end": 1},
            "summary": "fake_question_source",
        },
        {
            "source_type": "answer",
            "source_id": "answer_001",
            "path": "sessions/session_001/answer",
            "span": {"start": 0, "end": 1},
            "summary": "fake_answer_source",
        },
    ]
    match output_type:
        case "question":
            return {"question_text": "fake_question", "coverage_id": "coverage_001", "rationale": "fake_rationale", "source_refs": refs[:1]}
        case "feedback":
            return {
                "feedback_summary": "fake_feedback",
                "score": 82,
                "evidence": ["fake_evidence"],
                "loss_points": [],
                "next_actions": ["follow_up"],
                "evidence_based_comments": [{"comment": "fake_feedback_comment", "source_refs": refs}],
                "source_refs": refs,
            }
        case "conflict":
            return {
                "conflict_id": "conflict_001",
                "resolution": "resolved",
                "impact_summary": "fake_conflict_resolution_impact",
                "conflict_items": [{"conflict_id": "conflict_001", "description": "fake_conflict", "evidence_refs": refs}],
                "resolution_options": [{"option_id": "clarify", "impact_summary": "fake_conflict_resolution_impact"}],
                "source_refs": refs,
            }
        case "next_actions":
            return {"next_actions": ["follow_up"], "state_decision": "Allowed", "applicable_lifecycle_state": "in_progress", "source_refs": refs[:1]}
        case "report":
            return {"report_summary": "fake_report", "unresolved_conflicts": [], "sample_size_marked": True, "sample_limitations": [], "source_refs": refs[:1]}
        case "coverage_plan":
            return {"coverage_focus": ["backend"]}
        case "story_card":
            return {"story_card": "fake_story_card"}
        case _:
            return {"draft": "fake_generic"}


def _source_ref(task: AgentTask) -> JsonObject:
    return {
        "source_type": "question",
        "source_id": f"source_{task.task_id}",
        "path": f"sessions/{task.session_id}/source",
        "span": {"start": 0, "end": 1},
        "summary": "fake_source_summary",
    }


def _string_field(data: JsonObject, field: str, fallback: str) -> str:
    value = data.get(field)
    match value:
        case str() as text if text:
            return text
        case _:
            return fallback


__all__ = ("FakeAgentHarness", "FakeReviewerHarness")
