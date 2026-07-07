from __future__ import annotations

from dataclasses import dataclass

from superinterviewer.contracts.tool_validate import JsonObject


@dataclass(frozen=True, slots=True)
class MCPServerSpec:
    server_id: str
    is_remote: bool
    enabled: bool


@dataclass(frozen=True, slots=True)
class MCPCapability:
    kind: str
    name: str
    version: str
    input_schema: JsonObject
    output_schema: JsonObject
    operation: str
    privacy_class: str
    source_refs_required: bool
    allowed_scopes: tuple[str, ...]
    data_boundary: str = "local"
    write_capability: bool = False


@dataclass(frozen=True, slots=True)
class RegisteredMCPCapability:
    server: MCPServerSpec
    capability: MCPCapability


@dataclass(frozen=True, slots=True)
class MCPDiscoveryDenied(Exception):
    server_id: str

    def __str__(self) -> str:
        return f"{self.server_id} discovery denied"


@dataclass(frozen=True, slots=True)
class MCPCapabilityConflict(Exception):
    capability_name: str
    version: str

    def __str__(self) -> str:
        return f"{self.capability_name}@{self.version} conflicts with an existing MCP capability"


class MCPRegistry:
    def __init__(self) -> None:
        self._records: dict[tuple[str, str, str], RegisteredMCPCapability] = {}
        self._tool_index: dict[str, tuple[str, str, str]] = {}

    def register_capability(self, server: MCPServerSpec, capability: MCPCapability) -> RegisteredMCPCapability:
        if server.is_remote and not server.enabled:
            raise MCPDiscoveryDenied(server.server_id)

        key = (server.server_id, capability.name, capability.version)
        record = RegisteredMCPCapability(server, capability)
        existing = self._records.get(key)
        if existing is not None:
            if existing == record:
                return existing
            raise MCPCapabilityConflict(capability.name, capability.version)

        indexed_key = self._tool_index.get(capability.name)
        if capability.kind == "tool" and indexed_key is not None and indexed_key != key:
            raise MCPCapabilityConflict(capability.name, capability.version)

        self._records[key] = record
        if capability.kind == "tool":
            self._tool_index[capability.name] = key
        return record

    def list_capabilities(self, server_id: str) -> list[RegisteredMCPCapability]:
        return [record for key, record in self._records.items() if key[0] == server_id]

    def get_tool(self, tool_name: str) -> RegisteredMCPCapability | None:
        key = self._tool_index.get(tool_name)
        if key is None:
            return None
        return self._records.get(key)
