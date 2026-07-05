from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum, unique
from typing import Protocol, TypeAlias

from superinterviewer.runtime.command_router import RawCommand, SessionCommand, route_command
from superinterviewer.runtime.commit import (
    CommitRejectedError,
    CommitRequest,
    DomainEvent,
    JsonValue,
    SessionState,
    WorkspaceStore,
    commit_domain_event,
)
from superinterviewer.runtime.state_guard import StateDecision, StateGuard
from superinterviewer.runtime.validation_gate import RuntimeValidationGate, ValidationResult

JsonObject: TypeAlias = dict[str, JsonValue]
CliViewModel: TypeAlias = JsonObject
AgentDraft: TypeAlias = JsonObject
ReviewResult: TypeAlias = JsonObject


@unique
class ReviewDecision(StrEnum):
    ACCEPTED = "accepted"
    RETRYABLE_ERROR = "retryable_error"
    BLOCKING_ERROR = "blocking_error"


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


@dataclass(frozen=True, slots=True)
class RuntimeConfigurationError(Exception):
    detail: str

    def __str__(self) -> str:
        return self.detail


class MemoryReadAdapter(Protocol):
    def read_state(self, session_id: str) -> SessionState: ...
    def read_for_context(self, plan: ContextPlan) -> JsonObject: ...


class ContextPackBuilder(Protocol):
    def build(self, plan: ContextPlan, memory: JsonObject) -> JsonObject: ...


class SkillLoader(Protocol):
    def load(self, skill_id: str) -> JsonObject: ...


class AgentHarness(Protocol):
    def run(self, task: AgentTask, context: JsonObject, skill: JsonObject) -> AgentDraft: ...


class ReviewerHarness(Protocol):
    def review(self, draft: AgentDraft, context: JsonObject, skill: JsonObject) -> ReviewResult: ...


@dataclass(frozen=True, slots=True)
class RuntimeDependencies:
    store: WorkspaceStore
    memory: MemoryReadAdapter
    context_builder: ContextPackBuilder
    skill_loader: SkillLoader
    agent_harness: AgentHarness
    reviewer_harness: ReviewerHarness
    validation_gate: RuntimeValidationGate


@dataclass(frozen=True, slots=True)
class _Command:
    command_role: str


