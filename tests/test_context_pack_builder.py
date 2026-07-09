from __future__ import annotations

import unittest
from pathlib import Path
from typing import TypeAlias, assert_never

from superinterviewer.context.context_pack_builder import (
    ContextPack,
    ContextPackBuildError,
    ContextPackBuilder,
    SessionStateSummary,
)
from superinterviewer.context.memory_read_adapter import (
    ContextPlan,
    ContextScope,
    MemoryFact,
    MemorySlice,
    SourceRef,
    SourceSpan,
)


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
FORBIDDEN_FIELDS = {"next_action", "transition", "state_change"}


def ref(source_id: str, source_type: str, *, summary: str = "fragment") -> SourceRef:
    return SourceRef(
        source_type=source_type,
        source_id=source_id,
        path=f"sessions/session_001/{source_id}.json",
        span=SourceSpan(start=1, end=3),
        summary=summary,
    )


def fact(fact_id: str, fact_type: str, source_refs: tuple[SourceRef, ...], text: str = "fact") -> MemoryFact:
    return MemoryFact(
        fact_id=fact_id,
        fact_type=fact_type,
        text=text,
        source_refs=source_refs,
        privacy_class="private",
    )


def memory_slice(*facts: MemoryFact, replay_data: tuple[JsonObject, ...] = ()) -> MemorySlice:
    source_refs: dict[str, SourceRef] = {}
    for item in facts:
        for source_ref in item.source_refs:
            source_refs.setdefault(source_ref.source_id, source_ref)
    return MemorySlice(
        facts=facts,
        source_refs=tuple(source_refs.values()),
        summaries=tuple(item.text for item in facts),
        replay_data=replay_data,
        privacy_class="private",
    )


def plan(task_type: str, *, question_id: str | None = None, answer_id: str | None = None) -> ContextPlan:
    return ContextPlan(
        session_id="session_001",
        task_type=task_type,
        scope=ContextScope(
            current_question_id=question_id,
            current_answer_id=answer_id,
            include_full_session=question_id is None and answer_id is None,
        ),
        source_ref_policy="required",
    )


def fact_ids(output: JsonObject) -> set[str]:
    facts = output["facts"]
    if not isinstance(facts, list):
        raise AssertionError(f"facts must be a list: {facts!r}")
    ids: set[str] = set()
    for item in facts:
        if not isinstance(item, dict):
            raise AssertionError(f"fact must be an object: {item!r}")
        fact_id = item.get("fact_id")
        if not isinstance(fact_id, str):
            raise AssertionError(f"fact_id must be a string: {fact_id!r}")
        ids.add(fact_id)
    return ids


def assert_no_forbidden_keys(test: unittest.TestCase, value: JsonValue | list[JsonObject]) -> None:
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


