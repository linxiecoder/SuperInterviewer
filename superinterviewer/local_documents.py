from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal, TypeAlias

JsonValue: TypeAlias = None | bool | int | float | str | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
SourceType: TypeAlias = Literal["resume", "job"]

DOCUMENT_DIRS: Final[dict[SourceType, str]] = {"resume": "resumes", "job": "jobs"}
REQUIRED_FRONTMATTER_FIELDS: Final = ("id", "title")
FRAGMENT_CACHE_FILENAME: Final = "material_fragments.json"


@dataclass(frozen=True, slots=True)
class LocalDocument:
    source_type: SourceType
    source_id: str
    title: str
    path: Path
    frontmatter_end_line: int


@dataclass(frozen=True, slots=True)
class InvalidLocalDocument:
    source_type: SourceType
    path: Path
    reason: str


@dataclass(frozen=True, slots=True)
class LocalDocumentLibrary:
    resumes: tuple[LocalDocument, ...]
    jobs: tuple[LocalDocument, ...]
    invalid_documents: tuple[InvalidLocalDocument, ...]


@dataclass(frozen=True, slots=True)
class MaterialFragment:
    source_type: SourceType
    source_id: str
    path: Path
    start_line: int
    end_line: int
    summary: str

    def to_source_ref(self) -> JsonObject:
        return {
            "source_type": self.source_type,
            "source_id": self.source_id,
            "path": str(self.path),
            "span": {"start": self.start_line, "end": self.end_line},
            "summary": self.summary,
        }

    def to_dict(self) -> JsonObject:
        return {
            "source_type": self.source_type,
            "source_id": self.source_id,
            "path": str(self.path),
            "span": {"start": self.start_line, "end": self.end_line},
            "summary": self.summary,
        }


@dataclass(frozen=True, slots=True)
class MaterialFragmentCache:
    session_id: str
    path: Path
    fragments: tuple[MaterialFragment, ...]

    def source_refs(self) -> list[JsonObject]:
        return [fragment.to_source_ref() for fragment in self.fragments]


@dataclass(frozen=True, slots=True)
class LocalDocumentError(Exception):
    path: Path
    reason: str

    def __str__(self) -> str:
        return f"{self.path}: {self.reason}"


def scan_local_document_library(workspace_root: str | Path) -> LocalDocumentLibrary:
    workspace = Path(workspace_root)
    valid: dict[SourceType, list[LocalDocument]] = {"resume": [], "job": []}
    invalid: list[InvalidLocalDocument] = []

    for source_type, dirname in DOCUMENT_DIRS.items():
        directory = workspace / dirname
        if not directory.exists():
            continue
        for path in sorted(directory.glob("*.md")):
            try:
                valid[source_type].append(_read_document(path, source_type))
            except LocalDocumentError as error:
                invalid.append(InvalidLocalDocument(source_type, path, error.reason))

    resumes, duplicate_resume_errors = _reject_duplicate_ids(valid["resume"])
    jobs, duplicate_job_errors = _reject_duplicate_ids(valid["job"])
    invalid.extend(duplicate_resume_errors)
    invalid.extend(duplicate_job_errors)

    return LocalDocumentLibrary(tuple(resumes), tuple(jobs), tuple(invalid))


def build_material_fragment_cache(
    workspace_root: str | Path,
    session_id: str,
    resume: LocalDocument,
    job: LocalDocument,
) -> MaterialFragmentCache:
    workspace = Path(workspace_root)
    resume_fragments = _fragments_for_document(resume) or (_document_fallback_fragment(resume),)
    job_fragments = _fragments_for_document(job) or (_document_fallback_fragment(job),)
    fragments = resume_fragments + job_fragments

    cache_path = workspace / "sessions" / session_id / FRAGMENT_CACHE_FILENAME
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    payload: JsonObject = {
        "schema_version": "material_fragment_cache.v1",
        "session_id": session_id,
        "documents": [
            _document_summary(resume),
            _document_summary(job),
        ],
        "fragments": [fragment.to_dict() for fragment in fragments],
    }
    cache_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return MaterialFragmentCache(session_id, cache_path, fragments)


def _read_document(path: Path, source_type: SourceType) -> LocalDocument:
    metadata, frontmatter_end_line = _read_frontmatter(path)
    source_id = metadata.get("id", "").strip()
    title = metadata.get("title", "").strip()
    if source_id == "":
        raise LocalDocumentError(path, "frontmatter.id 缺失或为空")
    if title == "":
        raise LocalDocumentError(path, "frontmatter.title 缺失或为空")
    return LocalDocument(source_type, source_id, title, path.resolve(), frontmatter_end_line)


