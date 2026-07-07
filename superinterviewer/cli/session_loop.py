from __future__ import annotations

from typing import TextIO

from superinterviewer.cli.parser import ParseError, parse_raw_command
from superinterviewer.cli.renderer import render_menu
from superinterviewer.runtime.runtime import SuperInterviewerRuntime


def run_cli_step(raw_text: str, *, runtime: SuperInterviewerRuntime, submit_answer: bool = False) -> str:
    """Render one parsed CLI command through the real runtime boundary."""
    raw_command = parse_raw_command(raw_text, submit_answer=submit_answer)
    return render_menu(runtime.handle_raw_command(raw_command))


def run_session_loop(runtime: SuperInterviewerRuntime, *, input_stream: TextIO, output_stream: TextIO) -> None:
    """Read commands until /exit and render each real runtime response."""
    for raw_line in input_stream:
        raw_text = raw_line.rstrip("\n")
        try:
            output_stream.write(run_cli_step(raw_text, runtime=runtime))
        except ParseError as error:
            output_stream.write(f"输入无法识别: {error}")
        output_stream.write("\n")
        if raw_text.strip().lower() == "/exit":
            return
