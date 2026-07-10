from __future__ import annotations

from typing import TextIO

from superinterviewer.cli.command_panel import (
    CommandOption,
    build_command_options,
    render_command_help,
    render_unknown_command,
    suggest_command,
)
from superinterviewer.cli.session_loop import CliRuntime, CliSessionController, SessionHistoryReader, run_session_loop


def run_tui_session(
    runtime: CliRuntime,
    *,
    input_stream: TextIO,
    output_stream: TextIO,
    workspace_root: str | None = None,
    history_reader: SessionHistoryReader | None = None,
) -> None:
    try:
        _run_textual_app(runtime, workspace_root=workspace_root, history_reader=history_reader)
    except ModuleNotFoundError as error:
        if error.name != "textual":
            raise
        output_stream.write("TUI 依赖 textual 未安装，已回退到普通 shell。请运行 python -m pip install -r requirements.txt 后重试 --tui。\n")
        run_session_loop(
            runtime,
            input_stream=input_stream,
            output_stream=output_stream,
            workspace_root=workspace_root,
            history_reader=history_reader,
        )


def _run_textual_app(runtime: CliRuntime, *, workspace_root: str | None, history_reader: SessionHistoryReader | None) -> None:
    controller = CliSessionController(
        runtime,
        workspace_root=workspace_root,
        history_reader=history_reader,
    )
    _create_textual_app(controller).run()


def _create_textual_app(controller: CliSessionController):
    from textual import on
    from textual.app import App, ComposeResult
    from textual.containers import Vertical
    from textual.widgets import Footer, Input, OptionList, RichLog
    from textual.widgets.option_list import Option

    class SuperInterviewerTui(App[None]):
        CSS = """
        Screen {
            layout: vertical;
        }

        #main {
            height: 1fr;
        }

        #log {
            height: 1fr;
            border: solid $primary;
        }

        #command-panel {
            height: auto;
            max-height: 10;
            border: solid $accent;
            display: none;
        }

        #input {
            dock: bottom;
        }
        """

        BINDINGS = [("escape", "hide_panel", "关闭命令面板"), ("ctrl+c", "quit", "退出")]

        def __init__(self, controller: CliSessionController) -> None:
            super().__init__()
            self._controller = controller
            self._panel_options: tuple[CommandOption, ...] = ()
            self._command_by_option_id: dict[str, str] = {}

        def compose(self) -> ComposeResult:
            with Vertical(id="main"):
                yield RichLog(id="log", wrap=True, markup=False)
                yield OptionList(id="command-panel")
            yield Input(placeholder="输入命令；输入 / 打开命令面板", id="input")
            yield Footer()

        def on_mount(self) -> None:
            initial = self._controller.initial_render()
            if initial:
                self._write(initial)
            self.query_one("#input", Input).focus()

        @on(Input.Changed, "#input")
        def handle_input_changed(self, event: Input.Changed) -> None:
            if event.value.strip() == "/":
                self._show_panel()

        @on(Input.Submitted, "#input")
        def handle_input_submitted(self, event: Input.Submitted) -> None:
            raw_text = event.value.strip()
            self.query_one("#input", Input).clear()
            if not raw_text:
                return
            if raw_text == "/":
                self._show_panel()
                return
            if raw_text == "/help":
                self._write(render_command_help(self._current_options()))
                return
            if raw_text.startswith("/") and suggest_command(raw_text, self._current_options()) is None:
                self._write(render_unknown_command(raw_text, self._current_options()))
                return
            self._execute(raw_text)

        def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
            option = getattr(event, "option", None)
            option_id = getattr(option, "id", None) or getattr(event, "option_id", None)
            if not isinstance(option_id, str):
                return
            command = self._command_by_option_id.get(option_id)
            if command is None:
                return
            self._hide_panel()
            self.query_one("#input", Input).clear()
            self._execute(command)

        def action_hide_panel(self) -> None:
            self._hide_panel()
            self.query_one("#input", Input).focus()

        def _execute(self, raw_text: str) -> None:
            rendered, should_exit = self._controller.handle_input(raw_text)
            if rendered:
                self._write(rendered)
            if should_exit:
                self.exit()

        def _show_panel(self) -> None:
            panel = self.query_one("#command-panel", OptionList)
            clear_options = getattr(panel, "clear_options", None)
            if callable(clear_options):
                clear_options()
            else:
                clear = getattr(panel, "clear")
                clear()
            self._panel_options = self._current_options()
            self._command_by_option_id = {}
            for index, option in enumerate(self._panel_options):
                option_id = f"command-{index}"
                self._command_by_option_id[option_id] = option.command
                description = "" if option.description is None else f"  {option.description}"
                panel.add_option(Option(f"{option.command}  {option.label}{description}", id=option_id))
            if self._panel_options:
                panel.highlighted = 0
            panel.display = True
            panel.focus()

        def _hide_panel(self) -> None:
            self.query_one("#command-panel", OptionList).display = False

        def _current_options(self) -> tuple[CommandOption, ...]:
            return build_command_options(
                self._controller.current_view,
                collecting_answer=self._controller.is_collecting_answer,
            )

        def _write(self, text: str) -> None:
            self.query_one("#log", RichLog).write(text)

    return SuperInterviewerTui(controller)
