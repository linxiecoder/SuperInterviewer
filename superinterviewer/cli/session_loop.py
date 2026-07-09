from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, TextIO, assert_never
from uuid import uuid4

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
from superinterviewer.local_documents import (
    LocalDocument,
    LocalDocumentLibrary,
    build_material_fragment_cache,
    scan_local_document_library,
)
from superinterviewer.runtime.command_router import JsonObject, JsonValue, RawCommand as RuntimeRawCommand
from superinterviewer.runtime.runtime import SuperInterviewerRuntime
from superinterviewer.story_library import story_library_menu_entries


_ANSWER_TOKEN = "/answer"
_SEND_TOKEN = "/send"
_CANCEL_TOKEN = "/cancel"
_SWITCH_MODE_TOKEN = "/switch_mode"
_REPEAT_TOKENS = frozenset(("/repeat", "repeat_answer", "重复回答"))
_COLLECTING_CONTROL_TOKENS = frozenset(("/answer", "/menu", "/done", "/exit", "/report", "/follow_up", "/coverage"))
_START_TOKENS = frozenset(("1", "start", "new", "/new", "开始新模拟"))
_HISTORY_TOKENS = frozenset(("2", "history", "/history", "继续进行中的历史模拟"))
_STORY_LIBRARY_TOKENS = frozenset(("3", "story", "story library", "故事库"))


@dataclass(frozen=True, slots=True)
class _CreationSelection:
    library: LocalDocumentLibrary
    step: str
    default_persona_id: str
    resume: LocalDocument | None = None
    job: LocalDocument | None = None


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


def run_cli_step(raw_text: str, *, runtime: SuperInterviewerRuntime, submit_answer: bool = False) -> str:
    """Render one parsed CLI command through the real runtime boundary."""
    return _run_cli_step(raw_text, runtime=runtime, submit_answer=submit_answer, session_id=None)


def _run_cli_step(
    raw_text: str,
    *,
    runtime: SuperInterviewerRuntime,
    submit_answer: bool = False,
    session_id: str | None = None,
) -> str:
    raw_command = parse_raw_command(raw_text, submit_answer=submit_answer)
    runtime_command = _runtime_raw_command(raw_command)
    if session_id is not None and runtime_command.get("intent") != "create_session":
        payload = runtime_command.get("payload")
        if not isinstance(payload, dict):
            payload = {}
            runtime_command["payload"] = payload
        payload.setdefault("session_id", session_id)
    return render_menu(runtime.handle_raw_command(runtime_command))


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


