from __future__ import annotations

import json
import unittest
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final, TypeAlias


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

ROOT: Final = Path(__file__).resolve().parents[1]
CONTRACTS_DIR: Final = ROOT / "superinterviewer" / "contracts"
FIXTURES_DIR: Final = CONTRACTS_DIR / "fixtures"

DOMAIN_EVENT_FIELDS: Final = set(
    "schema_version event_id event_type aggregate_type aggregate_id session_id "
    "sequence causation_id correlation_id occurred_at actor payload source_refs "
    "privacy_class audit_summary".split(),
)
EVENT_TYPES: Final = (
    "resume_registered job_registered session_created coverage_plan_generated "
    "question_created answer_submitted feedback_generated conflict_detected "
    "conflict_resolved next_actions_generated session_ended report_generated "
    "story_candidate_added story_card_upserted story_card_confirmed "
    "runtime_error_recorded"
).split()
ACTOR_TYPES: Final = ["user", "runtime", "agent", "tool"]
PAYLOAD_FIELDS_BY_EVENT_TYPE: Final = {
    "resume_registered": ["resume_id", "path", "summary"],
    "job_registered": ["job_id", "path", "summary"],
    "session_created": ["session_id", "resume_id", "job_id", "persona_id"],
    "coverage_plan_generated": ["coverage", "draft_id", "review_id"],
    "question_created": ["question_id", "coverage_id", "question", "rationale", "draft_id", "review_id"],
    "answer_submitted": ["answer_id", "question_id", "answer_text"],
    "feedback_generated": ["feedback_id", "answer_id", "score", "evidence", "loss_points", "next_actions", "draft_id", "review_id"],
    "conflict_detected": ["conflict_id", "evidence", "options", "impact_summary", "draft_id", "review_id"],
    "conflict_resolved": ["conflict_id", "resolution", "impact_summary", "review_id"],
    "next_actions_generated": ["next_actions", "state_decision"],
    "session_ended": ["reason", "requested_by"],
    "report_generated": ["report_id", "path", "draft_id", "review_id", "sample_limitations"],
    "story_candidate_added": ["candidate_id", "source_session_id", "question_id", "draft_id"],
    "story_card_upserted": ["card_id", "candidate_id", "unreviewed", "draft_id", "review_id"],
    "story_card_confirmed": ["card_id", "confirmed_by", "confirmed_at"],
    "runtime_error_recorded": ["error_code", "summary", "retryable", "correlation_id"],
}
SOURCE_REFS_OPTIONAL_EVENTS: Final = ["resume_registered", "job_registered"]
SOURCE_REFS_RECOMMENDED_EVENTS: Final = ["runtime_error_recorded"]
SOURCE_REFS_REQUIRED_EVENTS: Final = [
    "session_created",
    "coverage_plan_generated",
    "question_created",
    "answer_submitted",
    "feedback_generated",
    "conflict_detected",
    "conflict_resolved",
    "next_actions_generated",
    "session_ended",
    "report_generated",
    "story_candidate_added",
    "story_card_upserted",
    "story_card_confirmed",
]


def load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def as_object(value: JsonValue) -> JsonObject | None:
    match value:
        case dict():
            return value
        case _:
            return None


def as_sequence(value: JsonValue) -> Sequence[JsonValue] | None:
    match value:
        case list():
            return value
        case _:
            return None


def require_object(test_case: unittest.TestCase, value: JsonValue, label: str) -> JsonObject:
    data = as_object(value)
    if data is None:
        test_case.fail(f"{label} must be an object")
    return data


def require_sequence(test_case: unittest.TestCase, value: JsonValue, label: str) -> Sequence[JsonValue]:
    data = as_sequence(value)
    if data is None:
        test_case.fail(f"{label} must be a list")
    return data


def require_string(test_case: unittest.TestCase, value: JsonValue, label: str) -> str:
    match value:
        case str() as text:
            return text
        case _:
            test_case.fail(f"{label} must be a string")


def require_string_list(test_case: unittest.TestCase, value: JsonValue, label: str) -> list[str]:
    texts: list[str] = []
    for index, item in enumerate(require_sequence(test_case, value, label)):
        texts.append(require_string(test_case, item, f"{label}[{index}]"))
    return texts


def validate_domain_event(
    event: JsonValue,
    payload_fields_by_event_type: Mapping[str, Sequence[str]],
) -> list[str]:
    data = as_object(event)
    if data is None:
        return ["event must be an object"]

    errors: list[str] = []
    for field in sorted(DOMAIN_EVENT_FIELDS):
        if field not in data:
            errors.append(f"{field} is required")

    if data.get("schema_version") != "domain_event.v1":
        errors.append("schema_version must be domain_event.v1")

    match data.get("event_id"):
        case str() as event_id if event_id:
            pass
        case _:
            errors.append("event_id must be a non-empty string")

    event_type = data.get("event_type")
    match event_type:
        case str() as known_event_type if known_event_type in payload_fields_by_event_type:
            payload = as_object(data.get("payload"))
            if payload is None:
                errors.append("payload must be an object")
            else:
                for field in payload_fields_by_event_type[known_event_type]:
                    if field not in payload:
                        errors.append(f"payload.{field} is required")
            if known_event_type in SOURCE_REFS_REQUIRED_EVENTS:
                source_refs = as_sequence(data.get("source_refs"))
                if source_refs is None or len(source_refs) == 0:
                    errors.append("source_refs must be non-empty")
        case _:
            errors.append("event_type is not allowed")

    match data.get("sequence"):
        case int():
            pass
        case _:
            errors.append("sequence must be an integer")

    actor = as_object(data.get("actor"))
    if actor is None:
        errors.append("actor is required")
    else:
        if actor.get("type") not in ACTOR_TYPES:
            errors.append("actor.type is not allowed")
        match actor.get("id"):
            case str() as actor_id if actor_id:
                pass
            case _:
                errors.append("actor.id must be a non-empty string")

    return errors


