from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, TypeAlias

from superinterviewer.agents.harness_payload import (
    AgentDraft,
    ContextInput,
    ReviewResult,
    agent_draft,
    contains_forbidden_field,
    render_prompt,
    retryable_review_result,
    sdk_request,
    string_field,
)
from superinterviewer.agents.provider_config import LlmProviderConfig
from superinterviewer.agents.sdk_runner import OpenAIAgentsSdkRunner, SdkRunner, SdkRunRequest
from superinterviewer.agents.skill_contracts import AuthoritativeSkillContractLoader, SkillContract, SkillContractLoader
from superinterviewer.context import ContextPack
from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue
from superinterviewer.skills.enforcement import SkillContractEnforcer


SkillContractAlias: TypeAlias = SkillContract


class AgentTask(Protocol):
    task_id: str
    session_id: str
    agent_id: str
    skill_id: str
    output_type: str
    retry_count: int


class AgentHarness(Protocol):
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft: ...


@dataclass(frozen=True, slots=True)
class AgentHarnessContractError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


class _BaseAgentRealHarness:
    agent_name: str
    skill_id: str
    output_type: str

    def __init__(
        self,
        sdk_runner: SdkRunner | None = None,
        contract_loader: SkillContractLoader | None = None,
        model: str | None = None,
        config: LlmProviderConfig | None = None,
    ) -> None:
        self._sdk_runner = sdk_runner or OpenAIAgentsSdkRunner()
        self._contract_loader = contract_loader or AuthoritativeSkillContractLoader()
        self._model = config.model if config is not None else model
        self._config = config

    def run(self, task: AgentTask, context: ContextInput, skill: SkillContract) -> AgentDraft:
        contract = self._contract_loader.load(self.skill_id)
        content = self._sdk_runner.run(
            sdk_request(
                self.agent_name,
                render_prompt(contract, task, context, {}),
                contract,
                task,
                context,
                self._model,
                self._config,
            )
        )
        warnings: list[JsonValue] = []
        if contains_forbidden_field(content):
            content = {"rejected_model_output": True, "reason": "forbidden_model_output"}
            warnings.append("retryable_error:forbidden_model_output")
        draft = agent_draft(task, self.agent_name, self.output_type, contract, content, context, warnings)
        result = SkillContractEnforcer.check_output_schema(draft, contract)
        if not result.allowed:
            draft["warnings"] = warnings + [
                f"{result.signal or 'retryable_error'}:{result.reason or 'output_schema_mismatch'}"
            ]
        return draft


class PlannerAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "PlannerAgent", "coverage_plan_v1", "coverage_plan"


class WriterAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "WriterAgent", "question_generation_v1", "question"


class EvaluatorAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "EvaluatorAgent", "backend_feedback_v1", "feedback"


class ConflictAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "ConflictAgent", "fact_conflict_v1", "conflict"


class ReportAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "ReportAgent", "report_generation_v1", "report"


class StoryAgentRealHarness(_BaseAgentRealHarness):
    agent_name, skill_id, output_type = "StoryAgent", "story_card_v1", "story_card"


@dataclass(frozen=True, slots=True)
class _DraftTask:
    task_id: str
    session_id: str
    agent_id: str = "ReviewerAgent"
    skill_id: str = "review_contract_v1"
    output_type: str = "unknown"
    retry_count: int = 0


class ReviewerAgentRealHarness:
    def __init__(
        self,
        sdk_runner: SdkRunner | None = None,
        contract_loader: SkillContractLoader | None = None,
        model: str | None = None,
        config: LlmProviderConfig | None = None,
    ) -> None:
        self._sdk_runner = sdk_runner or OpenAIAgentsSdkRunner()
        self._contract_loader = contract_loader or AuthoritativeSkillContractLoader()
        self._model = config.model if config is not None else model
        self._config = config

    def review(self, draft: AgentDraft, context: ContextInput, skill: SkillContract) -> ReviewResult:
        contract = self._contract_loader.load("review_contract_v1")
        task = _DraftTask(
            string_field(draft, "task_id", "task_unknown"),
            string_field(draft, "session_id", "session_unknown"),
            output_type=string_field(draft, "output_type", "unknown"),
        )
        prompt = render_prompt(contract, task, context, {"draft_content": draft, "output_type": task.output_type})
        result = self._sdk_runner.run(
            sdk_request("ReviewerAgent", prompt, contract, task, context, self._model, self._config)
        )
        if contains_forbidden_field(result):
            return retryable_review_result(draft, "forbidden_model_output")
        schema = SkillContractEnforcer.check_output_schema({"content": result}, contract)
        if not schema.allowed:
            return retryable_review_result(draft, schema.reason or "output_schema_mismatch")
        return result
