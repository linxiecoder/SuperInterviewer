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
from superinterviewer.runtime.interview_analysis import (
    conflict_detected_payload,
    conflict_resolution,
    coverage_analysis,
    feedback_payload,
    feedback_summary,
    next_actions,
)
from superinterviewer.runtime.state_guard import StateDecision, StateGuard
from superinterviewer.runtime.runtime_support import (
    ReviewDecision,
    RuntimeConfigurationError,
    _actions,
    _answer_submitted_payload,
    _conflict_payload,
    _coverage_payload,
    _decision,
    _event_type,
    _items,
    _menu_actions,
    _obj,
    _question_payload,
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
_feedback_payload = feedback_payload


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
            state = self._state()
            return self._view(state, decision, None, _short_circuit_message(command, state))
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
            if _guided_create_payload(command):
                return self._handle_guided_create_session(command)
            return self._commit_direct(command, "session_created", _session_created_payload(command, self._session_id(command)))
        if role == "submit_answer_candidate":
            return self._handle_submit_answer(command)
        if role == "finish_intent":
            return self._commit_direct(command, "session_ended", _session_ended_payload(command))
        if role == "question_request_candidate":
            return self._handle_agent_event(command, None, "WriterAgent", "question_generation_v1", "question")
        if role in ("conflict_resolution_candidate", "report_request_candidate"):
            return self._handle_reviewed_agent(command, None)
        if role == "exit_or_resume_display":
            return self._commit_direct(command, "session_ended", _session_ended_payload(command))
        if role == "read_only_menu":
            raise RuntimeConfigurationError("read-only commands do not commit events")
        raise RuntimeConfigurationError(f"unsupported command_role: {role}")

    def _handle_guided_create_session(self, command: SessionCommand) -> CliViewModel:
        create_view = self._commit_direct(command, "session_created", _session_created_payload(command, self._session_id(command)))
        if create_view["state_decision"] != StateDecision.ALLOWED.value:
            return create_view
        return self._handle_agent_event(command, None, "WriterAgent", "question_generation_v1", "question")

    def _handle_submit_answer(self, command: SessionCommand) -> CliViewModel:
        answer_id = f"answer_{uuid4().hex}"
        answer_view = self._commit_direct(
            command,
            "answer_submitted",
            _answer_submitted_payload(command, answer_id, _current_question_id(self._state())),
        )
        if answer_view["state_decision"] != StateDecision.ALLOWED.value:
            return answer_view
        feedback_view = self._handle_reviewed_agent(command, answer_id)
        if feedback_view["state_decision"] != StateDecision.ALLOWED.value:
            return feedback_view
        return self._handle_conflict_detect(command, feedback_view)

    def _handle_agent_event(
        self,
        command: SessionCommand,
        answer_id: str | None,
        agent_id: str,
        skill_id: str,
        output_type: str,
    ) -> CliViewModel:
        context_id = _string(self.build_context(command), "context_pack_id", "context_001")
        for retry_count in range(2):
            task = AgentTask(
                f"task_{command['raw_intent']}_{output_type}_{retry_count}",
                self._session_id(command),
                agent_id,
                skill_id,
                output_type,
                context_id,
                retry_count,
            )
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
        payload = conflict_detected_payload(content, _string(draft, "draft_id", task.task_id), review_id)
        payload["source_refs"] = _items(draft, "source_refs")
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
        elif role in ("create_session_candidate", "finish_intent", "read_only_menu", "exit_or_resume_display", "question_request_candidate"):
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
        if event_type == "coverage_plan_generated":
            payload = _coverage_payload(content, draft_id, review_id, source_refs)
        elif event_type == "question_created":
            payload = _question_payload(content, draft_id, review_id)
            _apply_question_request_payload(payload, self._command())
        elif event_type == "feedback_generated":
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
        state_data = _state_data(state)
        story_summary: JsonObject = {"candidate_count": 0, "unreviewed_card_count": 0, "card_paths": []}
        allowed_actions: list[JsonValue] = []
        source_actions = (
            _menu_actions(state.lifecycle_state, state.blocking_issue)
            if self._command()["command_role"] == "read_only_menu"
            else _actions(decision)
        )
        for action in source_actions:
            allowed_actions.append(dict(action))
        feedback: JsonObject = dict(feedback_summary(draft, refs))
        resolved_next_actions: list[JsonValue] = []
        for action in next_actions(decision, draft, state_data):
            resolved_next_actions.append(dict(action))
        display_message = _display_message(message, state_data)
        view: CliViewModel = {
            "schema_version": "cli_view_model.v1", "session_id": self._session_id(self._command()),
            "lifecycle_state": state.lifecycle_state, "blocking_issue": state.blocking_issue,
            "state_decision": decision.value, "allowed_actions": allowed_actions,
            "current_question": _current_question(draft) or _current_question_from_state(state_data), "feedback_summary": feedback,
            "coverage_analysis": coverage_analysis(state_data), "conflict_resolution": conflict_resolution(state_data),
            "next_actions": resolved_next_actions, "report_path": None,
            "story_deposit_summary": story_summary,
            "message": display_message, "source_refs": refs, "privacy_summary": "runtime_privacy_boundary",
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
        feedback_summary["reference_answer"] = None
        story_summary: JsonObject = {"candidate_count": 0, "unreviewed_card_count": 0, "card_paths": []}
        view: CliViewModel = {
            "schema_version": "cli_view_model.v1", "session_id": None,
            "lifecycle_state": None, "blocking_issue": None,
            "state_decision": StateDecision.READ_ONLY.value, "allowed_actions": allowed_actions,
            "current_question": None, "feedback_summary": feedback_summary,
            "coverage_analysis": {"status": "需加强", "items": []}, "conflict_resolution": None,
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


def _guided_create_payload(command: SessionCommand) -> bool:
    payload = command.get("normalized_payload")
    return isinstance(payload, dict) and isinstance(payload.get("material_fragment_cache_path"), str)


def _state_data(state: SessionState) -> JsonObject:
    to_dict = getattr(state, "to_dict", None)
    if not callable(to_dict):
        return {
            "lifecycle_state": state.lifecycle_state,
            "blocking_issue": state.blocking_issue,
            "coverage": [],
            "next_actions": [],
            "conflict_resolution": None,
        }
    data = to_dict()
    if isinstance(data, dict):
        return data
    return {}


def _current_question_id(state: SessionState) -> str:
    to_dict = getattr(state, "to_dict", None)
    if not callable(to_dict):
        return "question_pending_v1"
    data = to_dict()
    if not isinstance(data, dict):
        return "question_pending_v1"
    value = data.get("current_question_id")
    return value if isinstance(value, str) and value else "question_pending_v1"


def _current_question_from_state(state_data: JsonObject) -> JsonObject | None:
    value = state_data.get("current_question_id")
    if not isinstance(value, str) or not value:
        return None
    return {
        "question_id": value,
        "question_text": f"请重新回答同题（{value}）。",
        "coverage_id": "coverage_current",
        "coverage_name": "当前考点",
        "rationale": "恢复时沿用当前问题上下文。",
        "source_refs": [],
    }


def _display_message(message: str | None, state_data: JsonObject) -> str | None:
    resume_message = _resume_message(state_data)
    if resume_message is not None and message == "runtime_short_circuit":
        return resume_message
    return message or resume_message


def _resume_message(state_data: JsonObject) -> str | None:
    answer_status = state_data.get("answer_status")
    if not isinstance(answer_status, dict):
        return None
    pending_answer_id = answer_status.get("pending_feedback_answer_id")
    if isinstance(pending_answer_id, str) and pending_answer_id:
        return "上次回答已保存但未点评，请重新回答同题；系统不会自动重试点评。"
    return None


def _apply_question_request_payload(payload: JsonObject, command: SessionCommand) -> None:
    command_payload = command.get("normalized_payload")
    if not isinstance(command_payload, dict):
        return
    coverage_id = command_payload.get("coverage_id")
    if isinstance(coverage_id, str) and coverage_id:
        payload["coverage_id"] = coverage_id


def _short_circuit_message(command: SessionCommand, state: SessionState) -> str:
    if command["command_role"] == "report_request_candidate":
        if state.blocking_issue == "fact_conflict":
            return "请先处理事实冲突，再生成报告。"
        if state.lifecycle_state == "completed":
            return "报告已生成，不能重复生成。"
    return "runtime_short_circuit"


def _current_question(draft: AgentDraft | None) -> JsonObject | None:
    if draft is None or _string(draft, "output_type", "") != "question":
        return None
    content = _obj(draft, "content")
    refs = _items(draft, "source_refs") or _items(content, "source_refs")
    coverage_id = _string(content, "coverage_id", "coverage_001")
    return {
        "question_id": _string(content, "question_id", _string(draft, "draft_id", "question_pending_v1")),
        "question_text": _string(content, "question", _string(content, "question_text", "请介绍一个你最有代表性的项目。")),
        "coverage_id": coverage_id,
        "coverage_name": _string(content, "coverage_name", coverage_id),
        "rationale": _string(content, "rationale", "基于所选简历和岗位生成首题。"),
        "source_refs": refs,
    }
