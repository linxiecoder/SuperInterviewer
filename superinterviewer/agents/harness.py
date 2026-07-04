from __future__ import annotations

from typing import Protocol, TypeAlias

from superinterviewer.context import ContextPack
from superinterviewer.contracts.skill_contract_validate import JsonObject


AgentDraft: TypeAlias = JsonObject
SkillContract: TypeAlias = JsonObject


class AgentTask(Protocol):
    @property
    def task_id(self) -> str: ...

    @property
    def session_id(self) -> str: ...

    @property
    def agent_id(self) -> str: ...

    @property
    def skill_id(self) -> str: ...

    @property
    def output_type(self) -> str: ...

    @property
    def retry_count(self) -> int: ...


class AgentHarness(Protocol):
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft: ...
