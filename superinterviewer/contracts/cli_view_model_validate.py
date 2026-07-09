from __future__ import annotations

from collections.abc import Collection, Sequence
from types import NoneType
from typing import Final, TypeAlias

try:
    from .tool_validate import validate_source_ref
except ImportError:  # pragma: no cover - direct script fallback
    from tool_validate import validate_source_ref


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

CLI_VIEW_MODEL_FIELDS: Final = set(
    "schema_version session_id lifecycle_state blocking_issue state_decision allowed_actions current_question feedback_summary coverage_analysis conflict_resolution next_actions report_path story_deposit_summary message source_refs privacy_summary".split()
)
ALLOWED_ACTIONS: Final = (
    "answer",
    "follow_up",
    "repeat_answer",
    "select_coverage",
    "end_session",
    "generate_report",
    "deposit_story",
    "handle_conflict",
    "view_evidence",
    "view_report",
    "view_story_library",
    "view_history",
    "exit",
)
FR9_NEXT_ACTIONS: Final = ("follow_up", "repeat_answer", "select_coverage", "end_session")
LIFECYCLE_STATES: Final = ("in_progress", "pending_report", "completed", None)
BLOCKING_ISSUES: Final = (None, "fact_conflict")
STATE_DECISIONS: Final = ("Allowed", "Blocked", "ReadOnly")
FORBIDDEN_FIELD_NAMES: Final = ("event_type", "state_change", "DomainEvent", "hidden_chain_of_thought")


def as_object(value: JsonValue) -> JsonObject | None:
    match value:  # noqa: MATCH_OK
        case dict() as data:
            return data
        case _:
            return None


def as_sequence(value: JsonValue) -> Sequence[JsonValue] | None:
    match value:  # noqa: MATCH_OK
        case list() as items:
            return items
        case _:
            return None


def as_string(value: JsonValue) -> str | None:
    match value:  # noqa: MATCH_OK
        case str() as text:
            return text
        case _:
            return None


def add_error(errors: list[str], error: str) -> None:
    if error not in errors:
        errors.append(error)


def missing_field_errors(data: JsonObject, fields: Collection[str], prefix: str) -> list[str]:
    return [f"{prefix}.{field} is required" if prefix else f"{field} is required" for field in sorted(fields) if field not in data]


def validate_known_fields(data: JsonObject, fields: Collection[str], prefix: str) -> list[str]:
    errors = missing_field_errors(data, fields, prefix)
    for field in sorted(set(data) - set(fields)):
        label = f"{prefix}.{field}" if prefix else field
        add_error(errors, f"{label} is not allowed")
    return errors


def validate_forbidden_fields(value: JsonValue, prefix: str) -> list[str]:
    errors: list[str] = []
    data = as_object(value)
    if data is not None:
        for field, child in data.items():
            label = f"{prefix}.{field}" if prefix else field
            if field in FORBIDDEN_FIELD_NAMES:
                add_error(errors, f"{label} is not allowed")
            for error in validate_forbidden_fields(child, label):
                add_error(errors, error)
        return errors

    items = as_sequence(value)
    if items is None:
        return errors
    for index, item in enumerate(items):
        child_prefix = f"{prefix}[{index}]"
        for error in validate_forbidden_fields(item, child_prefix):
            add_error(errors, error)
    return errors


def require_non_empty_string(data: JsonObject, field: str, prefix: str) -> list[str]:
    label = f"{prefix}.{field}" if prefix else field
    text = as_string(data.get(field))
    if text is None or text == "":
        return [f"{label} must be a non-empty string"]
    return []


def validate_string_or_null(value: JsonValue, label: str) -> list[str]:
    if value is None or as_string(value) is not None:
        return []
    return [f"{label} must be a string or null"]


def validate_string_sequence(value: JsonValue, label: str) -> list[str]:
    items = as_sequence(value)
    if items is None:
        return [f"{label} must be a list"]
    return [f"{label}[{index}] must be a string" for index, item in enumerate(items) if as_string(item) is None]


def validate_source_refs(value: JsonValue, label: str) -> list[str]:
    items = as_sequence(value)
    if items is None:
        return [f"{label} must be a list"]
    errors: list[str] = []
    for index, item in enumerate(items):
        errors.extend(validate_source_ref(item, f"{label}[{index}]"))
    return errors


def validate_allowed_actions(value: JsonValue) -> list[str]:
    items = as_sequence(value)
    if items is None:
        return ["allowed_actions must be a list"]
    errors: list[str] = []
    for index, item in enumerate(items):
        label = f"allowed_actions[{index}]"
        action = as_object(item)
        if action is None:
            add_error(errors, f"{label} must be an object")
            continue
        for error in validate_known_fields(action, {"action", "label", "reason"}, label):
            add_error(errors, error)
        if action.get("action") not in ALLOWED_ACTIONS:
            add_error(errors, f"{label}.action is not allowed")
        for error in require_non_empty_string(action, "label", label):
            add_error(errors, error)
        for error in validate_string_or_null(action.get("reason"), f"{label}.reason"):
            add_error(errors, error)
    return errors


