from __future__ import annotations

import unittest
import json
from pathlib import Path
from typing import Final

from superinterviewer.runtime.commit import CommitRejectedError, CommitRequest, _FORBIDDEN_PAYLOAD_FIELDS, commit_domain_event
from tests.test_commit_domain_event import Command, RecordingStore, State, accepted_review, feedback_event


ROOT: Final = Path(__file__).resolve().parents[1]


class CommitDomainEventReviewEvidenceTests(unittest.TestCase):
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

    def test_forbidden_payload_fields_match_runtime_validation_contract(self) -> None:
        # Given
        schema_path = ROOT / "superinterviewer" / "contracts" / "agent_draft.schema.json"

        # When
        with schema_path.open("r", encoding="utf-8") as handle:
            schema = json.load(handle)

        # Then
        self.assertEqual(tuple(schema["x-forbidden-fields"]), _FORBIDDEN_PAYLOAD_FIELDS)
