from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tests.support.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.cli.renderer import render_menu
from superinterviewer.contracts.cli_view_model_validate import validate_cli_view_model
from superinterviewer.runtime.commit import JsonObject, JsonValue
from superinterviewer.runtime.dependencies import AgentHarness, AgentTask, RuntimeDependencies
from superinterviewer.runtime.runtime import SuperInterviewerRuntime
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.storage.session_store import read_events_for_session
from superinterviewer.storage.workspace_store import WorkspaceStore
from tests.test_runtime_gap_repair import ExplicitConflictHarness
from tests.test_runtime_real_eventstore import (
    SESSION_ID,
    ContextPackBuilder,
    RealStoreMemoryAdapter,
    SkillLoader,
    payload_of,
    read_state,
    submit_answer_command,
)


DIMENSION_NAMES = ("技术深度", "架构设计", "复杂问题解决", "工程化交付", "业务判断与影响力")
DIMENSION_WEIGHTS = (0.3, 0.25, 0.2, 0.15, 0.1)
CONFLICT_OPTION_IDS = ("use_resume_fact", "use_current_answer", "keep_both_with_context", "defer_update")


class StructuredFeedbackHarness:
    def run(self, task: AgentTask, context: JsonObject, skill: JsonObject) -> JsonObject:
        refs = _source_refs(task.session_id)
        content = _feedback_content(refs) if task.output_type == "feedback" else {"conflicts": [], "source_refs": refs}
        return {
            "schema_version": "agent_draft.v1",
            "draft_id": f"draft_{task.task_id}_{task.retry_count}",
            "task_id": task.task_id,
            "session_id": task.session_id,
            "agent_id": task.agent_id,
            "skill_id": task.skill_id,
            "output_type": task.output_type,
            "content": content,
            "source_refs": refs,
            "confidence": "medium",
            "warnings": [],
            "audit_summary": "story_10_structured_feedback",
            "created_at": "2026-07-09T10:00:00+08:00",
        }


def _runtime(workspace_root: Path, harness: AgentHarness) -> SuperInterviewerRuntime:
    return SuperInterviewerRuntime(
        RuntimeDependencies(
            store=WorkspaceStore(workspace_root),
            memory=RealStoreMemoryAdapter(workspace_root),
            context_builder=ContextPackBuilder(),
            skill_loader=SkillLoader(),
            agent_harness=harness,
            reviewer_harness=ReviewerAgentFakeHarness(),
            validation_gate=RuntimeValidationGate(),
        )
    )


def _create_session_command() -> JsonObject:
    refs = _source_refs(SESSION_ID)
    return {
        "raw_text": "start",
        "intent": "create_session",
        "payload": {
            "session_id": SESSION_ID,
            "resume_id": "resume_001",
            "job_id": "job_001",
            "persona_id": "backend",
            "initial_coverage": [
                {"coverage_id": "coverage_001", "name": "技术深度", "weight": 0.4, "status": "in_progress", "evidence_refs": refs[:1]},
                {"coverage_id": "coverage_002", "name": "工程化交付", "weight": 0.35, "status": "covered", "evidence_refs": refs[:1]},
                {"coverage_id": "coverage_003", "name": "业务影响", "weight": 0.25, "status": "weak", "evidence_refs": refs[:1]},
            ],
            "source_refs": refs,
        },
    }


def _feedback_content(refs: list[JsonValue]) -> JsonObject:
    dimensions: list[JsonValue] = []
    for name, weight in zip(DIMENSION_NAMES, DIMENSION_WEIGHTS, strict=True):
        dimensions.append(
            {
                "name": name,
                "weight": weight,
                "score": 2.4,
                "rationale": f"{name}证据不足，回答中缺失可量化落地细节。",
                "strengths": ["能覆盖基础概念"],
                "loss_points": ["回答中缺失验证证据"],
                "improvement": "补充约束、指标和失败处理。",
            }
        )
    return {
        "feedback_id": "feedback_structured_001",
        "answer_id": "answer_structured_001",
        "coverage_id": "coverage_001",
        "dimensions": dimensions,
        "overall_score": 2.4,
        "disclaimer": "本评分用于训练改进，不代表真实招聘评价",
        "reference_answer": {
            "full": "我会先说明约束，再给方案取舍，最后补充监控和回滚。",
            "compact": "先讲约束、再讲取舍，最后补监控和回滚。",
        },
        "source_refs": refs,
    }