def validate_current_question(value: JsonValue) -> list[str]:
    if value is None:
        return []
    data = as_object(value)
    if data is None:
        return ["current_question must be an object or null"]
    fields = {"question_id", "question_text", "coverage_id", "coverage_name", "rationale", "source_refs"}
    errors = validate_known_fields(data, fields, "current_question")
    for field in sorted(fields - {"source_refs"}):
        errors.extend(require_non_empty_string(data, field, "current_question"))
    errors.extend(validate_source_refs(data.get("source_refs"), "current_question.source_refs"))
    return errors


def validate_feedback_dimension(value: JsonValue, label: str) -> list[str]:
    data = as_object(value)
    if data is None:
        return [f"{label} must be an object"]
    fields = {"name", "weight", "score", "rationale", "gains", "losses", "improvements", "evidence"}
    errors = validate_known_fields(data, fields, label)
    for field in ["name", "rationale"]:
        errors.extend(require_non_empty_string(data, field, label))
    for field in ["weight", "score"]:
        number = data.get(field)
        if not isinstance(number, int | float) or isinstance(number, bool):
            errors.append(f"{label}.{field} must be a number")
    for field in ["gains", "losses", "improvements", "evidence"]:
        errors.extend(validate_string_sequence(data.get(field), f"{label}.{field}"))
    return errors


