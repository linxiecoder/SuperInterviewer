from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, TypeAlias, assert_never

from superinterviewer.context.memory_read_adapter import (
    ContextPlan,
    ContextScope,
    MemoryReadAdapter,
    MemorySliceContractError,
    InvalidContextPlanError,
)
from superinterviewer.storage.session_store import SessionNotFoundError, SessionStore
from superinterviewer.storage.workspace_store import WorkspaceStore


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
FixtureEventType: TypeAlias = Literal[
    "session_created",
    "coverage_plan_generated",
    "question_created",
    "answer_submitted",
    "feedback_generated",
]
FORBIDDEN_FIELDS = {"next_action", "transition", "state_change"}


def source_ref(source_id: str, source_type: str = "session") -> JsonObject:
    return {
        "source_type": source_type,
        "source_id": source_id,
        "path": f"sessions/session_001/{source_id}.json",
        "span": {"start": 1, "end": 1},
        "summary": f"source for {source_id}",
    }


def payload_for(event_type: FixtureEventType, sequence: int) -> JsonObject:
    match event_type:
        case "session_created":
            return {
                "session_id": "session_001",
                "resume_id": "resume_001",
                "job_id": "job_001",
                "persona_id": "backend_engineer",
            }
        case "coverage_plan_generated":
            return {"coverage": [], "draft_id": "draft_001", "review_id": "review_001"}
        case "question_created":
            question_id = f"question_{sequence:03d}"
            return {
                "question_id": question_id,
                "coverage_id": "coverage_001",
                "question": f"question text {sequence}",
                "rationale": "check backend experience",
                "draft_id": f"draft_question_{sequence:03d}",
                "review_id": f"review_question_{sequence:03d}",
            }
        case "answer_submitted":
            return {
                "answer_id": "answer_001",
                "question_id": "question_003",
                "answer_text": "q1 answer text",
                "submitted_at": "2026-07-04T15:20:04Z",
            }
        case "feedback_generated":
            return {
                "feedback_id": "feedback_001",
                "answer_id": "answer_001",
                "score": 4,
                "evidence": ["mentions idempotency"],
                "loss_points": [],
                "next_actions": ["add metric example"],
                "draft_id": "draft_feedback_001",
                "review_id": "review_feedback_001",
            }
        case unreachable:
            assert_never(unreachable)


def event(
    event_id: str,
    event_type: FixtureEventType,
    sequence: int,
    *,
    refs: list[JsonValue] | None = None,
    privacy_class: str = "private",
) -> JsonObject:
    payload = payload_for(event_type, sequence)
    source_refs: list[JsonValue] = refs if refs is not None else [source_ref(event_id, source_type_for(event_type))]
    return {
        "schema_version": "domain_event.v1",
        "event_id": event_id,
        "event_type": event_type,
        "aggregate_type": "session",
        "aggregate_id": "session_001",
        "session_id": "session_001",
        "sequence": sequence,
        "causation_id": f"cmd_{sequence:03d}",
        "correlation_id": "corr_001",
        "occurred_at": f"2026-07-04T15:20:{sequence:02d}Z",
        "actor": {"type": "runtime", "id": "runtime_core"},
        "payload": payload,
        "source_refs": source_refs,
        "privacy_class": privacy_class,
        "audit_summary": f"{event_type} persisted.",
    }


def source_type_for(event_type: FixtureEventType) -> str:
    match event_type:
        case "session_created" | "coverage_plan_generated":
            return "session"
        case "question_created":
            return "question"
        case "answer_submitted":
            return "answer"
        case "feedback_generated":
            return "feedback"
        case unreachable:
            assert_never(unreachable)


def append_fixture_events(store: SessionStore) -> None:
    for row in [
        event("evt_001", "session_created", 1),
        event("evt_002", "coverage_plan_generated", 2),
        event("evt_003", "question_created", 3),
        event("evt_004", "answer_submitted", 4),
        event(
            "evt_005",
            "question_created",
            5,
            refs=[
                source_ref("resume_001", "resume"),
                {**source_ref("resume_001", "resume"), "span": {"start": 4, "end": 6}, "summary": "source for resume_001 part 2"},
                source_ref("job_001", "job"),
                source_ref("tool_result_001", "tool_result"),
            ],
            privacy_class="sensitive",
        ),
    ]:
        store.append_event(row)


def events_path(workspace: Path) -> Path:
    return workspace / "sessions" / "session_001" / "events.jsonl"


