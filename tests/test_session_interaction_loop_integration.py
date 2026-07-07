from __future__ import annotations

import tempfile
import unittest
from io import StringIO
from pathlib import Path
from typing import Final

from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.cli.parser import parse_raw_command
from superinterviewer.cli.renderer import render_menu
from superinterviewer.cli.session_loop import run_cli_step, run_session_loop
from superinterviewer.runtime.commit import JsonValue
from superinterviewer.runtime.dependencies import AgentHarness, RuntimeDependencies
from superinterviewer.runtime.runtime import SuperInterviewerRuntime
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.storage.session_store import read_events_for_session
from superinterviewer.storage.workspace_store import WorkspaceStore
from tests.test_runtime_gap_repair import ExplicitConflictHarness, NoConflictHarness, RealNoActiveMemory
from tests.test_runtime_real_eventstore import SESSION_ID, ContextPackBuilder, RealStoreMemoryAdapter, SkillLoader, read_state, runtime_for


ROOT: Final = Path(__file__).resolve().parents[1]
SESSION_LOOP: Final = ROOT / "superinterviewer" / "cli" / "session_loop.py"
CLI_FILES: Final = (
    ROOT / "superinterviewer" / "cli" / "parser.py",
    ROOT / "superinterviewer" / "cli" / "renderer.py",
    ROOT / "superinterviewer" / "cli" / "session_loop.py",
)
START_COMMAND: Final = "resume_001 job_001 backend"
MULTILINE_ANSWER: Final = "first line\nsecond line"
IN_PROGRESS_MENU_ACTIONS: Final = ("answer", "follow_up", "repeat_answer", "select_coverage", "end_session", "exit")
PENDING_REPORT_MENU_ACTIONS: Final = ("view_history", "generate_report", "exit")
COMPLETED_MENU_ACTIONS: Final = ("view_report", "deposit_story", "view_story_library", "exit")
CONFLICT_MENU_ACTIONS: Final = ("handle_conflict", "view_evidence", "end_session")


def _runtime_with_harness(workspace_root: Path, harness: AgentHarness, *, no_active_memory: bool = False) -> SuperInterviewerRuntime:
    memory = RealNoActiveMemory(workspace_root) if no_active_memory else RealStoreMemoryAdapter(workspace_root)
    return SuperInterviewerRuntime(
        RuntimeDependencies(
            store=WorkspaceStore(workspace_root),
            memory=memory,
            context_builder=ContextPackBuilder(),
            skill_loader=SkillLoader(),
            agent_harness=harness,
            reviewer_harness=ReviewerAgentFakeHarness(),
            validation_gate=RuntimeValidationGate(),
        )
    )


def _event_types(workspace_root: Path) -> list[str]:
    return [event["event_type"] for event in read_events_for_session(workspace_root, SESSION_ID)]


def _menu_view(runtime: SuperInterviewerRuntime) -> dict[str, JsonValue]:
    return runtime.handle_raw_command(parse_raw_command("/menu"))


def _action_names(view: dict[str, JsonValue]) -> tuple[str, ...]:
    actions = view.get("allowed_actions")
    if not isinstance(actions, list):
        raise AssertionError("allowed_actions must be a list")
    names: list[str] = []
    for action in actions:
        if not isinstance(action, dict):
            raise AssertionError("allowed_actions entries must be objects")
        action_name = action.get("action")
        if not isinstance(action_name, str):
            raise AssertionError("allowed_actions.action must be a string")
        names.append(action_name)
    return tuple(names)


