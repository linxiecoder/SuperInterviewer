from __future__ import annotations

import unittest

import superinterviewer.agents as agents
from superinterviewer.agents.harness import (
    AgentHarness,
    AgentTask,
    ConflictAgentRealHarness,
    EvaluatorAgentRealHarness,
    PlannerAgentRealHarness,
    ReportAgentRealHarness,
    ReviewerAgentRealHarness,
    StoryAgentRealHarness,
    WriterAgentRealHarness,
)
from superinterviewer.agents.provider_config import LlmProviderConfig, ProviderConfigError
from superinterviewer.agents.reviewer import ReviewerHarness


class AgentsPackageExportsTests(unittest.TestCase):
    def test_agents_package_exports_production_harnesses_and_protocols(self) -> None:
        # Given / When / Then
        self.assertIs(AgentTask, agents.AgentTask)
        self.assertIs(AgentHarness, agents.AgentHarness)
        self.assertIs(ReviewerHarness, agents.ReviewerHarness)
        self.assertIs(PlannerAgentRealHarness, agents.PlannerAgentRealHarness)
        self.assertIs(WriterAgentRealHarness, agents.WriterAgentRealHarness)
        self.assertIs(EvaluatorAgentRealHarness, agents.EvaluatorAgentRealHarness)
        self.assertIs(ConflictAgentRealHarness, agents.ConflictAgentRealHarness)
        self.assertIs(ReportAgentRealHarness, agents.ReportAgentRealHarness)
        self.assertIs(StoryAgentRealHarness, agents.StoryAgentRealHarness)
        self.assertIs(ReviewerAgentRealHarness, agents.ReviewerAgentRealHarness)
        self.assertIs(LlmProviderConfig, agents.LlmProviderConfig)
        self.assertIs(ProviderConfigError, agents.ProviderConfigError)
        self.assertFalse(hasattr(agents, "FakeAgentHarness"))


if __name__ == "__main__":
    unittest.main()
