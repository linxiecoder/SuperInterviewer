from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final, Literal, Protocol

from superinterviewer.contracts.tool_validate import (
    JsonObject,
    JsonValue,
    TOOL_RESULT_FORBIDDEN_FIELDS,
    as_object,
    as_sequence,
    as_string,
    validate_tool_result,
)
from superinterviewer.tools.mcp_registry import MCPCapability, MCPRegistry, MCPServerSpec, RegisteredMCPCapability
from superinterviewer.tools.policy_engine import ToolPolicyEngine, ToolRequest, ToolResult, ToolSpec

ToolResultStatus = Literal["ok", "denied", "error"]
EXPLICIT_ENABLE_BOUNDARIES: Final = {"external_share", "remote_repository_write"}


class MCPHandler(Protocol):
    def __call__(self, request: ToolRequest) -> ToolResult: ...


@dataclass(frozen=True, slots=True)
class MCPExecutionError(Exception):
    reason: str

    def __str__(self) -> str:
        return self.reason


@dataclass(frozen=True, slots=True)
class StubMCPServer:
    spec: MCPServerSpec
    capabilities: tuple[MCPCapability, ...]
    handlers: Mapping[str, MCPHandler]

    def register_into(self, registry: MCPRegistry) -> None:
        for capability in self.capabilities:
            registry.register_capability(self.spec, capability)

    def execute(self, request: ToolRequest) -> ToolResult:
        tool_name = as_string(request.get("tool_name"))
        if tool_name is None:
            raise MCPExecutionError("missing_tool_name")
        handler = self.handlers.get(tool_name)
        if handler is None:
            raise MCPExecutionError("mcp_tool_not_registered")
        return handler(request)


class MCPAdapter:
    def __init__(
        self,
        registry: MCPRegistry,
        servers: Mapping[str, StubMCPServer],
        policy_engine: ToolPolicyEngine | None = None,
    ) -> None:
        self._registry = registry
        self._servers = dict(servers)
        self._policy_engine = policy_engine or ToolPolicyEngine()

    def discover(self, server_id: str) -> list[ToolSpec]:
        return [_tool_spec(record) for record in self._registry.list_capabilities(server_id) if record.capability.kind == "tool"]

    def execute_via_mcp(self, request: ToolRequest) -> ToolResult:
        tool_name = as_string(request.get("tool_name"))
        if tool_name is None:
            return _denied_result(request, "mcp_tool_name_missing")

        record = self._registry.get_tool(tool_name)
        if record is None:
            return _denied_result(request, "mcp_capability_not_registered")

        spec = _tool_spec(record)
        decision = self._policy_engine.evaluate(request, spec)
        if not decision.allowed:
            return _denied_result(request, decision.reason or "policy_denied")
        if _requires_explicit_enable(record) and not _has_explicit_enable(request):
            return _denied_result(request, "explicit_mcp_enable_required")

        server = self._servers.get(record.server.server_id)
        if server is None:
            return _error_result(request, "mcp_server_not_registered")
        try:
            result = server.execute(request)
        except MCPExecutionError:
            return _error_result(request, "mcp_execution_error")

        if _has_forbidden_key(result):
            return _error_result(request, "forbidden_mcp_tool_result_field")
        if validate_tool_result(result):
            return _error_result(request, "invalid_mcp_tool_result")
        if result.get("status") == "ok" and self._policy_engine.requires_source_refs(request, spec) and not _has_source_refs(result):
            return _denied_result(request, "source_refs_required")
        return result


def _tool_spec(record: RegisteredMCPCapability) -> ToolSpec:
    capability = record.capability
    return {
        "tool_name": capability.name,
        "version": capability.version,
        "operations": [capability.operation],
        "input_schema": dict(capability.input_schema),
        "output_schema": dict(capability.output_schema),
        "allowed_callers": ["runtime"],
        "allowed_scopes": list(capability.allowed_scopes),
        "privacy_class": capability.privacy_class,
        "source_refs_required": capability.source_refs_required,
        "is_remote": record.server.is_remote,
        "enabled": record.server.enabled,
        "write_capability": capability.write_capability,
    }


def _requires_explicit_enable(record: RegisteredMCPCapability) -> bool:
    return record.server.is_remote or record.capability.data_boundary in EXPLICIT_ENABLE_BOUNDARIES


def _has_explicit_enable(request: ToolRequest) -> bool:
    arguments = as_object(request.get("arguments"))
    return arguments is not None and arguments.get("explicit_mcp_enable") is True


def _denied_result(request: ToolRequest, reason: str) -> ToolResult:
    return _base_result(request, "denied", reason)


def _error_result(request: ToolRequest, code: str) -> ToolResult:
    return _base_result(request, "error", code)


def _base_result(request: ToolRequest, status: ToolResultStatus, error: str) -> ToolResult:
    return {
        "schema_version": "tool_result.v1",
        "result_id": f"mcpres_{as_string(request.get('request_id')) or 'unknown'}",
        "request_id": as_string(request.get("request_id")) or "",
        "tool_name": as_string(request.get("tool_name")) or "",
        "status": status,
        "data": {},
        "source_refs": [],
        "warnings": [],
        "error": {"code": error},
        "privacy_summary": "No remote MCP, external share, repository write, or full user text returned.",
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
