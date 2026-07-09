from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, TypeAlias, assert_never

from superinterviewer.runtime.commit import DomainEvent, _runtime_event_record
from superinterviewer.storage import InvalidDomainEventError, SessionStore, WorkspaceStore
from superinterviewer.storage.event_validation import EventValidationCategory, validate_event_shape


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
FixtureEventType: TypeAlias = Literal[
    "session_created",
    "answer_submitted",
    "feedback_generated",
    "coverage_plan_generated",
    "report_generated",
]


def source_ref() -> JsonObject:
    return {
        "source_type": "question",
        "source_id": "question_001",
        "path": "workspace_inputs/sessions/session_001/transcript.md",
        "span": {"start": 1, "end": 2},
        "summary": "Question source.",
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
        case "answer_submitted":
            return {
                "answer_id": "answer_001",
                "question_id": "question_001",
                "answer_text": "I improved the payment retry path.",
                "submitted_at": "2026-07-04T02:10:02Z",
            }
        case "feedback_generated":
            return {
                "feedback_id": "feedback_001",
                "answer_id": "answer_001",
                "score": 4,
                "evidence": ["clear tradeoff"],
                "loss_points": [],
                "next_actions": ["quantify impact"],
                "draft_id": "draft_feedback_001",
                "review_id": "review_feedback_001",
            }
        case "coverage_plan_generated":
            return {
                "coverage": [{"topic": "reliability"}],
                "draft_id": "draft_coverage_001",
                "review_id": "review_coverage_001",
            }
        case "report_generated":
            return {
                "report_id": "report_001",
                "path": "sessions/session_001/report.md",
                "draft_id": "draft_report_001",
                "review_id": "review_report_001",
                "sample_limitations": ["fake harness only"],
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
        "occurred_at": f"2026-07-04T02:10:{sequence:02d}Z",
        "actor": {"type": "runtime", "id": "runtime_core"},
        "payload": payload_for(event_type),
        "source_refs": [source_ref()],
        "privacy_class": "private",
        "audit_summary": f"{event_type} persisted.",
    }


def events_path(workspace: Path) -> Path:
    return workspace / "sessions" / "session_001" / "events.jsonl"


def read_jsonl(path: Path) -> list[JsonObject]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


class EventStoreAppendTests(unittest.TestCase):
    def test_append_preserves_existing_bytes_when_event_is_valid(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            store = SessionStore(workspace)
            first = event("evt_session_001", "session_created", 1)
            store.append_event(first)
            path = events_path(workspace)
            before = path.read_bytes()

            # When
            store.append_event(event("evt_answer_001", "answer_submitted", 2))

            # Then
            after = path.read_bytes()
            self.assertTrue(after.startswith(before))
            self.assertEqual(2, len(after.splitlines()))

    def test_three_valid_events_append_as_parseable_json_lines(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            store = SessionStore(Path(temp_dir))

            # When
            results = [
                store.append_event(event("evt_session_001", "session_created", 1)),
                store.append_event(event("evt_answer_001", "answer_submitted", 2)),
                store.append_event(event("evt_feedback_001", "feedback_generated", 3)),
            ]

            # Then
            path = events_path(Path(temp_dir))
            rows = read_jsonl(path)
            self.assertEqual([None, None, None], results)
            self.assertEqual(["evt_session_001", "evt_answer_001", "evt_feedback_001"], [row["event_id"] for row in rows])

    def test_unknown_top_level_event_field_is_rejected(self) -> None:
        # Given
        candidate = event("evt_session_001", "session_created", 1)
        candidate["foo"] = 1

        # When / Then
        with self.assertRaises(InvalidDomainEventError) as error:
            validate_event_shape(candidate)
        self.assertEqual(EventValidationCategory.FIELD_INTEGRITY, error.exception.category)
        self.assertEqual("foo", error.exception.field)

    def test_duplicate_event_id_is_rejected_without_file_change(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            store = SessionStore(workspace)
            store.append_event(event("evt_session_001", "session_created", 1))
            before = events_path(workspace).read_text(encoding="utf-8")

            # When / Then
            with self.assertRaises(InvalidDomainEventError) as error:
                store.append_event(event("evt_session_001", "answer_submitted", 2))
            self.assertIn("duplicate_event_id", str(error.exception))
            self.assertEqual(before, events_path(workspace).read_text(encoding="utf-8"))

    def test_sequence_gap_repeat_and_rewind_are_rejected_without_file_change(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            store = SessionStore(workspace)
            store.append_event(event("evt_session_001", "session_created", 1))
            store.append_event(event("evt_answer_001", "answer_submitted", 2))
            before = events_path(workspace).read_text(encoding="utf-8")

            # When / Then
            for sequence in (4, 2, 1):
                with self.assertRaises(InvalidDomainEventError) as error:
                    store.append_event(event(f"evt_feedback_{sequence}", "feedback_generated", sequence))
                self.assertIn("sequence_not_contiguous", str(error.exception))
                self.assertEqual(before, events_path(workspace).read_text(encoding="utf-8"))

    def test_event_type_must_be_allowed(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            store = SessionStore(Path(temp_dir))
            invalid = event("evt_invalid_001", "answer_submitted", 1)
            invalid["event_type"] = "question_deleted"

            # When / Then
            with self.assertRaises(InvalidDomainEventError) as error:
                store.append_event(invalid)
            self.assertIn("event_type_not_allowed", str(error.exception))
            self.assertFalse(events_path(Path(temp_dir)).exists())

    def test_payload_required_fields_and_types_are_validated(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            store = SessionStore(Path(temp_dir))
            invalid_events: list[tuple[FixtureEventType, JsonObject]] = [
                ("session_created", {"session_id": ""}),
                ("answer_submitted", {"answer_text": 42}),
                ("report_generated", {"sample_limitations": "not-a-list"}),
                ("coverage_plan_generated", {"coverage": "not-a-list"}),
            ]

            # When / Then
            for index, (event_type, payload_update) in enumerate(invalid_events, start=1):
                candidate = event(f"evt_invalid_{index}", event_type, 1)
                payload = candidate["payload"]
                if not isinstance(payload, dict):
                    raise AssertionError("payload fixture must be an object")
                payload.update(payload_update)
                with self.assertRaises(InvalidDomainEventError) as error:
                    store.append_event(candidate)
                self.assertIn("payload_mismatch", str(error.exception))
                self.assertFalse(events_path(Path(temp_dir)).exists())

    def test_report_generated_is_idempotent_by_event_stream(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            store = SessionStore(workspace)
            store.append_event(event("evt_report_001", "report_generated", 1))
            before = events_path(workspace).read_text(encoding="utf-8")

            # When / Then
            with self.assertRaises(InvalidDomainEventError) as error:
                store.append_event(event("evt_report_002", "report_generated", 2))
            self.assertIn("report_already_generated", str(error.exception))
            self.assertEqual(before, events_path(workspace).read_text(encoding="utf-8"))

    def test_required_fields_and_empty_event_id_are_rejected_without_file_change(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            store = SessionStore(workspace)
            store.append_event(event("evt_session_001", "session_created", 1))
            before = events_path(workspace).read_text(encoding="utf-8")
            missing_schema_version = event("evt_answer_001", "answer_submitted", 2)
            del missing_schema_version["schema_version"]
            empty_event_id = event("", "answer_submitted", 2)

            # When / Then
            for candidate in (missing_schema_version, empty_event_id):
                with self.assertRaises(InvalidDomainEventError) as error:
                    store.append_event(candidate)
                self.assertIn("field_integrity", str(error.exception))
                self.assertEqual(before, events_path(workspace).read_text(encoding="utf-8"))

    def test_append_event_returns_no_flow_decision(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            store = SessionStore(Path(temp_dir))

            # When
            result = store.append_event(event("evt_session_001", "session_created", 1))

            # Then
            self.assertIsNone(result)

    def test_importing_workspace_store_does_not_load_runtime_modules(self) -> None:
        # Given
        script = (
            "import sys\n"
            "import superinterviewer.storage.workspace_store\n"
            "loaded = [\n"
            "    name\n"
            "    for name in (\n"
            "        'superinterviewer.runtime.commit',\n"
            "        'superinterviewer.runtime.state_guard',\n"
            "    )\n"
            "    if name in sys.modules\n"
            "]\n"
            "if loaded:\n"
            "    raise SystemExit('runtime modules loaded: ' + ','.join(loaded))\n"
        )

        # When
        result = subprocess.run(
            [sys.executable, "-B", "-c", script],
            capture_output=True,
            check=False,
            text=True,
        )

        # Then
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_workspace_store_accepts_runtime_enriched_event_record(self) -> None:
        with TemporaryDirectory() as temp_dir:
            # Given
            workspace = Path(temp_dir)
            store = WorkspaceStore(workspace)
            runtime_event = DomainEvent(
                event_id="evt_answer_001",
                event_type="answer_submitted",
                session_id="session_001",
                sequence=1,
                payload=payload_for("answer_submitted"),
            )

            # When
            store.append_event(_runtime_event_record(runtime_event))

            # Then
            rows = read_jsonl(events_path(workspace))
            self.assertEqual("evt_answer_001", rows[0]["event_id"])


if __name__ == "__main__":
    unittest.main()
