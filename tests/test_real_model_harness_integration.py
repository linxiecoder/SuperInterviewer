from __future__ import annotations

import json
import unittest
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final, TypeAlias, assert_never

from superinterviewer.agents.conflict_agent import ConflictAgentFakeHarness
from superinterviewer.agents.evaluator_agent import EvaluatorAgentFakeHarness
from superinterviewer.agents.harness import (
    EvaluatorAgentRealHarness,
    PlannerAgentRealHarness,
    ReviewerAgentRealHarness,
    SdkRunRequest,
    WriterAgentRealHarness,
)
from superinterviewer.agents.model_provider import agent_harness_for, real_model_enabled, reviewer_harness_for
from superinterviewer.agents.planner_agent import PlannerAgentFakeHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.agents.writer_agent import WriterAgentFakeHarness
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.context.context_pack_builder import ContextTaskType
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue
from superinterviewer.skills.enforcement import SkillContractEnforcer


ROOT: Final = Path(__file__).resolve().parents[1]
SKILL_CONTENT: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content"
FORBIDDEN_FIELDS: Final = frozenset(("next_state", "state_change", "transition", "commit_intent", "event_type"))
JsonList: TypeAlias = list[JsonValue]


@dataclass(frozen=True, slots=True)
class FakeAgentTask:
    task_id: str = "task_coverage_001"
    session_id: str = "session_001"
    agent_id: str = "PlannerAgent"
    skill_id: str = "coverage_plan_v1"
    output_type: str = "coverage_plan"
    retry_count: int = 0


@dataclass(frozen=True, slots=True)
class Task:
    task_id: str
    session_id: str
    agent_id: str
    skill_id: str
    output_type: str
    retry_count: int = 0


@dataclass(slots=True)  # noqa: MUTABLE_OK
class RecordingSdkRunner:
    output: JsonObject
    requests: list[SdkRunRequest] = field(default_factory=list)

    def run(self, request: SdkRunRequest) -> JsonObject:
        self.requests.append(request)
        return self.output


