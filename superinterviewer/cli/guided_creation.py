from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Protocol
from uuid import uuid4

from superinterviewer.cli.personas import load_default_persona, pick_persona, render_persona_choices
from superinterviewer.cli.renderer import render_menu
from superinterviewer.cli.view_model import CliViewModel, JsonObject, JsonValue
from superinterviewer.local_documents import (
    LocalDocument,
    LocalDocumentLibrary,
    MaterialFragment,
    build_material_fragment_cache,
    scan_local_document_library,
)
from superinterviewer.story_library import story_library_menu_entries


class GuidedCreationRuntime(Protocol):
    def handle_raw_command(self, raw: Mapping[str, JsonValue]) -> CliViewModel: ...


@dataclass(frozen=True, slots=True)
class CreationSelection:
    library: LocalDocumentLibrary
    step: str
    default_persona_id: str
    resume: LocalDocument | None = None
    job: LocalDocument | None = None


def render_story_library_menu() -> str:
    return "\n".join(("故事库", *(f"- {entry}" for entry in story_library_menu_entries())))


def start_creation(workspace: Path) -> tuple[CreationSelection | None, str]:
    library = scan_local_document_library(workspace)
    if not library.resumes or not library.jobs:
        return None, _render_library_blocker(workspace, library)
    selection = CreationSelection(library=library, step="resume", default_persona_id=load_default_persona(workspace))
    return selection, _render_document_choices("选择简历", library.resumes, library)


def advance_creation(
    raw_text: str,
    selection: CreationSelection,
    workspace: Path,
    runtime: GuidedCreationRuntime,
) -> tuple[CreationSelection | None, str, str | None, str | None]:
    normalized = raw_text.strip().lower()
    if normalized in {"/cancel", "cancel", "q"}:
        return None, "已取消创建模拟，返回菜单。", None, None

    if selection.step == "resume":
        resume = _pick_document(raw_text, selection.library.resumes)
        if resume is None:
            return selection, _render_retry("简历编号无效", "选择简历", selection.library.resumes, selection.library), None, None
        next_selection = CreationSelection(selection.library, "job", selection.default_persona_id, resume=resume)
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
        next_selection = CreationSelection(selection.library, "persona", selection.default_persona_id, resume=selection.resume, job=job)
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
    runtime: GuidedCreationRuntime,
    resume: LocalDocument,
    job: LocalDocument,
    persona_id: str,
) -> tuple[str, str]:
    session_id = f"session_{uuid4().hex}"
    cache = build_material_fragment_cache(workspace, session_id, resume, job)
    source_refs: list[JsonValue] = [_material_fragment_source_ref(fragment) for fragment in cache.fragments]
    payload: JsonObject = {
        "session_id": session_id,
        "resume_id": resume.source_id,
        "job_id": job.source_id,
        "persona_id": persona_id,
        "resume_title": resume.title,
        "job_title": job.title,
        "material_fragment_cache_path": str(cache.path),
        "initial_coverage": _initial_coverage(source_refs),
        "source_refs": source_refs,
    }
    view = runtime.handle_raw_command(
        {"raw_text": f"{resume.source_id} {job.source_id} {persona_id}", "intent": "create_session", "payload": payload}
    )
    return render_menu(view), session_id


def _material_fragment_source_ref(fragment: MaterialFragment) -> JsonObject:
    return {
        "source_type": fragment.source_type,
        "source_id": fragment.source_id,
        "path": str(fragment.path),
        "span": {"start": fragment.start_line, "end": fragment.end_line},
        "summary": fragment.summary,
    }


def _initial_coverage(source_refs: list[JsonValue]) -> list[JsonValue]:
    coverage: list[JsonValue] = []
    for coverage_id, name, weight in (
        ("coverage_001", "简历岗位匹配项目经验", 0.4),
        ("coverage_002", "系统设计与技术深度", 0.35),
        ("coverage_003", "工程化交付与业务判断", 0.25),
    ):
        coverage.append(
            {
                "coverage_id": coverage_id,
                "name": name,
                "weight": weight,
                "status": "new",
                "evidence_refs": list(source_refs),
            }
        )
    return coverage
