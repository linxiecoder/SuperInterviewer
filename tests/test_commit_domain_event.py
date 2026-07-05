from __future__ import annotations

# noqa: SIZE_OK - commit boundary regression tests are intentionally kept together.
import json
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from superinterviewer.runtime import commit as commit_module
from superinterviewer.runtime.commit import (
    CommitRejectedError,
    CommitRequest,
    DomainEvent,
    _FORBIDDEN_PAYLOAD_FIELDS,
    commit_domain_event,
)


ROOT: Final = Path(__file__).resolve().parents[1]
APPEND_EVENT_SCAN_DIRS: Final = ("agents", "tools", "cli", "context", "runtime", "storage")


@dataclass(frozen=True, slots=True)
class Command:
    command_role: str


@dataclass(frozen=True, slots=True)
class State:
    lifecycle_state: str
    blocking_issue: str | None
    last_event_id: str | None = None
    last_sequence: int = 0


class RecordingStore:
    def __init__(self, rebuilt_state: State) -> None:
        self.appended_events: list[commit_module.JsonObject] = []
        self.calls: list[str] = []
        self.rebuilt_state = rebuilt_state

    def append_event(self, record: commit_module.JsonObject) -> None:
        self.calls.append("append")
        self.appended_events.append(record)

    def rebuild_state(self, session_id: str) -> State:
        self.calls.append(f"rebuild:{session_id}")
        return self.rebuilt_state


@dataclass(frozen=True, slots=True)
class AppendFailedError(Exception):
    event_id: str

    def __str__(self) -> str:
        return f"append failed for {self.event_id}"


class FailingAppendStore:
    def __init__(self) -> None:
        self.rebuild_called = False

    def append_event(self, record: commit_module.JsonObject) -> None:
        raise AppendFailedError(event_id=f"{record['event_id']}")

    def rebuild_state(self, session_id: str) -> State:
        self.rebuild_called = True
        return State(
            lifecycle_state="in_progress",
            blocking_issue=None,
            last_event_id="should_not_return",
            last_sequence=999,
        )


def answer_event(payload_extra: dict[str, commit_module.JsonValue] | None = None) -> DomainEvent:
    payload: dict[str, commit_module.JsonValue] = {
        "answer_id": "answer_001",
        "question_id": "question_001",
        "answer_text": "I improved a payment workflow.",
    }
    if payload_extra is not None:
        payload.update(payload_extra)
    return DomainEvent(
        event_id="evt_answer_001",
        event_type="answer_submitted",
        session_id="session_001",
        sequence=4,
        payload=payload,
    )


def session_created_event() -> DomainEvent:
    return DomainEvent(
        event_id="evt_session_001",
        event_type="session_created",
        session_id="session_001",
        sequence=1,
        payload={
            "session_id": "session_001",
            "resume_id": "resume_001",
            "job_id": "job_001",
            "persona_id": "backend",
        },
    )


def feedback_event(payload_extra: dict[str, commit_module.JsonValue] | None = None) -> DomainEvent:
    payload: dict[str, commit_module.JsonValue] = {
        "feedback_id": "feedback_001",
        "answer_id": "answer_001",
        "score": 4,
        "evidence": [{"source_id": "context_001"}],
        "loss_points": [],
        "next_actions": ["tighten the system-design tradeoff"],
        "draft_id": "draft_feedback_001",
        "review_id": "review_feedback_001",
    }
    if payload_extra is not None:
        payload.update(payload_extra)
    return DomainEvent(
        event_id="evt_feedback_001",
        event_type="feedback_generated",
        session_id="session_001",
        sequence=5,
        payload=payload,
    )


def accepted_review(review_id: str = "review_feedback_001") -> commit_module.JsonObject:
    return {
        "schema_version": "review_result.v1",
        "review_id": review_id,
        "decision": "accepted",
        "findings": [],
        "source_refs": [],
    }


