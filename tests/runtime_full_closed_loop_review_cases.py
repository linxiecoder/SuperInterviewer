from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from superinterviewer.agents.fake_harness import FakeAgentHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.contracts.cli_view_model_validate import validate_cli_view_model
from superinterviewer.runtime.runtime import RuntimeDependencies, SuperInterviewerRuntime
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.storage.event_validation import InvalidDomainEventError, validate_event_shape
from tests.test_runtime_full_closed_loop import (
    BadAgent,
    CapturingReviewer,
    ContextBuilder,
    JsonlStore,
    MemoryAdapter,
    ReviewerScript,
    SkillLoader,
    State,
)


class RuntimeFullClosedLoopReviewTests(unittest.TestCase):
    def runtime(
        self,
        store: JsonlStore,
        memory: MemoryAdapter,
        agent: FakeAgentHarness | BadAgent | None = None,
        reviewer: ReviewerAgentFakeHarness | ReviewerScript | CapturingReviewer | None = None,
    ) -> SuperInterviewerRuntime:
        return SuperInterviewerRuntime(
            RuntimeDependencies(
                store=store,
                memory=memory,
                context_builder=ContextBuilder(),
                skill_loader=SkillLoader(),
                agent_harness=agent or FakeAgentHarness(),
                reviewer_harness=reviewer or ReviewerAgentFakeHarness(),
                validation_gate=RuntimeValidationGate(),
            )
        )

    def test_validation_gate_rejects_forbidden_agent_draft_before_reviewer(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            store = JsonlStore(Path(tmpdir))
            reviewer = ReviewerScript(["accepted"])
            runtime = self.runtime(store, MemoryAdapter(store), BadAgent(), reviewer)

            # When
            view = runtime.handle_raw_command(
                {"raw_text": "answer", "intent": "submit_answer", "payload": {"session_id": "session_001"}}
            )

            # Then
            self.assertEqual("Blocked", view["state_decision"])
            self.assertEqual(0, reviewer.calls)
            self.assertEqual(["answer_submitted"], [event["event_type"] for event in store.events])

    def test_retryable_and_blocking_reviews_do_not_commit(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            store = JsonlStore(Path(tmpdir))
            retry_reviewer = ReviewerScript(["retryable_error", "retryable_error"])
            blocking_reviewer = ReviewerScript(["blocking_error"])

            # When
            retry_view = self.runtime(store, MemoryAdapter(store), reviewer=retry_reviewer).handle_raw_command(
                {"raw_text": "answer", "intent": "submit_answer", "payload": {"session_id": "session_001"}}
            )
            blocking_view = self.runtime(store, MemoryAdapter(store), reviewer=blocking_reviewer).handle_raw_command(
                {"raw_text": "answer", "intent": "submit_answer", "payload": {"session_id": "session_001"}}
            )

            # Then
            self.assertEqual("Blocked", retry_view["state_decision"])
            self.assertEqual("Blocked", blocking_view["state_decision"])
            self.assertEqual(2, retry_reviewer.calls)
            self.assertEqual(1, blocking_reviewer.calls)
            self.assertEqual(["answer_submitted", "answer_submitted"], [event["event_type"] for event in store.events])

    def test_accepted_review_commits_and_returns_contract_valid_view_model(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            store = JsonlStore(root)
            runtime = self.runtime(store, MemoryAdapter(store))

            # When
            first_view = runtime.handle_raw_command(
                {
                    "raw_text": "start",
                    "intent": "create_session",
                    "payload": {
                        "session_id": "session_001",
                        "resume_id": "resume_001",
                        "job_id": "job_001",
                        "persona_id": "backend",
                    },
                }
            )
            second_view = runtime.handle_raw_command(
                {
                    "raw_text": "answer",
                    "intent": "submit_answer",
                    "payload": {"session_id": "session_001", "question_id": "question_001", "answer_text": "answer text"},
                }
            )

            # Then
            self.assertEqual("Allowed", first_view["state_decision"])
            self.assertEqual("Allowed", second_view["state_decision"])
            self.assertEqual([], validate_cli_view_model(second_view))
            self.assertEqual(
                ["session_created", "answer_submitted", "feedback_generated"],
                [event["event_type"] for event in store.events],
            )
            self.assertNotIn("question_generated", [event["event_type"] for event in store.events])
            for event in store.events:
                validate_event_shape(event)
            answer_payload = store.events[1]["payload"]
            feedback_payload = store.events[2]["payload"]
            if not isinstance(answer_payload, dict) or not isinstance(feedback_payload, dict):
                self.fail("payload must be an object")
            self.assertEqual(answer_payload["answer_id"], feedback_payload["answer_id"])
            self.assertIn("feedback_id", feedback_payload)
            self.assertEqual(3, len((root / "events.jsonl").read_text(encoding="utf-8").splitlines()))

    def test_real_reviewer_accepts_feedback_and_commits_feedback_generated_event(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            store = JsonlStore(Path(tmpdir))
            reviewer = CapturingReviewer()
            runtime = self.runtime(store, MemoryAdapter(store), reviewer=reviewer)

            # When
            view = runtime.handle_raw_command(
                {
                    "raw_text": "answer",
                    "intent": "submit_answer",
                    "payload": {"session_id": "session_001", "question_id": "question_001", "answer_text": "answer text"},
                }
            )

            # Then
            self.assertEqual("Allowed", view["state_decision"])
            self.assertEqual(["answer_submitted", "feedback_generated"], [event["event_type"] for event in store.events])
            self.assertEqual(1, len(reviewer.contexts))
            self.assertEqual("feedback", reviewer.contexts[0]["validated_draft"]["output_type"])
            self.assertEqual({"lifecycle_state": "in_progress", "blocking_issue": None}, reviewer.contexts[0]["current_session_state"])
            self.assertTrue(all(reviewer.contexts[0]["policy_checks"].values()))
            feedback_event = store.events[-1]
            validate_event_shape(feedback_event)
            self.assertEqual("feedback_generated", feedback_event["event_type"])

    def test_review_receives_skill_with_non_empty_skill_id(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            store = JsonlStore(Path(tmpdir))
            reviewer = CapturingReviewer()
            runtime = self.runtime(store, MemoryAdapter(store), reviewer=reviewer)

            # When
            runtime.handle_raw_command(
                {"raw_text": "answer", "intent": "submit_answer", "payload": {"session_id": "session_001", "answer_text": "answer text"}}
            )

            # Then
            self.assertEqual(1, len(reviewer.skills))
            self.assertEqual("backend_feedback_v1", reviewer.skills[0]["skill_id"])

    def test_feedback_event_without_feedback_id_fails_payload_validation(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            store = JsonlStore(Path(tmpdir))
            runtime = self.runtime(store, MemoryAdapter(store))
            runtime.handle_raw_command(
                {"raw_text": "answer", "intent": "submit_answer", "payload": {"session_id": "session_001", "answer_text": "answer text"}}
            )
            feedback_event = json.loads(json.dumps(store.events[-1]))
            payload = feedback_event["payload"]
            if not isinstance(payload, dict):
                self.fail("payload must be an object")
            del payload["feedback_id"]

            # When / Then
            with self.assertRaisesRegex(InvalidDomainEventError, "payload.feedback_id"):
                validate_event_shape(feedback_event)

    def test_second_state_guard_rejection_is_reported_without_append(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            store = JsonlStore(Path(tmpdir))
            states = [
                State(lifecycle_state="in_progress", blocking_issue=None),
                State(lifecycle_state="in_progress", blocking_issue="fact_conflict"),
            ]
            runtime = self.runtime(store, MemoryAdapter(store, states))

            # When
            view = runtime.handle_raw_command(
                {"raw_text": "answer", "intent": "submit_answer", "payload": {"session_id": "session_001"}}
            )

            # Then
            self.assertEqual("Blocked", view["state_decision"])
            self.assertEqual([], store.events)
