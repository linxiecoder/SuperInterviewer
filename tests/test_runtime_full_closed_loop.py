from __future__ import annotations

import json
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from superinterviewer.agents.fake_harness import FakeAgentHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.contracts.cli_view_model_validate import validate_cli_view_model
from superinterviewer.runtime.commit import DomainEvent, JsonObject, JsonValue
from superinterviewer.runtime.runtime import AgentTask, ContextPlan, RuntimeDependencies, SuperInterviewerRuntime, _event_type
from superinterviewer.runtime.state_guard import StateDecision
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.storage.event_validation import InvalidDomainEventError, validate_event_shape


@dataclass(frozen=True, slots=True)
class State:
    lifecycle_state: str; blocking_issue: str | None
    last_event_id: str | None = None; last_sequence: int = 0


class JsonlStore:
    def __init__(self, root: Path) -> None:
        self.root = root; self.events: list[JsonObject] = []
        self.state = State(lifecycle_state="in_progress", blocking_issue=None)

    @property
    def events_path(self) -> Path:
        return self.root / "events.jsonl"

    def append_event(self, record: JsonObject) -> None:
        self.events.append(record)
        with self.events_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False))
            handle.write("\n")

    def rebuild_state(self, session_id: str) -> State:
        event = self.events[-1]
        event_type = event["event_type"]
        lifecycle = "completed" if event_type == "report_generated" else "in_progress"
        if event_type in {"feedback_generated", "session_ended"}:
            lifecycle = "pending_report"
        self.state = State(
            lifecycle_state=lifecycle,
            blocking_issue=None,
            last_event_id=str(event["event_id"]),
            last_sequence=int(event["sequence"]),
        )
        return self.state


class MemoryAdapter:
    def __init__(self, store: JsonlStore, states: list[State] | None = None) -> None:
        self.store = store; self.states = list(states or [])

    def read_state(self, session_id: str) -> State:
        if self.states:
            return self.states.pop(0)
        return self.store.state

    def read_for_context(self, plan: ContextPlan) -> dict[str, JsonValue]:
        return {"memory_slice_id": "memory_001"}


class ContextBuilder:
    def __init__(self) -> None:
        self.calls = 0

    def build(
        self,
        plan: ContextPlan,
        memory: dict[str, JsonValue],
    ) -> dict[str, JsonValue]:
        self.calls += 1
        return {"context_pack_id": "context_001", "memory": memory}


class SkillLoader:
    def load(self, skill_id: str) -> dict[str, JsonValue]:
        return {"skill_id": skill_id, "version": "skill_contract.v1"}


class ReviewerScript:
    def __init__(self, decisions: list[str]) -> None:
        self.decisions = decisions
        self.calls = 0

    def review(
        self,
        draft: dict[str, JsonValue],
        context: dict[str, JsonValue],
        skill: dict[str, JsonValue],
    ) -> dict[str, JsonValue]:
        self.calls += 1
        decision = self.decisions.pop(0)
        return review_result(decision, self.calls)


class CapturingReviewer:
    def __init__(self) -> None:
        self.skills: list[dict[str, JsonValue]] = []
        self.contexts: list[dict[str, JsonValue]] = []
        self._reviewer = ReviewerAgentFakeHarness()

    def review(
        self,
        draft: dict[str, JsonValue],
        context: dict[str, JsonValue],
        skill: dict[str, JsonValue],
    ) -> dict[str, JsonValue]:
        self.skills.append(skill)
        self.contexts.append(context)
        return self._reviewer.review(draft, context, skill)


class BadAgent:
    def __init__(self) -> None:
        self.calls = 0

    def run(
        self,
        task: AgentTask,
        context: dict[str, JsonValue],
        skill: dict[str, JsonValue],
    ) -> dict[str, JsonValue]:
        self.calls += 1
        draft = FakeAgentHarness().run(task, context, skill)
        content = draft["content"]
        if isinstance(content, dict):
            content["next_state"] = "completed"
        return draft


def review_result(decision: str, index: int) -> dict[str, JsonValue]:
    return {
        "schema_version": "review_result.v1",
        "review_id": f"review_{index:03}",
        "draft_id": f"draft_{index:03}",
        "task_id": f"task_{index:03}",
        "session_id": "session_001",
        "reviewer_agent_id": "ReviewerAgent",
        "decision": decision,
        "issues": [] if decision == "accepted" else ["runtime_issue"],
        "required_changes": [] if decision == "accepted" else ["retry_or_block"],
        "policy_checks": {
            "schema_valid": True,
            "source_refs_valid": decision != "retryable_error",
            "privacy_valid": True,
            "state_valid": True,
            "domain_scope_valid": decision != "blocking_error",
            "no_hidden_chain_of_thought": True,
        },
        "accepted_draft_hash": "sha256:test" if decision == "accepted" else None,
        "audit_summary": "review_summary",
        "created_at": "2026-07-04T01:00:00+08:00",
    }


