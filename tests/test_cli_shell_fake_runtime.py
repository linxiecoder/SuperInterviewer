from __future__ import annotations

import unittest
from collections.abc import Iterable
from pathlib import Path
from typing import Final

from superinterviewer.cli.fake_runtime import SAMPLE_VIEW_MODELS, SampleName, handle_raw_command, sample_view_model
from superinterviewer.cli.parser import JsonObject, ParseError, RawCommand, RawIntent, parse_raw_command
from superinterviewer.cli.renderer import RenderError, render_menu
from superinterviewer.contracts.cli_view_model_validate import validate_cli_view_model


ROOT: Final = Path(__file__).resolve().parents[1]
CLI_DIR: Final = ROOT / "superinterviewer" / "cli"
FORBIDDEN_RAW_FIELDS: Final = {"event_type", "state_change", "lifecycle_state"}
FORBIDDEN_IMPORTS: Final = (
    "superinterviewer.storage",
    "superinterviewer.agents",
    "superinterviewer.tools",
    "superinterviewer.skills",
    "superinterviewer.context",
)


def repo_file_set() -> set[str]:
    ignored_parts = {".git", "__pycache__"}
    return {
        str(path.relative_to(ROOT))
        for path in ROOT.rglob("*")
        if path.is_file() and ignored_parts.isdisjoint(path.parts)
    }


def assert_raw_command_shape(test_case: unittest.TestCase, command: RawCommand) -> None:
    test_case.assertIn(command["intent"], {
        "create_session",
        "submit_answer",
        "menu",
        "done",
        "exit",
        "resolve_conflict",
        "generate_report",
    })
    test_case.assertTrue(FORBIDDEN_RAW_FIELDS.isdisjoint(set(command)))


def require_payload(test_case: unittest.TestCase, command: RawCommand) -> JsonObject:
    payload = command.get("payload")
    if isinstance(payload, dict):
        return payload
    test_case.fail("payload must be present")


def action_texts(rendered: str, labels: Iterable[str]) -> dict[str, bool]:
    return {label: label in rendered for label in labels}


class CliParserTests(unittest.TestCase):
    def test_raw_commands_when_supported_inputs_are_parsed(self) -> None:
        # Given
        answer = "Line one.\n\nLine two with  spaces.  "
        cases: list[tuple[str, bool, RawIntent]] = [
            ("resume-001 job-001 backend", False, "create_session"),
            (answer, True, "submit_answer"),
            ("/menu", False, "menu"),
            ("/done", False, "done"),
            ("/exit", False, "exit"),
            ("use resume fact", False, "resolve_conflict"),
            ("generate report", False, "generate_report"),
        ]

        # When
        commands = [
            parse_raw_command(raw_text, submit_answer=submit_answer)
            for raw_text, submit_answer, _expected_intent in cases
        ]

        # Then
        self.assertEqual([expected for _raw, _submit, expected in cases], [command["intent"] for command in commands])
        for command in commands:
            assert_raw_command_shape(self, command)
        self.assertEqual(answer, require_payload(self, commands[1])["answer_text"])
        self.assertEqual({"resume_id": "resume-001", "job_id": "job-001", "persona_id": "backend"}, require_payload(self, commands[0]))
        self.assertNotIn("payload", commands[3])
        self.assertNotIn("payload", commands[4])

    def test_error_when_input_is_unknown(self) -> None:
        # Given / When / Then
        with self.assertRaisesRegex(ParseError, "unsupported CLI input"):
            parse_raw_command("???")

    def test_no_files_created_when_read_only_commands_are_parsed(self) -> None:
        # Given
        before = repo_file_set()

        # When
        parse_raw_command("/done")
        parse_raw_command("/exit")
        parse_raw_command("answer\nbody", submit_answer=True)

        # Then
        self.assertEqual(before, repo_file_set())


