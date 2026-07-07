from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final, Mapping, Sequence, TextIO

from superinterviewer.agents.fake_harness import FakeAgentHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.cli.session_loop import run_session_loop
from superinterviewer.context.context_pack_builder import (
    ContextPackBuilder,
    SessionStateSummary,
)
from superinterviewer.context.memory_read_adapter import (
    ContextPlan as MemoryContextPlan,
    ContextScope,
    MemoryReadAdapter,
    MemorySlice,
    MemorySliceContractError,
)
from superinterviewer.runtime.dependencies import (
    AgentTask,
    ContextPlan as RuntimeContextPlan,
    JsonObject,
    RuntimeDependencies,
)
from superinterviewer.runtime.runtime import SuperInterviewerRuntime
from superinterviewer.runtime.validation_gate import RuntimeValidationGate
from superinterviewer.skills.loader import SkillLoader
from superinterviewer.storage.state_rebuilder import SessionStateSnapshot
from superinterviewer.storage.workspace_store import WorkspaceStore


DEFAULT_WORKSPACE_DIRNAME: Final = ".superinterviewer-workspace"
SOURCE_REF_POLICY_REQUIRED: Final = "required"
SKILL_CONTRACT_REGISTRY: Final = Path(__file__).resolve().parent / "contracts" / "fixtures" / "skill_contract"
TASK_TYPE_BY_COMMAND_ROLE: Final[Mapping[str, str]] = MappingProxyType(
    {
        "submit_answer_candidate": "feedback",
        "conflict_resolution_candidate": "conflict",
        "report_request_candidate": "report",
    }
)


@dataclass(frozen=True, slots=True)
class CliBootstrapError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


class _RuntimeMemoryAdapter:
    def __init__(self, reader: MemoryReadAdapter) -> None:
        self._reader = reader

    def read_state(self, session_id: str) -> SessionStateSnapshot:
        return self._reader.read_state(session_id)

    def read_for_context(self, plan: RuntimeContextPlan) -> JsonObject:
        return {"session_id": plan.session_id, "memory_slice_id": "runtime_context_requested"}


@dataclass(slots=True)  # noqa: MUTABLE_OK
class _FakeHarnessTask:
    """Mutable only to satisfy the existing fake harness protocol shape."""

    task_id: str
    session_id: str
    agent_id: str
    skill_id: str
    output_type: str
    retry_count: int


class _RuntimeAgentHarness:
    def __init__(self, harness: FakeAgentHarness) -> None:
        self._harness = harness

    def run(self, task: AgentTask, context: JsonObject, skill: JsonObject) -> JsonObject:
        return self._harness.run(
            _FakeHarnessTask(
                task.task_id,
                task.session_id,
                task.agent_id,
                task.skill_id,
                task.output_type,
                task.retry_count,
            ),
            context,
            skill,
        )


class _RuntimeContextBuilder:
    def __init__(self, reader: MemoryReadAdapter, builder: ContextPackBuilder) -> None:
        self._reader = reader
        self._builder = builder

    def build(self, plan: RuntimeContextPlan, memory: JsonObject) -> JsonObject:
        del memory
        context_plan = _context_plan_for(plan)
        memory_slice = self._memory_slice(context_plan)
        context_pack = self._builder.build(
            context_plan,
            memory_slice,
            state_summary=self._state_summary(context_plan),
        )
        return context_pack.to_dict()

    def _memory_slice(self, plan: MemoryContextPlan) -> MemorySlice:
        try:
            return self._reader.read_for_context(plan)
        except MemorySliceContractError:
            # ponytail: fake harness ignores context content until the 3-8 real-model lane closes source_refs gaps.
            return MemorySlice(facts=(), source_refs=(), summaries=(), replay_data=(), privacy_class="internal")

    def _state_summary(self, plan: MemoryContextPlan) -> SessionStateSummary | None:
        if plan.task_type != "report":
            return None
        state = self._reader.read_state(plan.session_id)
        return SessionStateSummary(state.lifecycle_state, state.blocking_issue)


def build_runtime(workspace_root: str | Path) -> SuperInterviewerRuntime:
    workspace = Path(workspace_root)
    reader = MemoryReadAdapter(workspace)
    return SuperInterviewerRuntime(
        RuntimeDependencies(
            store=WorkspaceStore(workspace),
            memory=_RuntimeMemoryAdapter(reader),
            context_builder=_RuntimeContextBuilder(reader, ContextPackBuilder()),
            skill_loader=SkillLoader(SKILL_CONTRACT_REGISTRY),
            agent_harness=_RuntimeAgentHarness(FakeAgentHarness()),
            reviewer_harness=ReviewerAgentFakeHarness(),
            validation_gate=RuntimeValidationGate(),
        )
    )


def resolve_workspace(workspace_arg: str | None) -> Path:
    workspace = Path.cwd() / DEFAULT_WORKSPACE_DIRNAME if workspace_arg is None else Path(workspace_arg)
    resolved = workspace.expanduser().resolve()
    resolved.mkdir(parents=True, exist_ok=True)
    return resolved


def main(argv: Sequence[str] | None = None, *, input_stream: TextIO | None = None, output_stream: TextIO | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m superinterviewer")
    parser.add_argument("--workspace", help="SuperInterviewer workspace path")
    args = parser.parse_args(argv)

    output = output_stream or sys.stdout
    workspace = resolve_workspace(args.workspace)
    output.write(f"Workspace: {workspace}\n")
    if args.workspace is None:
        output.write(f"默认 workspace: 当前目录下 {DEFAULT_WORKSPACE_DIRNAME}\n")

    run_session_loop(
        build_runtime(workspace),
        input_stream=input_stream or sys.stdin,
        output_stream=output,
    )
    return 0


def _context_plan_for(plan: RuntimeContextPlan) -> MemoryContextPlan:
    return MemoryContextPlan(
        session_id=plan.session_id,
        task_type=_task_type_for(plan.command_role),
        scope=ContextScope(include_full_session=True),
        source_ref_policy=SOURCE_REF_POLICY_REQUIRED,
    )


def _task_type_for(command_role: str) -> str:
    try:
        return TASK_TYPE_BY_COMMAND_ROLE[command_role]
    except KeyError as error:
        raise CliBootstrapError("command_role", f"does not build context: {command_role}") from error


if __name__ == "__main__":
    raise SystemExit(main())
