from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from superinterviewer.cli.session_loop import run_cli_step
from superinterviewer.runtime.dependencies import AgentTask
from superinterviewer.runtime.commit import JsonObject
from superinterviewer.storage.session_store import read_events_for_session
from tests.support.agents.fake_harness import FakeAgentHarness
from tests.test_runtime_gap_repair import ExplicitConflictHarness, _runtime_with_harness
from tests.test_runtime_real_eventstore import SESSION_ID, read_state

START_COMMAND = "resume_001 job_001 backend"
ANSWER_TEXT = "first line\nsecond line"


class ObjectSampleReportHarness(FakeAgentHarness):
    def run(self, task: AgentTask, context: JsonObject, skill: JsonObject) -> JsonObject:
        draft = super().run(task, context, skill)
        if task.output_type == "report":
            content = draft["content"]
            if isinstance(content, dict):
                content["sample_limitations"] = {
                    "insufficient": True,
                    "reason": "完成点评题目少于 3 道",
                    "completed_feedback_count": 1,
                    "covered_knowledge_points_count": 1,
                }
        return draft


class ReportGenerationGateTests(unittest.TestCase):
    def test_report_generation_blocks_pending_report_when_fact_conflict_is_unresolved(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime_with_harness(workspace, ExplicitConflictHarness())
            run_cli_step(START_COMMAND, runtime=runtime)
            run_cli_step(ANSWER_TEXT, runtime=runtime, submit_answer=True)
            run_cli_step("/exit", runtime=runtime)

            # When
            report_view = runtime.handle_raw_command({"raw_text": "generate report", "intent": "generate_report", "payload": {"session_id": SESSION_ID}})

            # Then
            self.assertEqual("Blocked", report_view["state_decision"])
            self.assertEqual("请先处理事实冲突，再生成报告。", report_view["message"])
            self.assertEqual("pending_report", read_state(workspace)["lifecycle_state"])
            self.assertNotIn("report_generated", [event["event_type"] for event in read_events_for_session(workspace, SESSION_ID)])

    def test_report_generation_is_one_time_and_preserves_original_generated_event_id(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            runtime = _runtime_with_harness(workspace, ObjectSampleReportHarness())
            run_cli_step(START_COMMAND, runtime=runtime)
            run_cli_step("/exit", runtime=runtime)
            run_cli_step("generate report", runtime=runtime)
            generated_state = read_state(workspace)
            generated_event_id = generated_state["report"]["generated_event_id"]
            before_events = read_events_for_session(workspace, SESSION_ID)

            # When
            blocked_view = runtime.handle_raw_command({"raw_text": "generate report", "intent": "generate_report", "payload": {"session_id": SESSION_ID}})
            after_events = read_events_for_session(workspace, SESSION_ID)
            after_state = read_state(workspace)

            # Then
            self.assertEqual("Blocked", blocked_view["state_decision"])
            self.assertEqual("报告已生成，不能重复生成。", blocked_view["message"])
            self.assertEqual([event["event_id"] for event in before_events], [event["event_id"] for event in after_events])
            self.assertEqual(generated_event_id, after_state["report"]["generated_event_id"])
            report_payload = after_events[-1]["payload"]
            if not isinstance(report_payload, dict):
                self.fail("report_generated payload must be an object")
            self.assertIn("完成点评题目少于 3 道", str(report_payload["sample_limitations"]))


if __name__ == "__main__":
    unittest.main()
