from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol

from superinterviewer.contracts.tool_validate import JsonObject, JsonValue, as_object, as_string
from superinterviewer.tools.errors import NativeToolError
from superinterviewer.tools.policy_engine import ToolRequest, ToolResult


class NativeToolHandler(Protocol):
    def __call__(self, request: ToolRequest) -> ToolResult: ...


class NativeToolAdapter:
    def __init__(self, handlers: Mapping[str, NativeToolHandler] | None = None) -> None:
        self._handlers = dict(handlers or _default_handlers())

    def execute(self, request: ToolRequest) -> ToolResult:
        tool_name = as_string(request.get("tool_name"))
        if tool_name is None:
            raise NativeToolError("missing_tool_name")
        handler = self._handlers.get(tool_name)
        if handler is None:
            raise NativeToolError("native_tool_not_registered")
        return handler(request)


def _default_handlers() -> dict[str, NativeToolHandler]:
    return {
        "read_resume_fragment": _read_resume_fragment,
        "read_job_fragment": _read_job_fragment,
    }


def _read_resume_fragment(request: ToolRequest) -> ToolResult:
    return _local_read_result(request, "resume", "resume_fragment")


def _read_job_fragment(request: ToolRequest) -> ToolResult:
    return _local_read_result(request, "job", "job_fragment")


def _local_read_result(request: ToolRequest, source_type: str, label: str) -> ToolResult:
    scope = as_object(request.get("scope")) or {}
    arguments = as_object(request.get("arguments")) or {}
    source_id = as_string(arguments.get("source_id")) or as_string(scope.get("session_id")) or "fixture_source"
    return {
        "schema_version": "tool_result.v1",
        "result_id": f"toolres_{as_string(request.get('request_id')) or 'unknown'}",
        "request_id": as_string(request.get("request_id")) or "",
        "tool_name": as_string(request.get("tool_name")) or "",
        "status": "ok",
        "data": {"fragment_id": source_id},
        "source_refs": [_source_ref(source_type, source_id, label)],
        "warnings": [],
        "error": None,
        "privacy_summary": "Returned a bounded fixture reference, not full user text.",
        "created_at": as_string(request.get("created_at")) or "",
    }


def _source_ref(source_type: str, source_id: str, label: str) -> JsonObject:
    return {
        "source_type": source_type,
        "source_id": source_id,
        "path": f"superinterviewer/tools/fixtures/{label}.json",
        "span": {"start": 0, "end": 0},
        "summary": f"Local trusted {label} fixture reference.",
    }
