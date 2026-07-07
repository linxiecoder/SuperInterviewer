from __future__ import annotations

import ast
import unittest
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import TypeAlias, assert_never

from superinterviewer.agents.harness import AgentHarness
from superinterviewer.agents.report_agent import ReportAgentFakeHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.context.context_pack_builder import ContextTaskType

JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
FORBIDDEN_FIELDS = {"next_state", "state_change", "transition", "commit_intent", "event_type", "lifecycle_state"}
CHAIN_OF_THOUGHT_MARKERS = ("首先", "然后", "我认为", "我的推理是")
REPORT_AGENT_PATH = Path("superinterviewer/agents/report_agent.py")


@dataclass(frozen=True, slots=True)
class FakeAgentTask:
    task_id: str = "task_report_001"
    session_id: str = "session_001"
    agent_id: str = "ReportAgent"
    skill_id: str = "report_generation_v1"
    output_type: str = "report"
    retry_count: int = 0


def source_ref(source_id: str, source_type: str) -> SourceRef:
    return SourceRef(
        source_type=source_type,
        source_id=source_id,
        path=f"sessions/session_001/{source_id}.json",
        span=SourceSpan(start=1, end=8),
        summary=f"{source_type} fragment",
    )


def memory_fact(fact_id: str, fact_type: str, *refs: SourceRef, text: str = "") -> MemoryFact:
    return MemoryFact(
        fact_id=fact_id,
        fact_type=fact_type,
        text=text or f"{fact_type} fact",
        source_refs=refs,
        privacy_class="private",
    )


def context_pack(*facts: MemoryFact) -> ContextPack:
    return ContextPack(
        task_type=ContextTaskType.REPORT,
        facts=facts,
        source_refs=tuple(ref for fact in facts for ref in fact.source_refs),
        scope_summary="session_id=session_001; lifecycle_state=pending_report; blocking_issue=null",
    )


def skill_contract() -> dict[str, JsonValue]:
    return {"skill_id": "report_generation_v1"}