def validate_sequence_continuity(events: Sequence[JsonValue]) -> list[str]:
    sequences: list[int] = []
    for event in events:
        data = as_object(event)
        if data is None:
            return ["event must be an object"]
        match data.get("sequence"):
            case int() as sequence:
                sequences.append(sequence)
            case _:
                return ["sequence must be an integer"]

    if not sequences:
        return []

    expected = list(range(sequences[0], sequences[0] + len(sequences)))
    if sequences != expected:
        return ["sequence is not contiguous"]
    return []


class DomainEventSchemaTests(unittest.TestCase):
    def test_top_level_fields_actor_and_common_refs_when_schema_loaded(self) -> None:
        schema = require_object(self, load_json(CONTRACTS_DIR / "events.schema.json"), "schema")

        self.assertEqual(DOMAIN_EVENT_FIELDS, set(require_string_list(self, schema["required"], "required")))
        properties = require_object(self, schema["properties"], "properties")

        self.assertEqual("domain_event.v1", require_object(self, properties["schema_version"], "schema_version")["const"])
        self.assertEqual("common_types.schema.json#/$defs/PrivacyClass", require_object(self, properties["privacy_class"], "privacy_class")["$ref"])
        source_refs = require_object(self, properties["source_refs"], "source_refs")
        self.assertEqual("common_types.schema.json#/$defs/SourceRef", require_object(self, source_refs["items"], "source_refs.items")["$ref"])

        actor = require_object(self, properties["actor"], "actor")
        actor_properties = require_object(self, actor["properties"], "actor.properties")
        self.assertEqual(
            ACTOR_TYPES,
            require_string_list(self, require_object(self, actor_properties["type"], "actor.type")["enum"], "actor.type.enum"),
        )

        defs = as_object(schema.get("$defs"))
        if defs is not None:
            self.assertNotIn("SourceRef", defs)
            self.assertNotIn("PrivacyClass", defs)

    def test_event_type_and_payload_matrix_when_schema_loaded(self) -> None:
        schema = require_object(self, load_json(CONTRACTS_DIR / "events.schema.json"), "schema")
        properties = require_object(self, schema["properties"], "properties")
        self.assertEqual(
            EVENT_TYPES,
            require_string_list(self, require_object(self, properties["event_type"], "event_type")["enum"], "event_type.enum"),
        )
        self.assertEqual(PAYLOAD_FIELDS_BY_EVENT_TYPE, schema["x-payload-required-fields"])
        self.assertEqual(
            {
                "optional_for": SOURCE_REFS_OPTIONAL_EVENTS,
                "required_non_empty_for": SOURCE_REFS_REQUIRED_EVENTS,
                "recommended_for": SOURCE_REFS_RECOMMENDED_EVENTS,
            },
            schema["x-source-refs-policy"],
        )
        self.assertIn("单会话内严格递增", require_string(self, schema["x-sequence-rule"], "x-sequence-rule"))
        self.assertIn("hidden chain-of-thought", require_string(self, schema["x-audit-summary-policy"], "x-audit-summary-policy"))


class DomainEventFixtureTests(unittest.TestCase):
    def test_valid_domain_event_fixture_when_validated(self) -> None:
        fixture = require_object(self, load_json(FIXTURES_DIR / "domain_event_valid.json"), "fixture")

        events = require_sequence(self, fixture["events"], "events")
        self.assertEqual(
            {"resume_registered", "question_created", "runtime_error_recorded"},
            {require_string(self, require_object(self, event, "event")["event_type"], "event.event_type") for event in events},
        )
        for event in events:
            self.assertEqual([], validate_domain_event(event, PAYLOAD_FIELDS_BY_EVENT_TYPE))
        self.assertEqual([], validate_sequence_continuity(events))

    def test_invalid_domain_event_fixture_when_validated(self) -> None:
        fixture = require_object(self, load_json(FIXTURES_DIR / "domain_event_invalid.json"), "fixture")

        cases = require_sequence(self, fixture["cases"], "cases")

        expected_case_names = {"sequence_gap", "event_type_not_allowed", "answer_submitted_missing_answer_text", "missing_session_id"}
        self.assertTrue(
            expected_case_names
            <= {require_string(self, require_object(self, case, "case")["name"], "case.name") for case in cases},
        )
        for case_value in cases:
            case = require_object(self, case_value, "case")
            events = require_sequence(self, case["events"], "case.events")

            errors: list[str] = []
            for event in events:
                errors.extend(validate_domain_event(event, PAYLOAD_FIELDS_BY_EVENT_TYPE))
            errors.extend(validate_sequence_continuity(events))
            expected_error = require_string(self, case["expected_error"], "case.expected_error")
            case_name = require_string(self, case["name"], "case.name")
            self.assertTrue(
                any(expected_error in error for error in errors),
                msg=f"{case_name} errors were {errors}",
            )


if __name__ == "__main__":
    unittest.main()
