from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tests.support.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.cli.renderer import render_menu
from superinterviewer.context.memory_read_adapter import MemoryReadAdapter
from superinterviewer.contracts.cli_view_model_validate import validate_cli_view_model
from superinterviewer.runtime.commit import JsonObject, JsonValue
from superinterviewer.runtime.dependencies import AgentHarness, AgentTask, ContextPlan, RuntimeDependencies
from superinterviewer.runtime.runtime import SuperInterviewerRuntime
from superinterviewer.runtime.types import SessionState
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.storage.session_store import read_events_for_session
from superinterviewer.storage.workspace_store import WorkspaceStore
from tests.test_runtime_real_eventstore import (
    SESSION_ID,
    ContextPackBuilder,
    RealStoreMemoryAdapter,
    SkillLoader,
    create_session_command,
    payload_of,
    read_state,
    runtime_for,
    submit_answer_command,
)


class ExplicitConflictHarness:
    def run(self, task: AgentTask, context: JsonObject, skill: JsonObject) -> JsonObject:
        refs = _conflict_refs(task.session_id)
        content = _content_for(task.output_type, refs)
        return {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{task.task_id}_{task.retry_count}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": task.agent_id,
            "skill_id": task.skill_id,
            "output_type": task.output_type,
            "content": content,
            "source_refs": refs,
            "confidence": "medium",
            "warnings": [],
            "audit_summary": "explicit_conflict_harness_summary",
            "created_at": "2026-07-06T19:00:00+08:00",
        }


class RealNoActiveMemory:
    def __init__(self, workspace_root: Path) -> None:
        self._reader = MemoryReadAdapter(workspace_root)

    def read_state(self, session_id: str) -> SessionState:
        return self._reader.read_state(session_id)

    def read_for_context(self, plan: ContextPlan) -> JsonObject:
        return {"memory_slice_id": "memory_001", "session_id": plan.session_id}


def _content_for(output_type: str, refs: list[JsonValue]) -> JsonObject:
    if output_type == "feedback":
        return {
            "feedback_summary": "fake_feedback",
            "score": 82,
            "evidence": ["fake_evidence"],
            "loss_points": [],
            "next_actions": ["follow_up"],
            "evidence_based_comments": [{"comment": "fake_feedback_comment", "source_refs": refs}],
            "source_refs": refs,
        }
    if output_type == "conflict":
        return _explicit_conflict_content(refs)
    return {"draft": "fake_generic", "source_refs": refs}


def _explicit_conflict_content(refs: list[JsonValue]) -> JsonObject:
    return {
        "conflict_id": "conflict_explicit_001",
        "resolution": "resolved",
        "impact_summary": "explicit conflict requires user clarification",
        "conflicts": [
            {
                "conflict_id": "conflict_explicit_001",
                "evidence": refs,
                "options": [{"option_id": "clarify", "impact_summary": "ask the user to clarify the conflict"}],
                "impact_summary": "explicit conflict requires user clarification",
            }
        ],
        "conflict_items": [
            {
                "conflict_id": "conflict_explicit_001",
                "description": "explicit conflict signal",
                "evidence_refs": refs,
            }
        ],
        "resolution_options": [{"option_id": "clarify", "impact_summary": "ask the user to clarify the conflict"}],
        "source_refs": refs,
    }


class NoConflictHarness(ExplicitConflictHarness):
    def run(self, task: AgentTask, context: JsonObject, skill: JsonObject) -> JsonObject:
        draft = super().run(task, context, skill)
        if task.output_type != "conflict":
            return draft
        refs = _conflict_refs(task.session_id)
        draft["content"] = {
            "conflict_id": "conflict_explicit_001",
            "resolution": "resolved",
            "impact_summary": "default conflict output has no explicit detect signal",
            "conflict_items": [
                {
                    "conflict_id": "conflict_explicit_001",
                    "description": "default conflict item without explicit signal",
                    "evidence_refs": refs,
                }
            ],
            "resolution_options": [{"option_id": "clarify", "impact_summary": "ask the user to clarify the conflict"}],
            "source_refs": refs,
        }
        draft["source_refs"] = refs
        return draft


def _conflict_refs(session_id: str) -> list[JsonValue]:
    return [
        {
            "source_type": "answer",
            "source_id": "answer_conflict_source",
            "path": f"sessions/{session_id}/answers/answer_conflict_source",
            "span": {"start": 0, "end": 1},
            "summary": "explicit conflict source",
        }
    ]


def _runtime_with_harness(workspace_root: Path, harness: AgentHarness) -> SuperInterviewerRuntime:
    return SuperInterviewerRuntime(
        RuntimeDependencies(
            store=WorkspaceStore(workspace_root),
            memory=RealStoreMemoryAdapter(workspace_root),
            context_builder=ContextPackBuilder(),
            skill_loader=SkillLoader(),
            agent_harness=harness,
            reviewer_harness=ReviewerAgentFakeHarness(),
            validation_gate=RuntimeValidationGate(),
        )
    )