def object_field(data: dict[str, JsonValue], field: str) -> dict[str, JsonValue]:
    match data.get(field):
        case dict() as child:
            return child
        case None | bool() | int() | float() | str() | list() as unexpected:
            raise AssertionError(f"{field} must be an object: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def list_field(data: dict[str, JsonValue], field: str) -> list[JsonValue]:
    match data.get(field):
        case list() as items:
            return items
        case None | bool() | int() | float() | str() | dict() as unexpected:
            raise AssertionError(f"{field} must be a list: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def assert_no_forbidden_keys(test: unittest.TestCase, value: JsonValue) -> None:
    match value:
        case dict() as data:
            test.assertTrue(FORBIDDEN_FIELDS.isdisjoint(data))
            for child in data.values():
                assert_no_forbidden_keys(test, child)
        case list() as items:
            for item in items:
                assert_no_forbidden_keys(test, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


def assert_no_chain_of_thought_text(test: unittest.TestCase, value: JsonValue) -> None:
    match value:
        case dict() as data:
            for child in data.values():
                assert_no_chain_of_thought_text(test, child)
        case list() as items:
            for item in items:
                assert_no_chain_of_thought_text(test, item)
        case str() as text:
            for marker in CHAIN_OF_THOUGHT_MARKERS:
                test.assertNotIn(marker, text)
        case None | bool() | int() | float():
            return
        case unreachable:
            assert_never(unreachable)


def sufficient_report_context() -> ContextPack:
    coverage_storage = source_ref("coverage_database_storage", "session")
    coverage_concurrency = source_ref("coverage_concurrency_performance", "session")
    return context_pack(
        memory_fact("coverage_database_storage", "coverage", coverage_storage, text="数据库与存储"),
        memory_fact("coverage_concurrency_performance", "coverage", coverage_concurrency, text="并发与性能"),
        memory_fact(
            "feedback_001",
            "feedback",
            source_ref("question_001", "question"),
            source_ref("answer_001", "answer"),
            source_ref("feedback_001", "feedback"),
        ),
        memory_fact(
            "feedback_002",
            "feedback",
            source_ref("question_002", "question"),
            source_ref("answer_002", "answer"),
            source_ref("feedback_002", "feedback"),
        ),
        memory_fact(
            "feedback_003",
            "feedback",
            source_ref("question_003", "question"),
            source_ref("answer_003", "answer"),
            source_ref("feedback_003", "feedback"),
        ),
        memory_fact("conflict_resolved_001", "conflict_status", source_ref("conflict_001", "session")),
    )


class ReportAgentFakeHarnessTests(unittest.TestCase):
    def test_run_returns_report_draft_with_fr25_shape_and_reviewer_accepted(self) -> None:
        # Given
        harness: AgentHarness = ReportAgentFakeHarness()

        # When
        first = harness.run(FakeAgentTask(), sufficient_report_context(), skill_contract())
        second = harness.run(FakeAgentTask(), sufficient_report_context(), skill_contract())

        # Then
        self.assertEqual("agent_draft.v1", first["schema_version"])
        self.assertEqual("ReportAgent", first["agent_id"])
        self.assertEqual("report", first["output_type"])
        self.assertEqual("task_report_001", first["task_id"])
        self.assertEqual("session_001", first["session_id"])
        self.assertEqual("report_generation_v1", first["skill_id"])
        self.assertNotEqual(first["draft_id"], second["draft_id"])
        self.assertEqual("medium", first["confidence"])
        datetime.fromisoformat(str(first["created_at"]))

        content = object_field(first, "content")
        for field in (
            "summary",
            "coverage_summary",
            "weak_points",
            "improvement_directions",
            "next_session_suggestions",
            "story_candidates",
            "question_details",
            "conflict_records",
            "sample_limitations",
        ):
            self.assertIn(field, content)
        self.assertNotIn("report_summary", content)
        self.assertEqual(False, object_field(content, "sample_limitations")["is_limited"])
        self.assertEqual(True, content["sample_size_marked"])
        self.assertEqual(3, len(list_field(content, "question_details")))
        self.assertGreaterEqual(len(list_field(first, "source_refs")), 1)
        self.assertGreaterEqual(len(list_field(content, "source_refs")), 1)
        for detail in list_field(content, "question_details"):
            detail_object = object_field({"detail": detail}, "detail")
            self.assertGreaterEqual(len(list_field(detail_object, "source_refs")), 1)
        for conflict in list_field(content, "conflict_records"):
            conflict_object = object_field({"conflict": conflict}, "conflict")
            self.assertEqual("resolved", conflict_object["status"])

        review_context = {
            "validated_draft": {"output_type": "report", "content": content},
            "current_session_state": {"blocking_issue": None},
            "question_answer_count": 3,
            "policy_checks": {
                "schema_valid": True,
                "source_refs_valid": True,
                "privacy_valid": True,
                "state_valid": True,
                "domain_scope_valid": True,
                "no_hidden_chain_of_thought": True,
            },
        }
        review = ReviewerAgentFakeHarness().review(first, review_context, {"skill_id": "review_contract_v1"})
        self.assertEqual("accepted", review["decision"])
        assert_no_forbidden_keys(self, first)
        assert_no_chain_of_thought_text(self, first)

    def test_run_marks_sample_limitations_when_feedback_or_coverage_is_insufficient(self) -> None:
        # Given
        harness = ReportAgentFakeHarness()
        context = context_pack(
            memory_fact(
                "feedback_001",
                "feedback",
                source_ref("question_001", "question"),
                source_ref("answer_001", "answer"),
                source_ref("feedback_001", "feedback"),
            )
        )

        # When
        draft = harness.run(FakeAgentTask(), context, skill_contract())

        # Then
        content = object_field(draft, "content")
        limitations = object_field(content, "sample_limitations")
        self.assertEqual(True, limitations["is_limited"])
        self.assertIn("完成点评题目少于 3 道", str(limitations["reasons"]))
        self.assertIn("考点覆盖少于 2 个", str(limitations["reasons"]))
        self.assertEqual(True, content["sample_size_marked"])
        self.assertGreaterEqual(len(list_field(content, "question_details")), 1)
        assert_no_forbidden_keys(self, draft)
        assert_no_chain_of_thought_text(self, draft)

    def test_report_agent_does_not_import_storage_tools_or_runtime_implementations(self) -> None:
        # Given
        forbidden_roots = {"superinterviewer.runtime", "superinterviewer.storage", "superinterviewer.tools"}

        # When
        tree = ast.parse(REPORT_AGENT_PATH.read_text(encoding="utf-8"), filename=str(REPORT_AGENT_PATH))
        imported_modules: list[str] = []
        for node in ast.walk(tree):
            match node:
                case ast.Import(names=names):
                    imported_modules.extend(alias.name for alias in names)
                case ast.ImportFrom(module=str() as module):
                    imported_modules.append(module)
                case _:
                    continue

        # Then
        self.assertEqual([], [module for module in imported_modules if any(module.startswith(root) for root in forbidden_roots)])


if __name__ == "__main__":
    unittest.main()