def load_json(path: Path) -> JsonObject:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    match value:
        case dict() as data:
            return data
        case None | bool() | int() | float() | str() | list() as unexpected:
            raise AssertionError(f"{path} must contain an object: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def success_content(skill_id: str, sample_name: str) -> JsonObject:
    sample = load_json(SKILL_CONTENT / skill_id / sample_name)
    match sample.get("content"):
        case dict() as content:
            return content
        case None | bool() | int() | float() | str() | list() as unexpected:
            raise AssertionError(f"sample.content must be an object: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def contract(skill_id: str) -> JsonObject:
    return load_json(SKILL_CONTENT / skill_id / "contract.json")


def source_ref(source_id: str, source_type: str, summary: str) -> SourceRef:
    return SourceRef(
        source_type=source_type,
        source_id=source_id,
        path=f"sessions/session_001/{source_id}.json",
        span=SourceSpan(start=1, end=8),
        summary=summary,
    )


def context_pack() -> ContextPack:
    refs = (
        source_ref("resume_snippet_1", "resume", "候选人负责过分布式缓存服务设计与维护"),
        source_ref("job_snippet_1", "job", "岗位要求具备高并发系统调优经验"),
    )
    facts = tuple(
        MemoryFact(
            fact_id=f"fact_{ref.source_id}",
            fact_type=ref.source_type,
            text=ref.summary,
            source_refs=(ref,),
            privacy_class="private",
        )
        for ref in refs
    )
    return ContextPack(
        task_type=ContextTaskType.QUESTION,
        facts=facts,
        source_refs=refs,
        scope_summary="session_id=session_001",
    )


def assert_no_forbidden_fields(test_case: unittest.TestCase, value: JsonValue) -> None:
    match value:
        case dict() as data:
            test_case.assertTrue(FORBIDDEN_FIELDS.isdisjoint(data))
            for child in data.values():
                assert_no_forbidden_fields(test_case, child)
        case list() as items:
            for item in items:
                assert_no_forbidden_fields(test_case, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


def list_field(data: JsonObject, field_name: str) -> JsonList:
    match data.get(field_name):
        case list() as items:
            return items
        case None | bool() | int() | float() | str() | dict() as unexpected:
            raise AssertionError(f"{field_name} must be a list: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


class RealModelHarnessIntegrationTests(unittest.TestCase):
    def test_provider_routes_to_fake_without_model_key_or_when_forced(self) -> None:
        # Given
        no_key_env = {"SUPERINTERVIEWER_AGENT_PROVIDER": "auto"}
        forced_fake_env = {"SUPERINTERVIEWER_AGENT_PROVIDER": "fake", "OPENAI_API_KEY": "sk-test"}

        # When / Then
        self.assertFalse(real_model_enabled(no_key_env))
        self.assertIsInstance(agent_harness_for("PlannerAgent", no_key_env), PlannerAgentFakeHarness)
        self.assertFalse(real_model_enabled(forced_fake_env))
        self.assertIsInstance(agent_harness_for("PlannerAgent", forced_fake_env), PlannerAgentFakeHarness)

    def test_provider_routes_core_agents_to_real_with_key_and_leaves_task9_fake(self) -> None:
        # Given
        env = {"OPENAI_API_KEY": "sk-test"}

        # When / Then
        self.assertTrue(real_model_enabled(env))
        self.assertIsInstance(agent_harness_for("PlannerAgent", env), PlannerAgentRealHarness)
        self.assertIsInstance(agent_harness_for("WriterAgent", env), WriterAgentRealHarness)
        self.assertIsInstance(agent_harness_for("EvaluatorAgent", env), EvaluatorAgentRealHarness)
        self.assertIsInstance(reviewer_harness_for(env), ReviewerAgentRealHarness)
        self.assertIsInstance(agent_harness_for("ConflictAgent", env), ConflictAgentFakeHarness)
        self.assertIsInstance(agent_harness_for("WriterAgent", {"SUPERINTERVIEWER_AGENT_PROVIDER": "fake", "OPENAI_API_KEY": "sk-test"}), WriterAgentFakeHarness)
        self.assertIsInstance(reviewer_harness_for({"SUPERINTERVIEWER_AGENT_PROVIDER": "fake", "OPENAI_API_KEY": "sk-test"}), ReviewerAgentFakeHarness)

    def test_real_planner_uses_authoritative_contract_prompt_and_validates_output_schema(self) -> None:
        # Given
        runner = RecordingSdkRunner(success_content("coverage_plan_v1", "success_example.json"))
        harness = PlannerAgentRealHarness(sdk_runner=runner)
        stale_skill: JsonObject = {"skill_id": "coverage_plan_v1", "prompt_template": "WRONG_TEMPLATE"}

        # When
        draft = harness.run(FakeAgentTask(), context_pack(), stale_skill)

        # Then
        self.assertEqual("PlannerAgent", draft["agent_id"])
        self.assertEqual("coverage_plan_v1", draft["skill_id"])
        self.assertTrue(SkillContractEnforcer.check_output_schema(draft, contract("coverage_plan_v1")).allowed)
        self.assertEqual(1, len(runner.requests))
        request = runner.requests[0]
        self.assertIn("PlannerAgent（考点规划智能体）", request.prompt)
        self.assertNotIn("WRONG_TEMPLATE", request.prompt)
        self.assertFalse(request.session_enabled)
        self.assertFalse(request.tool_calls_enabled)
        self.assertFalse(request.handoff_enabled)
        self.assertTrue(request.tracing_disabled)
        self.assertEqual({"task_id", "agent_id", "skill_id", "source_ref_ids"}, set(request.trace_metadata))
        self.assertNotIn("候选人负责过分布式缓存服务设计与维护", str(request.trace_metadata))
        assert_no_forbidden_fields(self, draft)

    def test_real_planner_marks_retryable_when_schema_validation_fails(self) -> None:
        # Given
        runner = RecordingSdkRunner({"wrong": "shape"})
        harness = PlannerAgentRealHarness(sdk_runner=runner)

        # When
        draft = harness.run(FakeAgentTask(), context_pack(), contract("coverage_plan_v1"))

        # Then
        self.assertFalse(SkillContractEnforcer.check_output_schema(draft, contract("coverage_plan_v1")).allowed)
        self.assertIn("retryable_error:output_schema_mismatch", list_field(draft, "warnings"))
        assert_no_forbidden_fields(self, draft)

    def test_real_planner_rejects_forbidden_model_output_before_runtime(self) -> None:
        # Given
        runner = RecordingSdkRunner({"next_state": "done"})
        harness = PlannerAgentRealHarness(sdk_runner=runner)

        # When
        draft = harness.run(FakeAgentTask(), context_pack(), contract("coverage_plan_v1"))

        # Then
        self.assertIn("retryable_error:forbidden_model_output", list_field(draft, "warnings"))
        self.assertNotIn("next_state", str(draft["content"]))
        assert_no_forbidden_fields(self, draft)

    def test_real_writer_and_evaluator_validate_authoritative_skill_outputs(self) -> None:
        cases = (
            (
                WriterAgentRealHarness,
                Task("task_question_001", "session_001", "WriterAgent", "question_generation_v1", "question"),
                "question_generation_v1",
                "success_example_initial.json",
            ),
            (
                EvaluatorAgentRealHarness,
                Task("task_feedback_001", "session_001", "EvaluatorAgent", "backend_feedback_v1", "feedback"),
                "backend_feedback_v1",
                "success_example.json",
            ),
        )
        for harness_type, task, skill_id, sample_name in cases:
            with self.subTest(skill_id=skill_id):
                # Given
                runner = RecordingSdkRunner(success_content(skill_id, sample_name))
                harness = harness_type(sdk_runner=runner)

                # When
                draft = harness.run(task, context_pack(), {"skill_id": skill_id, "prompt_template": "WRONG_TEMPLATE"})

                # Then
                self.assertTrue(SkillContractEnforcer.check_output_schema(draft, contract(skill_id)).allowed)
                self.assertEqual(task.agent_id, draft["agent_id"])
                self.assertEqual(skill_id, draft["skill_id"])
                self.assertNotIn("WRONG_TEMPLATE", runner.requests[0].prompt)
                assert_no_forbidden_fields(self, draft)

    def test_real_reviewer_returns_review_result_and_validates_review_contract(self) -> None:
        # Given
        runner = RecordingSdkRunner(load_json(SKILL_CONTENT / "review_contract_v1" / "success_example_feedback_accepted.json"))
        harness = ReviewerAgentRealHarness(sdk_runner=runner)
        draft = load_json(SKILL_CONTENT / "backend_feedback_v1" / "success_example.json")

        # When
        result = harness.review(draft, context_pack(), {"skill_id": "review_contract_v1", "prompt_template": "WRONG_TEMPLATE"})

        # Then
        self.assertTrue(SkillContractEnforcer.check_output_schema({"content": result}, contract("review_contract_v1")).allowed)
        self.assertEqual("ReviewerAgent", result["reviewer_agent_id"])
        self.assertIn("ReviewerAgent 审查模板", runner.requests[0].prompt)
        self.assertNotIn("WRONG_TEMPLATE", runner.requests[0].prompt)
        assert_no_forbidden_fields(self, result)


if __name__ == "__main__":
    unittest.main()
