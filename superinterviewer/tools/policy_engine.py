from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Final, TypeAlias

from superinterviewer.contracts.tool_validate import (
    JsonObject,
    JsonValue,
    as_object,
    as_sequence,
    as_string,
    validate_tool_request,
    validate_tool_spec,
)


ToolRequest: TypeAlias = JsonObject
ToolResult: TypeAlias = JsonObject
ToolSpec: TypeAlias = JsonObject

RUNTIME_CALLER: Final = "runtime"


@dataclass(frozen=True, slots=True)
class PolicyDecision:
    allowed: bool
    reason: str | None = None


class ToolPolicyEngine:
    def evaluate(self, request: ToolRequest, spec: ToolSpec) -> PolicyDecision:
        request_errors = validate_tool_request(request)
        if request_errors:
            return PolicyDecision(False, "invalid_tool_request")

        spec_errors = validate_tool_spec(spec)
        if spec_errors:
            return PolicyDecision(False, "invalid_tool_spec")

        if request["tool_name"] != spec["tool_name"]:
            return PolicyDecision(False, "allowlist_miss")
        if spec.get("is_remote") is True and spec.get("enabled") is not True:
            return PolicyDecision(False, "remote_disabled")
        if spec.get("enabled") is not True:
            return PolicyDecision(False, "tool_disabled")
        if request["caller"] not in _string_values(spec.get("allowed_callers")):
            return PolicyDecision(False, "caller_not_allowed")
        if request["operation"] not in _string_values(spec.get("operations")):
            return PolicyDecision(False, "operation_not_allowed")
        if not _scope_allowed(request, spec):
            return PolicyDecision(False, "scope_invalid")
        if request["privacy_class"] != spec["privacy_class"]:
            return PolicyDecision(False, "privacy_mismatch")
        return PolicyDecision(True)

    def allows_listing(self, spec: ToolSpec, caller: str, scope: str) -> bool:
        if validate_tool_spec(spec):
            return False
        if spec.get("enabled") is not True:
            return False
        if spec.get("is_remote") is True and spec.get("enabled") is not True:
            return False
        return caller in _string_values(spec.get("allowed_callers")) and scope in _string_values(spec.get("allowed_scopes"))

    def requires_source_refs(self, request: ToolRequest, spec: ToolSpec) -> bool:
        return request.get("source_refs_required") is True or spec.get("source_refs_required") is True


def _scope_allowed(request: ToolRequest, spec: ToolSpec) -> bool:
    scope = as_object(request.get("scope"))
    if scope is None:
        return False
    scope_type = as_string(scope.get("scope_type"))
    if scope_type is None or scope_type not in _string_values(spec.get("allowed_scopes")):
        return False
    return _resource_ids_allowed(scope_type, scope)


def _resource_ids_allowed(scope_type: str, scope: JsonObject) -> bool:
    resource_ids = _string_values(scope.get("resource_ids"))
    if not resource_ids:
        return True
    if scope_type != "current_session":
        return True
    session_id = as_string(scope.get("session_id"))
    return session_id is not None and all(resource_id == session_id for resource_id in resource_ids)


def _string_values(value: JsonValue | None) -> tuple[str, ...]:
    items = as_sequence(value)
    if items is None:
        return ()
    return tuple(_strings(items))


def _strings(items: Sequence[JsonValue]) -> list[str]:
    values: list[str] = []
    for item in items:
        text = as_string(item)
        if text is not None:
            values.append(text)
    return values
