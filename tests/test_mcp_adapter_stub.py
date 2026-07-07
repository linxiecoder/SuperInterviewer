from __future__ import annotations

import json
import unittest
from pathlib import Path

from superinterviewer.contracts.tool_validate import (
    JsonObject,
    JsonValue,
    as_object,
    as_sequence,
    as_string,
    validate_tool_result,
    validate_tool_spec,
)
from superinterviewer.tools.mcp_adapter import MCPAdapter, StubMCPServer
from superinterviewer.tools.mcp_registry import (
    MCPCapability,
    MCPDiscoveryDenied,
    MCPRegistry,
    MCPServerSpec,
)
from superinterviewer.tools.policy_engine import PolicyDecision, ToolPolicyEngine, ToolRequest, ToolSpec

ROOT = Path(__file__).resolve().parents[1]
TOOL_FIXTURES = ROOT / "superinterviewer" / "contracts" / "fixtures"
MCP_FIXTURES = ROOT / "superinterviewer" / "tools" / "fixtures" / "mcp"
FORBIDDEN_TOOL_RESULT_KEYS = {"event_type", "state_change", "DomainEvent"}


def load_object(path: Path) -> JsonObject:
    with path.open("r", encoding="utf-8") as handle:
        value: JsonValue = json.load(handle)
    match value:
        case dict() as data:
            return data
        case _:
            raise AssertionError(f"{path} must contain a JSON object")


def tool_request(tool_name: str) -> ToolRequest:
    request = load_object(TOOL_FIXTURES / "tool_request" / "valid.json")
    request["tool_name"] = tool_name
    return request


def tool_result(request: ToolRequest, data: JsonObject | None = None) -> JsonObject:
    result = load_object(TOOL_FIXTURES / "tool_result" / "valid.json")
    result["request_id"] = request["request_id"]
    result["tool_name"] = request["tool_name"]
    result["data"] = data or {"notes": ["bounded fixture"]}
    return result


def required_object(data: JsonObject, field: str) -> JsonObject:
    value = as_object(data.get(field))
    if value is None:
        raise AssertionError(f"{field} must be an object")
    return value


def required_string(data: JsonObject, field: str) -> str:
    value = as_string(data.get(field))
    if value is None:
        raise AssertionError(f"{field} must be a string")
    return value


def required_bool(data: JsonObject, field: str) -> bool:
    value = data.get(field)
    if not isinstance(value, bool):
        raise AssertionError(f"{field} must be a boolean")
    return value


def required_string_sequence(data: JsonObject, field: str) -> tuple[str, ...]:
    values = as_sequence(data.get(field))
    if values is None:
        raise AssertionError(f"{field} must be a list")
    result: list[str] = []
    for value in values:
        text = as_string(value)
        if text is None:
            raise AssertionError(f"{field} must contain only strings")
        result.append(text)
    return tuple(result)


def fixture_capabilities(fixture: JsonObject) -> tuple[JsonObject, ...]:
    values = as_sequence(fixture.get("capabilities"))
    if values is None:
        raise AssertionError("capabilities must be a list")
    capabilities: list[JsonObject] = []
    for value in values:
        data = as_object(value)
        if data is None:
            raise AssertionError("capability must be an object")
        capabilities.append(data)
    return tuple(capabilities)


def server_spec(server_id: str = "local-fixture", is_remote: bool = False, enabled: bool = True) -> MCPServerSpec:
    return MCPServerSpec(server_id=server_id, is_remote=is_remote, enabled=enabled)


def capability(name: str = "mcp_read_session_notes", data_boundary: str = "local") -> MCPCapability:
    return MCPCapability(
        kind="tool",
        name=name,
        version="v1",
        input_schema={"type": "object"},
        output_schema={"$ref": "tool.schema.json#/$defs/ToolResult"},
        operation="read",
        privacy_class="private",
        source_refs_required=True,
        allowed_scopes=("current_session",),
        data_boundary=data_boundary,
        write_capability=data_boundary == "remote_repository_write",
    )