class CliRendererTests(unittest.TestCase):
    def test_menu_when_no_active_session(self) -> None:
        # Given
        view = sample_view_model("no_active")

        # When
        rendered = render_menu(view)

        # Then
        states = action_texts(rendered, ["开始新模拟", "继续进行中的历史模拟", "故事库", "退出", "回答当前问题"])
        self.assertEqual({"开始新模拟": True, "继续进行中的历史模拟": True, "故事库": True, "退出": True, "回答当前问题": False}, states)

    def test_menu_when_in_progress(self) -> None:
        # Given
        view = sample_view_model("in_progress")

        # When
        rendered = render_menu(view)

        # Then
        states = action_texts(rendered, ["回到当前问题", "当前分析", "回答当前问题", "继续追问", "重复回答", "选择考点继续模拟", "结束模拟", "退出"])
        self.assertTrue(all(states.values()), msg=states)

    def test_menu_when_fact_conflict_forces_narrow_actions(self) -> None:
        # Given
        view = sample_view_model("fact_conflict")
        actions = view["allowed_actions"]
        if not isinstance(actions, list):
            self.fail("allowed_actions must be a list")
        actions.append({"action": "answer", "label": "回答当前问题", "reason": "bad fixture"})
        actions.append({"action": "generate_report", "label": "生成报告", "reason": "bad fixture"})

        # When
        rendered = render_menu(view)

        # Then
        states = action_texts(rendered, ["处理冲突", "查看证据", "结束模拟", "回答当前问题", "生成报告"])
        self.assertEqual({"处理冲突": True, "查看证据": True, "结束模拟": True, "回答当前问题": False, "生成报告": False}, states)

    def test_menu_when_pending_report(self) -> None:
        # Given
        view = sample_view_model("pending_report")

        # When
        rendered = render_menu(view)

        # Then
        states = action_texts(rendered, ["查看历史", "生成报告", "退出", "回答当前问题", "继续追问"])
        self.assertEqual({"查看历史": True, "生成报告": True, "退出": True, "回答当前问题": False, "继续追问": False}, states)

    def test_menu_when_completed(self) -> None:
        # Given
        view = sample_view_model("completed")

        # When
        rendered = render_menu(view)

        # Then
        states = action_texts(rendered, ["查看报告", "沉淀故事", "查看故事库", "退出", "回答当前问题"])
        self.assertEqual({"查看报告": True, "沉淀故事": True, "查看故事库": True, "退出": True, "回答当前问题": False}, states)

    def test_message_is_rendered_without_rewriting(self) -> None:
        # Given
        view = sample_view_model("fact_conflict")
        view["message"] = "存在事实冲突，已暂停继续模拟和报告生成。"

        # When
        rendered = render_menu(view)

        # Then
        self.assertIn("消息: 存在事实冲突，已暂停继续模拟和报告生成。", rendered)

    def test_error_when_forbidden_content_is_present(self) -> None:
        # Given
        view = sample_view_model("in_progress")
        view["event_type"] = "answer_submitted"

        # When / Then
        with self.assertRaisesRegex(RenderError, "event_type"):
            render_menu(view)


class FakeRuntimeTests(unittest.TestCase):
    def test_sample_view_models_when_validated(self) -> None:
        # Given / When / Then
        sample_names: tuple[SampleName, ...] = SAMPLE_VIEW_MODELS
        for name in sample_names:
            self.assertEqual([], validate_cli_view_model(sample_view_model(name)), msg=name)

    def test_view_model_when_raw_command_handled(self) -> None:
        # Given
        cases: list[tuple[RawCommand, SampleName]] = [
            (parse_raw_command("resume-001 job-001 backend"), "in_progress"),
            (parse_raw_command("answer\nbody", submit_answer=True), "fact_conflict"),
            (parse_raw_command("/menu"), "fact_conflict"),
            (parse_raw_command("generate report"), "pending_report"),
        ]

        # When / Then
        for command, expected in cases:
            self.assertEqual(sample_view_model(expected), handle_raw_command(command))


class CliSmokeTests(unittest.TestCase):
    def test_cli_smoke_when_driven_through_fake_runtime(self) -> None:
        # Given
        steps = [
            ("resume-001 job-001 backend", False),
            ("first line\nsecond line", True),
            ("/menu", False),
            ("generate report", False),
        ]

        # When
        outputs = [
            render_menu(handle_raw_command(parse_raw_command(raw_text, submit_answer=submit_answer)))
            for raw_text, submit_answer in steps
        ]

        # Then
        self.assertIn("回到当前问题", outputs[0])
        self.assertIn("处理冲突", outputs[1])
        self.assertIn("查看证据", outputs[2])
        self.assertIn("生成报告", outputs[3])


class CliBoundaryTests(unittest.TestCase):
    def test_cli_modules_do_not_import_forbidden_layers(self) -> None:
        # Given / When
        sources = {path.name: path.read_text(encoding="utf-8") for path in CLI_DIR.glob("*.py")}

        # Then
        for name, source in sources.items():
            if name != "session_loop.py":
                self.assertNotIn("superinterviewer.runtime", source, msg=f"{name} imports runtime")
            for forbidden_import in FORBIDDEN_IMPORTS:
                self.assertNotIn(forbidden_import, source, msg=f"{name} imports {forbidden_import}")
            self.assertNotIn("append_event", source, msg=name)
            self.assertNotIn("rebuild_state", source, msg=name)


if __name__ == "__main__":
    unittest.main()
