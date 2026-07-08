from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Final

from superinterviewer.agents.conflict_agent import ConflictAgentFakeHarness
from superinterviewer.agents.evaluator_agent import EvaluatorAgentFakeHarness
from superinterviewer.agents.fake_harness import FakeAgentHarness
from superinterviewer.agents.harness import (
    AgentHarness,
    EvaluatorAgentRealHarness,
    PlannerAgentRealHarness,
    ReviewerAgentRealHarness,
    SdkRunner,
    WriterAgentRealHarness,
)
from superinterviewer.agents.planner_agent import PlannerAgentFakeHarness
from superinterviewer.agents.report_agent import ReportAgentFakeHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness, ReviewerHarness
from superinterviewer.agents.story_agent import StoryAgentFakeHarness
from superinterviewer.agents.writer_agent import WriterAgentFakeHarness


PROVIDER_MODE_ENV: Final = "SUPERINTERVIEWER_AGENT_PROVIDER"
OPENAI_KEY_ENV: Final = "OPENAI_API_KEY"
REAL_MODE: Final = "real"
FAKE_MODE: Final = "fake"


def real_model_enabled(env: Mapping[str, str] | None = None) -> bool:
    values = os.environ if env is None else env
    mode = values.get(PROVIDER_MODE_ENV, "auto").strip().lower()
    if mode == FAKE_MODE:
        return False
    return values.get(OPENAI_KEY_ENV, "").strip() != ""


def agent_harness_for(agent_id: str, env: Mapping[str, str] | None = None, sdk_runner: SdkRunner | None = None) -> AgentHarness:
    use_real = real_model_enabled(env)
    match agent_id:  # noqa: MATCH_OK - agent_id is registry data, not a closed enum.
        case "PlannerAgent":
            return PlannerAgentRealHarness(sdk_runner=sdk_runner) if use_real else PlannerAgentFakeHarness()
        case "WriterAgent":
            return WriterAgentRealHarness(sdk_runner=sdk_runner) if use_real else WriterAgentFakeHarness()
        case "EvaluatorAgent":
            return EvaluatorAgentRealHarness(sdk_runner=sdk_runner) if use_real else EvaluatorAgentFakeHarness()
        case "ConflictAgent":
            return ConflictAgentFakeHarness()
        case "ReportAgent":
            return ReportAgentFakeHarness()
        case "StoryAgent":
            return StoryAgentFakeHarness()
        case _:
            return FakeAgentHarness()


def reviewer_harness_for(env: Mapping[str, str] | None = None, sdk_runner: SdkRunner | None = None) -> ReviewerHarness:
    if real_model_enabled(env):
        return ReviewerAgentRealHarness(sdk_runner=sdk_runner)
    return ReviewerAgentFakeHarness()