def capability_from_fixture(data: JsonObject) -> MCPCapability:
    return MCPCapability(
        kind=required_string(data, "kind"),
        name=required_string(data, "name"),
        version=required_string(data, "version"),
        input_schema=required_object(data, "input_schema"),
        output_schema=required_object(data, "output_schema"),
        operation=required_string(data, "operation"),
        privacy_class=required_string(data, "privacy_class"),
        source_refs_required=required_bool(data, "source_refs_required"),
        allowed_scopes=required_string_sequence(data, "allowed_scopes"),
        data_boundary=required_string(data, "data_boundary"),
        write_capability=required_bool(data, "write_capability"),
    )


def has_forbidden_key(value: JsonValue, forbidden: set[str] = FORBIDDEN_TOOL_RESULT_KEYS) -> bool:
    match value:
        case dict() as data:
            return any(key in forbidden or has_forbidden_key(item, forbidden) for key, item in data.items())
        case list() as items:
            return any(has_forbidden_key(item, forbidden) for item in items)
        case _:
            return False


def error_code(test_case: unittest.TestCase, result: JsonObject) -> str:
    match result["error"]:
        case {"code": str() as code}:
            return code
        case invalid:
            test_case.fail(f"error must be an object with code, got {invalid!r}")


class RecordingPolicyEngine(ToolPolicyEngine):
    def __init__(self) -> None:
        self.calls: list[tuple[ToolRequest, ToolSpec]] = []

    def evaluate(self, request: ToolRequest, spec: ToolSpec) -> PolicyDecision:
        self.calls.append((request, spec))
        return super().evaluate(request, spec)