def _runtime_with_real_memory(workspace_root: Path) -> SuperInterviewerRuntime:
    return SuperInterviewerRuntime(
        RuntimeDependencies(
            store=WorkspaceStore(workspace_root),
            memory=RealNoActiveMemory(workspace_root),
            context_builder=ContextPackBuilder(),
            skill_loader=SkillLoader(),
            agent_harness=NoConflictHarness(),
            reviewer_harness=ReviewerAgentFakeHarness(),
            validation_gate=RuntimeValidationGate(),
        )
    )


def _done_command() -> JsonObject:
    return {"raw_text": "/done", "intent": "done", "payload": {"session_id": SESSION_ID}}


def _menu_command() -> JsonObject:
    return {"raw_text": "/menu", "intent": "menu", "payload": {"session_id": SESSION_ID}}


def _report_command() -> JsonObject:
    return {"raw_text": "generate report", "intent": "generate_report", "payload": {"session_id": SESSION_ID}}


def _resolve_conflict_command() -> JsonObject:
    return {
        "raw_text": "resolve conflict",
        "intent": "resolve_conflict",
        "payload": {"session_id": SESSION_ID, "conflict_id": "conflict_explicit_001", "resolution": "resolved"},
    }


class RuntimeGapRepairTests(unittest.TestCase):
    def test_submit_answer_commits_conflict_detected_when_explicit_conflict_signal_exists(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime_with_harness(workspace, ExplicitConflictHarness())
            runtime.handle_raw_command(create_session_command())

            # When
            submit_view = runtime.handle_raw_command(submit_answer_command())
            events = read_events_for_session(workspace, SESSION_ID)

            # Then
            self.assertEqual("Allowed", submit_view["state_decision"])
            self.assertEqual(
                ["session_created", "answer_submitted", "feedback_generated", "conflict_detected"],
                [event["event_type"] for event in events],
            )
            conflict_event = events[-1]
            conflict_payload = payload_of(conflict_event)
            self.assertEqual(
                ["conflict_id", "evidence", "options", "impact_summary", "draft_id", "review_id", "source_refs"],
                list(conflict_payload),
            )
            source_refs = conflict_event.get("source_refs")
            if not isinstance(source_refs, list):
                self.fail("conflict_detected source_refs must be a list")
            self.assertGreater(len(source_refs), 0)
            state = read_state(workspace)
            self.assertEqual("fact_conflict", state["blocking_issue"])

            # When
            blocked_submit = runtime.handle_raw_command(submit_answer_command())
            blocked_done = runtime.handle_raw_command(_done_command())
            blocked_report = runtime.handle_raw_command(_report_command())
            resolved_view = runtime.handle_raw_command(_resolve_conflict_command())
            resolved_events = read_events_for_session(workspace, SESSION_ID)
            resolved_state = read_state(workspace)

            # Then
            self.assertEqual("Blocked", blocked_submit["state_decision"])
            self.assertEqual("Blocked", blocked_done["state_decision"])
            self.assertEqual("Blocked", blocked_report["state_decision"])
            self.assertEqual("Allowed", resolved_view["state_decision"])
            self.assertEqual("conflict_resolved", resolved_events[-1]["event_type"])
            self.assertIsNone(resolved_state["blocking_issue"])

    def test_submit_answer_keeps_default_fake_harness_on_no_conflict_path(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)
            runtime.handle_raw_command(create_session_command())

            # When
            submit_view = runtime.handle_raw_command(submit_answer_command())
            events = read_events_for_session(workspace, SESSION_ID)
            state = read_state(workspace)

            # Then
            self.assertEqual("Allowed", submit_view["state_decision"])
            self.assertEqual(
                ["session_created", "answer_submitted", "feedback_generated"],
                [event["event_type"] for event in events],
            )
            self.assertEqual("in_progress", state["lifecycle_state"])
            self.assertIsNone(state["blocking_issue"])

    def test_menu_before_create_returns_no_active_view_from_runtime(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            runtime = _runtime_with_real_memory(Path(tmpdir))

            # When
            view = runtime.handle_raw_command(_menu_command())

            # Then
            self.assertEqual([], validate_cli_view_model(view))
            self.assertIsNone(view["lifecycle_state"])
            self.assertIsNone(view["session_id"])
            self.assertIsNone(view["blocking_issue"])
            self.assertEqual("ReadOnly", view["state_decision"])
            self.assertEqual("当前没有活跃模拟。", view["message"])
            actions = view.get("allowed_actions")
            if not isinstance(actions, list):
                self.fail("allowed_actions must be a list")
            action_names: list[str] = []
            for action in actions:
                if not isinstance(action, dict):
                    self.fail("allowed_actions entries must be objects")
                action_name = action.get("action")
                if not isinstance(action_name, str):
                    self.fail("allowed action name must be a string")
                action_names.append(action_name)
            self.assertEqual(
                ["view_history", "view_story_library", "exit"],
                action_names,
            )
            self.assertIn("开始新模拟", render_menu(view))


if __name__ == "__main__":
    unittest.main()
