from __future__ import annotations

# noqa: SIZE_OK - single control-plane state machine; split only in a dedicated runtime refactor.
from dataclasses import dataclass
from uuid import uuid4

from superinterviewer.contracts.review_result_validate import POLICY_CHECK_FIELDS
from superinterviewer.runtime.command_router import RawCommand, SessionCommand, route_command
from superinterviewer.runtime.commit import (
    CommitRejectedError,
    CommitRequest,
    DomainEvent,
    JsonObject,
    JsonValue,
    commit_domain_event,
)
from superinterviewer.runtime.state_guard import StateDecision, StateGuard
from superinterviewer.runtime.runtime_support import (
    ReviewDecision,
    RuntimeConfigurationError,
    _actions,
    _answer_submitted_payload,
    _conflict_detected_payload,
    _conflict_payload,
    _decision,
    _event_type,
    _feedback,
    _feedback_payload,
    _items,
    _menu_actions,
    _next,
    _obj,
    _report_payload,
    _session_created_payload,
    _session_ended_payload,
    _string,
)
from superinterviewer.runtime.dependencies import AgentTask, ContextPlan, RuntimeDependencies
from superinterviewer.runtime.types import SessionState
from superinterviewer.runtime.validation_gate import ValidationResult
from superinterviewer.storage.session_store import SessionNotFoundError

CliViewModel = JsonObject
AgentDraft = JsonObject
ReviewResult = JsonObject


class _PayloadWithSourceRefs(dict[str, JsonValue]):
    def __init__(self, payload: JsonObject, source_refs: list[JsonValue]) -> None:
        super().__init__(payload)
        self._source_refs = source_refs

    def get(self, key, default=None):
        if key == "source_refs":
            return self._source_refs
        return super().get(key, default)


@dataclass(frozen=True, slots=True)
class _Command:
    command_role: str


@dataclass(frozen=True, slots=True)
class _InitialSessionState:
    lifecycle_state: str = "in_progress"
    blocking_issue: str | None = None
    last_event_id: str | None = None
    last_sequence: int = 0