class RuntimeFullClosedLoopTests(unittest.TestCase):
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

    def test_output_type_mapping_uses_event_schema_names(self) -> None:
        # Given
        expected = {
            "question": "question_created",
            "feedback": "feedback_generated",
            "conflict": "conflict_resolved",
            "next_actions": "next_actions_generated",
            "report": "report_generated",
            "coverage_plan": "coverage_plan_generated",
            "story_card": "story_card_upserted",
        }

        # When / Then
        self.assertEqual(expected, {output_type: _event_type(output_type) for output_type in expected})
        self.assertNotIn("question_generated", expected.values())
        self.assertNotIn("story_card_generated", expected.values())

    def test_public_methods_delegate_to_upstream_components_when_called_independently(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            store = JsonlStore(Path(tmpdir))
            runtime = self.runtime(store, MemoryAdapter(store))
            raw = {"raw_text": "hello", "intent": "submit_answer", "payload": {"session_id": "session_001"}}

            # When
            command = runtime.route_command(raw)
            decision = runtime.evaluate_state(command)
            context = runtime.build_context(command)
            task = AgentTask(
                task_id="task_001",
                session_id="session_001",
                agent_id="EvaluatorAgent",
                skill_id="backend_feedback_v1",
                output_type="feedback",
                context_pack_id=str(context["context_pack_id"]),
                retry_count=0,
            )
            draft = runtime.run_agent_task(task)
            review = runtime.review_draft(draft)
            payload: JsonObject = {
                "feedback_id": "feedback_001",
                "answer_id": "answer_001",
                "score": 80,
                "evidence": [],
                "loss_points": [],
                "next_actions": [],
                "draft_id": "draft_001",
                "review_id": str(review["review_id"]),
                "source_refs": [],
            }
            event = DomainEvent("evt_001", "feedback_generated", "session_001", 1, payload)
            state = runtime.commit_domain_event(event)

            # Then
            self.assertEqual("submit_answer_candidate", command["command_role"])
            self.assertEqual(StateDecision.ALLOWED, decision)
            self.assertEqual("feedback", draft["output_type"])
            self.assertEqual("accepted", review["decision"])
            self.assertEqual("evt_001", state.last_event_id)
            validate_event_shape(store.events[0])
            self.assertEqual(state, runtime.rebuild_state("session_001"))

    def test_blocked_and_read_only_commands_short_circuit_before_context_agent_or_commit(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            store = JsonlStore(root)
            blocked = State(lifecycle_state="in_progress", blocking_issue="fact_conflict")
            context_builder = ContextBuilder()
            runtime = SuperInterviewerRuntime(
                RuntimeDependencies(
                    store=store,
                    memory=MemoryAdapter(store, [blocked]),
                    context_builder=context_builder,
                    skill_loader=SkillLoader(),
                    agent_harness=FakeAgentHarness(),
                    reviewer_harness=ReviewerAgentFakeHarness(),
                    validation_gate=RuntimeValidationGate(),
                )
            )

            # When
            blocked_view = runtime.handle_raw_command(
                {"raw_text": "answer", "intent": "submit_answer", "payload": {"session_id": "session_001"}}
            )
            read_only_view = runtime.handle_raw_command({"raw_text": "/menu", "intent": "menu"})

            # Then
            self.assertEqual("Blocked", blocked_view["state_decision"])
            self.assertEqual("ReadOnly", read_only_view["state_decision"])
            self.assertEqual(0, context_builder.calls)
            self.assertEqual([], store.events)
            self.assertFalse((root / "events.jsonl").exists())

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
                    "payload": {
                        "session_id": "session_001",
                        "question_id": "question_001",
                        "answer_text": "answer text",
                    },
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
                    "payload": {
                        "session_id": "session_001",
                        "question_id": "question_001",
                        "answer_text": "answer text",
                    },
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

    def test_command_roles_commit_expected_event_type_and_payload_fields(self) -> None:
        # Given
        cases = [
            (
                {"raw_text": "start", "intent": "create_session", "payload": {"session_id": "session_001", "resume_id": "resume_001", "job_id": "job_001", "persona_id": "backend"}},
                ["session_created"],
                {"session_created": {"session_id", "resume_id", "job_id", "persona_id"}},
                State(lifecycle_state="in_progress", blocking_issue=None),
            ),
            (
                {"raw_text": "answer", "intent": "submit_answer", "payload": {"session_id": "session_001", "question_id": "question_001", "answer_text": "answer text"}},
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


if __name__ == "__main__":
    unittest.main()