def _source_refs(session_id: str) -> list[JsonValue]:
    return [
        {
            "source_type": "question",
            "source_id": "question_001",
            "path": f"sessions/{session_id}/questions/question_001",
            "span": {"start": 0, "end": 1},
            "summary": "当前问题要求说明工程落地。",
        },
        {
            "source_type": "answer",
            "source_id": "answer_structured_001",
            "path": f"sessions/{session_id}/answers/answer_structured_001",
            "span": {"start": 0, "end": 1},
            "summary": "回答证据不足。",
        },
    ]


def _require_object(value: JsonValue, label: str) -> JsonObject:
    if not isinstance(value, dict):
        raise AssertionError(f"{label} must be an object")
    return value


def _require_list(value: JsonValue, label: str) -> list[JsonValue]:
    if not isinstance(value, list):
        raise AssertionError(f"{label} must be a list")
    return value


class Story10RuntimeFeedbackTests(unittest.TestCase):
    def test_submit_answer_returns_structured_feedback_reference_coverage_and_next_action(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime(workspace, StructuredFeedbackHarness())
            runtime.handle_raw_command(_create_session_command())

            # When
            view = runtime.handle_raw_command(submit_answer_command())
            events = read_events_for_session(workspace, SESSION_ID)
            state = read_state(workspace)

            # Then
            self.assertEqual([], validate_cli_view_model(view))
            feedback = _require_object(view["feedback_summary"], "feedback_summary")
            score = _require_object(feedback["score"], "feedback_summary.score")
            dimensions = _require_list(score["dimensions"], "score.dimensions")
            self.assertEqual(list(DIMENSION_NAMES), [str(_require_object(item, "dimension")["name"]) for item in dimensions])
            self.assertEqual(list(DIMENSION_WEIGHTS), [float(_require_object(item, "dimension")["weight"]) for item in dimensions])
            self.assertEqual(2.4, score["weighted_total"])
            for item in dimensions:
                dimension = _require_object(item, "dimension")
                self.assertTrue(_require_list(dimension["evidence"], "dimension.evidence"))
            reference = _require_object(feedback["reference_answer"], "feedback_summary.reference_answer")
            self.assertIn("监控", str(reference["full"]))

            coverage_panel = _require_object(view["coverage_analysis"], "coverage_analysis")
            self.assertEqual("需加强", coverage_panel["status"])
            coverage_items = _require_list(coverage_panel["items"], "coverage_analysis.items")
            self.assertEqual(3, len(coverage_items))
            refreshed = _require_object(coverage_items[0], "coverage item")
            self.assertEqual("coverage_001", refreshed["coverage_id"])
            self.assertEqual("需加强", refreshed["status_label"])
            self.assertIn("回答证据不足", refreshed["evidence_summary"])
            self.assertTrue(_require_list(refreshed["trace_refs"], "coverage trace_refs"))

            next_actions = _require_list(view["next_actions"], "next_actions")
            self.assertEqual("repeat_answer", _require_object(next_actions[0], "next action")["action"])
            self.assertIn("薄弱", str(_require_object(next_actions[0], "next action")["reason"]))
            self.assertEqual("weak", _require_object(_require_list(state["coverage"], "state.coverage")[0], "state.coverage[0]")["status"])
            feedback_payload = payload_of(events[-1])
            self.assertIn("reference_answer", feedback_payload)
            self.assertIn("coverage_updates", feedback_payload)

    def test_fact_conflict_view_exposes_default_confirmation_options(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime(workspace, ExplicitConflictHarness())
            runtime.handle_raw_command(_create_session_command())

            # When
            blocked_view = runtime.handle_raw_command(submit_answer_command())
            menu_view = runtime.handle_raw_command({"raw_text": "/menu", "intent": "menu", "payload": {"session_id": SESSION_ID}})
            rendered = render_menu(menu_view)

            # Then
            for view in (blocked_view, menu_view):
                self.assertEqual([], validate_cli_view_model(view))
                conflict = _require_object(view["conflict_resolution"], "conflict_resolution")
                options = _require_list(conflict["options"], "conflict_resolution.options")
                self.assertEqual(list(CONFLICT_OPTION_IDS), [str(_require_object(option, "option")["option_id"]) for option in options])
                for option in options:
                    data = _require_object(option, "option")
                    for field in ("impact", "pros", "cons", "recommended", "recommendation_reason"):
                        self.assertIn(field, data)
            self.assertIn("以简历为准", rendered)
            self.assertIn("保留两者并标注场景差异", rendered)


if __name__ == "__main__":
    unittest.main()