class MCPAdapterStubTests(unittest.TestCase):
    def test_registry_registers_tools_resources_prompts_and_is_idempotent(self) -> None:
        # Given
        fixture = load_object(MCP_FIXTURES / "local_capabilities.json")
        registry = MCPRegistry()
        spec = server_spec()
        capabilities = fixture_capabilities(fixture)

        # When
        for item in capabilities:
            registry.register_capability(spec, capability_from_fixture(item))
        registry.register_capability(spec, capability_from_fixture(capabilities[0]))

        # Then
        self.assertEqual(
            ["mcp_read_session_notes", "mcp_session_resource", "mcp_followup_prompt"],
            [item.capability.name for item in registry.list_capabilities("local-fixture")],
        )

    def test_remote_server_disabled_is_not_discoverable(self) -> None:
        # Given
        registry = MCPRegistry()

        # When / Then
        with self.assertRaises(MCPDiscoveryDenied):
            registry.register_capability(server_spec("remote-disabled", is_remote=True, enabled=False), capability())
        self.assertEqual([], registry.list_capabilities("remote-disabled"))

    def test_local_server_discovers_and_executes_through_policy_engine(self) -> None:
        # Given
        registry = MCPRegistry()
        cap = capability()
        server = StubMCPServer(server_spec(), (cap,), {cap.name: lambda request: tool_result(request)})
        server.register_into(registry)
        policy_engine = RecordingPolicyEngine()
        adapter = MCPAdapter(registry, {"local-fixture": server}, policy_engine)

        # When
        specs = adapter.discover("local-fixture")
        result = adapter.execute_via_mcp(tool_request(cap.name))

        # Then
        self.assertEqual([cap.name], [spec["tool_name"] for spec in specs])
        self.assertEqual("ok", result["status"])
        self.assertFalse(validate_tool_spec(specs[0]))
        self.assertFalse(validate_tool_result(result))
        self.assertFalse(has_forbidden_key(result))
        self.assertEqual(1, len(policy_engine.calls))

    def test_remote_enabled_server_requires_explicit_mcp_enable_intent(self) -> None:
        # Given
        registry = MCPRegistry()
        cap = capability("mcp_remote_read")
        server = StubMCPServer(server_spec("remote-enabled", is_remote=True, enabled=True), (cap,), {cap.name: lambda request: tool_result(request)})
        server.register_into(registry)
        adapter = MCPAdapter(registry, {"remote-enabled": server}, RecordingPolicyEngine())

        # When
        result = adapter.execute_via_mcp(tool_request(cap.name))

        # Then
        self.assertEqual("denied", result["status"])
        self.assertEqual("explicit_mcp_enable_required", error_code(self, result))

    def test_remote_enabled_server_executes_when_request_has_explicit_intent(self) -> None:
        # Given
        registry = MCPRegistry()
        cap = capability("mcp_remote_read")
        server = StubMCPServer(server_spec("remote-enabled", is_remote=True, enabled=True), (cap,), {cap.name: lambda request: tool_result(request)})
        server.register_into(registry)
        adapter = MCPAdapter(registry, {"remote-enabled": server}, RecordingPolicyEngine())
        request = tool_request(cap.name)
        request["arguments"] = {"explicit_mcp_enable": True}

        # When
        result = adapter.execute_via_mcp(request)

        # Then
        self.assertEqual("ok", result["status"])

    def test_external_share_requires_explicit_enable_intent(self) -> None:
        # Given
        registry = MCPRegistry()
        cap = capability("mcp_external_share", data_boundary="external_share")
        server = StubMCPServer(server_spec(), (cap,), {cap.name: lambda request: tool_result(request)})
        server.register_into(registry)
        adapter = MCPAdapter(registry, {"local-fixture": server}, RecordingPolicyEngine())

        # When
        result = adapter.execute_via_mcp(tool_request(cap.name))

        # Then
        self.assertEqual("denied", result["status"])
        self.assertEqual("explicit_mcp_enable_required", error_code(self, result))

    def test_remote_repository_write_requires_explicit_enable_intent(self) -> None:
        # Given
        registry = MCPRegistry()
        cap = capability("mcp_remote_repo_write", data_boundary="remote_repository_write")
        server = StubMCPServer(server_spec(), (cap,), {cap.name: lambda request: tool_result(request)})
        server.register_into(registry)
        adapter = MCPAdapter(registry, {"local-fixture": server}, RecordingPolicyEngine())

        # When
        result = adapter.execute_via_mcp(tool_request(cap.name))

        # Then
        self.assertEqual("denied", result["status"])
        self.assertEqual("explicit_mcp_enable_required", error_code(self, result))

    def test_adapter_rejects_forbidden_recursive_tool_result_fields(self) -> None:
        # Given
        registry = MCPRegistry()
        cap = capability()
        server = StubMCPServer(server_spec(), (cap,), {cap.name: lambda request: tool_result(request, {"event_type": "session_created"})})
        server.register_into(registry)
        adapter = MCPAdapter(registry, {"local-fixture": server}, RecordingPolicyEngine())

        # When
        result = adapter.execute_via_mcp(tool_request(cap.name))

        # Then
        self.assertEqual("error", result["status"])
        self.assertEqual("forbidden_mcp_tool_result_field", error_code(self, result))
        self.assertFalse(has_forbidden_key(result))

    def test_adapter_control_surface_has_no_runtime_flow_push_method(self) -> None:
        # Given / When
        public_methods = {name for name in dir(MCPAdapter) if not name.startswith("_")}

        # Then
        self.assertEqual({"discover", "execute_via_mcp"}, public_methods)

    def test_mcp_files_do_not_import_runtime_or_storage_and_do_not_write_state(self) -> None:
        # Given
        files = [ROOT / "superinterviewer" / "tools" / "mcp_registry.py", ROOT / "superinterviewer" / "tools" / "mcp_adapter.py"]

        # When
        source = "\n".join(path.read_text(encoding="utf-8") for path in files)

        # Then
        for forbidden in ["superinterviewer.runtime", "superinterviewer.storage", "append_event", "rebuild_state", "events.jsonl", "state.json"]:
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