class SuperInterviewerRuntime:
    def __init__(self, dependencies: RuntimeDependencies, default_session_id: str = "session_001") -> None:
        self._dependencies = dependencies
        self._default_session_id = default_session_id
        self._last_command: SessionCommand | None = None
        self._last_state: SessionState | None = None
        self._last_context: JsonObject | None = None
        self._accepted_review: ReviewResult | None = None
        self._no_active_session = False

    def handle_raw_command(self, raw: RawCommand) -> CliViewModel:
        command = self.route_command(raw)
        decision = self.evaluate_state(command)
        if decision is StateDecision.ALLOWED:
            return self._handle_allowed(command)
        if decision is StateDecision.READ_ONLY and self._no_active_session:
            return self._no_active_view()
        if decision in (StateDecision.BLOCKED, StateDecision.READ_ONLY):
            return self._view(self._state(), decision, None, "runtime_short_circuit")
        raise RuntimeConfigurationError(f"unsupported state decision: {decision}")

    def route_command(self, raw: RawCommand) -> SessionCommand:
        self._last_command = route_command(raw)
        return self._last_command

    def evaluate_state(self, command: SessionCommand) -> StateDecision:
        self._no_active_session = False
        if command["command_role"] == "create_session_candidate":
            self._last_state = _InitialSessionState()
        else:
            try:
                self._last_state = self._dependencies.memory.read_state(self._session_id(command))
            except SessionNotFoundError:
                if command["command_role"] in ("read_only_menu", "exit_or_resume_display"):
                    self._last_state = _InitialSessionState()
                    self._no_active_session = True
                    return StateDecision.READ_ONLY
                raise
        return StateGuard.evaluate(_Command(command["command_role"]), self._last_state)

    def build_context(self, command: SessionCommand) -> JsonObject:
        plan = ContextPlan(self._session_id(command), command["command_role"], command["raw_intent"])
        self._last_context = self._dependencies.context_builder.build(plan, self._dependencies.memory.read_for_context(plan))
        return self._last_context

    def run_agent_task(self, task: AgentTask) -> AgentDraft:
        context = self._last_context or {"context_pack_id": task.context_pack_id}
        return self._dependencies.agent_harness.run(task, context, self._dependencies.skill_loader.load(task.skill_id))

    def review_draft(self, draft: AgentDraft) -> ReviewResult:
        context_pack = self._last_context or {"context_pack_id": "context_001"}
        current_state = self._state()
        review_context: JsonObject = dict(context_pack)
        review_context["validated_draft"] = draft
        review_context["policy_checks"] = {field: True for field in POLICY_CHECK_FIELDS}
        review_context["current_session_state"] = {
            "lifecycle_state": current_state.lifecycle_state,
            "blocking_issue": current_state.blocking_issue,
        }
        review_context["context_pack"] = context_pack
        review = self._dependencies.reviewer_harness.review(
            draft,
            review_context,
            self._dependencies.skill_loader.load(_string(draft, "skill_id", "review_contract_v1")),
        )
        if _decision(review) is ReviewDecision.ACCEPTED:
            self._accepted_review = review
        return review

    def commit_domain_event(self, event: DomainEvent) -> SessionState:
        command = self._command()
        current_state = self._state() if event.event_type == "session_created" else self._dependencies.memory.read_state(event.session_id)
        request = CommitRequest(
            event,
            _Command(command["command_role"]),
            current_state,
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
        role = command["command_role"]
        if role == "create_session_candidate":
            return self._commit_direct(command, "session_created", _session_created_payload(command, self._session_id(command)))
        if role == "submit_answer_candidate":
            return self._handle_submit_answer(command)
        if role == "finish_intent":
            return self._commit_direct(command, "session_ended", _session_ended_payload(command))
        if role in ("conflict_resolution_candidate", "report_request_candidate"):
            return self._handle_reviewed_agent(command, None)
        if role in ("read_only_menu", "exit_or_resume_display"):
            raise RuntimeConfigurationError("read-only commands do not commit events")
        raise RuntimeConfigurationError(f"unsupported command_role: {role}")

    def _handle_submit_answer(self, command: SessionCommand) -> CliViewModel:
        answer_id = f"answer_{uuid4().hex}"
        answer_view = self._commit_direct(command, "answer_submitted", _answer_submitted_payload(command, answer_id))
        if answer_view["state_decision"] != StateDecision.ALLOWED.value:
            return answer_view
        feedback_view = self._handle_reviewed_agent(command, answer_id)
        if feedback_view["state_decision"] != StateDecision.ALLOWED.value:
            return feedback_view
        return self._handle_conflict_detect(command, feedback_view)

    def _handle_reviewed_agent(self, command: SessionCommand, answer_id: str | None) -> CliViewModel:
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
            decision = _decision(review)
            if decision is ReviewDecision.ACCEPTED:
                try:
                    return self._view(self.commit_domain_event(self._event(draft, task, answer_id)), StateDecision.ALLOWED, draft, None)
                except CommitRejectedError:
                    return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_commit_rejected")
            if decision is ReviewDecision.RETRYABLE_ERROR:
                if retry_count == 0:
                    continue
                return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_retry_exhausted")
            if decision is ReviewDecision.BLOCKING_ERROR:
                return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_review_blocked")
            raise RuntimeConfigurationError("unsupported review decision")
        return self._view(self._state(), StateDecision.BLOCKED, None, "runtime_retry_exhausted")

    def _handle_conflict_detect(self, command: SessionCommand, feedback_view: CliViewModel) -> CliViewModel:
        context_id = _string(self.build_context(command), "context_pack_id", "context_001")
        for retry_count in range(2):
            task = AgentTask(
                f"task_conflict_detect_{retry_count}",
                self._session_id(command),
                "ConflictAgent",
                "fact_conflict_v1",
                "conflict",
                context_id,
                retry_count,
            )
            draft = self.run_agent_task(task)
            draft_result = self._dependencies.validation_gate.validate_agent_draft(draft)
            if not draft_result.valid:
                return self._blocked(draft_result)
            if not _items(_obj(draft, "content"), "conflicts"):
                return feedback_view
            review = self.review_draft(draft)
            review_result = self._dependencies.validation_gate.validate_review_result(review)
            if not review_result.valid:
                return self._blocked(review_result)
            decision = _decision(review)
            if decision is ReviewDecision.ACCEPTED:
                return self._commit_conflict_detected(task, draft)
            if decision is ReviewDecision.RETRYABLE_ERROR:
                if retry_count == 0:
                    continue
                return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_retry_exhausted")
            if decision is ReviewDecision.BLOCKING_ERROR:
                return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_review_blocked")
            raise RuntimeConfigurationError("unsupported review decision")
        return self._view(self._state(), StateDecision.BLOCKED, None, "runtime_retry_exhausted")

    def _commit_conflict_detected(self, task: AgentTask, draft: AgentDraft) -> CliViewModel:
        content = _obj(draft, "content")
        review_id = _string(self._accepted_review or {}, "review_id", "")
        payload = _conflict_detected_payload(content, _string(draft, "draft_id", task.task_id), review_id)
        event_payload = _PayloadWithSourceRefs(payload, _items(draft, "source_refs"))
        try:
            return self._view(
                self.commit_domain_event(
                    DomainEvent(f"evt_{task.task_id}_{uuid4().hex}", "conflict_detected", task.session_id, self._state().last_sequence + 1, event_payload)
                ),
                StateDecision.ALLOWED,
                draft,
                None,
            )
        except CommitRejectedError:
            return self._view(self._state(), StateDecision.BLOCKED, draft, "runtime_commit_rejected")

    def _commit_direct(self, command: SessionCommand, event_type: str, payload: JsonObject) -> CliViewModel:
        try:
            return self._view(
                self.commit_domain_event(
                    DomainEvent(f"evt_{event_type}_{uuid4().hex}", event_type, self._session_id(command), self._state().last_sequence + 1, payload)
                ),
                StateDecision.ALLOWED,
                None,
                None,
            )
        except CommitRejectedError:
            return self._view(self._state(), StateDecision.BLOCKED, None, "runtime_commit_rejected")

    def _blocked(self, result: ValidationResult) -> CliViewModel:
        return self._view(self._state(), StateDecision.BLOCKED, None, result.violated_field or "runtime_validation_failed")

    def _task(self, command: SessionCommand, context_pack_id: str, retry_count: int) -> AgentTask:
        role = command["command_role"]
        if role == "submit_answer_candidate":
            agent_id, skill_id, output_type = "EvaluatorAgent", "backend_feedback_v1", "feedback"
        elif role == "conflict_resolution_candidate":
            agent_id, skill_id, output_type = "ConflictAgent", "fact_conflict_v1", "conflict"
        elif role == "report_request_candidate":
            agent_id, skill_id, output_type = "ReportAgent", "report_generation_v1", "report"
        elif role in ("create_session_candidate", "finish_intent", "read_only_menu", "exit_or_resume_display"):
            raise RuntimeConfigurationError(f"{role} does not create AgentTask")
        else:
            raise RuntimeConfigurationError(f"unsupported command_role: {role}")
        return AgentTask(f"task_{command['raw_intent']}_{retry_count}", self._session_id(command), agent_id, skill_id, output_type, context_pack_id, retry_count)

    def _event(self, draft: AgentDraft, task: AgentTask, answer_id: str | None) -> DomainEvent:
        output_type = _string(draft, "output_type", task.output_type)
        event_type = _event_type(output_type)
        content = _obj(draft, "content")
        review_id = _string(self._accepted_review or {}, "review_id", "")
        draft_id = _string(draft, "draft_id", task.task_id)
        source_refs = _items(draft, "source_refs")
        if event_type == "feedback_generated":
            payload = _feedback_payload(content, draft_id, review_id, answer_id or "")
        elif event_type == "conflict_resolved":
            payload = _conflict_payload(content, review_id)
        elif event_type == "report_generated":
            payload = _report_payload(content, draft_id, review_id, task.session_id)
        elif event_type == "next_actions_generated":
            payload = {"next_actions": _items(content, "next_actions"), "state_decision": _string(content, "state_decision", StateDecision.ALLOWED.value)}
        else:
            raise RuntimeConfigurationError(f"unsupported runtime agent event_type: {event_type}")
        payload["source_refs"] = source_refs
        return DomainEvent(f"evt_{task.task_id}_{uuid4().hex}", event_type, task.session_id, self._state().last_sequence + 1, payload)

    def _view(self, state: SessionState, decision: StateDecision, draft: AgentDraft | None, message: str | None) -> CliViewModel:
        refs: list[JsonValue] = _items(draft, "source_refs") if draft is not None else []
        story_summary: JsonObject = {"candidate_count": 0, "unreviewed_card_count": 0, "card_paths": []}
        allowed_actions: list[JsonValue] = []
        source_actions = (
            _menu_actions(state.lifecycle_state, state.blocking_issue)
            if self._command()["command_role"] == "read_only_menu"
            else _actions(decision)
        )
        for action in source_actions:
            allowed_actions.append(dict(action))
        feedback_summary: JsonObject = dict(_feedback(draft, refs))
        next_actions: list[JsonValue] = []
        for action in _next(decision):
            next_actions.append(dict(action))
        view: CliViewModel = {
            "schema_version": "cli_view_model.v1", "session_id": self._session_id(self._command()),
            "lifecycle_state": state.lifecycle_state, "blocking_issue": state.blocking_issue,
            "state_decision": decision.value, "allowed_actions": allowed_actions,
            "current_question": None, "feedback_summary": feedback_summary,
            "next_actions": next_actions, "report_path": None,
            "story_deposit_summary": story_summary,
            "message": message, "source_refs": refs, "privacy_summary": "runtime_privacy_boundary",
        }
        return view

    def _no_active_view(self) -> CliViewModel:
        empty_refs: list[JsonValue] = []
        allowed_actions: list[JsonValue] = [
            {"action": "view_history", "label": "view_history", "reason": "runtime_no_active_session"},
            {"action": "view_story_library", "label": "view_story_library", "reason": "runtime_no_active_session"},
            {"action": "exit", "label": "exit", "reason": "runtime_no_active_session"},
        ]
        feedback_summary: JsonObject = {"has_feedback": False, "score": None, "reference_answer_available": False, "source_refs": empty_refs}
        story_summary: JsonObject = {"candidate_count": 0, "unreviewed_card_count": 0, "card_paths": []}
        view: CliViewModel = {
            "schema_version": "cli_view_model.v1", "session_id": None,
            "lifecycle_state": None, "blocking_issue": None,
            "state_decision": StateDecision.READ_ONLY.value, "allowed_actions": allowed_actions,
            "current_question": None, "feedback_summary": feedback_summary,
            "next_actions": [], "report_path": None,
            "story_deposit_summary": story_summary,
            "message": "当前没有活跃模拟。", "source_refs": empty_refs, "privacy_summary": "runtime_privacy_boundary",
        }
        return view

    def _session_id(self, command: SessionCommand) -> str:
        payload = command.get("normalized_payload")
        if isinstance(payload, dict):
            value = payload.get("session_id")
            if isinstance(value, str) and value:
                return value
        return self._default_session_id

    def _command(self) -> SessionCommand:
        if self._last_command is None:
            raise RuntimeConfigurationError("route_command must run before commit_domain_event")
        return self._last_command

    def _state(self) -> SessionState:
        if self._last_state is None:
            raise RuntimeConfigurationError("evaluate_state must run before rendering")
        return self._last_state
