from __future__ import annotations

from dataclasses import dataclass
from difflib import get_close_matches
from typing import Final

from superinterviewer.cli.view_model import CliViewModel, JsonObject, JsonValue


@dataclass(frozen=True, slots=True)
class CommandOption:
    command: str
    label: str
    description: str | None = None
    action: str | None = None


_ACTION_COMMANDS: Final[dict[str, tuple[str, str]]] = {
    "answer": ("/answer", "进入回答收集"),
    "follow_up": ("/follow_up", "继续追问当前考点"),
    "repeat_answer": ("/repeat", "重新回答当前问题"),
    "end_session": ("/done", "结束当前模拟"),
    "generate_report": ("/report", "生成训练报告"),
    "view_history": ("/history", "查看历史模拟"),
    "view_story_library": ("/story", "打开故事库"),
    "exit": ("/exit", "退出 CLI"),
}

_STATIC_COMMANDS: Final[tuple[CommandOption, ...]] = (
    CommandOption("/help", "帮助", "显示当前可用命令"),
)

_COLLECTING_COMMANDS: Final[tuple[CommandOption, ...]] = (
    CommandOption("/send", "提交回答", "提交已收集的多行回答"),
    CommandOption("/cancel", "取消回答", "放弃当前回答收集"),
)


def build_command_options(view: CliViewModel | None, *, collecting_answer: bool = False) -> tuple[CommandOption, ...]:
    """Build status-aware slash commands from the current CLI view model."""
    options: list[CommandOption] = list(_STATIC_COMMANDS)
    if collecting_answer:
        options.extend(_COLLECTING_COMMANDS)
    if view is None:
        options.extend(
            (
                CommandOption("/new", "开始新模拟", "从本地资料库创建模拟"),
                CommandOption("/history", "历史模拟", "继续进行中的历史模拟"),
                CommandOption("/story", "故事库", "查看故事库入口"),
                CommandOption("/exit", "退出 CLI", None, "exit"),
            )
        )
        return _dedupe(options)

    for action in _allowed_actions(view):
        action_name = _string_or_none(action.get("action"))
        if action_name is None:
            continue
        if action_name == "select_coverage":
            options.extend(_coverage_options(view, action))
            continue
        if action_name == "handle_conflict":
            options.extend(_conflict_options(view))
            continue
        command = _ACTION_COMMANDS.get(action_name)
        if command is None:
            continue
        slash, fallback = command
        options.append(
            CommandOption(
                slash,
                _action_label(action, fallback),
                _string_or_none(action.get("reason")),
                action_name,
            )
        )
    return _dedupe(options)


def filter_command_options(options: tuple[CommandOption, ...], prefix: str) -> tuple[CommandOption, ...]:
    normalized = prefix.strip().lower()
    if normalized in {"", "/"}:
        return options
    return tuple(option for option in options if option.command.lower().startswith(normalized))


def suggest_command(raw_text: str, options: tuple[CommandOption, ...]) -> str | None:
    normalized = raw_text.strip().lower()
    if not normalized.startswith("/"):
        return None
    commands = [option.command for option in options]
    matches = get_close_matches(normalized, [command.lower() for command in commands], n=1, cutoff=0.55)
    if not matches:
        return None
    matched = matches[0]
    for command in commands:
        if command.lower() == matched:
            return command
    return None


def render_command_help(options: tuple[CommandOption, ...]) -> str:
    lines = ["可用命令："]
    for option in options:
        suffix = "" if option.description is None else f" - {option.description}"
        lines.append(f"{option.command}  {option.label}{suffix}")
    lines.append("输入 / 打开命令面板，使用上下键选择，Enter 执行。")
    return "\n".join(lines)


def render_unknown_command(raw_text: str, options: tuple[CommandOption, ...]) -> str:
    suggestion = suggest_command(raw_text, options)
    if suggestion is not None:
        return f"未知命令: {raw_text.strip()}。Did you mean {suggestion}?"
    return f"输入无法识别: {raw_text.strip()}。输入 / 打开命令面板，或输入 /help 查看可用命令。"


def _allowed_actions(view: CliViewModel) -> tuple[JsonObject, ...]:
    value = view.get("allowed_actions")
    if not isinstance(value, list):
        return ()
    return tuple(action for action in value if isinstance(action, dict))


def _coverage_options(view: CliViewModel, action: JsonObject) -> tuple[CommandOption, ...]:
    panel = view.get("coverage_analysis")
    if not isinstance(panel, dict):
        return ()
    items = panel.get("items")
    if not isinstance(items, list):
        return ()
    options: list[CommandOption] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        coverage_id = _string_or_none(item.get("coverage_id"))
        name = _string_or_none(item.get("name"))
        if coverage_id is None or name is None:
            continue
        suggestion = _string_or_none(item.get("next_suggestion")) or _string_or_none(action.get("reason"))
        options.append(CommandOption(f"/coverage {coverage_id}", f"选择考点：{name}", suggestion, "select_coverage"))
    return tuple(options)


def _conflict_options(view: CliViewModel) -> tuple[CommandOption, ...]:
    conflict = view.get("conflict_resolution")
    if not isinstance(conflict, dict):
        return ()
    raw_options = conflict.get("options")
    if not isinstance(raw_options, list):
        return ()
    options: list[CommandOption] = []
    for item in raw_options:
        if not isinstance(item, dict):
            continue
        option_id = _string_or_none(item.get("option_id"))
        label = _string_or_none(item.get("label"))
        if option_id is None or label is None:
            continue
        reason = _string_or_none(item.get("recommendation_reason"))
        options.append(CommandOption(f"/{option_id}", label, reason, "handle_conflict"))
    return tuple(options)


def _action_label(action: JsonObject, fallback: str) -> str:
    label = _string_or_none(action.get("label"))
    action_name = _string_or_none(action.get("action"))
    if label is None or label == action_name:
        return fallback
    return label


def _string_or_none(value: JsonValue | None) -> str | None:
    return value if isinstance(value, str) and value else None


def _dedupe(options: list[CommandOption]) -> tuple[CommandOption, ...]:
    result: list[CommandOption] = []
    seen: set[str] = set()
    for option in options:
        key = option.command.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(option)
    return tuple(result)
