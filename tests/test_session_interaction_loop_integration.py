from __future__ import annotations

import tempfile
import unittest
import json
from io import StringIO
from pathlib import Path
from typing import Final

from tests.support.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.cli.parser import parse_raw_command
from superinterviewer.cli.renderer import render_menu
from superinterviewer.cli.session_loop import run_cli_step, run_session_loop
from superinterviewer.context.session_history import SessionHistoryReader
from superinterviewer.runtime.commit import JsonValue
from superinterviewer.runtime.dependencies import AgentHarness, ReviewerHarness, RuntimeDependencies
from superinterviewer.runtime.runtime import SuperInterviewerRuntime
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.storage.session_store import read_events_for_session, state_path_for_session
from superinterviewer.storage.workspace_store import WorkspaceStore
from tests.test_runtime_gap_repair import ExplicitConflictHarness, NoConflictHarness, RealNoActiveMemory
from tests.test_runtime_full_closed_loop import ReviewerScript
from tests.test_runtime_real_eventstore import (
    SESSION_ID,
    ContextPackBuilder,
    RealStoreMemoryAdapter,
    SkillLoader,
    payload_of,
    read_state,
    runtime_for,
)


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


def _runtime_with_harness(
    workspace_root: Path,
    harness: AgentHarness,
    *,
    no_active_memory: bool = False,
    reviewer: ReviewerHarness | None = None,
) -> SuperInterviewerRuntime:
    memory = RealNoActiveMemory(workspace_root) if no_active_memory else RealStoreMemoryAdapter(workspace_root)
    return SuperInterviewerRuntime(
        RuntimeDependencies(
            store=WorkspaceStore(workspace_root),
            memory=memory,
            context_builder=ContextPackBuilder(),
            skill_loader=SkillLoader(),
            agent_harness=harness,
            reviewer_harness=reviewer or ReviewerAgentFakeHarness(),
            validation_gate=RuntimeValidationGate(),
        )
    )


def _event_types(workspace_root: Path) -> list[str]:
    return [event["event_type"] for event in read_events_for_session(workspace_root, SESSION_ID)]


def _write_markdown(path: Path, source_id: str, title: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(("---", f"id: {source_id}", f"title: {title}", "---", "", body)) + "\n", encoding="utf-8")


def _source_ref(source_id: str = "resume_001") -> dict[str, JsonValue]:
    return {
        "source_type": "resume",
        "source_id": source_id,
        "path": f"resumes/{source_id}.md",
        "span": {"start": 1, "end": 1},
        "summary": "测试资料片段",
    }


