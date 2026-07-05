from __future__ import annotations

import json
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

import superinterviewer.runtime.runtime as runtime_module
from superinterviewer.agents.fake_harness import FakeAgentHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.context.memory_read_adapter import MemoryReadAdapter as RealMemoryReadAdapter
from superinterviewer.contracts.cli_view_model_validate import validate_cli_view_model
from superinterviewer.runtime.commit import CommitRequest, DomainEvent, JsonObject, JsonValue, commit_domain_event
from superinterviewer.runtime.runtime import ContextPlan, RuntimeDependencies, SuperInterviewerRuntime
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.storage.event_validation import (
    EventInput,
    EventValidationCategory,
    InvalidDomainEventError,
    validate_event_shape,
)
from superinterviewer.storage.session_store import SessionNotFoundError, SessionStore, read_events_for_session, state_path_for_session
from superinterviewer.storage.state_rebuilder import SessionStateSnapshot
from superinterviewer.storage.workspace_store import WorkspaceStore


SESSION_ID = "session_001"


@dataclass(frozen=True, slots=True)
class CommitCommand:
    command_role: str


class RealStoreMemoryAdapter:
    def __init__(self, workspace_root: Path) -> None:
        self._reader = RealMemoryReadAdapter(workspace_root)

    def read_state(self, session_id: str) -> SessionStateSnapshot:
        try:
            return self._reader.read_state(session_id)
        except SessionNotFoundError:
            return SessionStateSnapshot(
                {
                    "schema_version": "session_state.v1",
                    "session_id": session_id,
                    "lifecycle_state": "in_progress",
                    "blocking_issue": None,
                    "last_event_id": "",
                    "last_sequence": 0,
                }
            )

    def read_for_context(self, plan: ContextPlan) -> JsonObject:
        return {"memory_slice_id": "memory_001", "session_id": plan.session_id}


class ContextPackBuilder:
    def build(self, plan: ContextPlan, memory: JsonObject) -> JsonObject:
        return {"context_pack_id": "context_001"}


class SkillLoader:
    def load(self, skill_id: str) -> JsonObject:
        return {"skill_id": skill_id, "version": "skill_contract.v1"}


def create_session_command() -> JsonObject:
    return {
        "raw_text": "start",
        "intent": "create_session",
        "payload": {
            "session_id": SESSION_ID,
            "resume_id": "resume_001",
            "job_id": "job_001",
            "persona_id": "backend",
        },
    }


def submit_answer_command() -> JsonObject:
    return {
        "raw_text": "answer",
        "intent": "submit_answer",
        "payload": {
            "session_id": SESSION_ID,
            "question_id": "question_001",
            "answer_text": "I improved the retry path and measured the impact.",
        },
    }


def runtime_for(workspace_root: Path) -> SuperInterviewerRuntime:
    return SuperInterviewerRuntime(
        RuntimeDependencies(
            store=WorkspaceStore(workspace_root),
            memory=RealStoreMemoryAdapter(workspace_root),
            context_builder=ContextPackBuilder(),
            skill_loader=SkillLoader(),
            agent_harness=FakeAgentHarness(),
            reviewer_harness=ReviewerAgentFakeHarness(),
            validation_gate=RuntimeValidationGate(),
        )
    )


