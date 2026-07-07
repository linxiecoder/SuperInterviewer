from __future__ import annotations

from typing import TextIO, assert_never

from superinterviewer.cli.parser import JsonValue as ParsedJsonValue
from superinterviewer.cli.parser import ParseError, RawCommand as ParsedRawCommand, parse_raw_command
from superinterviewer.cli.renderer import render_menu
from superinterviewer.runtime.command_router import JsonObject, JsonValue, RawCommand as RuntimeRawCommand
from superinterviewer.runtime.runtime import SuperInterviewerRuntime


_ANSWER_TOKEN = "/answer"
_SEND_TOKEN = "/send"
_CANCEL_TOKEN = "/cancel"
_COLLECTING_CONTROL_TOKENS = frozenset(("/answer", "/menu", "/done", "/exit", "/report"))


def run_cli_step(raw_text: str, *, runtime: SuperInterviewerRuntime, submit_answer: bool = False) -> str:
    """Render one parsed CLI command through the real runtime boundary."""
    raw_command = parse_raw_command(raw_text, submit_answer=submit_answer)
    return render_menu(runtime.handle_raw_command(_runtime_raw_command(raw_command)))


def _runtime_raw_command(raw_command: ParsedRawCommand) -> RuntimeRawCommand:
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


def run_session_loop(runtime: SuperInterviewerRuntime, *, input_stream: TextIO, output_stream: TextIO) -> None:
    """Read commands until /exit and render each real runtime response."""
    answer_lines: list[str] | None = None
    for raw_line in input_stream:
        raw_text = raw_line.rstrip("\n")
        normalized = raw_text.strip().lower()
        if answer_lines is not None:
            if normalized == _SEND_TOKEN:
                answer_text = "\n".join(answer_lines)
                if answer_text.strip() == "":
                    output_stream.write("回答为空，继续输入或使用 /cancel 取消。")
                else:
                    output_stream.write(run_cli_step(answer_text, runtime=runtime, submit_answer=True))
                    answer_lines = None
            elif normalized == _CANCEL_TOKEN:
                answer_lines = None
                output_stream.write("已取消回答收集。")
            elif normalized in _COLLECTING_CONTROL_TOKENS:
                output_stream.write("回答收集中：请先 /send 提交或 /cancel 取消。")
            else:
                answer_lines.append(raw_text)
                output_stream.write(f"已记录回答第 {len(answer_lines)} 行。")
        elif normalized == _ANSWER_TOKEN:
            answer_lines = []
            output_stream.write("进入回答收集，输入 /send 提交、/cancel 取消。")
        else:
            try:
                output_stream.write(run_cli_step(raw_text, runtime=runtime))
            except ParseError as error:
                output_stream.write(f"输入无法识别: {error}")
        output_stream.write("\n")
        if answer_lines is None and normalized == "/exit":
            return