def _created_session_id(workspace_root: Path) -> str:
    sessions = sorted(path.name for path in (workspace_root / "sessions").iterdir() if (path / "events.jsonl").exists())
    if len(sessions) != 1:
        raise AssertionError(f"expected one session directory: {sessions!r}")
    return sessions[0]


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
            self.assertEqual(["session_created", "session_ended"], [event["event_type"] for event in events])

    def test_workspace_menu_guides_document_selection_and_keeps_active_session(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            _write_markdown(workspace / "resumes" / "resume.md", "resume_001", "后端简历", "## 项目\n负责订单服务。")
            _write_markdown(workspace / "jobs" / "job.md", "job_001", "后端岗位", "## 要求\n熟悉系统设计。")
            runtime = runtime_for(workspace)
            inputs = StringIO("1\n1\n1\n1\n/answer\n回答当前首题\n/send\n/done\n/exit\n")
            outputs = StringIO()

            # When
            run_session_loop(
                runtime,
                input_stream=inputs,
                output_stream=outputs,
                workspace_root=workspace,
                history_reader=SessionHistoryReader(workspace),
            )

            # Then
            rendered = outputs.getvalue()
            self.assertIn("SuperInterviewer CLI 工作台", rendered)
            self.assertIn("选择简历", rendered)
            self.assertIn("选择岗位", rendered)
            self.assertIn("选择面试官人设", rendered)
            self.assertIn("回到当前问题", rendered)
            session_id = _created_session_id(workspace)
            events = read_events_for_session(workspace, session_id)
            self.assertEqual(
                [
                    "session_created",
                    "question_created",
                    "answer_submitted",
                    "feedback_generated",
                    "session_ended",
                ],
                [event["event_type"] for event in events],
            )
            create_payload = payload_of(events[0])
            self.assertTrue(Path(str(create_payload["material_fragment_cache_path"])).exists())
            self.assertEqual(3, len(create_payload["initial_coverage"]))
            self.assertGreater(len(events[0]["source_refs"]), 0)
            answer_payload = payload_of(events[2])
            question_payload = payload_of(events[1])
            self.assertEqual(question_payload["question_id"], answer_payload["question_id"])
            state = json.loads(state_path_for_session(workspace, session_id).read_text(encoding="utf-8"))
            self.assertEqual("pending_report", state["lifecycle_state"])
            self.assertEqual(3, len(state["coverage"]))

    def test_switch_mode_saves_default_and_active_session_locks_persona(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            _write_markdown(workspace / "resumes" / "resume.md", "resume_001", "后端简历", "## 项目\n负责订单服务。")
            _write_markdown(workspace / "jobs" / "job.md", "job_001", "后端岗位", "## 要求\n熟悉系统设计。")
            runtime = runtime_for(workspace)
            inputs = StringIO("/switch_mode\n2\n1\n1\n1\n\n/switch_mode\n/exit\n")
            outputs = StringIO()

            # When
            run_session_loop(
                runtime,
                input_stream=inputs,
                output_stream=outputs,
                workspace_root=workspace,
                history_reader=SessionHistoryReader(workspace),
            )

            # Then
            rendered = outputs.getvalue()
            for label in (
                "默认综合型",
                "强压迫式深挖",
                "温和但高标准",
                "先听完整回答再追问漏洞",
                "结构化复盘型",
                "业务影响力型",
            ):
                self.assertIn(label, rendered)
            self.assertIn("已保存默认面试官人设", rendered)
            self.assertIn("当前会话人设已锁定：强压迫式深挖", rendered)
            session_id = _created_session_id(workspace)
            events = read_events_for_session(workspace, session_id)
            self.assertEqual("pressure", payload_of(events[0])["persona_id"])

    def test_history_lists_and_resumes_only_in_progress_sessions(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)
            runtime.handle_raw_command(
                {
                    "raw_text": "start pending",
                    "intent": "create_session",
                    "payload": {
                        "session_id": "session_pending",
                        "resume_id": "resume_001",
                        "job_id": "job_001",
                        "persona_id": "default",
                        "resume_title": "后端简历",
                        "job_title": "后端岗位",
                        "source_refs": [_source_ref()],
                    },
                }
            )
            runtime.handle_raw_command({"raw_text": "/done", "intent": "done", "payload": {"session_id": "session_pending"}})
            runtime.handle_raw_command(
                {
                    "raw_text": "start live",
                    "intent": "create_session",
                    "payload": {
                        "session_id": "session_live",
                        "resume_id": "resume_002",
                        "job_id": "job_002",
                        "persona_id": "pressure",
                        "resume_title": "平台简历",
                        "job_title": "平台岗位",
                        "source_refs": [_source_ref("resume_002")],
                    },
                }
            )
            inputs = StringIO("2\n2\n1\n/answer\n继续回答\n/send\n2\n/exit\n")
            outputs = StringIO()

            # When
            run_session_loop(
                runtime,
                input_stream=inputs,
                output_stream=outputs,
                workspace_root=workspace,
                history_reader=SessionHistoryReader(workspace),
            )

            # Then
            rendered = outputs.getvalue()
            self.assertIn("历史模拟面试列表", rendered)
            self.assertIn("简历: 平台简历", rendered)
            self.assertIn("岗位: 平台岗位", rendered)
            self.assertIn("日期:", rendered)
            self.assertIn("创建:", rendered)
            self.assertIn("更新:", rendered)
            self.assertIn("状态: in_progress", rendered)
            self.assertIn("该会话状态为 pending_report，不能继续模拟。", rendered)
            self.assertIn("活跃模拟期间不能打开其他历史模拟。", rendered)
            events = read_events_for_session(workspace, "session_live")
            self.assertEqual(
                ["session_created", "answer_submitted", "feedback_generated", "session_ended"],
                [event["event_type"] for event in events],
            )
            self.assertEqual("继续回答", payload_of(events[1])["answer_text"])

    def test_follow_up_repeat_and_selected_coverage_keep_question_flow(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)

            # When
            run_cli_step(START_COMMAND, runtime=runtime)
            follow_up_output = run_cli_step("/follow_up", runtime=runtime)
            coverage_output = run_cli_step("/coverage coverage_002", runtime=runtime)

            # Then
            repeat_output = StringIO()
            run_session_loop(runtime, input_stream=StringIO("/repeat\n/exit\n"), output_stream=repeat_output, workspace_root=workspace)
            self.assertIn("SuperInterviewer CLI", follow_up_output)
            self.assertIn("SuperInterviewer CLI", coverage_output)
            self.assertIn("保留当前问题", repeat_output.getvalue())
            events = read_events_for_session(workspace, SESSION_ID)
            self.assertEqual(["session_created", "question_created", "question_created", "session_ended"], [event["event_type"] for event in events])
            self.assertEqual("coverage_002", payload_of(events[2])["coverage_id"])

    def test_pending_feedback_resume_keeps_saved_answer_without_auto_retry(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime_with_harness(workspace, NoConflictHarness(), reviewer=ReviewerScript(["blocking_error"]))
            run_cli_step(START_COMMAND, runtime=runtime)

            # When
            answer_output = run_cli_step(MULTILINE_ANSWER, runtime=runtime, submit_answer=True)
            menu_output = run_cli_step("/menu", runtime=runtime)

            # Then
            self.assertIn("runtime_review_blocked", answer_output)
            self.assertIn("上次回答已保存但未点评", menu_output)
            events = read_events_for_session(workspace, SESSION_ID)
            self.assertEqual(["session_created", "answer_submitted"], [event["event_type"] for event in events])
            answer_payload = payload_of(events[1])
            self.assertEqual(MULTILINE_ANSWER, answer_payload["answer_text"])
            self.assertEqual("question_pending_v1", answer_payload["question_id"])
            self.assertIn("submitted_at", answer_payload)
            state = read_state(workspace)
            answer_status = state["answer_status"]
            self.assertEqual(answer_payload["answer_id"], answer_status["pending_feedback_answer_id"])
            self.assertEqual(
                [
                    {
                        "answer_id": answer_payload["answer_id"],
                        "question_id": "question_pending_v1",
                        "answer_text": MULTILINE_ANSWER,
                        "submitted_at": answer_payload["submitted_at"],
                    }
                ],
                answer_status["answer_records"],
            )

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
            self.assertEqual(["session_created", "session_ended"], _event_types(workspace))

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

    def test_exit_ends_in_progress_session_once(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = runtime_for(workspace)
            run_cli_step(START_COMMAND, runtime=runtime)
            # When
            rendered = run_cli_step("/exit", runtime=runtime)

            # Then
            self.assertIn("SuperInterviewer CLI", rendered)
            after = read_events_for_session(workspace, SESSION_ID)
            after_state = read_state(workspace)
            self.assertEqual(["session_created", "session_ended"], [event["event_type"] for event in after])
            self.assertEqual("pending_report", after_state["lifecycle_state"])


if __name__ == "__main__":
    unittest.main()
