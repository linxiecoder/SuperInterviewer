from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, TypeAlias, assert_never

from superinterviewer.storage.event_validation import InvalidDomainEventError
from superinterviewer.storage.session_store import SessionNotFoundError
from superinterviewer.storage.session_store import SessionStore
from superinterviewer.storage.workspace_store import WorkspaceStore


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
FixtureEventType: TypeAlias = Literal[
    "session_created",
    "coverage_plan_generated",
    "question_created",
    "answer_submitted",
    "feedback_generated",
    "conflict_detected",
    "conflict_resolved",
    "next_actions_generated",
    "report_generated",
]


def source_ref() -> JsonObject:
    return {
        "source_type": "answer",
        "source_id": "answer_001",
        "path": "sessions/session_001/transcript.md",
        "span": {"start": 1, "end": 8},
        "summary": "Replay fixture source.",
    }


def payload_for(event_type: FixtureEventType) -> JsonObject:
    match event_type:
        case "session_created":
            return {
                "session_id": "session_001",
                "resume_id": "resume_001",
                "job_id": "job_001",
                "persona_id": "backend_engineer",
            }
        case "coverage_plan_generated":
            return {
                "coverage": [
                    {
                        "coverage_id": "coverage_001",
                        "name": "可靠性设计",
                        "weight": 0.4,
                        "status": "in_progress",
                        "evidence_refs": [source_ref()],
                    }
                ],
                "draft_id": "draft_coverage_001",
                "review_id": "review_coverage_001",
            }
        case "question_created":
            return {
                "question_id": "question_001",
                "coverage_id": "coverage_001",
                "question": "如何设计支付重试？",
                "rationale": "验证可靠性经验。",
                "draft_id": "draft_question_001",
                "review_id": "review_question_001",
            }
        case "answer_submitted":
            return {
                "answer_id": "answer_001",
                "question_id": "question_001",
                "answer_text": "I used idempotency keys and bounded retries.",
                "submitted_at": "2026-07-04T02:20:04Z",
            }
        case "feedback_generated":
            return {
                "feedback_id": "feedback_001",
                "answer_id": "answer_001",
                "score": 4,
                "evidence": ["mentions idempotency"],
                "loss_points": [],
                "next_actions": ["add metrics example"],
                "draft_id": "draft_feedback_001",
                "review_id": "review_feedback_001",
            }
        case "conflict_detected":
            return {
                "conflict_id": "conflict_001",
                "evidence": ["resume and answer disagree"],
                "options": ["clarify"],
                "impact_summary": "Fact conflict blocks progress.",
                "draft_id": "draft_conflict_001",
                "review_id": "review_conflict_001",
            }
        case "conflict_resolved":
            return {
                "conflict_id": "conflict_001",
                "resolution": "candidate clarified ownership",
                "impact_summary": "Conflict cleared.",
                "review_id": "review_conflict_resolved_001",
            }
        case "next_actions_generated":
            return {"next_actions": ["ask follow-up"], "state_decision": "allowed"}
        case "report_generated":
            return {
                "report_id": "report_001",
                "path": "sessions/session_001/report.md",
                "draft_id": "draft_report_001",
                "review_id": "review_report_001",
                "sample_limitations": ["fixture only"],
            }
        case unreachable:
            assert_never(unreachable)


def event(event_id: str, event_type: FixtureEventType, sequence: int) -> JsonObject:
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
        "occurred_at": f"2026-07-04T02:20:{sequence:02d}Z",
        "actor": {"type": "runtime", "id": "runtime_core"},
        "payload": payload_for(event_type),
        "source_refs": [source_ref()],
        "privacy_class": "private",
        "audit_summary": f"{event_type} persisted.",
    }


def events_path(workspace: Path) -> Path:
    return workspace / "sessions" / "session_001" / "events.jsonl"


def state_path(workspace: Path) -> Path:
    return workspace / "sessions" / "session_001" / "state.json"


def object_at(data: JsonObject, field: str) -> JsonObject:
    value = data.get(field)
    match value:
        case dict() as child:
            return child
        case unreachable:
            raise AssertionError(f"{field} must be an object: {unreachable!r}")
            assert_never(unreachable)


def write_events(workspace: Path, events: list[JsonObject]) -> None:
    path = events_path(workspace)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in events]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def append_events(store: SessionStore, event_types: list[FixtureEventType]) -> None:
    for sequence, event_type in enumerate(event_types, start=1):
        store.append_event(event(f"evt_{sequence:03d}", event_type, sequence))


