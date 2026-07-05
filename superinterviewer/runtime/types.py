from __future__ import annotations

from dataclasses import dataclass
from types import NoneType
from typing import Protocol, TypeAlias

from superinterviewer.runtime.validation_gate import RuntimeValidationGate


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]


class SessionCommand(Protocol):
    @property
    def command_role(self) -> str: ...


class SessionState(Protocol):
    @property
    def lifecycle_state(self) -> str: ...

    @property
    def blocking_issue(self) -> str | None: ...

    @property
    def last_event_id(self) -> str | None: ...

    @property
    def last_sequence(self) -> int: ...


@dataclass(frozen=True, slots=True)
class ContextPlan:
    session_id: str
    command_role: str
    raw_intent: str


@dataclass(frozen=True, slots=True)
class AgentTask:
    task_id: str
    session_id: str
    agent_id: str
    skill_id: str
    output_type: str
    context_pack_id: str
    retry_count: int


class MemoryReadAdapter(Protocol):
    def read_state(self, session_id: str) -> SessionState: ...
    def read_for_context(self, plan: ContextPlan) -> JsonObject: ...


class ContextPackBuilder(Protocol):
    def build(self, plan: ContextPlan, memory: JsonObject) -> JsonObject: ...


class SkillLoader(Protocol):
    def load(self, skill_id: str) -> JsonObject: ...


class AgentHarness(Protocol):
    def run(self, task: AgentTask, context: JsonObject, skill: JsonObject) -> JsonObject: ...


class ReviewerHarness(Protocol):
    def review(self, draft: JsonObject, context: JsonObject, skill: JsonObject) -> JsonObject: ...


class RuntimeStore(Protocol):
    pass


@dataclass(frozen=True, slots=True)
class RuntimeDependencies:
    store: RuntimeStore
    memory: MemoryReadAdapter
    context_builder: ContextPackBuilder
    skill_loader: SkillLoader
    agent_harness: AgentHarness
    reviewer_harness: ReviewerHarness
    validation_gate: RuntimeValidationGate


__all__ = (
    "AgentHarness",
    "AgentTask",
    "ContextPackBuilder",
    "ContextPlan",
    "JsonObject",
    "JsonValue",
    "MemoryReadAdapter",
    "ReviewerHarness",
    "RuntimeDependencies",
    "RuntimeStore",
    "SessionCommand",
    "SessionState",
    "SkillLoader",
)
