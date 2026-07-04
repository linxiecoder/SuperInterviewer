from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final, Mapping, NotRequired, TypeAlias, TypedDict


JsonValue: TypeAlias = (
    None | bool | int | float | str | list["JsonValue"] | dict[str, "JsonValue"]
)
JsonObject: TypeAlias = dict[str, JsonValue]
RawCommand: TypeAlias = Mapping[str, JsonValue]


class SessionCommand(TypedDict):
    raw_text: str
    raw_intent: str
    command_role: str
    normalized_payload: NotRequired[JsonObject]


@dataclass(frozen=True, slots=True)
class CommandRouterError(Exception):
    detail: str

    def __str__(self) -> str:
        return self.detail


@dataclass(frozen=True, slots=True)
class CommandRouterConfigError(Exception):
    detail: str

    def __str__(self) -> str:
        return self.detail


SCHEMA_PATH: Final = (
    Path(__file__).resolve().parents[1] / "contracts" / "command.schema.json"
)
RAW_COMMAND_FIELDS: Final = frozenset({"raw_text", "intent", "payload"})
FORBIDDEN_STATE_FIELDS: Final = frozenset({"event_type", "state_change"})


def route_command(raw: RawCommand) -> SessionCommand:
    raw_text = _raw_text(raw)
    intent = _intent(raw)
    command_role = _command_role(intent)
    command: SessionCommand = {
        "raw_text": raw_text,
        "raw_intent": intent,
        "command_role": command_role,
    }
    if "payload" in raw:
        command["normalized_payload"] = _payload(raw["payload"])
    return command


def _raw_text(raw: RawCommand) -> str:
    _reject_forbidden_fields(raw)
    _reject_unknown_fields(raw)
    if "raw_text" not in raw:
        raise CommandRouterError("raw_text is required")
    raw_text = raw["raw_text"]
    match raw_text:
        case str() if raw_text:
            return raw_text
        case _:
            raise CommandRouterError("raw_text must be a non-empty string")


def _intent(raw: RawCommand) -> str:
    if "intent" not in raw:
        raise CommandRouterError("intent is required")
    intent = raw["intent"]
    match intent:
        case str():
            return intent
        case _:
            raise CommandRouterError("intent must be a string")


def _command_role(intent: str) -> str:
    if intent in COMMAND_ROLE_BY_INTENT:
        return COMMAND_ROLE_BY_INTENT[intent]
    raise CommandRouterError(f"unsupported intent: {intent}")


def _payload(payload: JsonValue) -> JsonObject:
    match payload:
        case dict() as normalized_payload:
            return dict(normalized_payload)
        case _:
            raise CommandRouterError("payload must be an object")


def _reject_forbidden_fields(raw: RawCommand) -> None:
    for field in sorted(FORBIDDEN_STATE_FIELDS):
        if field in raw:
            raise CommandRouterError(f"{field} is forbidden in RawCommand")


def _reject_unknown_fields(raw: RawCommand) -> None:
    unknown_fields = set(raw) - RAW_COMMAND_FIELDS
    if unknown_fields:
        raise CommandRouterError(
            f"unsupported RawCommand field: {sorted(unknown_fields)[0]}"
        )


def _load_schema() -> JsonObject:
    with SCHEMA_PATH.open("r", encoding="utf-8") as handle:
        schema = json.load(handle)
    match schema:
        case dict() as schema_object:
            return schema_object
        case _:
            raise CommandRouterConfigError("command schema must be an object")


def _load_command_role_by_intent() -> Mapping[str, str]:
    mapping_data = _load_schema().get("x-raw-intent-to-command-role")
    match mapping_data:
        case dict() as raw_mapping:
            mapping: dict[str, str] = {}
            for intent, command_role in raw_mapping.items():
                match intent, command_role:
                    case str() as intent_text, str() as role_text:
                        mapping[intent_text] = role_text
                    case _:
                        raise CommandRouterConfigError(
                            "command role mapping must contain string keys and values"
                        )
            return MappingProxyType(mapping)
        case _:
            raise CommandRouterConfigError(
                "command schema missing x-raw-intent-to-command-role"
            )


COMMAND_ROLE_BY_INTENT: Final[Mapping[str, str]] = _load_command_role_by_intent()
