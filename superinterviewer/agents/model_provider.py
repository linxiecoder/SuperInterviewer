from __future__ import annotations

from dataclasses import dataclass

from superinterviewer.agents.harness import (
    AgentHarness,
    ConflictAgentRealHarness,
    EvaluatorAgentRealHarness,
    PlannerAgentRealHarness,
    ReportAgentRealHarness,
    ReviewerAgentRealHarness,
    SdkRunner,
    StoryAgentRealHarness,
    WriterAgentRealHarness,
)
from superinterviewer.agents.provider_config import LlmProviderConfig
from superinterviewer.agents.reviewer import ReviewerHarness


@dataclass(frozen=True, slots=True)
class UnsupportedAgentError(Exception):
    agent_id: str

    def __str__(self) -> str:
        return f"agent_id: unsupported production agent: {self.agent_id}"


def agent_harness_for(agent_id: str, config: LlmProviderConfig, sdk_runner: SdkRunner | None = None) -> AgentHarness:
    match agent_id:  # noqa: MATCH_OK - agent_id is registry data, not a closed enum.
        case "PlannerAgent":
            return PlannerAgentRealHarness(sdk_runner=sdk_runner, config=config)
        case "WriterAgent":
            return WriterAgentRealHarness(sdk_runner=sdk_runner, config=config)
        case "EvaluatorAgent":
            return EvaluatorAgentRealHarness(sdk_runner=sdk_runner, config=config)
        case "ConflictAgent":
            return ConflictAgentRealHarness(sdk_runner=sdk_runner, config=config)
        case "ReportAgent":
            return ReportAgentRealHarness(sdk_runner=sdk_runner, config=config)
        case "StoryAgent":
            return StoryAgentRealHarness(sdk_runner=sdk_runner, config=config)
        case _:
            raise UnsupportedAgentError(agent_id)


def reviewer_harness_for(config: LlmProviderConfig, sdk_runner: SdkRunner | None = None) -> ReviewerHarness:
    return ReviewerAgentRealHarness(sdk_runner=sdk_runner, config=config)
