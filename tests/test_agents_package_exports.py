from __future__ import annotations

import unittest

import superinterviewer.agents as agents
from superinterviewer.agents.conflict_agent import ConflictAgentFakeHarness
from superinterviewer.agents.evaluator_agent import EvaluatorAgentFakeHarness
from superinterviewer.agents.fake_harness import FakeAgentHarness, FakeReviewerHarness
from superinterviewer.agents.harness import AgentHarness, AgentTask
from superinterviewer.agents.planner_agent import PlannerAgentFakeHarness
from superinterviewer.agents.report_agent import ReportAgentFakeHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness, ReviewerHarness
from superinterviewer.agents.writer_agent import WriterAgentFakeHarness


class AgentsPackageExportsTests(unittest.TestCase):
    def test_agents_package_exports_current_fake_harnesses_and_protocols(self) -> None:
        # Given / When / Then
        self.assertIs(AgentTask, agents.AgentTask)
        self.assertIs(AgentHarness, agents.AgentHarness)
        self.assertIs(ReviewerHarness, agents.ReviewerHarness)
        self.assertIs(FakeAgentHarness, agents.FakeAgentHarness)
        self.assertIs(FakeReviewerHarness, agents.FakeReviewerHarness)
        self.assertIs(PlannerAgentFakeHarness, agents.PlannerAgentFakeHarness)
        self.assertIs(WriterAgentFakeHarness, agents.WriterAgentFakeHarness)
        self.assertIs(EvaluatorAgentFakeHarness, agents.EvaluatorAgentFakeHarness)
        self.assertIs(ConflictAgentFakeHarness, agents.ConflictAgentFakeHarness)
        self.assertIs(ReportAgentFakeHarness, agents.ReportAgentFakeHarness)
        self.assertIs(ReviewerAgentFakeHarness, agents.ReviewerAgentFakeHarness)


if __name__ == "__main__":
    unittest.main()
