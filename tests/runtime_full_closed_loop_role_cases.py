from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from superinterviewer.agents.fake_harness import FakeAgentHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.runtime.runtime import RuntimeDependencies, SuperInterviewerRuntime
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.storage.event_validation import validate_event_shape
from tests.test_runtime_full_closed_loop import ContextBuilder, JsonlStore, MemoryAdapter, SkillLoader, State


class RuntimeFullClosedLoopRoleTests(unittest.TestCase):
    def runtime(self, store: JsonlStore, memory: MemoryAdapter) -> SuperInterviewerRuntime:
        return SuperInterviewerRuntime(
            RuntimeDependencies(
                store=store,
                memory=memory,
                context_builder=ContextBuilder(),
                skill_loader=SkillLoader(),
                agent_harness=FakeAgentHarness(),
                reviewer_harness=ReviewerAgentFakeHarness(),
                validation_gate=RuntimeValidationGate(),
            )
        )

    def test_command_roles_commit_expected_event_type_and_payload_fields(self) -> None:
        # Given
        cases = [
            (
                {
                    "raw_text": "start",
                    "intent": "create_session",
                    "payload": {"session_id": "session_001", "resume_id": "resume_001", "job_id": "job_001", "persona_id": "backend"},
                },
                ["session_created"],
                {"session_created": {"session_id", "resume_id", "job_id", "persona_id"}},
                State(lifecycle_state="in_progress", blocking_issue=None),
            ),
            (
                {
                    "raw_text": "answer",
                    "intent": "submit_answer",
                    "payload": {"session_id": "session_001", "question_id": "question_001", "answer_text": "answer text"},
                },
                ["answer_submitted", "feedback_generated"],
                {
                    "answer_submitted": {"answer_id", "question_id", "answer_text"},
                    "feedback_generated": {"feedback_id", "answer_id", "score", "evidence", "loss_points", "next_actions", "draft_id", "review_id"},
                },
                State(lifecycle_state="in_progress", blocking_issue=None),
            ),
            (
                {"raw_text": "done", "intent": "done", "payload": {"session_id": "session_001", "reason": "user_done"}},
                ["session_ended"],
                {"session_ended": {"reason", "requested_by"}},
                State(lifecycle_state="in_progress", blocking_issue=None),
            ),
            (
                {"raw_text": "resolve", "intent": "resolve_conflict", "payload": {"session_id": "session_001"}},
                ["conflict_resolved"],
                {"conflict_resolved": {"conflict_id", "resolution", "impact_summary", "review_id"}},
                State(lifecycle_state="in_progress", blocking_issue="fact_conflict"),
            ),
            (
                {"raw_text": "report", "intent": "generate_report", "payload": {"session_id": "session_001"}},
                ["report_generated"],
                {"report_generated": {"report_id", "path", "draft_id", "review_id", "sample_limitations"}},
                State(lifecycle_state="pending_report", blocking_issue=None),
            ),
        ]

        for raw, event_types, required_fields, initial_state in cases:
            with self.subTest(event_types=event_types):
                with tempfile.TemporaryDirectory() as tmpdir:
                    store = JsonlStore(Path(tmpdir))
                    store.state = initial_state
                    runtime = self.runtime(store, MemoryAdapter(store))

                    # When
                    view = runtime.handle_raw_command(raw)

                    # Then
                    self.assertEqual("Allowed", view["state_decision"])
                    self.assertEqual(event_types, [event["event_type"] for event in store.events])
                    for event in store.events:
                        validate_event_shape(event)
                        payload = event["payload"]
                        if not isinstance(payload, dict):
                            self.fail("payload must be an object")
                        self.assertTrue(required_fields[str(event["event_type"])] <= set(payload))