def assert_no_forbidden_keys(test: unittest.TestCase, value: JsonValue | list[JsonObject]) -> None:
    match value:
        case dict() as data:
            test.assertTrue(FORBIDDEN_FIELDS.isdisjoint(data))
            for child in data.values():
                assert_no_forbidden_keys(test, child)
        case list() as items:
            for item in items:
                assert_no_forbidden_keys(test, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


class MemoryReadAdapterTests(unittest.TestCase):
    def test_read_state_matches_rebuild_state_without_writing_files(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            append_fixture_events(SessionStore(workspace))
            store = WorkspaceStore(workspace)
            expected = store.rebuild_state("session_001").to_dict()
            state_before = (workspace / "sessions" / "session_001" / "state.json").read_text(encoding="utf-8")
            events_before = events_path(workspace).read_text(encoding="utf-8")

            # When
            adapter = MemoryReadAdapter(workspace)
            first = adapter.read_state("session_001").to_dict()
            second = adapter.read_state("session_001").to_dict()

            # Then
            self.assertEqual(expected, first)
            self.assertEqual(first, second)
            self.assertEqual(events_before, events_path(workspace).read_text(encoding="utf-8"))
            self.assertEqual(state_before, (workspace / "sessions" / "session_001" / "state.json").read_text(encoding="utf-8"))
            assert_no_forbidden_keys(self, first)

    def test_read_events_filters_after_sequence_and_preserves_event_file(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            append_fixture_events(SessionStore(workspace))
            before = events_path(workspace).read_text(encoding="utf-8")

            # When
            events = MemoryReadAdapter(workspace).read_events("session_001", after_sequence=2)

            # Then
            self.assertEqual([3, 4, 5], [row["sequence"] for row in events])
            self.assertEqual(before, events_path(workspace).read_text(encoding="utf-8"))
            assert_no_forbidden_keys(self, events)

    def test_read_for_context_filters_scope_and_keeps_refs_privacy_and_replay(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            append_fixture_events(SessionStore(workspace))
            plan = ContextPlan(
                session_id="session_001",
                task_type="build_context",
                scope=ContextScope(current_question_id="question_005"),
                source_ref_policy="required",
            )

            # When
            memory_slice = MemoryReadAdapter(workspace).read_for_context(plan)
            output = memory_slice.to_dict()

            # Then
            self.assertEqual({"facts", "source_refs", "summaries", "replay_data", "privacy_class"}, set(output))
            self.assertEqual({"source_type", "source_id", "path", "span", "summary"}, set(memory_slice.source_refs[0].to_dict()))
            self.assertEqual(1, len(memory_slice.facts))
            self.assertEqual("sensitive", memory_slice.facts[0].privacy_class)
            self.assertTrue(memory_slice.facts[0].source_refs)
            self.assertEqual(4, len(memory_slice.source_refs))
            self.assertEqual({"resume", "job", "tool_result"}, {source_ref.source_type for source_ref in memory_slice.source_refs})
            self.assertEqual({"source for resume_001", "source for resume_001 part 2"}, {source_ref.summary for source_ref in memory_slice.source_refs if source_ref.source_id == "resume_001"})
            self.assertEqual(["evt_005"], [row["event_id"] for row in memory_slice.replay_data])
            self.assertNotIn("question text 3", json.dumps(output, ensure_ascii=False))
            self.assertNotIn("q1 answer text", json.dumps(output, ensure_ascii=False))
            assert_no_forbidden_keys(self, output)

    def test_read_for_context_rejects_invalid_plan(self) -> None:
        with TemporaryDirectory() as temp_dir:
            adapter = MemoryReadAdapter(Path(temp_dir))

            with self.assertRaises(InvalidContextPlanError):
                adapter.read_for_context(
                    ContextPlan(
                        session_id="",
                        task_type="build_context",
                        scope=ContextScope(current_question_id="question_001"),
                        source_ref_policy="required",
                    )
                )

            with self.assertRaises(InvalidContextPlanError):
                adapter.read_for_context(
                    ContextPlan(
                        session_id="session_001",
                        task_type="build_context",
                        scope=ContextScope(),
                        source_ref_policy="required",
                    )
                )

    def test_missing_session_raises_for_all_reads(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            adapter = MemoryReadAdapter(Path(temp_dir))
            plan = ContextPlan(
                session_id="missing_session",
                task_type="build_context",
                scope=ContextScope(include_full_session=True),
                source_ref_policy="required",
            )

            # When / Then
            with self.assertRaises(SessionNotFoundError):
                adapter.read_state("missing_session")
            with self.assertRaises(SessionNotFoundError):
                adapter.read_events("missing_session")
            with self.assertRaises(SessionNotFoundError):
                adapter.read_for_context(plan)

    def test_read_for_context_rejects_fact_without_source_refs(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            SessionStore(workspace).append_event(event("evt_001", "session_created", 1, refs=[]))
            plan = ContextPlan(
                session_id="session_001",
                task_type="build_context",
                scope=ContextScope(include_full_session=True),
                source_ref_policy="required",
            )

            # When / Then
            with self.assertRaises(MemorySliceContractError):
                MemoryReadAdapter(workspace).read_for_context(plan)


if __name__ == "__main__":
    unittest.main()
