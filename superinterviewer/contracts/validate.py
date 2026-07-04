from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from types import NoneType
from typing import Final, Literal, TypeAlias, assert_never


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
ContractName: TypeAlias = Literal["tool_request", "tool_result", "tool_spec", "skill_contract", "review_result", "cli_view_model"]
Outcome: TypeAlias = Literal["accepted", "rejected"]


class ContractValidatorLoadError(TypeError):
    """Raised when a contract validator module exposes the wrong shape."""


def load_skill_contract_validator() -> tuple[tuple[str, ...], Callable[[JsonValue], list[str]]]:
    module = import_module(".skill_contract_validate", package=__package__) if __package__ else import_module("skill_contract_validate")
    ids = getattr(module, "SKILL_CONTRACT_IDS")
    validator = getattr(module, "validate_skill_contract")
    if not isinstance(ids, tuple) or not callable(validator):
        raise ImportError("skill_contract_validate must expose ids and validator")

    def validate(value: JsonValue) -> list[str]:
        result = validator(value)
        if not isinstance(result, list):
            raise ContractValidatorLoadError("skill_contract validator must return list[str]")
        return [str(error) for error in result]

    return tuple(str(skill_id) for skill_id in ids), validate


def load_contract_validator(module_name: str, validator_name: str) -> Callable[[JsonValue], list[str]]:
    module = import_module(f".{module_name}", package=__package__) if __package__ else import_module(module_name)
    validator = getattr(module, validator_name)
    if not callable(validator):
        raise ImportError(f"{module_name} must expose {validator_name}")

    def validate(value: JsonValue) -> list[str]:
        result = validator(value)
        if not isinstance(result, list):
            raise ContractValidatorLoadError(f"{module_name}.{validator_name} must return list[str]")
        return [str(error) for error in result]

    return validate


SKILL_CONTRACT_IDS, validate_skill_contract = load_skill_contract_validator()
validate_tool_request = load_contract_validator("tool_validate", "validate_tool_request")
validate_tool_result = load_contract_validator("tool_validate", "validate_tool_result")
validate_tool_spec = load_contract_validator("tool_validate", "validate_tool_spec")
validate_review_result = load_contract_validator("review_result_validate", "validate_review_result")
validate_cli_view_model = load_contract_validator("cli_view_model_validate", "validate_cli_view_model")

CONTRACTS_DIR: Final = Path(__file__).resolve().parent
FIXTURES_DIR: Final = CONTRACTS_DIR / "fixtures"


@dataclass(frozen=True, slots=True)
class FixtureExpectation:
    relative_path: str
    contract: ContractName
    expected: Outcome


@dataclass(frozen=True, slots=True)
class ValidationRow:
    fixture: str
    expected: Outcome
    actual: Outcome
    errors: tuple[str, ...]
    matched: bool


