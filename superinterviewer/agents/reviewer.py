from __future__ import annotations

from typing import Protocol, TypeAlias

from superinterviewer.agents.harness import AgentDraft, SkillContract
from superinterviewer.contracts.skill_contract_validate import JsonObject


ReviewContext: TypeAlias = JsonObject
ReviewResult: TypeAlias = JsonObject


class ReviewerHarness(Protocol):
    def review(self, draft: AgentDraft, context: ReviewContext, skill: SkillContract) -> ReviewResult: ...
