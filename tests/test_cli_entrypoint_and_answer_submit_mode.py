from __future__ import annotations

import os
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from typing import Final

from superinterviewer.cli.session_loop import run_session_loop
from superinterviewer.storage.session_store import read_events_for_session, state_path_for_session
from superinterviewer.__main__ import DEFAULT_WORKSPACE_DIRNAME, build_runtime, main, resolve_workspace


ROOT: Final = Path(__file__).resolve().parents[1]
SESSION_ID: Final = "session_001"
START_COMMAND: Final = "resume_001 job_001 backend"
MULTILINE_ANSWER: Final = "first line\nsecond line"
FORBIDDEN_CLI_TOKENS: Final = (
    "superinterviewer.storage",
    "superinterviewer.context.memory_read_adapter",
    "MemoryReadAdapter",
    "WorkspaceStore",
    "append_event",
    "rebuild_state",
    "StateGuard",
)
CLI_BOUNDARY_FILES: Final = (
    ROOT / "superinterviewer" / "cli" / "parser.py",
    ROOT / "superinterviewer" / "cli" / "renderer.py",
    ROOT / "superinterviewer" / "cli" / "session_loop.py",
)


def _event_types(workspace: Path) -> list[str]:
    event_types: list[str] = []
    for event in read_events_for_session(workspace, SESSION_ID):
        event_type = event["event_type"]
        if not isinstance(event_type, str):
            raise AssertionError("event_type must be a string")
        event_types.append(event_type)
    return event_types


def _answer_text(workspace: Path) -> str:
    for event in read_events_for_session(workspace, SESSION_ID):
        if event["event_type"] != "answer_submitted":
            continue
        payload = event["payload"]
        if not isinstance(payload, dict):
            raise AssertionError("answer payload must be an object")
        answer_text = payload["answer_text"]
        if not isinstance(answer_text, str):
            raise AssertionError("answer_text must be a string")
        return answer_text
    raise AssertionError("answer_submitted event not found")


class CliEntrypointAndAnswerSubmitModeTests(unittest.TestCase):
    def test_default_workspace_is_named_child_and_announced(self) -> None:
        # Given
        original_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as tmpdir:
            os.chdir(tmpdir)
            try:
                output = StringIO()

                # When
                exit_code = main([], input_stream=StringIO("/exit\n"), output_stream=output)

                # Then
                expected_workspace = (Path(tmpdir) / DEFAULT_WORKSPACE_DIRNAME).resolve()
                self.assertEqual(0, exit_code)
                self.assertEqual(expected_workspace, resolve_workspace(None))
                self.assertTrue(expected_workspace.exists())
                self.assertIn(f"Workspace: {expected_workspace}", output.getvalue())
                self.assertIn("默认 workspace", output.getvalue())
            finally:
                os.chdir(original_cwd)

    def test_build_runtime_uses_production_entrypoint_for_real_closed_loop(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = build_runtime(workspace)
            inputs = StringIO(
                f"{START_COMMAND}\n"
                "/answer\n"
                "first line\n"
                "second line\n"
                "/send\n"
                "/done\n"
                "generate report\n"
                "/exit\n"
            )
            output = StringIO()

            # When
            run_session_loop(runtime, input_stream=inputs, output_stream=output)

            # Then
            rendered = output.getvalue()
            self.assertIn("进入回答收集", rendered)
            self.assertIn("当前分析", rendered)
            self.assertIn("故事沉淀候选", rendered)
            self.assertEqual(
                ["session_created", "answer_submitted", "feedback_generated", "session_ended", "report_generated"],
                _event_types(workspace),
            )
            self.assertEqual(MULTILINE_ANSWER, _answer_text(workspace))
            state = state_path_for_session(workspace, SESSION_ID).read_text(encoding="utf-8")
            self.assertIn('"lifecycle_state": "completed"', state)

    def test_answer_cancel_discards_collected_lines(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = build_runtime(workspace)
            inputs = StringIO(f"{START_COMMAND}\n/answer\nline to discard\n/cancel\n/exit\n")
            output = StringIO()

            # When
            run_session_loop(runtime, input_stream=inputs, output_stream=output)

            # Then
            self.assertIn("已取消回答收集", output.getvalue())
            self.assertEqual(["session_created"], _event_types(workspace))

    def test_collecting_exit_token_continues_until_cancel_then_exit(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = build_runtime(workspace)
            inputs = StringIO(f"{START_COMMAND}\n/answer\n/exit\n/cancel\n/exit\n")
            output = StringIO()

            # When
            run_session_loop(runtime, input_stream=inputs, output_stream=output)

            # Then
            rendered = output.getvalue()
            self.assertIn("请先 /send 提交或 /cancel 取消", rendered)
            self.assertEqual(2, rendered.count("SuperInterviewer CLI"))
            self.assertEqual(["session_created"], _event_types(workspace))

    def test_cli_boundary_files_do_not_import_storage_or_memory(self) -> None:
        # Given / When / Then
        for path in CLI_BOUNDARY_FILES:
            source = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_CLI_TOKENS:
                with self.subTest(path=path.name, token=token):
                    self.assertNotIn(token, source)


if __name__ == "__main__":
    unittest.main()
