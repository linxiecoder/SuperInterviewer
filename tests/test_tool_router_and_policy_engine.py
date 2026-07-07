from __future__ import annotations

import json
import unittest
from collections.abc import Iterable
from pathlib import Path
from types import NoneType
from typing import Final, TypeAlias

from superinterviewer.contracts.tool_validate import JsonObject, JsonValue
from superinterviewer.tools.errors import NativeToolError
from superinterviewer.tools.native_adapter import NativeToolAdapter
from superinterviewer.tools.router import ToolRouter


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonData: TypeAlias = JsonScalar | list["JsonData"] | dict[str, "JsonData"]

ROOT: Final = Path(__file__).resolve().parents[1]
FIXTURES_DIR: Final = ROOT / "superinterviewer" / "contracts" / "fixtures"
FORBIDDEN_TOOL_RESULT_KEYS: Final = {"event_type", "state_change", "DomainEvent"}


def load_object(path: Path) -> JsonObject:
    with path.open("r", encoding="utf-8") as handle:
        value: JsonData = json.load(handle)
    match value:
        case dict() as data:
            return data
        case _:
            raise AssertionError(f"{path} must contain a JSON object")


def tool_request() -> JsonObject:
    return load_object(FIXTURES_DIR / "tool_request" / "valid.json")


def tool_spec() -> JsonObject:
    return load_object(FIXTURES_DIR / "tool_spec" / "valid.json")


def tool_result(source_refs: list[JsonValue] | None = None, data: JsonObject | None = None) -> JsonObject:
    result = load_object(FIXTURES_DIR / "tool_result" / "valid.json")
    match result["source_refs"]:  # noqa: MATCH_OK - test fixture parser accepts malformed fixture values.
        case list() as fixture_source_refs:
            result["source_refs"] = fixture_source_refs if source_refs is None else source_refs
        case _:
            raise AssertionError("tool_result fixture source_refs must be a list")
    result["data"] = dict(data or {"events": []})
    return result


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


def router_with(specs: Iterable[JsonObject], adapter: NativeToolAdapter) -> ToolRouter:
    router = ToolRouter(adapter=adapter)
    for spec in specs:
        router.register(spec)
    return router


class ToolRouterPolicyTests(unittest.TestCase):
    def test_execute_returns_ok_with_source_refs_when_local_tool_is_allowed(self) -> None:
        # Given
        router = router_with([tool_spec()], NativeToolAdapter({"read_session_events": lambda request: tool_result()}))

        # When
        result = router.execute(tool_request())

        # Then
        self.assertEqual("ok", result["status"])
        self.assertNotEqual([], result["source_refs"])
        self.assertFalse(has_forbidden_key(result))

    def test_execute_denies_allowlist_miss_before_adapter_runs(self) -> None:
        # Given
        calls: list[str] = []
        router = router_with([], NativeToolAdapter({"read_session_events": lambda request: calls.append("called") or tool_result()}))

        # When
        result = router.execute(tool_request())

        # Then
        self.assertEqual("denied", result["status"])
        self.assertEqual("allowlist_miss", error_code(self, result))
        self.assertEqual([], calls)

    def test_execute_denies_scope_outside_registered_spec(self) -> None:
        # Given
        spec = tool_spec()
        spec["allowed_scopes"] = ["other_session"]
        router = router_with([spec], NativeToolAdapter({"read_session_events": lambda request: tool_result()}))

        # When
        result = router.execute(tool_request())

        # Then
        self.assertEqual("denied", result["status"])

    def test_execute_denies_current_session_resource_id_mismatch(self) -> None:
        # Given
        request = tool_request()
        scope = request["scope"]
        if not isinstance(scope, dict):
            self.fail("scope must be object")
        scope["resource_ids"] = ["other_session"]
        router = router_with([tool_spec()], NativeToolAdapter({"read_session_events": lambda request: tool_result()}))

        # When
        result = router.execute(request)

        # Then
        self.assertEqual("denied", result["status"])

    def test_execute_denies_remote_tool_until_explicitly_enabled(self) -> None:
        # Given
        spec = tool_spec()
        spec["is_remote"] = True
        spec["enabled"] = False
        router = router_with([spec], NativeToolAdapter({"read_session_events": lambda request: tool_result()}))

        # When
        result = router.execute(tool_request())

        # Then
        self.assertEqual("denied", result["status"])

    def test_execute_denies_unknown_caller(self) -> None:
        # Given
        request = tool_request()
        request["caller"] = "agent"
        router = router_with([tool_spec()], NativeToolAdapter({"read_session_events": lambda request: tool_result()}))

        # When
        result = router.execute(request)

        # Then
        self.assertEqual("denied", result["status"])

    def test_execute_does_not_return_ok_when_required_source_refs_are_missing(self) -> None:
        # Given
        router = router_with([tool_spec()], NativeToolAdapter({"read_session_events": lambda request: tool_result([])}))

        # When
        result = router.execute(tool_request())

        # Then
        self.assertNotEqual("ok", result["status"])

    def test_execute_returns_sanitized_error_when_adapter_fails(self) -> None:
        # Given
        def fail_tool(request: JsonObject) -> JsonObject:
            raise NativeToolError("full resume body should not leak")

        router = router_with([tool_spec()], NativeToolAdapter({"read_session_events": fail_tool}))

        # When
        result = router.execute(tool_request())

        # Then
        self.assertEqual("error", result["status"])
        self.assertEqual("native_tool_error", error_code(self, result))
        self.assertNotIn("full resume body", json.dumps(result, ensure_ascii=False))

    def test_execute_rejects_adapter_result_with_forbidden_recursive_key(self) -> None:
        # Given
        router = router_with(
            [tool_spec()],
            NativeToolAdapter({"read_session_events": lambda request: tool_result(data={"event_type": "session_created"})}),
        )

        # When
        result = router.execute(tool_request())

        # Then
        self.assertEqual("error", result["status"])
        self.assertFalse(has_forbidden_key(result))

    def test_list_allowed_filters_by_caller_scope_remote_and_enabled_flags(self) -> None:
        # Given
        allowed = tool_spec()
        out_of_scope = dict(tool_spec(), tool_name="out_of_scope", allowed_scopes=["other_session"])
        disabled_remote = dict(tool_spec(), tool_name="remote_disabled", is_remote=True, enabled=False)
        router = router_with([allowed, out_of_scope, disabled_remote], NativeToolAdapter())

        # When
        specs = router.list_allowed(caller="runtime", scope="current_session")

        # Then
        self.assertEqual(["read_session_events"], [spec["tool_name"] for spec in specs])


class ToolLayerBoundaryTests(unittest.TestCase):
    def test_tools_package_has_no_runtime_storage_import_or_state_write_calls(self) -> None:
        # Given
        tools_dir = ROOT / "superinterviewer" / "tools"
        forbidden_fragments = [
            "superinterviewer.runtime",
            "superinterviewer.storage",
            "append_event",
            "rebuild_state",
            "events.jsonl",
            "state.json",
        ]

        # When
        source = "\n".join(path.read_text(encoding="utf-8") for path in tools_dir.glob("*.py"))

        # Then
        for fragment in forbidden_fragments:
            self.assertNotIn(fragment, source)


if __name__ == "__main__":
    unittest.main()
