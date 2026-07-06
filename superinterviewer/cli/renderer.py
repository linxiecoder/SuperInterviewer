from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal, TypeAlias, assert_never

from superinterviewer.cli.fake_runtime import CliViewModel, JsonObject, JsonValue


LifecycleState: TypeAlias = Literal["in_progress", "pending_report", "completed"] | None
BlockingIssue: TypeAlias = Literal["fact_conflict"] | None

FORBIDDEN_FIELD_NAMES: Final = frozenset({"event_type", "state_change", "DomainEvent", "hidden_chain_of_thought"})
FORBIDDEN_TEXT_MARKERS: Final = ("hidden_chain_of_thought", "完整简历正文", "完整回答正文", "完整故事卡片正文")
DEFAULT_ACTION_LABELS: Final[dict[str, str]] = {
    "answer": "回答当前问题",
    "follow_up": "继续追问",
    "repeat_answer": "重复回答",
    "select_coverage": "选择考点继续模拟",
    "end_session": "结束模拟",
    "generate_report": "生成报告",
    "deposit_story": "沉淀故事",
    "handle_conflict": "处理冲突",
    "view_evidence": "查看证据",
    "view_report": "查看报告",
    "view_story_library": "查看故事库",
    "view_history": "查看历史",
    "exit": "退出",
}


@dataclass(frozen=True, slots=True)
class RenderError(Exception):
    detail: str

    def __str__(self) -> str:
        return self.detail


def render_menu(view: CliViewModel) -> str:
    """Render a CliViewModel as one status-aware CLI menu screen."""
    _reject_forbidden(view, "")
    lines = _status_lines(view)
    actions = _actions_by_name(view)
    blocking_issue = _blocking_issue(view)
    if blocking_issue == "fact_conflict":
        _append_actions(lines, ("handle_conflict", "view_evidence", "end_session"), actions, DEFAULT_ACTION_LABELS)
        return "\n".join(lines)

    lifecycle_state = _lifecycle_state(view)
    match lifecycle_state:
        case None:
            lines.append("- 开始新模拟")
            _append_actions(lines, ("view_history", "view_story_library", "exit"), actions, {**DEFAULT_ACTION_LABELS, "view_history": "继续进行中的历史模拟"})
        case "in_progress":
            _append_current_question(lines, view)
            _append_feedback(lines, view)
            _append_actions(lines, ("answer", "follow_up", "repeat_answer", "select_coverage", "end_session", "exit"), actions, DEFAULT_ACTION_LABELS)
        case "pending_report":
            _append_actions(lines, ("view_history", "generate_report", "exit"), actions, DEFAULT_ACTION_LABELS)
        case "completed":
            _append_report(lines, view)
            _append_story_deposit(lines, view)
            _append_actions(lines, ("view_report", "deposit_story", "view_story_library", "exit"), actions, DEFAULT_ACTION_LABELS)
        case unreachable:
            assert_never(unreachable)
    return "\n".join(lines)


def _status_lines(view: CliViewModel) -> list[str]:
    lines = ["SuperInterviewer CLI"]
    message = _string_or_none(view.get("message"), "message")
    if message is not None:
        lines.append(f"消息: {message}")
    return lines


def _append_current_question(lines: list[str], view: CliViewModel) -> None:
    question = _object_or_none(view.get("current_question"), "current_question")
    if question is None:
        return
    text = _required_string(question, "question_text", "current_question")
    lines.append(f"回到当前问题: {text}")


def _append_feedback(lines: list[str], view: CliViewModel) -> None:
    feedback = _object_or_none(view.get("feedback_summary"), "feedback_summary")
    if feedback is None:
        return
    score = _object_or_none(feedback.get("score"), "feedback_summary.score")
    if score is None:
        lines.append("当前分析: 暂无评分")
        return
    total = score.get("weighted_total")
    lines.append(f"当前分析: 评分 {total}")


def _append_report(lines: list[str], view: CliViewModel) -> None:
    report_path = _string_or_none(view.get("report_path"), "report_path")
    if report_path is not None:
        lines.append(f"报告路径: {report_path}")