def read_state(workspace_root: Path) -> JsonObject:
    loaded = json.loads(state_path_for_session(workspace_root, SESSION_ID).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise AssertionError("state.json must contain an object")
    return dict(loaded)


def payload_of(event: JsonObject) -> JsonObject:
    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise AssertionError("event payload must be an object")
    return payload


def accepted_review() -> JsonObject:
    return {
        "schema_version": "review_result.v1",
        "review_id": "review_probe_001",
        "draft_id": "draft_probe_001",
        "task_id": "task_probe_001",
        "session_id": SESSION_ID,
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
        "accepted_draft_hash": "sha256:probe",
        "audit_summary": "probe accepted review",
        "created_at": "2026-07-06T00:00:00+08:00",
    }


class RuntimeRealEventStoreTests(unittest.TestCase):
    def test_closed_loop_persists_valid_events_and_contract_view(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)

            # When
            create_view = runtime.handle_raw_command(create_session_command())
            first_events = read_events_for_session(workspace, SESSION_ID)

            # Then
            self.assertEqual("Allowed", create_view["state_decision"])
            self.assertEqual(["session_created"], [event["event_type"] for event in first_events])
            validate_event_shape(first_events[0])
            self.assertEqual("backend", payload_of(first_events[0])["persona_id"])
            first_state = read_state(workspace)
            self.assertEqual("in_progress", first_state["lifecycle_state"])
            self.assertEqual("backend", first_state["persona_id"])

            # When
            submit_view = runtime.handle_raw_command(submit_answer_command())
            events = read_events_for_session(workspace, SESSION_ID)

            # Then
            self.assertEqual("Allowed", submit_view["state_decision"])
            self.assertEqual([], validate_cli_view_model(submit_view))
            self.assertEqual(
                ["session_created", "answer_submitted", "feedback_generated"],
                [event["event_type"] for event in events],
            )
            self.assertEqual([1, 2, 3], [event["sequence"] for event in events])
            for event in events:
                validate_event_shape(event)

            answer_payload = payload_of(events[1])
            feedback_payload = payload_of(events[2])
            self.assertEqual(answer_payload["answer_id"], feedback_payload["answer_id"])
            source_refs = events[2]["source_refs"]
            self.assertIsInstance(source_refs, list)
            self.assertGreater(len(source_refs), 0)

            state = read_state(workspace)
            self.assertEqual("in_progress", state["lifecycle_state"])
            self.assertEqual(3, state["last_sequence"])
            self.assertEqual(events[2]["event_id"], state["last_event_id"])
            answer_status = state["answer_status"]
            if not isinstance(answer_status, dict):
                self.fail("answer_status must be an object")
            self.assertIsNone(answer_status["pending_feedback_answer_id"])

    def test_question_generated_probe_is_rejected_by_real_event_store(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)
            runtime.handle_raw_command(create_session_command())
            store = WorkspaceStore(workspace)
            state = store.rebuild_state(SESSION_ID)

            def question_generated(output_type: str) -> str:
                return "question_generated"

            # When / Then
            with patch.object(runtime_module, "_event_type", question_generated):
                event = DomainEvent(
                    "evt_question_probe",
                    runtime_module._event_type("question"),
                    SESSION_ID,
                    state.last_sequence + 1,
                    {"question_id": "question_001", "question_text": "probe", "source_refs": []},
                )
                with self.assertRaises(InvalidDomainEventError) as error:
                    commit_domain_event(
                        CommitRequest(event, CommitCommand("submit_answer_candidate"), state, store, "review_probe_001", accepted_review())
                    )
            self.assertEqual(EventValidationCategory.EVENT_TYPE_NOT_ALLOWED, error.exception.category)
            self.assertEqual("event_type", error.exception.field)

    def test_feedback_without_feedback_id_is_rejected_by_real_event_store(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)
            runtime.handle_raw_command(create_session_command())
            original = runtime_module._feedback_payload

            def feedback_without_id(content: JsonObject, draft_id: str, review_id: str, answer_id: str) -> JsonObject:
                payload = original(content, draft_id, review_id, answer_id)
                del payload["feedback_id"]
                return payload

            # When / Then
            with patch.object(runtime_module, "_feedback_payload", feedback_without_id):
                with self.assertRaises(InvalidDomainEventError) as error:
                    runtime.handle_raw_command(submit_answer_command())
            self.assertEqual(EventValidationCategory.PAYLOAD_MISMATCH, error.exception.category)
            self.assertEqual("payload.feedback_id", error.exception.field)

    def test_unknown_top_level_field_is_rejected_by_real_event_store(self) -> None:
        # Given
        original = SessionStore.append_event

        def append_with_unknown_field(self: SessionStore, event: EventInput) -> None:
            record: JsonObject = dict(event)
            record["unexpected_top_level"] = "probe"
            original(self, record)

        with tempfile.TemporaryDirectory() as tmpdir:
            runtime = runtime_for(Path(tmpdir))

            # When / Then
            with patch.object(SessionStore, "append_event", append_with_unknown_field):
                with self.assertRaises(InvalidDomainEventError) as error:
                    runtime.handle_raw_command(create_session_command())
            self.assertEqual(EventValidationCategory.FIELD_INTEGRITY, error.exception.category)
            self.assertEqual("unexpected_top_level", error.exception.field)

    def test_create_session_persona_alias_without_persona_id_is_rejected(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            runtime = runtime_for(Path(tmpdir))

            # When / Then
            with self.assertRaises(InvalidDomainEventError) as error:
                runtime.handle_raw_command(
                    {
                        "raw_text": "start",
                        "intent": "create_session",
                        "payload": {
                            "session_id": SESSION_ID,
                            "resume_id": "resume_001",
                            "job_id": "job_001",
                            "persona": "backend",
                        },
                    }
                )
            self.assertEqual(EventValidationCategory.PAYLOAD_MISMATCH, error.exception.category)
            self.assertEqual("payload.persona_id", error.exception.field)


if __name__ == "__main__":
    unittest.main()