FIXTURE_EXPECTATIONS: Final = (
    FixtureExpectation("tool_request/valid.json", "tool_request", "accepted"),
    FixtureExpectation("tool_request/missing_scope_type.json", "tool_request", "rejected"),
    FixtureExpectation("tool_request/empty_scope_type.json", "tool_request", "rejected"),
    FixtureExpectation("tool_result/valid.json", "tool_result", "accepted"),
    FixtureExpectation("tool_result/invalid_status_success.json", "tool_result", "rejected"),
    FixtureExpectation("tool_result/forbidden_event_type.json", "tool_result", "rejected"),
    FixtureExpectation("tool_spec/valid.json", "tool_spec", "accepted"),
    FixtureExpectation("tool_spec/missing_tool_name.json", "tool_spec", "rejected"),
    FixtureExpectation("tool_spec/invalid_privacy_class.json", "tool_spec", "rejected"),
    *(FixtureExpectation(f"skill_contract/{skill_id}.json", "skill_contract", "accepted") for skill_id in SKILL_CONTRACT_IDS),
    FixtureExpectation("skill_contract/_invalid_missing_reviewer_requirement.json", "skill_contract", "rejected"),
    FixtureExpectation("skill_contract/_invalid_unknown_skill_id.json", "skill_contract", "rejected"),
    FixtureExpectation("review_result/accepted.json", "review_result", "accepted"),
    FixtureExpectation("review_result/retryable_error.json", "review_result", "accepted"),
    FixtureExpectation("review_result/blocking_error.json", "review_result", "accepted"),
    FixtureExpectation("review_result/invalid_decision_rejected.json", "review_result", "rejected"),
    FixtureExpectation("review_result/missing_policy_no_hidden_chain_of_thought.json", "review_result", "rejected"),
    FixtureExpectation("review_result/accepted_null_hash.json", "review_result", "rejected"),
    FixtureExpectation("cli_view_model/success_full.json", "cli_view_model", "accepted"),
    FixtureExpectation("cli_view_model/success_fact_conflict_narrowed.json", "cli_view_model", "accepted"),
    FixtureExpectation("cli_view_model/invalid_action_enum.json", "cli_view_model", "rejected"),
    FixtureExpectation("cli_view_model/invalid_forbidden_field.json", "cli_view_model", "rejected"),
    FixtureExpectation("cli_view_model/invalid_lifecycle_state.json", "cli_view_model", "rejected"),
    FixtureExpectation("cli_view_model/invalid_missing_training_disclaimer.json", "cli_view_model", "rejected"),
    FixtureExpectation("cli_view_model/invalid_next_action_generate_report.json", "cli_view_model", "rejected"),
    FixtureExpectation("cli_view_model/invalid_source_ref_missing_summary.json", "cli_view_model", "rejected"),
)


def load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def as_object(value: JsonValue) -> JsonObject | None:
    match value:  # noqa: MATCH_OK
        case dict() as data:
            return data
        case _:
            return None


def as_string(value: JsonValue) -> str | None:
    match value:  # noqa: MATCH_OK
        case str() as text:
            return text
        case _:
            return None


def validate_payload(contract: ContractName, data: JsonValue) -> list[str]:
    match contract:
        case "tool_request":
            return validate_tool_request(data)
        case "tool_result":
            return validate_tool_result(data)
        case "tool_spec":
            return validate_tool_spec(data)
        case "skill_contract":
            return validate_skill_contract(data)
        case "review_result":
            return validate_review_result(data)
        case "cli_view_model":
            return validate_cli_view_model(data)
        case unreachable:
            assert_never(unreachable)


def fixture_payload(expectation: FixtureExpectation) -> tuple[JsonValue, str | None]:
    raw = load_json(FIXTURES_DIR / expectation.relative_path)
    if expectation.expected == "accepted":
        return raw, None
    case = as_object(raw)
    if case is None:
        return raw, "fixture case must be an object"
    return case.get("data"), as_string(case.get("expected_error"))


def run_fixture(expectation: FixtureExpectation) -> ValidationRow:
    payload, expected_error = fixture_payload(expectation)
    errors = validate_payload(expectation.contract, payload)
    actual: Outcome = "accepted" if not errors else "rejected"
    matched = expectation.expected == actual
    if expected_error is not None and not any(expected_error in error for error in errors):
        matched = False
        errors.append(f"expected error did not match: {expected_error}")
    return ValidationRow(expectation.relative_path, expectation.expected, actual, tuple(errors), matched)


def row_to_json(row: ValidationRow) -> JsonObject:
    return {
        "fixture": row.fixture,
        "expected": row.expected,
        "actual": row.actual,
        "matched": row.matched,
        "errors": list(row.errors),
    }


def main() -> int:
    rows = [run_fixture(expectation) for expectation in FIXTURE_EXPECTATIONS]
    report: JsonObject = {
        "ok": all(row.matched for row in rows),
        "results": [row_to_json(row) for row in rows],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] is True else 1


if __name__ == "__main__":
    raise SystemExit(main())