class EventStoreReplayRebuildTests(unittest.TestCase):
    def test_rebuild_state_is_deterministic_and_preserves_events_file(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            session_store = SessionStore(workspace)
            append_events(
                session_store,
                [
                    "session_created",
                    "coverage_plan_generated",
                    "question_created",
                    "answer_submitted",
                    "feedback_generated",
                ],
            )
            store = WorkspaceStore(workspace)
            before = events_path(workspace).read_text(encoding="utf-8")

            # When
            snapshots = [store.rebuild_state("session_001").to_dict() for _ in range(3)]

            # Then
            self.assertEqual(snapshots[0], snapshots[1])
            self.assertEqual(snapshots[1], snapshots[2])
            self.assertEqual(before, events_path(workspace).read_text(encoding="utf-8"))
            self.assertEqual(snapshots[0], json.loads(state_path(workspace).read_text(encoding="utf-8")))
            answer_status = object_at(snapshots[0], "answer_status")
            self.assertEqual("answer_001", answer_status["last_answer_id"])
            self.assertIsNone(answer_status["pending_feedback_answer_id"])
            self.assertEqual(
                [
                    {
                        "answer_id": "answer_001",
                        "question_id": "question_001",
                        "answer_text": "I used idempotency keys and bounded retries.",
                        "submitted_at": "2026-07-04T02:20:04Z",
                    }
                ],
                answer_status["answer_records"],
            )
            self.assertEqual("question_001", snapshots[0]["current_question_id"])
            self.assertEqual(5, snapshots[0]["last_sequence"])
            self.assertEqual("evt_005", snapshots[0]["last_event_id"])

    def test_session_created_event_initializes_minimal_state(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            SessionStore(workspace).append_event(event("evt_session_001", "session_created", 1))

            # When
            snapshot = WorkspaceStore(workspace).rebuild_state("session_001").to_dict()

            # Then
            self.assertEqual("in_progress", snapshot["lifecycle_state"])
            self.assertIsNone(snapshot["blocking_issue"])
            self.assertEqual(1, snapshot["last_sequence"])
            self.assertEqual("evt_session_001", snapshot["last_event_id"])

    def test_conflict_events_toggle_blocking_issue(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            session_store = SessionStore(workspace)
            append_events(session_store, ["session_created", "conflict_detected"])
            store = WorkspaceStore(workspace)

            # When
            blocked = store.rebuild_state("session_001").to_dict()
            session_store.append_event(event("evt_003", "conflict_resolved", 3))
            cleared = store.rebuild_state("session_001").to_dict()

            # Then
            self.assertEqual("fact_conflict", blocked["blocking_issue"])
            self.assertIsNone(cleared["blocking_issue"])

    def test_report_generated_marks_completed_without_flow_fields(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            append_events(SessionStore(workspace), ["session_created", "next_actions_generated", "report_generated"])

            # When
            snapshot = WorkspaceStore(workspace).rebuild_state("session_001").to_dict()

            # Then
            self.assertEqual("completed", snapshot["lifecycle_state"])
            self.assertIsNone(snapshot["blocking_issue"])
            report = object_at(snapshot, "report")
            self.assertEqual("generated", report["status"])
            self.assertEqual("evt_003", report["generated_event_id"])
            self.assertEqual(["ask follow-up"], snapshot["next_actions"])
            self.assertEqual(3, snapshot["last_sequence"])
            self.assertNotIn("next_action", snapshot)
            self.assertNotIn("transition", snapshot)
            self.assertNotIn("state_change", snapshot)

    def test_rebuild_sorts_events_by_sequence_before_folding(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            write_events(
                workspace,
                [
                    event("evt_answer_001", "answer_submitted", 2),
                    event("evt_session_001", "session_created", 1),
                ],
            )

            # When
            snapshot = WorkspaceStore(workspace).rebuild_state("session_001").to_dict()

            # Then
            self.assertEqual("answer_001", object_at(snapshot, "answer_status")["last_answer_id"])
            self.assertEqual(2, snapshot["last_sequence"])
            self.assertEqual("evt_answer_001", snapshot["last_event_id"])

    def test_missing_event_stream_raises_session_not_found(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            store = WorkspaceStore(Path(temp_dir))

            # When / Then
            with self.assertRaises(SessionNotFoundError):
                store.rebuild_state("missing_session")

    def test_corrupt_event_line_reports_line_number(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            write_events(workspace, [event("evt_session_001", "session_created", 1)])
            with events_path(workspace).open("a", encoding="utf-8", newline="") as handle:
                handle.write("{not-json}\n")

            # When / Then
            with self.assertRaises(InvalidDomainEventError) as error:
                WorkspaceStore(workspace).rebuild_state("session_001")
            self.assertIn("event_stream_corrupt:events.jsonl:2", str(error.exception))

    def test_missing_required_event_field_reports_line_number(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            corrupted = event("evt_session_001", "session_created", 1)
            del corrupted["event_id"]
            write_events(workspace, [corrupted])

            # When / Then
            with self.assertRaises(InvalidDomainEventError) as error:
                WorkspaceStore(workspace).rebuild_state("session_001")
            self.assertIn("event_stream_corrupt:events.jsonl:1", str(error.exception))


if __name__ == "__main__":
    unittest.main()