class ContextPackBuilderTests(unittest.TestCase):
    def test_question_context_keeps_resume_job_coverage_and_excludes_story_library(self) -> None:
        # Given
        memory = memory_slice(
            fact("resume_001", "resume", (ref("resume_001", "resume"),)),
            fact("job_001", "job", (ref("job_001", "job"),)),
            fact("coverage_001", "coverage", (ref("coverage_001", "session"),)),
            fact("story_001", "story_card", (ref("story_001", "story_card"),), text="story library"),
            fact("answer_001", "answer", (ref("answer_001", "answer"),)),
        )

        # When
        output = ContextPackBuilder().build(plan("question"), memory).to_dict()

        # Then
        self.assertEqual("question", output["task_type"])
        self.assertEqual({"resume_001", "job_001", "coverage_001"}, fact_ids(output))
        self.assertNotIn("story library", str(output))
        assert_no_forbidden_keys(self, output)

    def test_feedback_context_keeps_current_question_answer_coverage_only(self) -> None:
        # Given
        memory = memory_slice(
            fact("session_created_001", "session_created", (ref("resume_001", "resume"), ref("job_001", "job")), text="bound materials"),
            fact("question_001", "question", (ref("question_001", "question"),), text="current question"),
            fact("answer_001", "answer", (ref("answer_001", "answer"),), text="current answer"),
            fact("coverage_001", "coverage", (ref("coverage_001", "session"),)),
            fact("story_001", "story_card", (ref("story_001", "story_card"),), text="story library"),
            fact("question_002", "question", (ref("question_002", "question"),), text="unrelated question"),
        )

        # When
        output = ContextPackBuilder().build(
            plan("feedback", question_id="question_001", answer_id="answer_001"), memory
        ).to_dict()

        # Then
        self.assertEqual({"session_created_001", "question_001", "answer_001", "coverage_001"}, fact_ids(output))
        self.assertNotIn("unrelated question", str(output))
        self.assertNotIn("story library", str(output))
        self.assertIn("resume_001", {source_ref["source_id"] for source_ref in output["source_refs"]})
        self.assertIn("job_001", {source_ref["source_id"] for source_ref in output["source_refs"]})
        self.assertTrue(output["source_refs"])
        assert_no_forbidden_keys(self, output)

    def test_feedback_context_keeps_exact_source_refs_when_ids_collide(self) -> None:
        # Given
        question_ref = ref("question_001", "question")
        unrelated_story_ref = ref("question_001", "story_card")
        memory = MemorySlice(
            facts=(fact("question_001", "question", (question_ref,), text="current question"),),
            source_refs=(question_ref, unrelated_story_ref),
            summaries=("current question",),
            replay_data=(),
            privacy_class="private",
        )

        # When
        output = ContextPackBuilder().build(plan("feedback", question_id="question_001"), memory).to_dict()

        # Then
        self.assertEqual([question_ref.to_dict()], output["source_refs"])

    def test_conflict_context_requires_fragmented_source_refs(self) -> None:
        # Given
        builder = ContextPackBuilder()
        fragmented = memory_slice(
            fact("session_fact_001", "session_fact", (ref("session_001", "session"),)),
            fact("resume_001", "resume", (ref("resume_001", "resume"),)),
            fact("job_001", "job", (ref("job_001", "job"),)),
            fact("story_001", "story_card", (ref("story_001", "story_card"),)),
        )
        whole_story = memory_slice(fact("story_001", "story_card", (ref("story_001", "story_card", summary=""),)))

        # When
        output = builder.build(plan("conflict"), fragmented).to_dict()

        # Then
        self.assertEqual({"session_fact_001", "resume_001", "job_001", "story_001"}, fact_ids(output))
        with self.assertRaises(ContextPackBuildError):
            builder.build(plan("conflict"), whole_story)
        assert_no_forbidden_keys(self, output)

    def test_report_context_requires_explicit_pending_report_state_summary(self) -> None:
        # Given
        real_event_replay: tuple[JsonObject, ...] = (
            {"event_type": "report_requested", "payload": {"question_id": "question_001"}},
        )
        builder = ContextPackBuilder()
        ready = memory_slice(
            fact("session_created_001", "session_created", (ref("resume_001", "resume"), ref("job_001", "job")), text="bound materials"),
            fact("feedback_001", "feedback", (ref("feedback_001", "feedback"),)),
            fact("conflict_status_001", "conflict_status", (ref("session_001", "session"),)),
            fact("sample_warning_001", "sample_warning", (ref("session_001", "session"),)),
            replay_data=real_event_replay,
        )
        pending_report = SessionStateSummary(lifecycle_state="pending_report", blocking_issue=None)
        in_progress = SessionStateSummary(lifecycle_state="in_progress", blocking_issue=None)
        blocked_report = SessionStateSummary(lifecycle_state="pending_report", blocking_issue="fact_conflict")

        # When
        output = builder.build(plan("report"), ready, state_summary=pending_report).to_dict()

        # Then
        self.assertEqual({"session_created_001", "feedback_001", "conflict_status_001", "sample_warning_001"}, fact_ids(output))
        self.assertIn("resume_001", {source_ref["source_id"] for source_ref in output["source_refs"]})
        self.assertIn("job_001", {source_ref["source_id"] for source_ref in output["source_refs"]})
        with self.assertRaises(ContextPackBuildError):
            builder.build(plan("report"), ready)
        with self.assertRaises(ContextPackBuildError):
            builder.build(plan("report"), ready, state_summary=in_progress)
        with self.assertRaises(ContextPackBuildError):
            builder.build(plan("report"), ready, state_summary=blocked_report)
        assert_no_forbidden_keys(self, output)

    def test_story_card_context_marks_default_review_status_unreviewed(self) -> None:
        # Given
        memory = memory_slice(
            fact("report_candidate_001", "report_candidate", (ref("report_001", "report"),)),
            fact("session_001", "session_fact", (ref("session_001", "session"),)),
            fact("question_001", "question", (ref("question_001", "question"),)),
            fact("conflict_status_001", "conflict_status", (ref("session_001", "session"),)),
        )

        # When
        output = ContextPackBuilder().build(plan("story_card", question_id="question_001"), memory).to_dict()

        # Then
        self.assertEqual("unreviewed", output["default_review_status"])
        self.assertEqual({"report_candidate_001", "session_001", "question_001", "conflict_status_001"}, fact_ids(output))
        assert_no_forbidden_keys(self, output)

    def test_rejects_unknown_or_non_context_pack_task_types_and_is_deterministic(self) -> None:
        # Given
        builder = ContextPackBuilder()
        memory = memory_slice(fact("question_001", "question", (ref("question_001", "question"),)))

        # When
        first = builder.build(plan("feedback", question_id="question_001"), memory).to_dict()
        second = builder.build(plan("feedback", question_id="question_001"), memory).to_dict()

        # Then
        self.assertEqual(first, second)
        with self.assertRaises(ContextPackBuildError):
            builder.build(plan("coverage_plan"), memory)
        with self.assertRaises(ContextPackBuildError):
            builder.build(plan("next_actions"), memory)
        with self.assertRaises(ContextPackBuildError):
            builder.build(plan("unexpected_task"), memory)

    def test_builder_does_not_import_storage_or_memory_read_adapter(self) -> None:
        # Given
        source = Path("superinterviewer/context/context_pack_builder.py").read_text(encoding="utf-8")

        # When / Then
        self.assertNotIn("superinterviewer.storage", source)
        self.assertNotIn("MemoryReadAdapter", source)

    def test_package_exports_context_pack_builder_public_symbols(self) -> None:
        # Given / When
        from superinterviewer import context

        # Then
        self.assertIs(context.ContextPack, ContextPack)
        self.assertIs(context.ContextPackBuildError, ContextPackBuildError)
        self.assertIs(context.ContextPackBuilder, ContextPackBuilder)
        self.assertIs(context.SessionStateSummary, SessionStateSummary)


if __name__ == "__main__":
    unittest.main()
