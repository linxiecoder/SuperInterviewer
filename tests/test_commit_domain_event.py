from __future__ import annotations

import json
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


class CommitDomainEventTests(unittest.TestCase):
    def test_commit_returns_rebuilt_state_when_guard_allows(self) -> None:
        # Given
        source_refs: list[commit_module.JsonValue] = [{"source_id": "context_001"}]
        event = answer_event({"source_refs": source_refs})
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
            accepted_review_id="review_answer_001",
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
            accepted_review_id="review_answer_001",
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
            accepted_review_id="review_answer_001",
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertIn("ReadOnly", str(error.exception))
        self.assertEqual([], store.appended_events)
        self.assertEqual([], store.calls)

    def test_commit_rejects_when_accepted_review_evidence_missing(self) -> None:
        # Given
        store = RecordingStore(State(lifecycle_state="in_progress", blocking_issue=None))
        request = CommitRequest(
            event=answer_event(),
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
            accepted_review_id="review_answer_001",
        )

        # When / Then
        with self.assertRaises(CommitRejectedError) as error:
            commit_domain_event(request)
        self.assertIn("payload.evidence[0].next_state", str(error.exception))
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
            accepted_review_id="review_answer_001",
        )

        # When / Then
        with self.assertRaises(AppendFailedError):
            commit_domain_event(request)
        self.assertFalse(store.rebuild_called)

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
        checked_dirs = ("agents", "tools", "cli", "context")
        offenders: list[str] = []

        # When
        for dirname in checked_dirs:
            base = ROOT / "superinterviewer" / dirname
            if not base.exists():
                continue
            for path in base.rglob("*.py"):
                text = path.read_text(encoding="utf-8")
                if "append_event(" in text or ".append_event" in text:
                    offenders.append(str(path.relative_to(ROOT)))

        # Then
        self.assertEqual([], offenders)
        self.assertNotIn("StateCommitAdapter", commit_module.__all__)


if __name__ == "__main__":
    unittest.main()
