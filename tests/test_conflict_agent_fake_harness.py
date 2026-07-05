from __future__ import annotations

import unittest
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import TypeAlias, assert_never

from superinterviewer.agents.conflict_agent import ConflictAgentFakeHarness
from superinterviewer.agents.harness import AgentHarness
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.context.context_pack_builder import ContextTaskType


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
FORBIDDEN_FIELDS = {
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
}
BLOCKING_FIELDS = {
    "blocking_issue",
    "blocking_flag",
    "set_blocking",
    "set_blocking_issue",
    "fact_conflict_flag",
}


@dataclass(frozen=True, slots=True)
class FakeAgentTask:
    task_id: str = "task_conflict_001"
    session_id: str = "session_001"
    agent_id: str = "ConflictAgent"
    skill_id: str = "fact_conflict_v1"
    output_type: str = "conflict"
    retry_count: int = 0


def source_ref(source_id: str, source_type: str) -> SourceRef:
    return SourceRef(
        source_type=source_type,
        source_id=source_id,
        path=f"sessions/session_001/{source_id}.json",
        span=SourceSpan(start=1, end=8),
        summary=f"{source_type} fragment",
    )


def memory_fact(fact_id: str, fact_type: str, source: SourceRef) -> MemoryFact:
    return MemoryFact(
        fact_id=fact_id,
        fact_type=fact_type,
        text=f"{fact_type} fact",
        source_refs=(source,),
        privacy_class="private",
    )


def context_pack(*facts: MemoryFact) -> ContextPack:
    return ContextPack(
        task_type=ContextTaskType.CONFLICT,
        facts=facts,
        source_refs=tuple(source for fact in facts for source in fact.source_refs),
        scope_summary="session_id=session_001; include_full_session=True",
    )


def skill_contract() -> dict[str, JsonValue]:
    return {"skill_id": "fact_conflict_v1"}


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
            test.assertTrue(BLOCKING_FIELDS.isdisjoint({key.lower() for key in data}))
            for child in data.values():
                assert_no_forbidden_keys(test, child)
        case list() as items:
            for item in items:
                assert_no_forbidden_keys(test, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


class ConflictAgentFakeHarnessTests(unittest.TestCase):
    def test_run_returns_conflict_draft_with_evidence_and_resolution_impacts(self) -> None:
        # Given
        harness: AgentHarness = ConflictAgentFakeHarness()
        session = source_ref("session_fact_001", "session")
        resume = source_ref("resume_fact_001", "resume")
        conflict = source_ref("conflict_status_001", "session")
        context = context_pack(
            memory_fact("session_fact_001", "session_fact", session),
            memory_fact("resume_fact_001", "resume", resume),
            memory_fact("conflict_status_001", "conflict_status", conflict),
        )

        # When
        first = harness.run(FakeAgentTask(), context, skill_contract())
        second = harness.run(FakeAgentTask(), context, skill_contract())

        # Then
        self.assertEqual("agent_draft.v1", first["schema_version"])
        self.assertEqual("ConflictAgent", first["agent_id"])
        self.assertEqual("conflict", first["output_type"])
        self.assertEqual("task_conflict_001", first["task_id"])
        self.assertEqual("session_001", first["session_id"])
        self.assertEqual("fact_conflict_v1", first["skill_id"])
        self.assertNotEqual(first["draft_id"], second["draft_id"])
        self.assertIn(first["confidence"], {"high", "medium", "low"})
        datetime.fromisoformat(str(first["created_at"]))

        content = object_field(first, "content")
        conflict_items = list_field(content, "conflict_items")
        resolution_options = list_field(content, "resolution_options")
        self.assertGreaterEqual(len(conflict_items), 1)
        self.assertGreaterEqual(len(resolution_options), 1)

        for item in conflict_items:
            item_object = object_field({"item": item}, "item")
            self.assertIn("conflict_id", item_object)
            self.assertIn("description", item_object)
            self.assertGreaterEqual(len(list_field(item_object, "evidence_refs")), 1)

        for option in resolution_options:
            option_object = object_field({"option": option}, "option")
            self.assertIn("option_id", option_object)
            self.assertIn("description", option_object)
            self.assertIsInstance(option_object["impact_summary"], str)
            self.assertNotEqual("", str(option_object["impact_summary"]).strip())

        self.assertIn("conflict_status_001", str(list_field(first, "source_refs")))
        self.assertIn("source_id", str(conflict_items))
        self.assertIn("summary", str(conflict_items))
        assert_no_forbidden_keys(self, first)

    def test_run_returns_empty_placeholder_result_with_warning_when_no_conflict_signal_exists(self) -> None:
        # Given
        harness = ConflictAgentFakeHarness()
        context = context_pack(
            memory_fact("session_fact_001", "session_fact", source_ref("session_fact_001", "session")),
            memory_fact("resume_fact_001", "resume", source_ref("resume_fact_001", "resume")),
        )

        # When
        draft = harness.run(FakeAgentTask(), context, skill_contract())

        # Then
        content = object_field(draft, "content")
        self.assertEqual([], list_field(content, "conflict_items"))
        self.assertEqual([], list_field(content, "resolution_options"))
        self.assertIn("fake harness 未执行真实冲突检测，此为占位空结果", str(list_field(draft, "warnings")))
        self.assertGreaterEqual(len(list_field(draft, "source_refs")), 1)
        assert_no_forbidden_keys(self, draft)

    def test_agents_do_not_import_storage_tools_or_runtime_implementations(self) -> None:
        # Given
        sources = (
            Path("superinterviewer/agents/harness.py").read_text(encoding="utf-8"),
            Path("superinterviewer/agents/conflict_agent.py").read_text(encoding="utf-8"),
        )

        # When / Then
        for source in sources:
            self.assertNotIn("superinterviewer.storage", source)
            self.assertNotIn("superinterviewer.tools", source)
            self.assertNotIn("superinterviewer.runtime", source)


if __name__ == "__main__":
    unittest.main()
