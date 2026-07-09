from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal, TypeAlias, assert_never

from superinterviewer.cli.parser import RawCommand
from superinterviewer.cli.view_model import CliViewModel, JsonObject
from superinterviewer.contracts.cli_view_model_validate import validate_cli_view_model


SampleName: TypeAlias = Literal["no_active", "in_progress", "fact_conflict", "pending_report", "completed"]

FIXTURE_DIR: Final = Path(__file__).resolve().parents[3] / "superinterviewer" / "contracts" / "fixtures" / "cli_view_model"
SAMPLE_VIEW_MODELS: Final[tuple[SampleName, ...]] = ("no_active", "in_progress", "fact_conflict", "pending_report", "completed")


@dataclass(frozen=True, slots=True)
class FakeRuntimeError(Exception):
    detail: str

    def __str__(self) -> str:
        return self.detail


def handle_raw_command(raw: RawCommand) -> CliViewModel:
    """Temporary 7-1 fake for SuperInterviewerRuntime.handle_raw_command(raw)."""
    intent = raw["intent"]
    match intent:
        case "create_session":
            return sample_view_model("in_progress")
        case "submit_answer":
            return sample_view_model("fact_conflict")
        case "menu":
            return sample_view_model("fact_conflict")
        case "done":
            return sample_view_model("pending_report")
        case "exit":
            return sample_view_model("no_active")
        case "resolve_conflict":
            return sample_view_model("in_progress")
        case "generate_report":
            return sample_view_model("pending_report")
        case unreachable:
            assert_never(unreachable)


def sample_view_model(name: SampleName) -> CliViewModel:
    match name:
        case "no_active":
            return _validate(_no_active())
        case "in_progress":
            return _validate(_in_progress())
        case "fact_conflict":
            return _validate(_fact_conflict())
        case "pending_report":
            return _validate(_pending_report())
        case "completed":
            return _validate(_completed())
        case unreachable:
            assert_never(unreachable)


def _load_fixture(name: str) -> CliViewModel:
    with (FIXTURE_DIR / name).open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    match data:  # noqa: MATCH_OK
        case dict() as model:
            return deepcopy(model)
        case _:
            raise FakeRuntimeError(f"{name} must be a JSON object")


def _action(action: str, label: str, reason: str | None) -> JsonObject:
    return {"action": action, "label": label, "reason": reason}


def _empty_story_deposit() -> JsonObject:
    return {"candidate_count": 0, "unreviewed_card_count": 0, "card_paths": []}


def _no_active() -> CliViewModel:
    return {
        "schema_version": "cli_view_model.v1",
        "session_id": None,
        "lifecycle_state": None,
        "blocking_issue": None,
        "state_decision": "ReadOnly",
        "allowed_actions": [
            _action("view_history", "继续进行中的历史模拟", "无活跃模拟时只读查看历史"),
            _action("view_story_library", "故事库", None),
            _action("exit", "退出", None),
        ],
        "current_question": None,
        "feedback_summary": None,
        "coverage_analysis": {"status": "需加强", "items": []},
        "conflict_resolution": None,
        "next_actions": [],
        "report_path": None,
        "story_deposit_summary": _empty_story_deposit(),
        "message": "当前没有活跃模拟。",
        "source_refs": [],
        "privacy_summary": "只展示只读摘要，未返回原始材料正文",
    }


def _in_progress() -> CliViewModel:
    model = _load_fixture("success_full.json")
    actions = model["allowed_actions"]
    if isinstance(actions, list):
        actions.append(_action("exit", "退出", "离开 CLI，不修改当前会话"))
    return model


def _fact_conflict() -> CliViewModel:
    return _load_fixture("success_fact_conflict_narrowed.json")


def _pending_report() -> CliViewModel:
    model = _load_fixture("success_full.json")
    model.update(
        {
            "lifecycle_state": "pending_report",
            "blocking_issue": None,
            "state_decision": "Allowed",
            "allowed_actions": [
                _action("view_history", "查看历史", "只读查看已结束的模拟记录"),
                _action("generate_report", "生成报告", "会话已结束，可以请求报告"),
                _action("exit", "退出", None),
            ],
            "current_question": None,
            "next_actions": [],
            "message": "会话已结束，可以生成训练报告。",
        }
    )
    return model


def _completed() -> CliViewModel:
    model = _load_fixture("success_full.json")
    model.update(
        {
            "lifecycle_state": "completed",
            "blocking_issue": None,
            "state_decision": "ReadOnly",
            "allowed_actions": [
                _action("view_report", "查看报告", "报告已经生成"),
                _action("deposit_story", "沉淀故事", "可将本轮素材沉淀为故事卡片"),
                _action("view_story_library", "查看故事库", None),
                _action("exit", "退出", None),
            ],
            "current_question": None,
            "feedback_summary": None,
            "next_actions": [],
            "report_path": "reports/session_20260703_001/report.md",
            "message": "模拟已完成，报告可查看。",
        }
    )
    return model


def _validate(model: CliViewModel) -> CliViewModel:
    errors = validate_cli_view_model(model)
    if errors:
        raise FakeRuntimeError(f"invalid fake CliViewModel: {errors[0]}")
    return model