def _append_event_boundary_offenders(root: Path, checked_dirs: tuple[str, ...] = APPEND_EVENT_SCAN_DIRS) -> list[str]:
    offenders: list[str] = []
    for dirname in checked_dirs:
        base = root / "superinterviewer" / dirname
        if not base.exists():
            continue
        for path in base.rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if _has_forbidden_append_event_reference(path.relative_to(root), text):
                offenders.append(path.relative_to(root).as_posix())
    return offenders


def _has_forbidden_append_event_reference(relative_path: Path, text: str) -> bool:
    if "append_event(" not in text and ".append_event" not in text:
        return False
    parts = relative_path.parts
    if len(parts) < 3 or parts[0] != "superinterviewer":
        return True
    if parts[1] == "runtime":
        return parts[2] != "commit.py"
    if parts[1] == "storage":
        return _storage_file_has_forbidden_append_event_reference(parts[2], text)
    return True


def _storage_file_has_forbidden_append_event_reference(filename: str, text: str) -> bool:
    if filename == "workspace_store.py":
        return any(
            _append_event_line_is_forbidden(line, {"def append_event(", "self._session_store.append_event"})
            for line in text.splitlines()
        )
    if filename == "session_store.py":
        return any(_append_event_line_is_forbidden(line, {"def append_event("}) for line in text.splitlines())
    return True


def _append_event_line_is_forbidden(line: str, allowed_fragments: set[str]) -> bool:
    if "append_event(" not in line and ".append_event" not in line:
        return False
    return not any(fragment in line for fragment in allowed_fragments)