def _append_story_deposit(lines: list[str], view: CliViewModel) -> None:
    summary = _required_object(view.get("story_deposit_summary"), "story_deposit_summary")
    candidate_count = summary.get("candidate_count")
    lines.append(f"故事沉淀候选: {candidate_count}")


def _append_actions(lines: list[str], action_names: tuple[str, ...], actions: dict[str, JsonObject], fallback_labels: dict[str, str]) -> None:
    for action_name in action_names:
        action = actions.get(action_name)
        label = _action_label(action, fallback_labels[action_name])
        reason = _action_reason(action)
        lines.append(f"- {label}" if reason is None else f"- {label}: {reason}")


def _actions_by_name(view: CliViewModel) -> dict[str, JsonObject]:
    value = view.get("allowed_actions")
    match value:  # noqa: MATCH_OK
        case list() as actions:
            result: dict[str, JsonObject] = {}
            for action in actions:
                match action:  # noqa: MATCH_OK
                    case dict() as data:
                        action_name = data.get("action")
                        if isinstance(action_name, str):
                            result[action_name] = data
                    case _:
                        raise RenderError("allowed_actions item must be an object")
            return result
        case _:
            raise RenderError("allowed_actions must be a list")


def _action_label(action: JsonObject | None, fallback: str) -> str:
    if action is None:
        return fallback
    label = _string_or_none(action.get("label"), "allowed_actions.label")
    action_name = _string_or_none(action.get("action"), "allowed_actions.action")
    if label is None or label == action_name:
        return fallback
    return label


def _action_reason(action: JsonObject | None) -> str | None:
    if action is None:
        return None
    return _string_or_none(action.get("reason"), "allowed_actions.reason")


def _lifecycle_state(view: CliViewModel) -> LifecycleState:
    value = view.get("lifecycle_state")
    match value:  # noqa: MATCH_OK
        case None | "in_progress" | "pending_report" | "completed":
            return value
        case _:
            raise RenderError("lifecycle_state is not supported")


def _blocking_issue(view: CliViewModel) -> BlockingIssue:
    value = view.get("blocking_issue")
    match value:  # noqa: MATCH_OK
        case None | "fact_conflict":
            return value
        case _:
            raise RenderError("blocking_issue is not supported")


def _string_or_none(value: JsonValue | None, label: str) -> str | None:
    match value:  # noqa: MATCH_OK
        case None:
            return None
        case str() as text:
            return text
        case _:
            raise RenderError(f"{label} must be a string or null")


def _required_string(data: JsonObject, field: str, label: str) -> str:
    value = data.get(field)
    match value:  # noqa: MATCH_OK
        case str() as text if text:
            return text
        case _:
            raise RenderError(f"{label}.{field} must be a non-empty string")


def _object_or_none(value: JsonValue | None, label: str) -> JsonObject | None:
    match value:  # noqa: MATCH_OK
        case None:
            return None
        case dict() as data:
            return data
        case _:
            raise RenderError(f"{label} must be an object or null")


def _required_object(value: JsonValue | None, label: str) -> JsonObject:
    match value:  # noqa: MATCH_OK
        case dict() as data:
            return data
        case _:
            raise RenderError(f"{label} must be an object")


def _reject_forbidden(value: JsonValue, label: str) -> None:
    match value:  # noqa: MATCH_OK
        case dict() as data:
            for field, child in data.items():
                child_label = f"{label}.{field}" if label else field
                if field in FORBIDDEN_FIELD_NAMES:
                    raise RenderError(f"{child_label} is forbidden")
                _reject_forbidden(child, child_label)
        case list() as items:
            for index, item in enumerate(items):
                _reject_forbidden(item, f"{label}[{index}]")
        case str() as text:
            marker = _forbidden_text_marker(text)
            if marker is not None:
                raise RenderError(f"{label} contains forbidden content: {marker}")
        case None | bool() | int() | float():
            return


def _forbidden_text_marker(text: str) -> str | None:
    for marker in FORBIDDEN_TEXT_MARKERS:
        if marker in text and not text.startswith("未返回"):
            return marker
    return None