class SuperInterviewerRuntime:
    def __init__(self, dependencies: RuntimeDependencies, default_session_id: str = "session_001") -> None:
        self._dependencies = dependencies
        self._default_session_id = default_session_id
        self._last_command: SessionCommand | None = None
        self._last_state: SessionState | None = None
        self._last_context: JsonObject | None = None
        self._accepted_review: ReviewResult | None = None

    def handle_raw_command(self, raw: RawCommand) -> CliViewModel:
        command = self.route_command(raw)
        decision = self.evaluate_state(command)
        match decision:
            case StateDecision.ALLOWED:
                return self._handle_allowed(command)
            case StateDecision.BLOCKED | StateDecision.READ_ONLY:
                return self._view(self._state(), decision, None, "runtime_short_circuit")
            case _:
                raise RuntimeConfigurationError(f"unsupported state decision: {decision}")

    def route_command(self, raw: RawCommand) -> SessionCommand:
        self._last_command = route_command(raw)
        return self._last_command

    def evaluate_state(self, command: SessionCommand) -> StateDecision:
        self._last_state = self._dependencies.memory.read_state(self._session_id(command))
        return StateGuard.evaluate(_Command(command["command_role"]), self._last_state)

    def build_context(self, command: SessionCommand) -> JsonObject:
        plan = ContextPlan(self._session_id(command), command["command_role"], command["raw_intent"])
        self._last_context = self._dependencies.context_builder.build(plan, self._dependencies.memory.read_for_context(plan))
        return self._last_context

    def run_agent_task(self, task: AgentTask) -> AgentDraft:
        context = self._last_context or {"context_pack_id": task.context_pack_id}
        return self._dependencies.agent_harness.run(task, context, self._dependencies.skill_loader.load(task.skill_id))

    def review_draft(self, draft: AgentDraft) -> ReviewResult:
        review = self._dependencies.reviewer_harness.review(
            draft,
            self._last_context or {"context_pack_id": "context_001"},
            self._dependencies.skill_loader.load(_string(draft, "skill_id", "review_contract_v1")),
        )
        if _decision(review) is ReviewDecision.ACCEPTED:
            self._accepted_review = review
        return review

    def commit_domain_event(self, event: DomainEvent) -> SessionState:
        command = self._command()
        request = CommitRequest(
            event,
            _Command(command["command_role"]),
            self._dependencies.memory.read_state(event.session_id),
            self._dependencies.store,
            "" if event.event_type in ("session_created", "answer_submitted", "session_ended") else _string(self._accepted_review or {}, "review_id", ""),
            None if event.event_type in ("session_created", "answer_submitted", "session_ended") else self._accepted_review,
        )
        self._last_state = commit_domain_event(request)
        return self._last_state

    def rebuild_state(self, session_id: str) -> SessionState:
        self._last_state = self._dependencies.store.rebuild_state(session_id)
        return self._last_state

    def _handle_allowed(self, command: SessionCommand) -> CliViewModel:
        context_id = _string(self.build_context(command), "context_pack_id", "context_001")
        for retry_count in range(2):
            task = self._task(command, context_id, retry_count)
            draft = self.run_agent_task(task)
            draft_result = self._dependencies.validation_gate.validate_agent_draft(draft)
            if not draft_result.valid:
                return self._blocked(draft_result)
            review = self.review_draft(draft)
            review_result = self._dependencies.validation_gate.validate_review_result(review)
            if not review_result.valid:
                return self._blocked(review_result)
            match _decision(review):
                case ReviewDecision.ACCEPTED:
                    try:
                        return self._view(self.commit_domain_event(self._event(draft, task)), StateDecision.ALLOWED, draft, None)
                    except CommitRejectedError:
                        return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_commit_rejected")
                case ReviewDecision.RETRYABLE_ERROR:
                    if retry_count == 0:
                        continue
                    return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_retry_exhausted")
                case ReviewDecision.BLOCKING_ERROR:
                    return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_review_blocked")
                case _:
                    raise RuntimeConfigurationError("unsupported review decision")
        return self._view(self._state(), StateDecision.BLOCKED, None, "runtime_retry_exhausted")

    def _blocked(self, result: ValidationResult) -> CliViewModel:
        return self._view(self._state(), StateDecision.BLOCKED, None, result.violated_field or "runtime_validation_failed")

    def _task(self, command: SessionCommand, context_pack_id: str, retry_count: int) -> AgentTask:
        role = command["command_role"]
        match role:
            case "create_session_candidate":
                agent_id, skill_id, output_type = "WriterAgent", "question_generation_v1", "question"
            case "submit_answer_candidate":
                agent_id, skill_id, output_type = "EvaluatorAgent", "backend_feedback_v1", "feedback"
            case "finish_intent":
                agent_id, skill_id, output_type = "PlannerAgent", "coverage_plan_v1", "next_actions"
            case "conflict_resolution_candidate":
                agent_id, skill_id, output_type = "ConflictAgent", "fact_conflict_v1", "conflict"
            case "report_request_candidate":
                agent_id, skill_id, output_type = "ReportAgent", "report_generation_v1", "report"
            case "read_only_menu" | "exit_or_resume_display":
                raise RuntimeConfigurationError("read-only commands do not create AgentTask")
            case _:
                raise RuntimeConfigurationError(f"unsupported command_role: {role}")
        return AgentTask(f"task_{command['raw_intent']}_{retry_count}", self._session_id(command), agent_id, skill_id, output_type, context_pack_id, retry_count)

    def _event(self, draft: AgentDraft, task: AgentTask) -> DomainEvent:
        output_type = _string(draft, "output_type", task.output_type)
        payload: JsonObject = {
            "draft_id": _string(draft, "draft_id", task.task_id),
            "task_id": task.task_id,
            "review_id": _string(self._accepted_review or {}, "review_id", ""),
            "output_type": output_type,
            "content": _obj(draft, "content"),
            "source_refs": _items(draft, "source_refs"),
        }
        return DomainEvent(f"evt_{task.task_id}", _event_type(output_type), task.session_id, self._state().last_sequence + 1, payload)

    def _view(self, state: SessionState, decision: StateDecision, draft: AgentDraft | None, message: str | None) -> CliViewModel:
        refs = _items(draft, "source_refs") if draft is not None else []
        return {
            "schema_version": "cli_view_model.v1", "session_id": self._session_id(self._command()),
            "lifecycle_state": state.lifecycle_state, "blocking_issue": state.blocking_issue,
            "state_decision": decision.value, "allowed_actions": _actions(decision),
            "current_question": None, "feedback_summary": _feedback(draft, refs),
            "next_actions": _next(decision), "report_path": None,
            "story_deposit_summary": {"candidate_count": 0, "unreviewed_card_count": 0, "card_paths": []},
            "message": message, "source_refs": refs, "privacy_summary": "runtime_privacy_boundary",
        }

    def _session_id(self, command: SessionCommand) -> str:
        payload = command.get("normalized_payload")
        match payload:
            case dict() as data:
                value = data.get("session_id")
                return value if isinstance(value, str) and value else self._default_session_id
            case _:
                return self._default_session_id

    def _command(self) -> SessionCommand:
        if self._last_command is None:
            raise RuntimeConfigurationError("route_command must run before commit_domain_event")
        return self._last_command

    def _state(self) -> SessionState:
        if self._last_state is None:
            raise RuntimeConfigurationError("evaluate_state must run before rendering")
        return self._last_state