class CommitDomainEventTests(unittest.TestCase):
    def test_commit_returns_rebuilt_state_when_guard_allows(self) -> None:
        # Given
        source_refs: list[commit_module.JsonValue] = [{"source_id": "context_001"}]
        event = feedback_event({"source_refs": source_refs})
        rebuilt_state = State(
            lifecycle_state="in_progress",
            blocking_issue=None,
            last_event_id=event.event_id,
            last_sequence=event.sequence,
        )
        store = RecordingStore(rebuilt_state)
        request = CommitRequest(
            event=event,
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="review_feedback_001",
            review=accepted_review(),
        )

        # When
        result = commit_domain_event(request)

        # Then
        self.assertIs(rebuilt_state, result)
        self.assertEqual(1, len(store.appended_events))
        record = store.appended_events[0]
        self.assertEqual("domain_event.v1", record["schema_version"])
        self.assertEqual(event.event_id, record["event_id"])
        self.assertEqual(event.event_type, record["event_type"])
        self.assertEqual(event.session_id, record["session_id"])
        self.assertEqual(event.sequence, record["sequence"])
        self.assertEqual(event.payload, record["payload"])
        self.assertEqual(source_refs, record["source_refs"])
        self.assertEqual(["append", "rebuild:session_001"], store.calls)

    def test_commit_rejects_without_side_effects_when_state_guard_blocks(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        request = CommitRequest(
            event=answer_event(),
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue="fact_conflict"),
            store=store,
            accepted_review_id="",
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertIn("Blocked", str(error.exception))
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_rejects_without_side_effects_when_state_guard_returns_read_only(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        request = CommitRequest(
            event=answer_event(),
            command=Command(command_role="read_only_menu"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="",
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertIn("ReadOnly", str(error.exception))
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_rejects_when_accepted_review_evidence_missing_for_agent_event(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        request = CommitRequest(
            event=feedback_event(),
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="",
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertIn("accepted_review_id", str(error.exception))
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_rejects_when_payload_contains_forbidden_field(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        request = CommitRequest(
            event=answer_event({"evidence": [{"next_state": "completed"}]}),
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="review_feedback_001",
            review=accepted_review(),
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertIn("payload.evidence[0].next_state", str(error.exception))
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_rejects_malformed_logical_event_without_append(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        event = DomainEvent(
            event_id="",
            event_type="feedback_generated",
            session_id="session_001",
            sequence=5,
            payload={},
        )
        request = CommitRequest(
            event=event,
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="review_feedback_001",
            review=accepted_review(),
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertEqual("event_id", error.exception.field)
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_does_not_rebuild_when_append_fails(self) -> None:
        # Given
        store = FailingAppendStore()
        request = CommitRequest(
            event=answer_event(),
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="",
        )

        # When / Then
        with self.assertRaises(AppendFailedError):
            commit_domain_event(request)
        self.assertFalse(store.rebuild_called)

    def test_commit_rejects_without_append_when_accepted_review_id_mismatches_review(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        request = CommitRequest(
            event=feedback_event(),
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="review_feedback_001",
            review=accepted_review("review_other_001"),
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertEqual("accepted_review_id", error.exception.field)
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_rejects_without_append_when_review_and_accepted_review_ids_are_blank(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        request = CommitRequest(
            event=feedback_event({"review_id": ""}),
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="",
            review=accepted_review(""),
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertEqual("accepted_review_id", error.exception.field)
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_rejects_without_append_when_agent_review_has_blank_accepted_review_id(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        request = CommitRequest(
            event=feedback_event(),
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="",
            review=accepted_review(),
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertEqual("accepted_review_id", error.exception.field)
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_rejects_without_append_when_review_decision_is_not_accepted(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        review = accepted_review()
        review["decision"] = "retryable_error"
        request = CommitRequest(
            event=feedback_event(),
            command=Command(command_role="submit_answer_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="review_feedback_001",
            review=review,
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertEqual("accepted_review_id", error.exception.field)
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_direct_commit_succeeds_without_review_and_appends_enriched_record(self) -> None:
        # Given
        event = session_created_event()
        rebuilt_state = State(
            lifecycle_state="in_progress",
            blocking_issue=None,
            last_event_id=event.event_id,
            last_sequence=event.sequence,
        )
        store = RecordingStore(rebuilt_state)
        request = CommitRequest(
            event=event,
            command=Command(command_role="create_session_candidate"),
            current_state=State(lifecycle_state="in_progress", blocking_issue=None),
            store=store,
            accepted_review_id="",
            review=None,
        )

        # When
        result = commit_domain_event(request)

        # Then
        self.assertIs(rebuilt_state, result)
        self.assertEqual(1, len(store.appended_events))
        record = store.appended_events[0]
        self.assertEqual(event.event_id, record["event_id"])
        self.assertIn("occurred_at", record)
        self.assertIn("actor", record)
        self.assertEqual(["append", "rebuild:session_001"], store.calls)

    def test_forbidden_payload_fields_match_runtime_validation_contract(self) -> None:
        # Given
        schema_path = ROOT / "superinterviewer" / "contracts" / "agent_draft.schema.json"

        # When
        with schema_path.open("r", encoding="utf-8") as handle:
            schema = json.load(handle)

        # Then
        self.assertEqual(tuple(schema["x-forbidden-fields"]), _FORBIDDEN_PAYLOAD_FIELDS)

    def test_commit_module_is_only_append_event_import_boundary(self) -> None:
        # Given
        checked_dirs = APPEND_EVENT_SCAN_DIRS

        # When
        offenders = _append_event_boundary_offenders(ROOT, checked_dirs)

        # Then
        self.assertEqual([], offenders)
        self.assertNotIn("StateCommitAdapter", commit_module.__all__)

    def test_append_event_boundary_scan_flags_non_commit_runtime_call(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runtime_dir = root / "superinterviewer" / "runtime"
            runtime_dir.mkdir(parents=True)
            planted = runtime_dir / "runtime.py"
            planted.write_text("def bypass(store):\n    store.append_event({})\n", encoding="utf-8")

            # When
            offenders = _append_event_boundary_offenders(root, ("runtime",))

        # Then
        self.assertEqual(["superinterviewer/runtime/runtime.py"], offenders)


if __name__ == "__main__":
    unittest.main()