def _read_frontmatter(path: Path) -> tuple[dict[str, str], int]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise LocalDocumentError(path, "缺少 Markdown frontmatter")

    metadata: dict[str, str] = {}
    for index, line in enumerate(lines[1:], start=2):
        if line.strip() == "---":
            for field in REQUIRED_FRONTMATTER_FIELDS:
                metadata.setdefault(field, "")
            return metadata, index
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = _strip_frontmatter_value(value)
    raise LocalDocumentError(path, "frontmatter 未闭合")


def _strip_frontmatter_value(value: str) -> str:
    stripped = value.strip()
    if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in {"'", '"'}:
        return stripped[1:-1].strip()
    return stripped


def _reject_duplicate_ids(
    documents: list[LocalDocument],
) -> tuple[list[LocalDocument], list[InvalidLocalDocument]]:
    by_id: dict[str, list[LocalDocument]] = {}
    for document in documents:
        by_id.setdefault(document.source_id, []).append(document)

    accepted: list[LocalDocument] = []
    rejected: list[InvalidLocalDocument] = []
    for document in documents:
        duplicates = by_id[document.source_id]
        if len(duplicates) == 1:
            accepted.append(document)
        else:
            rejected.append(
                InvalidLocalDocument(
                    document.source_type,
                    document.path,
                    f"id 重复: {document.source_id}",
                )
            )
    return accepted, rejected


def _fragments_for_document(document: LocalDocument) -> tuple[MaterialFragment, ...]:
    lines = document.path.read_text(encoding="utf-8").splitlines()
    fragments: list[MaterialFragment] = []
    heading: str | None = None
    paragraph_start: int | None = None
    paragraph_lines: list[str] = []

    for line_number, line in enumerate(lines, start=1):
        if line_number <= document.frontmatter_end_line:
            continue
        stripped = line.strip()
        if stripped.startswith("#"):
            _append_paragraph_fragment(fragments, document, heading, paragraph_start, paragraph_lines, line_number - 1)
            heading = stripped.lstrip("#").strip() or None
            paragraph_start = None
            paragraph_lines = []
            continue
        if stripped == "":
            _append_paragraph_fragment(fragments, document, heading, paragraph_start, paragraph_lines, line_number - 1)
            paragraph_start = None
            paragraph_lines = []
            continue
        if paragraph_start is None:
            paragraph_start = line_number
        paragraph_lines.append(stripped)

    _append_paragraph_fragment(fragments, document, heading, paragraph_start, paragraph_lines, len(lines))
    return tuple(fragments)


def _append_paragraph_fragment(
    fragments: list[MaterialFragment],
    document: LocalDocument,
    heading: str | None,
    paragraph_start: int | None,
    paragraph_lines: list[str],
    end_line: int,
) -> None:
    if paragraph_start is None or not paragraph_lines:
        return
    fragments.append(
        MaterialFragment(
            source_type=document.source_type,
            source_id=document.source_id,
            path=document.path,
            start_line=paragraph_start,
            end_line=max(paragraph_start, end_line),
            summary=_fragment_summary(heading, paragraph_lines),
        )
    )


def _fragment_summary(heading: str | None, paragraph_lines: list[str]) -> str:
    text = " ".join(paragraph_lines).strip()
    if heading:
        text = f"{heading}: {text}"
    return text[:160] if len(text) > 160 else text


def _document_fallback_fragment(document: LocalDocument) -> MaterialFragment:
    return MaterialFragment(
        source_type=document.source_type,
        source_id=document.source_id,
        path=document.path,
        start_line=document.frontmatter_end_line,
        end_line=document.frontmatter_end_line,
        summary=f"{document.title}：未发现正文段落",
    )


def _document_summary(document: LocalDocument) -> JsonObject:
    return {
        "source_type": document.source_type,
        "source_id": document.source_id,
        "title": document.title,
        "path": str(document.path),
    }


__all__ = (
    "LocalDocument",
    "LocalDocumentError",
    "LocalDocumentLibrary",
    "InvalidLocalDocument",
    "MaterialFragment",
    "MaterialFragmentCache",
    "build_material_fragment_cache",
    "scan_local_document_library",
)
