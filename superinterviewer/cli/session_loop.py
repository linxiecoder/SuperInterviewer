from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Protocol, TextIO, assert_never

from superinterviewer.cli.command_panel import build_command_options, render_command_help, render_unknown_command
from superinterviewer.cli.guided_creation import (
    CreationSelection,
    advance_creation,
    render_story_library_menu,
    start_creation,
)
from superinterviewer.cli.history_menu import (
    SessionHistoryEntry,
    SessionHistoryReader,
    pick_history_entry,
    render_history_entries,
    render_history_retry,
)
from superinterviewer.cli.parser import JsonValue as ParsedJsonValue
from superinterviewer.cli.parser import ParseError, RawCommand as ParsedRawCommand, parse_raw_command
from superinterviewer.cli.personas import (
    load_default_persona,
    persona_description,
    pick_persona,
    render_persona_choices,
    save_default_persona,
)
from superinterviewer.cli.renderer import render_menu
from superinterviewer.cli.view_model import CliViewModel
from superinterviewer.runtime.command_router import JsonObject, JsonValue, RawCommand as RuntimeRawCommand

if TYPE_CHECKING:
    from superinterviewer.runtime.runtime import SuperInterviewerRuntime


_ANSWER_TOKEN = "/answer"
_SEND_TOKEN = "/send"
_CANCEL_TOKEN = "/cancel"
_HELP_TOKEN = "/help"
_SWITCH_MODE_TOKEN = "/switch_mode"
_REPEAT_TOKENS = frozenset(("/repeat", "repeat_answer", "重复回答"))
_COLLECTING_CONTROL_TOKENS = frozenset(("/answer", "/menu", "/done", "/exit", "/report", "/follow_up", "/coverage"))
_START_TOKENS = frozenset(("1", "start", "new", "/new", "开始新模拟"))
_HISTORY_TOKENS = frozenset(("2", "history", "/history", "继续进行中的历史模拟"))
_STORY_LIBRARY_TOKENS = frozenset(("3", "story", "story library", "故事库"))


class CliRuntime(Protocol):
    def handle_raw_command(self, raw: RuntimeRawCommand) -> CliViewModel: ...


def run_cli_step(raw_text: str, *, runtime: CliRuntime, submit_answer: bool = False) -> str:
    """Render one parsed CLI command through the real runtime boundary."""
    return _run_cli_step(raw_text, runtime=runtime, submit_answer=submit_answer, session_id=None)


def _run_cli_view(
    raw_text: str,
    *,
    runtime: CliRuntime,
    submit_answer: bool = False,
    session_id: str | None = None,
) -> CliViewModel:
    raw_command = parse_raw_command(raw_text, submit_answer=submit_answer)
    runtime_command = _runtime_raw_command(raw_command)
    if session_id is not None and runtime_command.get("intent") != "create_session":
        payload = runtime_command.get("payload")
        if not isinstance(payload, dict):
            payload = {}
            runtime_command["payload"] = payload
        payload.setdefault("session_id", session_id)
    return runtime.handle_raw_command(runtime_command)


def _run_cli_step(
    raw_text: str,
    *,
    runtime: CliRuntime,
    submit_answer: bool = False,
    session_id: str | None = None,
) -> str:
    return render_menu(_run_cli_view(raw_text, runtime=runtime, submit_answer=submit_answer, session_id=session_id))


def _runtime_raw_command(raw_command: ParsedRawCommand) -> JsonObject:
    runtime_command: JsonObject = {"raw_text": raw_command["raw_text"], "intent": raw_command["intent"]}
    if "payload" in raw_command:
        runtime_command["payload"] = _runtime_json(raw_command["payload"])
    return runtime_command


def _runtime_json(value: ParsedJsonValue) -> JsonValue:
    match value:
        case None | bool() | int() | float() | str():
            return value
        case list() as items:
            return [_runtime_json(item) for item in items]
        case dict() as data:
            return {key: _runtime_json(child) for key, child in data.items()}
        case unreachable:
            assert_never(unreachable)


