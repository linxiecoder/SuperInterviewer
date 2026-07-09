from __future__ import annotations

import os
import json
import tempfile
import unittest
from dataclasses import dataclass, field
from io import StringIO
from pathlib import Path
from typing import Final

from superinterviewer.agents.harness import SdkRunRequest
from superinterviewer.agents.provider_config import LlmProvider, LlmProviderConfig
from superinterviewer.cli.session_loop import run_session_loop
from superinterviewer.contracts.skill_contract_validate import JsonObject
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
SKILL_CONTENT: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content"
TEST_PROVIDER_CONFIG: Final = LlmProviderConfig(
    provider=LlmProvider.OPENAI_COMPATIBLE,
    model="test-model",
    base_url="https://llm.example/v1",
    api_key="sk-test",
)


@dataclass(slots=True)  # noqa: MUTABLE_OK
class CliSdkRunner:
    requests: list[SdkRunRequest] = field(default_factory=list)

    def run(self, request: SdkRunRequest) -> JsonObject:
        self.requests.append(request)
        match request.agent_name:  # noqa: MATCH_OK - SDK request agent names are registry data.
            case "EvaluatorAgent":
                return _skill_content("backend_feedback_v1", "success_example.json")
            case "ConflictAgent":
                return _skill_content("fact_conflict_v1", "success_example_resolve.json")
            case "ReportAgent":
                return _skill_content("report_generation_v1", "success_example.json")
            case "ReviewerAgent":
                return _fixture("review_contract_v1", "success_example_feedback_accepted.json")
            case unexpected:
                raise AssertionError(f"unexpected agent call: {unexpected}")


def _fixture(skill_id: str, file_name: str) -> JsonObject:
    with (SKILL_CONTENT / skill_id / file_name).open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise AssertionError(f"{skill_id}/{file_name} must be an object")
    return value


def _skill_content(skill_id: str, file_name: str) -> JsonObject:
    value = _fixture(skill_id, file_name).get("content")
    if not isinstance(value, dict):
        raise AssertionError(f"{skill_id}/{file_name}.content must be an object")
    return value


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
                Path(".env").write_text(
                    "\n".join(
                        (
                            "SUPERINTERVIEWER_PROVIDER=openai_compatible",
                            "SUPERINTERVIEWER_MODEL=test-model",
                            "SUPERINTERVIEWER_BASE_URL=https://llm.example/v1",
                            "SUPERINTERVIEWER_API_KEY=sk-test",
                        )
                    ),
                    encoding="utf-8",
                )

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
            runtime = build_runtime(workspace, TEST_PROVIDER_CONFIG, CliSdkRunner())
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
            runtime = build_runtime(workspace, TEST_PROVIDER_CONFIG, CliSdkRunner())
            inputs = StringIO(f"{START_COMMAND}\n/answer\nline to discard\n/cancel\n/exit\n")
            output = StringIO()

            # When
            run_session_loop(runtime, input_stream=inputs, output_stream=output)

            # Then
            self.assertIn("已取消回答收集", output.getvalue())
            self.assertEqual(["session_created", "session_ended"], _event_types(workspace))

    def test_collecting_exit_token_continues_until_cancel_then_exit(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = build_runtime(workspace, TEST_PROVIDER_CONFIG, CliSdkRunner())
            inputs = StringIO(f"{START_COMMAND}\n/answer\n/exit\n/cancel\n/exit\n")
            output = StringIO()

            # When
            run_session_loop(runtime, input_stream=inputs, output_stream=output)

            # Then
            rendered = output.getvalue()
            self.assertIn("请先 /send 提交或 /cancel 取消", rendered)
            self.assertEqual(2, rendered.count("SuperInterviewer CLI"))
            self.assertEqual(["session_created", "session_ended"], _event_types(workspace))

    def test_cli_boundary_files_do_not_import_storage_or_memory(self) -> None:
        # Given / When / Then
        for path in CLI_BOUNDARY_FILES:
            source = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_CLI_TOKENS:
                with self.subTest(path=path.name, token=token):
                    self.assertNotIn(token, source)


if __name__ == "__main__":
    unittest.main()