def run_session_loop(
    runtime: SuperInterviewerRuntime,
    *,
    input_stream: TextIO,
    output_stream: TextIO,
    workspace_root: str | Path | None = None,
    history_reader: SessionHistoryReader | None = None,
) -> None:
    """Read commands until /exit and render each real runtime response."""
    answer_lines: list[str] | None = None
    creation: _CreationSelection | None = None
    history_entries: tuple[SessionHistoryEntry, ...] | None = None
    switching_persona = False
    active_session_id: str | None = None
    active_persona_id: str | None = None
    workspace = None if workspace_root is None else Path(workspace_root)
    if workspace is not None:
        output_stream.write(_render_workspace_menu(workspace))
        output_stream.write("\n")
    for raw_line in input_stream:
        raw_text = raw_line.rstrip("\n")
        normalized = raw_text.strip().lower()
        if answer_lines is not None:
            if normalized == _SEND_TOKEN:
                answer_text = "\n".join(answer_lines)
                if answer_text.strip() == "":
                    output_stream.write("回答为空，继续输入或使用 /cancel 取消。")
                else:
                    output_stream.write(_run_cli_step(answer_text, runtime=runtime, submit_answer=True, session_id=active_session_id))
                    answer_lines = None
            elif normalized == _CANCEL_TOKEN:
                answer_lines = None
                output_stream.write("已取消回答收集。")
            elif normalized in _COLLECTING_CONTROL_TOKENS:
                output_stream.write("回答收集中：请先 /send 提交或 /cancel 取消。")
            else:
                answer_lines.append(raw_text)
                output_stream.write(f"已记录回答第 {len(answer_lines)} 行。")
        elif creation is not None and workspace is not None:
            creation, rendered, created_session_id, created_persona_id = _advance_creation(raw_text, creation, workspace, runtime)
            if created_session_id is not None:
                active_session_id = created_session_id
                active_persona_id = created_persona_id
            output_stream.write(rendered)
        elif history_entries is not None:
            if _is_cancel(raw_text):
                history_entries = None
                output_stream.write("已取消历史会话选择，返回菜单。")
            else:
                entry = _pick_history_entry(raw_text, history_entries)
                if entry is None:
                    output_stream.write(_render_history_retry(history_entries))
                elif entry.status != "in_progress":
                    output_stream.write(f"该会话状态为 {entry.status}，不能继续模拟。")
                else:
                    active_session_id = entry.session_id
                    active_persona_id = entry.persona_id
                    history_entries = None
                    output_stream.write(_run_cli_step("/menu", runtime=runtime, session_id=active_session_id))
        elif switching_persona and workspace is not None:
            persona_id = pick_persona(raw_text, load_default_persona(workspace))
            if persona_id is None:
                output_stream.write("\n".join(("人设编号无效。", render_persona_choices(load_default_persona(workspace)))))
            else:
                save_default_persona(workspace, persona_id)
                switching_persona = False
                output_stream.write(f"已保存默认面试官人设：{persona_description(persona_id)}")
        elif normalized == _ANSWER_TOKEN:
            answer_lines = []
            output_stream.write("进入回答收集，输入 /send 提交、/cancel 取消。")
        elif normalized == _SWITCH_MODE_TOKEN:
            if workspace is None:
                output_stream.write("未配置 workspace，无法保存默认人设。")
            elif active_session_id is not None:
                output_stream.write(f"当前会话人设已锁定：{persona_description(active_persona_id)}")
            else:
                switching_persona = True
                output_stream.write(render_persona_choices(load_default_persona(workspace)))
        elif normalized in _REPEAT_TOKENS:
            output_stream.write("保留当前问题，请输入 /answer 重新回答；本轮会保存为新的回答记录。")
        elif workspace is not None and normalized in _START_TOKENS:
            creation, rendered = _start_creation(workspace)
            output_stream.write(rendered)
        elif workspace is not None and normalized in _HISTORY_TOKENS:
            if active_session_id is not None:
                output_stream.write("活跃模拟期间不能打开其他历史模拟。")
            elif history_reader is None:
                output_stream.write("未配置历史会话读取器。")
            else:
                entries = history_reader.list_sessions()
                history_entries = entries if entries else None
                output_stream.write(_render_history_entries(entries))
        elif workspace is not None and normalized in _STORY_LIBRARY_TOKENS:
            output_stream.write(_render_story_library_menu())
        else:
            try:
                output_stream.write(_run_cli_step(raw_text, runtime=runtime, session_id=active_session_id))
            except ParseError as error:
                output_stream.write(f"输入无法识别: {error}")
        output_stream.write("\n")
        if answer_lines is None and normalized == "/exit":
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


def _render_story_library_menu() -> str:
    return "\n".join(("故事库", *(f"- {entry}" for entry in story_library_menu_entries())))


def _render_history_entries(entries: tuple[SessionHistoryEntry, ...]) -> str:
    if not entries:
        return "暂无历史模拟。"
    lines = ["历史模拟面试列表", "输入编号继续 in_progress 会话，或输入 /cancel 取消。"]
    for index, entry in enumerate(entries, start=1):
        lines.append(
            f"{index}. {entry.title} | 简历: {entry.resume} | 岗位: {entry.job} | 日期: {entry.date} | 创建: {entry.created_at} | 更新: {entry.updated_at} | 状态: {entry.status}"
        )
    return "\n".join(lines)


def _render_history_retry(entries: tuple[SessionHistoryEntry, ...]) -> str:
    return "\n".join(("历史会话编号无效。", _render_history_entries(entries)))


def _pick_history_entry(raw_text: str, entries: tuple[SessionHistoryEntry, ...]) -> SessionHistoryEntry | None:
    normalized = raw_text.strip().lower()
    try:
        index = int(normalized)
    except ValueError:
        return None
    if index < 1 or index > len(entries):
        return None
    return entries[index - 1]


def _is_cancel(raw_text: str) -> bool:
    return raw_text.strip().lower() in {"/cancel", "cancel", "q"}


def _start_creation(workspace: Path) -> tuple[_CreationSelection | None, str]:
    library = scan_local_document_library(workspace)
    if not library.resumes or not library.jobs:
        return None, _render_library_blocker(workspace, library)
    selection = _CreationSelection(library=library, step="resume", default_persona_id=load_default_persona(workspace))
    return selection, _render_document_choices("选择简历", library.resumes, library)