class CliSessionController:
    def __init__(
        self,
        runtime: CliRuntime,
        *,
        workspace_root: str | Path | None = None,
        history_reader: SessionHistoryReader | None = None,
    ) -> None:
        self._runtime = runtime
        self._workspace = None if workspace_root is None else Path(workspace_root)
        self._history_reader = history_reader
        self._answer_lines: list[str] | None = None
        self._creation: CreationSelection | None = None
        self._history_entries: tuple[SessionHistoryEntry, ...] | None = None
        self._switching_persona = False
        self._active_session_id: str | None = None
        self._active_persona_id: str | None = None
        self._current_view: CliViewModel | None = None

    @property
    def current_view(self) -> CliViewModel | None:
        return self._current_view

    @property
    def is_collecting_answer(self) -> bool:
        return self._answer_lines is not None

    @property
    def command_options(self):
        return build_command_options(self._current_view, collecting_answer=self.is_collecting_answer)

    def initial_render(self) -> str:
        if self._workspace is None:
            return ""
        return _render_workspace_menu(self._workspace)

    def handle_input(self, raw_text: str) -> tuple[str, bool]:
        normalized = raw_text.strip().lower()
        rendered = self._handle_input(raw_text, normalized)
        return rendered, self._answer_lines is None and normalized == _EXIT_TOKEN

    def _handle_input(self, raw_text: str, normalized: str) -> str:
        if normalized == _HELP_TOKEN:
            return render_command_help(self.command_options)
        if self._answer_lines is not None:
            if normalized == _SEND_TOKEN:
                answer_text = "\n".join(self._answer_lines)
                if answer_text.strip() == "":
                    return "回答为空，继续输入或使用 /cancel 取消。"
                self._answer_lines = None
                return self._run_runtime_command(answer_text, submit_answer=True)
            if normalized == _CANCEL_TOKEN:
                self._answer_lines = None
                return "已取消回答收集。"
            if normalized in _COLLECTING_CONTROL_TOKENS:
                return "回答收集中：请先 /send 提交或 /cancel 取消。"
            self._answer_lines.append(raw_text)
            return f"已记录回答第 {len(self._answer_lines)} 行。"
        if self._creation is not None and self._workspace is not None:
            self._creation, rendered, created_session_id, created_persona_id = advance_creation(raw_text, self._creation, self._workspace, self._runtime)
            if created_session_id is not None:
                self._active_session_id = created_session_id
                self._active_persona_id = created_persona_id
            return rendered
        if self._history_entries is not None:
            if _is_cancel(raw_text):
                self._history_entries = None
                return "已取消历史会话选择，返回菜单。"
            entry = pick_history_entry(raw_text, self._history_entries)
            if entry is None:
                return render_history_retry(self._history_entries)
            if entry.status != "in_progress":
                return f"该会话状态为 {entry.status}，不能继续模拟。"
            self._active_session_id = entry.session_id
            self._active_persona_id = entry.persona_id
            self._history_entries = None
            return self._run_runtime_command("/menu")
        if self._switching_persona and self._workspace is not None:
            persona_id = pick_persona(raw_text, load_default_persona(self._workspace))
            if persona_id is None:
                return "\n".join(("人设编号无效。", render_persona_choices(load_default_persona(self._workspace))))
            save_default_persona(self._workspace, persona_id)
            self._switching_persona = False
            return f"已保存默认面试官人设：{persona_description(persona_id)}"
        if normalized == _ANSWER_TOKEN:
            self._answer_lines = []
            return "进入回答收集，输入 /send 提交、/cancel 取消。"
        if normalized == _SWITCH_MODE_TOKEN:
            if self._workspace is None:
                return "未配置 workspace，无法保存默认人设。"
            if self._active_session_id is not None:
                return f"当前会话人设已锁定：{persona_description(self._active_persona_id)}"
            self._switching_persona = True
            return render_persona_choices(load_default_persona(self._workspace))
        if normalized in _REPEAT_TOKENS:
            return "保留当前问题，请输入 /answer 重新回答；本轮会保存为新的回答记录。"
        if self._workspace is not None and normalized in _START_TOKENS:
            self._creation, rendered = start_creation(self._workspace)
            return rendered
        if self._workspace is not None and normalized in _HISTORY_TOKENS:
            if self._active_session_id is not None:
                return "活跃模拟期间不能打开其他历史模拟。"
            if self._history_reader is None:
                return "未配置历史会话读取器。"
            entries = self._history_reader.list_sessions()
            self._history_entries = entries if entries else None
            return render_history_entries(entries)
        if self._workspace is not None and normalized in _STORY_LIBRARY_TOKENS:
            return render_story_library_menu()
        try:
            return self._run_runtime_command(raw_text)
        except ParseError as error:
            if normalized.startswith("/"):
                return render_unknown_command(raw_text, self.command_options)
            return f"输入无法识别: {error}。输入 / 打开命令面板，或输入 /help 查看可用命令。"

    def _run_runtime_command(self, raw_text: str, *, submit_answer: bool = False) -> str:
        self._current_view = _run_cli_view(
            raw_text,
            runtime=self._runtime,
            submit_answer=submit_answer,
            session_id=self._active_session_id,
        )
        return render_menu(self._current_view)


_EXIT_TOKEN = "/exit"


def run_session_loop(
    runtime: CliRuntime,
    *,
    input_stream: TextIO,
    output_stream: TextIO,
    workspace_root: str | Path | None = None,
    history_reader: SessionHistoryReader | None = None,
) -> None:
    """Read commands until /exit and render each real runtime response."""
    controller = CliSessionController(runtime, workspace_root=workspace_root, history_reader=history_reader)
    initial = controller.initial_render()
    if initial:
        output_stream.write(initial)
        output_stream.write("\n")
    for raw_line in input_stream:
        rendered, should_exit = controller.handle_input(raw_line.rstrip("\n"))
        output_stream.write(rendered)
        output_stream.write("\n")
        if should_exit:
            return


def _render_workspace_menu(workspace: Path) -> str:
    return "\n".join(
        (
            "SuperInterviewer CLI 工作台",
            f"资料库: {workspace}",
            "1. 开始新模拟",
            "2. 继续进行中的历史模拟",
            "3. 故事库",
            "4. 退出",
        )
    )


def _is_cancel(raw_text: str) -> bool:
    return raw_text.strip().lower() in {"/cancel", "cancel", "q"}