def validate_feedback_score(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["feedback_summary.score must be an object or null"]
    fields = {"weighted_total", "dimensions", "training_disclaimer"}
    errors = validate_known_fields(data, fields, "feedback_summary.score")
    weighted_total = data.get("weighted_total")
    if not isinstance(weighted_total, int | float) or isinstance(weighted_total, bool):
        errors.append("feedback_summary.score.weighted_total must be a number")
    dimensions = as_sequence(data.get("dimensions"))
    if dimensions is None:
        errors.append("feedback_summary.score.dimensions must be a list")
    else:
        for index, item in enumerate(dimensions):
            errors.extend(validate_feedback_dimension(item, f"feedback_summary.score.dimensions[{index}]"))
    disclaimer = as_string(data.get("training_disclaimer"))
    if "training_disclaimer" in data and (disclaimer is None or "训练" not in disclaimer):
        errors.append("feedback_summary.score.training_disclaimer must contain training usage boundary")
    return errors


def validate_feedback_summary(value: JsonValue) -> list[str]:
    if value is None:
        return []
    data = as_object(value)
    if data is None:
        return ["feedback_summary must be an object or null"]
    fields = {"has_feedback", "score", "reference_answer_available", "reference_answer", "source_refs"}
    errors = missing_field_errors(data, {"has_feedback", "reference_answer_available", "reference_answer", "source_refs"}, "feedback_summary")
    for field in ["has_feedback", "reference_answer_available"]:
        if field in data and not isinstance(data.get(field), bool):
            errors.append(f"feedback_summary.{field} must be boolean")
    if "score" in data and data.get("score") is not None:
        errors.extend(validate_feedback_score(data["score"]))
    errors.extend(validate_reference_answer(data.get("reference_answer")))
    for error in validate_source_refs(data.get("source_refs"), "feedback_summary.source_refs"):
        add_error(errors, error)
    for field in sorted(set(data) - fields):
        add_error(errors, f"feedback_summary.{field} is not allowed")
    return errors


def validate_reference_answer(value: JsonValue | None) -> list[str]:
    if value is None:
        return []
    data = as_object(value)
    if data is None:
        return ["feedback_summary.reference_answer must be an object or null"]
    fields = {"full", "compact"}
    errors = validate_known_fields(data, fields, "feedback_summary.reference_answer")
    errors.extend(require_non_empty_string(data, "full", "feedback_summary.reference_answer"))
    errors.extend(validate_string_or_null(data.get("compact"), "feedback_summary.reference_answer.compact"))
    return errors


def validate_coverage_analysis(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["coverage_analysis must be an object"]
    errors = validate_known_fields(data, {"status", "items"}, "coverage_analysis")
    if data.get("status") not in ("已覆盖", "需加强", "可结束"):
        errors.append("coverage_analysis.status is not allowed")
    items = as_sequence(data.get("items"))
    if items is None:
        errors.append("coverage_analysis.items must be a list")
        return errors
    for index, item in enumerate(items):
        errors.extend(validate_coverage_item(item, f"coverage_analysis.items[{index}]"))
    return errors


def validate_coverage_item(value: JsonValue, label: str) -> list[str]:
    data = as_object(value)
    if data is None:
        return [f"{label} must be an object"]
    fields = {"coverage_id", "name", "weight", "status", "status_label", "mastery", "evidence_summary", "next_suggestion", "trace_refs"}
    errors = validate_known_fields(data, fields, label)
    for field in ["coverage_id", "name", "status", "status_label", "evidence_summary", "next_suggestion"]:
        errors.extend(require_non_empty_string(data, field, label))
    if data.get("status") not in ("new", "in_progress", "covered", "weak"):
        errors.append(f"{label}.status is not allowed")
    if data.get("status_label") not in ("未开始", "进行中", "已覆盖", "需加强"):
        errors.append(f"{label}.status_label is not allowed")
    for field in ["weight", "mastery"]:
        number = data.get(field)
        if not isinstance(number, int | float) or isinstance(number, bool):
            errors.append(f"{label}.{field} must be a number")
    errors.extend(validate_source_refs(data.get("trace_refs"), f"{label}.trace_refs"))
    return errors


def validate_conflict_resolution(value: JsonValue | None) -> list[str]:
    if value is None:
        return []
    data = as_object(value)
    if data is None:
        return ["conflict_resolution must be an object or null"]
    fields = {"conflict_id", "evidence", "options", "impact_summary"}
    errors = validate_known_fields(data, fields, "conflict_resolution")
    errors.extend(require_non_empty_string(data, "conflict_id", "conflict_resolution"))
    errors.extend(require_non_empty_string(data, "impact_summary", "conflict_resolution"))
    errors.extend(validate_source_refs(data.get("evidence"), "conflict_resolution.evidence"))
    options = as_sequence(data.get("options"))
    if options is None:
        errors.append("conflict_resolution.options must be a list")
        return errors
    for index, option in enumerate(options):
        errors.extend(validate_conflict_option(option, f"conflict_resolution.options[{index}]"))
    return errors


def validate_conflict_option(value: JsonValue, label: str) -> list[str]:
    data = as_object(value)
    if data is None:
        return [f"{label} must be an object"]
    fields = {"option_id", "label", "impact", "pros", "cons", "recommended", "recommendation_reason"}
    errors = validate_known_fields(data, fields, label)
    for field in ["option_id", "label", "impact", "pros", "cons", "recommendation_reason"]:
        errors.extend(require_non_empty_string(data, field, label))
    if "recommended" in data and not isinstance(data.get("recommended"), bool):
        errors.append(f"{label}.recommended must be boolean")
    return errors


def validate_next_actions(value: JsonValue) -> list[str]:
    items = as_sequence(value)
    if items is None:
        return ["next_actions must be a list"]
    errors: list[str] = []
    for index, item in enumerate(items):
        label = f"next_actions[{index}]"
        action = as_object(item)
        if action is None:
            add_error(errors, f"{label} must be an object")
            continue
        errors.extend(validate_known_fields(action, {"action", "reason"}, label))
        if action.get("action") not in FR9_NEXT_ACTIONS:
            add_error(errors, f"{label}.action is not allowed")
        errors.extend(require_non_empty_string(action, "reason", label))
    return errors


def validate_story_deposit_summary(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["story_deposit_summary must be an object"]
    errors = validate_known_fields(data, {"candidate_count", "unreviewed_card_count", "card_paths"}, "story_deposit_summary")
    for field in ["candidate_count", "unreviewed_card_count"]:
        count = data.get(field)
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            errors.append(f"story_deposit_summary.{field} must be a non-negative integer")
    errors.extend(validate_string_sequence(data.get("card_paths"), "story_deposit_summary.card_paths"))
    return errors


def validate_cli_view_model(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["CliViewModel must be an object"]

    errors = validate_forbidden_fields(value, "")
    for error in validate_known_fields(data, CLI_VIEW_MODEL_FIELDS, ""):
        add_error(errors, error)
    if data.get("schema_version") != "cli_view_model.v1":
        add_error(errors, "schema_version must be cli_view_model.v1")
    if "lifecycle_state" in data and data.get("lifecycle_state") not in LIFECYCLE_STATES:
        add_error(errors, "lifecycle_state is not allowed")
    if "blocking_issue" in data and data.get("blocking_issue") not in BLOCKING_ISSUES:
        add_error(errors, "blocking_issue is not allowed")
    if "state_decision" in data and data.get("state_decision") not in STATE_DECISIONS:
        add_error(errors, "state_decision is not allowed")
    for field in ["session_id", "report_path", "message"]:
        if field in data:
            errors.extend(validate_string_or_null(data[field], field))
    if "privacy_summary" in data:
        errors.extend(require_non_empty_string(data, "privacy_summary", ""))
    errors.extend(validate_allowed_actions(data.get("allowed_actions")))
    errors.extend(validate_current_question(data.get("current_question")))
    errors.extend(validate_feedback_summary(data.get("feedback_summary")))
    errors.extend(validate_coverage_analysis(data.get("coverage_analysis")))
    errors.extend(validate_conflict_resolution(data.get("conflict_resolution")))
    errors.extend(validate_next_actions(data.get("next_actions")))
    errors.extend(validate_story_deposit_summary(data.get("story_deposit_summary")))
    errors.extend(validate_source_refs(data.get("source_refs"), "source_refs"))
    return errors