class SessionInteractionLoopIntegrationTests(unittest.TestCase):
    def test_cli_step_uses_real_runtime_when_runtime_is_injected(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)

            # When
            rendered = run_cli_step("resume_001 job_001 backend", runtime=runtime)

            # Then
            self.assertIn("SuperInterviewer CLI", rendered)
            events = read_events_for_session(workspace, SESSION_ID)
            self.assertEqual(["session_created"], [event["event_type"] for event in events])

    def test_session_loop_reads_commands_until_exit(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)
            inputs = StringIO("resume_001 job_001 backend\n/exit\n")
            outputs = StringIO()

            # When
            run_session_loop(runtime, input_stream=inputs, output_stream=outputs)

            # Then
            rendered = outputs.getvalue()
            self.assertEqual(2, rendered.count("SuperInterviewer CLI"))
            events = read_events_for_session(workspace, SESSION_ID)
            self.assertEqual(["session_created"], [event["event_type"] for event in events])

    def test_session_loop_continues_after_parse_error(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)
            inputs = StringIO("???\nresume_001 job_001 backend\n/exit\n")
            outputs = StringIO()

            # When
            run_session_loop(runtime, input_stream=inputs, output_stream=outputs)

            # Then
            rendered = outputs.getvalue()
            self.assertIn("输入无法识别: unsupported CLI input: ???", rendered)
            self.assertEqual(2, rendered.count("SuperInterviewer CLI"))
            self.assertEqual(["session_created"], _event_types(workspace))

    def test_session_loop_calls_real_runtime_without_store_access(self) -> None:
        # Given / When
        source = SESSION_LOOP.read_text(encoding="utf-8")

        # Then
        self.assertIn("SuperInterviewerRuntime", source)
        self.assertNotIn("superinterviewer.cli.fake_runtime", source)
        self.assertNotIn("WorkspaceStore", source)
        self.assertNotIn("append_event", source)
        self.assertNotIn("rebuild_state", source)

    def test_cli_files_keep_storage_and_memory_boundaries_out(self) -> None:
        # Given / When / Then
        for path in CLI_FILES:
            with self.subTest(path=path.name):
                source = path.read_text(encoding="utf-8")
                self.assertNotIn("superinterviewer.storage", source)
                self.assertNotIn("MemoryReadAdapter", source)
                self.assertNotIn("WorkspaceStore", source)
                self.assertNotIn("append_event", source)
                self.assertNotIn("rebuild_state", source)
                self.assertNotIn("StateGuard", source)

    def test_menu_renders_real_runtime_state_matrix(self) -> None:
        # Given / When / Then: no active session
        with tempfile.TemporaryDirectory() as tmpdir:
            runtime = _runtime_with_harness(Path(tmpdir), NoConflictHarness(), no_active_memory=True)
            view = _menu_view(runtime)
            rendered = render_menu(view)
            self.assertEqual(("view_history", "view_story_library", "exit"), _action_names(view))
            self.assertIn("开始新模拟", rendered)
            self.assertIn("继续进行中的历史模拟", rendered)
            self.assertIn("查看故事库", rendered)
            self.assertNotIn("回答当前问题", rendered)

        # Given / When / Then: in_progress, pending_report, completed
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime_with_harness(workspace, NoConflictHarness())
            run_cli_step(START_COMMAND, runtime=runtime)
            view = _menu_view(runtime)
            in_progress = render_menu(view)
            self.assertEqual(IN_PROGRESS_MENU_ACTIONS, _action_names(view))
            self.assertIn("回答当前问题", in_progress)
            self.assertIn("结束模拟", in_progress)
            self.assertNotIn("生成报告", in_progress)

            run_cli_step("/done", runtime=runtime)
            view = _menu_view(runtime)
            pending_report = render_menu(view)
            self.assertEqual(PENDING_REPORT_MENU_ACTIONS, _action_names(view))
            self.assertIn("生成报告", pending_report)
            self.assertIn("查看历史", pending_report)
            self.assertNotIn("回答当前问题", pending_report)

            run_cli_step("generate report", runtime=runtime)
            view = _menu_view(runtime)
            completed = render_menu(view)
            self.assertEqual(COMPLETED_MENU_ACTIONS, _action_names(view))
            self.assertIn("查看报告", completed)
            self.assertIn("沉淀故事", completed)
            self.assertIn("故事沉淀候选", completed)
            self.assertNotIn("回答当前问题", completed)

        # Given / When / Then: blocking_issue=fact_conflict
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime_with_harness(workspace, ExplicitConflictHarness())
            run_cli_step(START_COMMAND, runtime=runtime)
            run_cli_step(MULTILINE_ANSWER, runtime=runtime, submit_answer=True)
            view = _menu_view(runtime)
            conflict_menu = render_menu(view)
            self.assertEqual(CONFLICT_MENU_ACTIONS, _action_names(view))
            self.assertIn("处理冲突", conflict_menu)
            self.assertIn("查看证据", conflict_menu)
            self.assertIn("结束模拟", conflict_menu)
            self.assertNotIn("回答当前问题", conflict_menu)
            self.assertEqual("fact_conflict", read_state(workspace)["blocking_issue"])

    def test_real_closed_loop_reaches_report_states_through_cli_steps(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)

            # When
            create_output = run_cli_step(START_COMMAND, runtime=runtime)
            answer_output = run_cli_step(MULTILINE_ANSWER, runtime=runtime, submit_answer=True)
            done_output = run_cli_step("/done", runtime=runtime)
            report_output = run_cli_step("generate report", runtime=runtime)

            # Then
            self.assertIn("SuperInterviewer CLI", create_output)
            self.assertIn("当前分析", answer_output)
            self.assertIn("生成报告", done_output)
            self.assertIn("故事沉淀候选", report_output)
            events = read_events_for_session(workspace, SESSION_ID)
            self.assertEqual(
                ["session_created", "answer_submitted", "feedback_generated", "session_ended", "report_generated"],
                [event["event_type"] for event in events],
            )
            state = read_state(workspace)
            self.assertEqual("completed", state["lifecycle_state"])

    def test_done_multiline_answer_and_exit_follow_runtime_boundary(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime_with_harness(workspace, NoConflictHarness())
            run_cli_step(START_COMMAND, runtime=runtime)

            # When
            answer_output = run_cli_step(MULTILINE_ANSWER, runtime=runtime, submit_answer=True)
            done_output = run_cli_step("/done", runtime=runtime)

            # Then
            self.assertIn("当前分析", answer_output)
            self.assertIn("生成报告", done_output)
            self.assertEqual(
                ["session_created", "answer_submitted", "feedback_generated", "session_ended"],
                _event_types(workspace),
            )
            state_after_done = read_state(workspace)
            self.assertEqual("pending_report", state_after_done["lifecycle_state"])

            # When
            before_events = read_events_for_session(workspace, SESSION_ID)
            before_state = read_state(workspace)
            exit_output = run_cli_step("/exit", runtime=runtime)
            after_events = read_events_for_session(workspace, SESSION_ID)
            after_state = read_state(workspace)

            # Then
            self.assertIn("SuperInterviewer CLI", exit_output)
            self.assertEqual([event["event_id"] for event in before_events], [event["event_id"] for event in after_events])
            self.assertEqual(before_state, after_state)

    def test_real_e2e_handles_conflict_then_report(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime_with_harness(workspace, ExplicitConflictHarness())

            # When
            create_output = run_cli_step(START_COMMAND, runtime=runtime)
            answer_output = run_cli_step(MULTILINE_ANSWER, runtime=runtime, submit_answer=True)
            resolve_output = run_cli_step("use latest answer", runtime=runtime)
            done_output = run_cli_step("/done", runtime=runtime)
            report_output = run_cli_step("generate report", runtime=runtime)

            # Then
            self.assertIn("SuperInterviewer CLI", create_output)
            self.assertIn("处理冲突", answer_output)
            self.assertIn("回答当前问题", resolve_output)
            self.assertIn("生成报告", done_output)
            self.assertIn("故事沉淀候选", report_output)
            self.assertEqual(
                [
                    "session_created",
                    "answer_submitted",
                    "feedback_generated",
                    "conflict_detected",
                    "conflict_resolved",
                    "session_ended",
                    "report_generated",
                ],
                _event_types(workspace),
            )
            state = read_state(workspace)
            self.assertEqual("completed", state["lifecycle_state"])
            self.assertIsNone(state["blocking_issue"])

    def test_exit_does_not_persist_events(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)
            run_cli_step(START_COMMAND, runtime=runtime)
            before = read_events_for_session(workspace, SESSION_ID)
            before_state = read_state(workspace)

            # When
            rendered = run_cli_step("/exit", runtime=runtime)

            # Then
            self.assertIn("SuperInterviewer CLI", rendered)
            after = read_events_for_session(workspace, SESSION_ID)
            after_state = read_state(workspace)
            self.assertEqual([event["event_id"] for event in before], [event["event_id"] for event in after])
            self.assertEqual(before_state, after_state)


if __name__ == "__main__":
    unittest.main()