def _advance_creation(
    raw_text: str,
    selection: _CreationSelection,
    workspace: Path,
    runtime: SuperInterviewerRuntime,
) -> tuple[_CreationSelection | None, str, str | None, str | None]:
    normalized = raw_text.strip().lower()
    if normalized in {"/cancel", "cancel", "q"}:
        return None, "已取消创建模拟，返回菜单。", None, None

    if selection.step == "resume":
        resume = _pick_document(raw_text, selection.library.resumes)
        if resume is None:
            return selection, _render_retry("简历编号无效", "选择简历", selection.library.resumes, selection.library), None, None
        next_selection = _CreationSelection(selection.library, "job", selection.default_persona_id, resume=resume)
        return next_selection, _render_document_choices("选择岗位", selection.library.jobs, selection.library), None, None

    if selection.step == "job":
        if normalized == "" and len(selection.library.jobs) == 1:
            job = selection.library.jobs[0]
            if selection.resume is None:
                return None, "创建模拟失败：缺少已选择的简历。", None, None
            rendered, session_id = _create_guided_session(
                workspace,
                runtime,
                selection.resume,
                job,
                selection.default_persona_id,
            )
            return None, rendered, session_id, selection.default_persona_id
        job = _pick_document(raw_text, selection.library.jobs)
        if job is None:
            return selection, _render_retry("岗位编号无效", "选择岗位", selection.library.jobs, selection.library), None, None
        next_selection = _CreationSelection(selection.library, "persona", selection.default_persona_id, resume=selection.resume, job=job)
        return next_selection, render_persona_choices(selection.default_persona_id), None, None

    if selection.step == "persona":
        persona_id = pick_persona(raw_text, selection.default_persona_id)
        if persona_id is None:
            return selection, "\n".join(("persona 编号无效。", render_persona_choices(selection.default_persona_id))), None, None
        if selection.resume is None or selection.job is None:
            return None, "创建模拟失败：缺少已选择的简历或岗位。", None, None
        rendered, session_id = _create_guided_session(workspace, runtime, selection.resume, selection.job, persona_id)
        return None, rendered, session_id, persona_id

    return None, "创建模拟失败：未知选择步骤。", None, None


def _render_document_choices(
    title: str,
    documents: tuple[LocalDocument, ...],
    library: LocalDocumentLibrary,
) -> str:
    lines = [title, "输入编号选择，或输入 /cancel 取消。"]
    for index, document in enumerate(documents, start=1):
        lines.append(f"{index}. {document.title} ({document.source_id})")
    lines.extend(_invalid_document_lines(library))
    return "\n".join(lines)


def _render_retry(reason: str, title: str, documents: tuple[LocalDocument, ...], library: LocalDocumentLibrary) -> str:
    return "\n".join((f"{reason}。", _render_document_choices(title, documents, library)))


def _render_library_blocker(workspace: Path, library: LocalDocumentLibrary) -> str:
    lines = ["无法创建模拟：缺少可选择的 Markdown 资料。"]
    if not library.resumes:
        lines.append(f"请在 {workspace / 'resumes'} 创建包含 frontmatter.id 和 frontmatter.title 的 .md 简历。")
    if not library.jobs:
        lines.append(f"请在 {workspace / 'jobs'} 创建包含 frontmatter.id 和 frontmatter.title 的 .md 岗位。")
    lines.extend(_invalid_document_lines(library))
    lines.append("已留在菜单。")
    return "\n".join(lines)


def _invalid_document_lines(library: LocalDocumentLibrary) -> list[str]:
    if not library.invalid_documents:
        return []
    lines = ["不可选择的文件："]
    for item in library.invalid_documents:
        lines.append(f"- {item.path}: {item.reason}")
    return lines


def _pick_document(raw_text: str, documents: tuple[LocalDocument, ...]) -> LocalDocument | None:
    try:
        index = int(raw_text.strip())
    except ValueError:
        return None
    if index < 1 or index > len(documents):
        return None
    return documents[index - 1]


def _create_guided_session(
    workspace: Path,
    runtime: SuperInterviewerRuntime,
    resume: LocalDocument,
    job: LocalDocument,
    persona_id: str,
) -> tuple[str, str]:
    session_id = f"session_{uuid4().hex}"
    cache = build_material_fragment_cache(workspace, session_id, resume, job)
    payload: JsonObject = {
        "session_id": session_id,
        "resume_id": resume.source_id,
        "job_id": job.source_id,
        "persona_id": persona_id,
        "resume_title": resume.title,
        "job_title": job.title,
        "material_fragment_cache_path": str(cache.path),
        "initial_coverage": _initial_coverage(cache.source_refs()),
        "source_refs": cache.source_refs(),
    }
    view = runtime.handle_raw_command(
        {"raw_text": f"{resume.source_id} {job.source_id} {persona_id}", "intent": "create_session", "payload": payload}
    )
    return render_menu(view), session_id


def _initial_coverage(source_refs: list[JsonObject]) -> list[JsonObject]:
    return [
        {
            "coverage_id": "coverage_001",
            "name": "简历岗位匹配项目经验",
            "weight": 0.4,
            "status": "new",
            "evidence_refs": source_refs,
        },
        {
            "coverage_id": "coverage_002",
            "name": "系统设计与技术深度",
            "weight": 0.35,
            "status": "new",
            "evidence_refs": source_refs,
        },
        {
            "coverage_id": "coverage_003",
            "name": "工程化交付与业务判断",
            "weight": 0.25,
            "status": "new",
            "evidence_refs": source_refs,
        },
    ]
