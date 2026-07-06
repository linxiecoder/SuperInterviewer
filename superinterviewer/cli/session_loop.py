from __future__ import annotations

from typing import Protocol

from superinterviewer.cli.fake_runtime import CliViewModel, handle_raw_command
from superinterviewer.cli.parser import RawCommand, parse_raw_command
from superinterviewer.cli.renderer import render_menu


class RuntimeHandler(Protocol):
    def __call__(self, raw: RawCommand) -> CliViewModel: ...


def run_cli_step(raw_text: str, *, submit_answer: bool = False, runtime: RuntimeHandler = handle_raw_command) -> str:
    """Temporary 7-1 smoke driver; 7-2 swaps the runtime dependency only."""
    raw_command = parse_raw_command(raw_text, submit_answer=submit_answer)
    return render_menu(runtime(raw_command))
