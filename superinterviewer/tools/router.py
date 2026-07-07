from __future__ import annotations

from typing import Literal

from superinterviewer.contracts.tool_validate import (
    JsonObject,
    JsonValue,
    TOOL_RESULT_FORBIDDEN_FIELDS,
    as_sequence,
    as_string,
    validate_tool_result,
    validate_tool_spec,
)
from superinterviewer.tools.errors import NativeToolError, ToolRegistrationError
from superinterviewer.tools.native_adapter import NativeToolAdapter
from superinterviewer.tools.policy_engine import ToolPolicyEngine, ToolRequest, ToolResult, ToolSpec


ToolResultStatus = Literal["ok", "denied", "error"]


class ToolRouter:
    def __init__(
        self,
        policy_engine: ToolPolicyEngine | None = None,
        adapter: NativeToolAdapter | None = None,
    ) -> None:
        self._policy_engine = policy_engine or ToolPolicyEngine()
        self._adapter = adapter or NativeToolAdapter()
        self._specs: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec) -> None:
        errors = validate_tool_spec(spec)
        if errors:
            raise ToolRegistrationError(as_string(spec.get("tool_name")) or "<unknown>", tuple(errors))
        self._specs[str(spec["tool_name"])] = dict(spec)

    def list_allowed(self, caller: str, scope: str) -> list[ToolSpec]:
        return [dict(spec) for spec in self._specs.values() if self._policy_engine.allows_listing(spec, caller, scope)]

    def execute(self, request: ToolRequest) -> ToolResult:
        tool_name = as_string(request.get("tool_name"))
        spec = self._specs.get(tool_name or "")
        if spec is None:
            return _denied_result(request, "allowlist_miss")

        decision = self._policy_engine.evaluate(request, spec)
        if not decision.allowed:
            return _denied_result(request, decision.reason or "policy_denied")

        try:
            result = self._adapter.execute(request)
        except NativeToolError:
            return _error_result(request, "native_tool_error")

        if _has_forbidden_key(result):
            return _error_result(request, "forbidden_tool_result_field")
        if validate_tool_result(result):
            return _error_result(request, "invalid_tool_result")
        if result.get("status") == "ok" and self._policy_engine.requires_source_refs(request, spec) and not _has_source_refs(result):
            return _denied_result(request, "source_refs_required")
        return result


def _denied_result(request: ToolRequest, reason: str) -> ToolResult:
    return _base_result(request, "denied", reason)


def _error_result(request: ToolRequest, code: str) -> ToolResult:
    return _base_result(request, "error", code)


def _base_result(request: ToolRequest, status: ToolResultStatus, error: str) -> ToolResult:
    return {
        "schema_version": "tool_result.v1",
        "result_id": f"toolres_{as_string(request.get('request_id')) or 'unknown'}",
        "request_id": as_string(request.get("request_id")) or "",
        "tool_name": as_string(request.get("tool_name")) or "",
        "status": status,
        "data": {},
        "source_refs": [],
        "warnings": [],
        "error": {"code": error},
        "privacy_summary": "No full resume, answer, or story body returned.",
        "created_at": as_string(request.get("created_at")) or "",
    }


def _has_source_refs(result: ToolResult) -> bool:
    source_refs = as_sequence(result.get("source_refs"))
    return source_refs is not None and bool(source_refs)


def _has_forbidden_key(value: JsonValue) -> bool:
    match value:  # noqa: MATCH_OK - recursive JSON scan accepts scalar leaves.
        case dict() as data:
            return any(key in TOOL_RESULT_FORBIDDEN_FIELDS or _has_forbidden_key(item) for key, item in data.items())
        case list() as items:
            return any(_has_forbidden_key(item) for item in items)
        case _:
            return False
