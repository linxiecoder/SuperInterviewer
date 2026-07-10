from __future__ import annotations

from typing import Protocol


class SessionHistoryEntry(Protocol):
    session_id: str
    title: str
    resume: str
    job: str
    date: str
    created_at: str
    updated_at: str
    status: str
    persona_id: str


class SessionHistoryReader(Protocol):
    def list_sessions(self) -> tuple[SessionHistoryEntry, ...]: ...


def render_history_entries(entries: tuple[SessionHistoryEntry, ...]) -> str:
    if not entries:
        return "暂无历史模拟。"
    lines = ["历史模拟面试列表", "输入编号继续 in_progress 会话，或输入 /cancel 取消。"]
    for index, entry in enumerate(entries, start=1):
        lines.append(
            f"{index}. {entry.title} | 简历: {entry.resume} | 岗位: {entry.job} | 日期: {entry.date} | 创建: {entry.created_at} | 更新: {entry.updated_at} | 状态: {entry.status}"
        )
    return "\n".join(lines)


def render_history_retry(entries: tuple[SessionHistoryEntry, ...]) -> str:
    return "\n".join(("历史会话编号无效。", render_history_entries(entries)))


def pick_history_entry(raw_text: str, entries: tuple[SessionHistoryEntry, ...]) -> SessionHistoryEntry | None:
    normalized = raw_text.strip().lower()
    try:
        index = int(normalized)
    except ValueError:
        return None
    if index < 1 or index > len(entries):
        return None
    return entries[index - 1]
