from __future__ import annotations

import importlib.util
import unittest
from collections.abc import Mapping

from superinterviewer.cli.session_loop import CliSessionController
from superinterviewer.cli.tui import _create_textual_app
from superinterviewer.cli.view_model import JsonObject
from tests.support.cli.fake_runtime import handle_raw_command


class _LoopFakeRuntime:
    def handle_raw_command(self, raw: Mapping[str, object]) -> JsonObject:
        return handle_raw_command(raw)


@unittest.skipIf(importlib.util.find_spec("textual") is None, "textual is not installed")
class CliTextualTuiTests(unittest.IsolatedAsyncioTestCase):
    async def test_tui_panel_when_slash_down_enter_executes_selected_command(self) -> None:
        from textual.widgets import OptionList

        controller = CliSessionController(_LoopFakeRuntime())
        rendered, should_exit = controller.handle_input("resume-001 job-001 backend")
        self.assertFalse(should_exit)
        self.assertIn("回到当前问题", rendered)

        app = _create_textual_app(controller)
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.press("/")
            panel = app.query_one("#command-panel", OptionList)
            self.assertTrue(panel.display)
            self.assertGreaterEqual(panel.option_count, 2)
            await pilot.press("down")
            await pilot.press("enter")
            self.assertTrue(controller.is_collecting_answer)
            self.assertFalse(panel.display)


if __name__ == "__main__":
    unittest.main()
