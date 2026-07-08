from __future__ import annotations

from collections.abc import Iterator

from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue


def _source_refs(data: JsonObject, field: str = "source_refs") -> tuple[JsonObject, ...]:
    return tuple(_object(item) for item in _list(data.get(field)) if _object(item))


def _content(draft: JsonObject) -> JsonObject:
    return _object(draft.get("content"))


def _object(value: JsonValue | None) -> JsonObject:
    match value:  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
        case dict() as data:
            return data
        case _:
            return {}


def _list(value: JsonValue | None) -> list[JsonValue]:
    match value:  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
        case list() as items:
            return items
        case _:
            return []


def _contains_key(value: JsonValue, keys: frozenset[str]) -> bool:
    match value:  # noqa: MATCH_OK - JSON tree traversal accepts all JSON variants.
        case dict() as data:
            return any(key in keys or _contains_key(child, keys) for key, child in data.items())
        case list() as items:
            return any(_contains_key(item, keys) for item in items)
        case None | bool() | int() | float() | str():
            return False


def _contains_text_marker(value: JsonValue, markers: tuple[str, ...]) -> bool:
    return any(marker in text for text in _text_values(value) for marker in markers)


def _output_type(draft: JsonObject, context: JsonObject) -> str:
    return _string_field(draft, "output_type", _string_field(_object(context.get("validated_draft")), "output_type", ""))


def _string_field(data: JsonObject, field: str, fallback: str) -> str:
    match data.get(field):  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
        case str() as text if text:
            return text
        case _:
            return fallback


def _first_string(data: JsonObject, fields: tuple[str, ...]) -> str:
    for field in fields:
        value = _string_field(data, field, "")
        if value != "":
            return value
    return ""


def _current_session_field(context: JsonObject, field: str) -> str:
    return _string_field(_object(context.get("current_session_state")), field, "")


def _question_answer_count(context: JsonObject) -> int | None:
    match context.get("question_answer_count"):  # noqa: MATCH_OK - JSON boundary parser accepts malformed values.
        case bool():
            return None
        case int() as count:
            return count
        case _:
            return None


def _blank(value: JsonValue | None) -> bool:
    return not isinstance(value, str) or value.strip() == ""


def _text_values(value: JsonValue) -> Iterator[str]:
    match value:  # noqa: MATCH_OK - JSON tree traversal accepts all JSON variants.
        case str() as text:
            yield text
        case dict() as data:
            for child in data.values():
                yield from _text_values(child)
        case list() as items:
            for item in items:
                yield from _text_values(item)
        case None | bool() | int() | float():
            return
