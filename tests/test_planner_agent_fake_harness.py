from __future__ import annotations

import unittest
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import TypeAlias, assert_never

from superinterviewer.agents.harness import AgentHarness
from superinterviewer.agents.planner_agent import PlannerAgentFakeHarness
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.context.context_pack_builder import ContextTaskType


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
FORBIDDEN_FIELDS = {"next_state", "state_change", "transition", "commit_intent", "event_type"}


@dataclass(frozen=True, slots=True)
class FakeAgentTask:
    task_id: str = "task_coverage_001"
    session_id: str = "session_001"
    agent_id: str = "PlannerAgent"
    skill_id: str = "coverage_plan_v1"
    output_type: str = "coverage_plan"
    retry_count: int = 0


def source_ref(source_id: str, source_type: str) -> SourceRef:
    return SourceRef(
        source_type=source_type,
        source_id=source_id,
        path=f"sessions/session_001/{source_id}.json",
        span=SourceSpan(start=1, end=8),
        summary=f"{source_type} fragment",
    )


def context_pack(*refs: SourceRef) -> ContextPack:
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


def skill_contract() -> dict[str, JsonValue]:
    return {"skill_id": "coverage_plan_v1"}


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


class PlannerAgentFakeHarnessTests(unittest.TestCase):
    def test_run_returns_coverage_plan_with_dynamic_task_fields_and_backend_coverage(self) -> None:
        # Given
        harness: AgentHarness = PlannerAgentFakeHarness()
        task = FakeAgentTask()
        context = context_pack(source_ref("resume_fragment_001", "resume"), source_ref("job_fragment_001", "job"))

        # When
        first = harness.run(task, context, skill_contract())
        second = harness.run(task, context, skill_contract())

        # Then
        self.assertEqual("agent_draft.v1", first["schema_version"])
        self.assertEqual("PlannerAgent", first["agent_id"])
        self.assertEqual("coverage_plan", first["output_type"])
        self.assertEqual(task.task_id, first["task_id"])
        self.assertEqual(task.session_id, first["session_id"])
        self.assertEqual(task.skill_id, first["skill_id"])
        self.assertNotEqual(first["draft_id"], second["draft_id"])
        self.assertIn(first["confidence"], {"high", "medium", "low"})
        self.assertIn("fake harness", str(first["audit_summary"]))
        datetime.fromisoformat(str(first["created_at"]))

        content = object_field(first, "content")
        coverage = list_field(content, "coverage")
        self.assertGreaterEqual(len(coverage), 3)
        for item in coverage:
            if not isinstance(item, dict):
                raise AssertionError(f"coverage item must be an object: {item!r}")
            self.assertTrue({"coverage_id", "name", "weight", "rationale", "initial_status", "source_refs"}.issubset(item))
            self.assertIn(item["name"], {"分布式系统设计", "数据库与存储", "并发与性能", "系统架构与技术选型"})
            self.assertEqual("not_started", item["initial_status"])
            self.assertTrue(list_field(item, "source_refs"))

        self.assertTrue(first["source_refs"])
        self.assertIn("resume_fragment_001", str(first["source_refs"]))
        self.assertIn("job_fragment_001", str(first["source_refs"]))
        assert_no_forbidden_keys(self, first)

    def test_run_uses_placeholder_source_ref_and_warning_when_context_has_no_refs(self) -> None:
        # Given
        harness = PlannerAgentFakeHarness()

        # When
        draft = harness.run(FakeAgentTask(), context_pack(), skill_contract())

        # Then
        self.assertIn("resume_snippet_placeholder", str(draft["source_refs"]))
        self.assertIn("ContextPack 未提供片段 ID，使用占位引用", list_field(draft, "warnings"))
        content = object_field(draft, "content")
        self.assertIn("resume_snippet_placeholder", str(list_field(content, "coverage")))
        assert_no_forbidden_keys(self, draft)

    def test_agents_do_not_import_storage_tools_or_runtime_implementations(self) -> None:
        # Given
        sources = (
            Path("superinterviewer/agents/harness.py").read_text(encoding="utf-8"),
            Path("superinterviewer/agents/planner_agent.py").read_text(encoding="utf-8"),
        )

        # When / Then
        for source in sources:
            self.assertNotIn("superinterviewer.storage", source)
            self.assertNotIn("superinterviewer.tools", source)
            self.assertNotIn("superinterviewer.runtime", source)


if __name__ == "__main__":
    unittest.main()