def _decision(review: ReviewResult) -> ReviewDecision:
    match _string(review, "decision", ""):
        case "accepted":
            return ReviewDecision.ACCEPTED
        case "retryable_error":
            return ReviewDecision.RETRYABLE_ERROR
        case "blocking_error":
            return ReviewDecision.BLOCKING_ERROR
        case value:
            raise RuntimeConfigurationError(f"unsupported review decision: {value}")


def _event_type(output_type: str) -> str:
    match output_type:
        case "question": return "question_generated"
        case "feedback": return "feedback_generated"
        case "conflict": return "conflict_resolved"
        case "next_actions": return "next_actions_generated"
        case "report": return "report_generated"
        case "coverage_plan": return "coverage_plan_generated"
        case "story_card": return "story_card_generated"
        case _: raise RuntimeConfigurationError(f"unsupported output_type: {output_type}")


def _actions(decision: StateDecision) -> list[JsonObject]:
    match decision:
        case StateDecision.ALLOWED: return [{"action": "answer", "label": "answer", "reason": "runtime_allowed"}, {"action": "end_session", "label": "end_session", "reason": None}]
        case StateDecision.BLOCKED: return [{"action": "view_evidence", "label": "view_evidence", "reason": "runtime_blocked"}, {"action": "handle_conflict", "label": "handle_conflict", "reason": None}]
        case StateDecision.READ_ONLY: return [{"action": "exit", "label": "exit", "reason": "runtime_read_only"}]
        case _: raise RuntimeConfigurationError(f"unsupported state decision: {decision}")


def _next(decision: StateDecision) -> list[JsonObject]:
    match decision:
        case StateDecision.ALLOWED: return [{"action": "follow_up", "reason": "runtime_allowed"}]
        case StateDecision.BLOCKED | StateDecision.READ_ONLY: return [{"action": "end_session", "reason": "runtime_not_allowed"}]
        case _: raise RuntimeConfigurationError(f"unsupported state decision: {decision}")


def _feedback(draft: AgentDraft | None, refs: list[JsonValue]) -> JsonObject:
    has_feedback = draft is not None and _string(draft, "output_type", "") == "feedback"
    return {"has_feedback": has_feedback, "score": None, "reference_answer_available": False, "source_refs": refs if has_feedback else []}


def _string(data: JsonObject, field: str, fallback: str) -> str:
    match data.get(field):
        case str() as text if text: return text
        case _: return fallback


def _obj(data: JsonObject, field: str) -> JsonObject:
    match data.get(field):
        case dict() as item: return item
        case _: return {}


def _items(data: JsonObject, field: str) -> list[JsonValue]:
    match data.get(field):
        case list() as items: return items
        case _: return []
