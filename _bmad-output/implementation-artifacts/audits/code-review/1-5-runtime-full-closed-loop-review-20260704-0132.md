# Code Review — Story 1-5: SuperInterviewerRuntime Full Closed Loop

- **Story Key:** `1-5-runtime-full-closed-loop`
- **Review Date:** 2026-07-04 01:32 (Asia/Shanghai)
- **Reviewer:** bmad-code-review (parallel adversarial layers: Blind Hunter, Edge Case Hunter, Acceptance Auditor)
- **Baseline Commit:** `ff2c55043a22ccad9d5dafa7212243cb8c28e65c`
- **Diff Source:** Untracked new files (full content) + modified story/sprint docs, per Story File List
- **Spec File:** `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md`
- **Review Mode:** full
- **Read-only audit:** No files modified other than this report.

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

> **Adversarial verification note.** The Edge Case Hunter raised two P0 candidates (sequence-number TOCTOU; duplicate `event_id`/`task_id`). Both were adversarially verified against 1-5's specified scope and downgraded to P2 `fix-before-integration`, because neither manifests within Story 1-5's defined acceptance path (the fake closed loop: `create_session` → `submit_answer` → feedback, three distinct intents, single-threaded, pre-seeded `MemoryAdapter`). Both are real correctness risks for real-runtime / `7-2` integration but do not violate any 1-5 AC or break the fake closed loop. The downgrade follows the user's explicit P2 rule: *affects integration / real-runtime stories but not current-story done → `fix-before-integration`*. See P2-01 and P2-02 for evidence and reasoning.

---

## P1：必须修复后才能 done 的问题

无。

> **Adversarial verification note.** The Edge Case Hunter raised seven P1 candidates. All were verified to be either (a) benign within the 1-5 pipeline, (b) belonging to already-`done` dependency stories (1-3 / 1-4), or (c) real-integration / real-runtime concerns outside 1-5's fake closed-loop scope. Each is recorded as P2 with the appropriate disposition below. None violate a 1-5 AC or the fake closed loop. The Acceptance Auditor independently confirmed all 11 ACs PASS with code and test evidence (see AC Trace Matrix).

---

## P2：可后续处理但需记录的问题

| ID | Title | Severity | Source | Location |
| --- | --- | --- | --- | --- |
| P2-01 | Sequence-number TOCTOU / collision on concurrent or state-popping memory | P2 | edge | `superinterviewer/runtime/runtime.py:217`, `:146`; `superinterviewer/runtime/commit.py:138-139` |
| P2-02 | Duplicate `event_id` / `task_id` on repeated same-intent commands | P2 | edge | `superinterviewer/runtime/runtime.py:205`, `:210`, `:217` |
| P2-03 | `_accepted_review_id` not reset between `handle_raw_command` calls | P2 | edge | `superinterviewer/runtime/runtime.py:101`, `:138`, `:148`, `:212` |
| P2-04 | Partial commit on `rebuild_state` failure (append succeeds, rebuild raises) | P2 | edge | `superinterviewer/runtime/commit.py:138-139`; `superinterviewer/runtime/runtime.py:150`, `:173` |
| P2-05 | `handle_raw_command` lets `RuntimeConfigurationError` / `StateGuardConfigError` / `CommandRouterError` propagate, violating `-> CliViewModel` | P2 | edge | `superinterviewer/runtime/runtime.py:112`, `:182`, `:202`, `:204`, `:260`, `:272`, `:280`, `:287` |
| P2-06 | `create_session_candidate` / read-only commands call `memory.read_state` for a possibly non-existent session | P2 | edge | `superinterviewer/runtime/runtime.py:118-120`, `:231-238` |
| P2-07 | Accepted review with empty/missing `review_id` passes the gate but is rejected at commit | P2 | edge | `superinterviewer/runtime/runtime.py:138`, `:148`; `superinterviewer/runtime/commit.py:100-104` |
| P2-08 | `content: {}` (empty object) passes `validate_agent_draft` and is committed | P2 | edge | `superinterviewer/runtime/validation_gate.py:94-95`; `superinterviewer/runtime/runtime.py:214` |
| P2-09 | Reviewer harness is loaded with the agent's generation `skill_id` instead of a review contract | P2 | blind+edge | `superinterviewer/runtime/runtime.py:135`; `superinterviewer/agents/fake_harness.py:29` |
| P2-10 | No `story_card` path in `_task`; `StoryAgent` unreachable; dead branch in `_event_type` | P2 | edge+blind | `superinterviewer/runtime/runtime.py:188-205`, `:271`; `superinterviewer/agents/fake_harness.py:81` |
| P2-11 | `story_deposit_summary` hardcoded to zero in every view | P2 | edge | `superinterviewer/runtime/runtime.py:227` |
| P2-12 | Context not rebuilt on retry; agent/reviewer reuse stale `_last_context` | P2 | edge | `superinterviewer/runtime/runtime.py:158-161` |
| P2-13 | Shared mutable references in event payload (no copy at boundary) | P2 | edge | `superinterviewer/runtime/runtime.py:214-215`; `superinterviewer/runtime/commit.py:131` |
| P2-14 | Inconsistent fallback `context_pack_id` between `run_agent_task` and `review_draft` | P2 | edge+blind | `superinterviewer/runtime/runtime.py:128`, `:134` |
| P2-15 | `run_agent_task` fallback uses `or`, silently dropping an explicitly-empty context dict | P2 | blind | `superinterviewer/runtime/runtime.py:128` |
| P2-16 | `_decision` raises inside the match expression, making the `case _` arm in `_handle_allowed` dead | P2 | blind | `superinterviewer/runtime/runtime.py:169-183`, `:251-260` |
| P2-17 | `rebuild_state` overwrites `_last_state` but leaves `_last_command` / `_last_context` / `_accepted_review_id` stale | P2 | blind | `superinterviewer/runtime/runtime.py:153-155` |
| P2-18 | Post-loop return in `_handle_allowed` is unreachable | P2 | blind | `superinterviewer/runtime/runtime.py:183` |
| P2-19 | `RuntimeConfigurationError` is a frozen dataclass `Exception` that never calls `super().__init__` (empty `args`) | P2 | blind | `superinterviewer/runtime/runtime.py:49-54` |
| P2-20 | Fake `_source_ref` always emits `source_type: "question"` regardless of `output_type` | P2 | blind | `superinterviewer/agents/fake_harness.py:87-94` |
| P2-21 | Extra `validate_review_result` call after `review_draft` is not enumerated in AC1's 10 steps | P2 | auditor | `superinterviewer/runtime/runtime.py:166` |
| P2-22 | `superinterviewer/agents/` has no `__init__.py` (PEP 420 works, but inconsistent with `runtime/`) | P2 | auditor | `superinterviewer/agents/` directory |
| P2-23 | Forbidden-field lists in `validation_gate` and `commit.py` are aligned but not derived from a shared constant | P2 | edge | `superinterviewer/runtime/validation_gate.py:69`; `superinterviewer/runtime/commit.py:19-25` |
| P2-24 | `story-index.md` snapshot lag: `1-5` shown as `ready-for-dev`; summary counts stale | P2 | main | `_bmad-output/implementation-artifacts/stories/story-index.md:41`, `:13-17` |

---

## P2 Disposition：逐条列出每个 P2 的处理结论

| ID | Disposition | Rationale |
| --- | --- | --- |
| P2-01 | `fix-before-integration` | Requires a concurrent writer or a state-popping `MemoryAdapter` between `evaluate_state` and `commit_domain_event`. 1-5's fake `MemoryAdapter` returns consistent `store.state`; the closed loop produces sequences 1, 2 correctly (test-asserted). `commit.py` not validating `sequence == current_state.last_sequence + 1` is a 1-4 / 2-1 / 2-2 concern. Fix before real-store / `7-2` integration. |
| P2-02 | `fix-before-integration` | `task_id = f"task_{raw_intent}_{retry_count}"` and `event_id = f"evt_{task_id}"` collide when the same intent is submitted twice. 1-5's closed loop uses three distinct intents (`create_session`, `submit_answer`, and the implied feedback path), so AC8 is unaffected. A real interview session (multiple `submit_answer`) hits this — affects `7-2` directly. Fix before `7-2` (and align with 2-1's uniqueness enforcement). |
| P2-03 | `defer` | Within the pipeline, `_accepted_review_id` is always set by `review_draft` before `commit_domain_event` reads it; on `retryable_error` / `blocking_error` no commit occurs, so the stale value is never used. The leak is only reachable via direct public-API misuse (calling `commit_domain_event` without `review_draft`). State-hygiene improvement, non-blocking. |
| P2-04 | `fix-before-integration` | `commit.py` (Story 1-4, `done`) does `append_event` then `rebuild_state`; if rebuild raises, the event is durable but the state is lost and the exception propagates uncaught (only `CommitRejectedError` is caught at `runtime.py:173`). Belongs to 1-4 / 2-2 robustness; 1-5's fake `rebuild_state` does not raise. Fix before real-store integration. |
| P2-05 | `fix-before-integration` | Only `CommitRejectedError` is caught. Contract/config errors propagate as exceptions, which technically violates the `-> CliViewModel` signature. However, these are contract violations (unsupported `decision` / `command_role` / `output_type`, bad `lifecycle_state`, malformed `RawCommand`), not normal user-input paths; fail-fast is a defensible design choice and no 1-5 AC requires otherwise. The fake reviewer/router return valid values. A defensive catch should be added when wiring the real reviewer (`3-5`) and CLI (`7-1`). Fix before integration. |
| P2-06 | `fix-before-integration` | `evaluate_state` calls `memory.read_state` for every role, including `create_session_candidate` (session may not exist yet) and read-only commands. The 1-5 fake `MemoryAdapter` is pre-seeded, so this works. Whether a real `MemoryReadAdapter` (Story 5-1) raises on unknown `session_id` or returns an initial state is a 5-1 interface-contract decision. Fix before 5-1 / 7-2 integration (define `read_state` semantics for unknown sessions). |
| P2-07 | `fix-before-integration` | `validate_review_result` (1-3) does not require `review_id` to be non-empty for `accepted`, but `commit._StateCommitAdapter.to_domain_event` (1-4) rejects an empty `accepted_review_id`. The fake reviewer always includes `review_id`, so 1-5 is unaffected. This is a 1-3 / 1-4 / 3-5 contract-bridge gap. Fix before `3-5` real reviewer integration. |
| P2-08 | `fix-before-integration` | `validate_agent_draft` (1-3) only checks `content` is an object; `{}` passes. `_event` writes `content` (fallback `{}`). The fake harness always populates `content`. Semantic per-`output_type` content validation is a 1-3 / 6-x concern. Fix before real agent / `3-8` integration. |
| P2-09 | `fix-before-integration` | `review_draft` loads `skill_loader.load(draft["skill_id"])`, but `draft["skill_id"]` is the agent's *generation* skill (e.g. `question_generation_v1`), not `review_contract_v1`. The `review_contract_v1` fallback is effectively dead (`FakeAgentHarness` always sets `skill_id` from `task.skill_id`). The fake reviewer ignores the skill, so 1-5 passes. A real `ReviewerHarness` (`3-5`) would receive the wrong contract. Fix before `3-5` integration. |
| P2-10 | `defer` | No `command_role` maps to `story_card` / `StoryAgent`; `_event_type` and `_content_for` have a dead `story_card` branch. Story 1-5's closed loop is explicitly `create → answer → feedback`; story-card generation is `3-7` / `6-9` scope. Out of scope for 1-5. |
| P2-11 | `defer` | `story_deposit_summary` is constant zeros. With no story cards in the closed loop, this is factually correct for 1-5's scope. Real story-deposit surfacing belongs to `3-7` / `7-1`. Non-blocking. |
| P2-12 | `defer` | `build_context` runs once before the `range(2)` retry loop; retry reuses `_last_context`. May be intentional (the retry is for reviewer transient errors, not context freshness). No AC specifies retry-context semantics. Non-blocking. |
| P2-13 | `defer` | `_event` reuses the draft's `content` / `source_refs` references in the payload rather than copying. Nothing mutates them between `_event` and `append_event` today. Defense-in-depth only. |
| P2-14 | `defer` | Fallback `context_pack_id` differs between `run_agent_task` (`task.context_pack_id`) and `review_draft` (hardcoded `"context_001"`). Only reachable via direct public-API misuse without `build_context`; the pipeline always calls `build_context` first. Non-blocking. |
| P2-15 | `defer` | `self._last_context or {...}` would replace an explicitly-empty `{}` context. `ContextBuilder.build` returns a non-empty dict, so not triggered in 1-5. Minor robustness improvement. |
| P2-16 | `defer` | `_decision` raises `RuntimeConfigurationError` on unknown values, so the `case _` arm in `_handle_allowed` is unreachable. Code-cleanliness; behavior is correct (unknown decisions still raise). Non-blocking. |
| P2-17 | `defer` | `rebuild_state` (the public method) does not clear `_last_command` / `_last_context` / `_accepted_review_id`. In the pipeline, `commit_domain_event` performs the internal rebuild and sets `_last_state`; the public `rebuild_state` is for external replay. Stale-cache risk only on unusual call sequences. Non-blocking. |
| P2-18 | `defer` | The trailing `return` after the `for range(2)` loop is unreachable (every iteration returns or continues, and `retry_count == 1` always returns). Defensive safety net; behavior is correct. Non-blocking. |
| P2-19 | `defer` | `RuntimeConfigurationError` is a frozen dataclass `Exception` that does not invoke `BaseException.__init__`, leaving `args == ()`. This is the **same pattern** used by already-`done` Stories 1-1 (`StateGuardConfigError`), 1-3, and 1-4 (`CommitRejectedError`); `__str__` is overridden so `str()` works and all tests pass. Consistent with the codebase; changing only 1-5 would create inconsistency. Non-blocking. |
| P2-20 | `defer` | The fake `_source_ref` always reports `source_type: "question"`. The fake harness is explicitly temporary ("replace when Story 3-1..3-5 lands") and `validate_source_ref` does not require `source_type` to match `output_type`. Replaced by `3-1` / `3-5`. Non-blocking. |
| P2-21 | `defer` | `validate_review_result` runs after `review_draft` (between AC1 step 8 and step 9). AC1 forbids skipping/reordering the 10 steps; this is a *supplementary* check, not a skip or reorder, and uses `RuntimeValidationGate`'s documented 1-3 interface. Compliant with AC1. Flagged for transparency only. |
| P2-22 | `fix-before-wave-closeout` | `superinterviewer/agents/` relies on PEP 420 (no `__init__.py`) while `superinterviewer/runtime/` ships one. Functionally fine; cosmetic consistency. Fix during wave closeout. |
| P2-23 | `defer` | `x-forbidden-fields` (`agent_draft.schema.json`) and `_FORBIDDEN_PAYLOAD_FIELDS` (`commit.py`) are currently identical and the gate recurses into `content`, so no path exists where validation passes but commit rejects on forbidden fields today. The two lists are defined separately and could diverge. Defense-in-depth; non-blocking. |
| P2-24 | `fix-during-status-registration` | `story-index.md` shows `1-5` as `ready-for-dev` and stale summary counts (done=7, ready-for-dev=30), while the Story body (`Status: review`) and `sprint-status.yaml` (`1-5-runtime-full-closed-loop: review`) are consistent. This is a generated-index snapshot lag, not an execution-gate issue. Per the P2 rule, classify as `fix-during-status-registration`; does not block `Done Eligibility: YES`. |

**P2 Disposition Summary:** 24 P2 items; all classified. 10 `fix-before-integration`, 12 `defer`, 1 `fix-before-wave-closeout`, 1 `fix-during-status-registration`, 0 `fix-before-next-story`. No unclassified P2.

---

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | Code Evidence | Test Evidence | Verdict |
| --- | --- | --- | --- |
| **AC1** 10-step ordering | `runtime.py:103-112` (`handle_raw_command`: route → evaluate → short-circuit match); `runtime.py:157-183` (`_handle_allowed`: build_context L158 → run_agent_task L161 → validate_agent_draft L162 → review_draft L165 → validate_review_result L166 → commit_domain_event L172 → _view L172). Validation gate (step 7) runs BEFORE review_draft (step 8). | `tests/test_runtime_full_closed_loop.py:168-199` (full chain); `:233-248` (gate precedes reviewer, `reviewer.calls==0`) | PASS |
| **AC2** Blocked short-circuits | `runtime.py:109-110` — `BLOCKED` returns `_view(...)` directly; no `build_context`/`run_agent_task`/`review_draft`/`commit_domain_event`. | `tests/test_runtime_full_closed_loop.py:201-231` — `context_builder.calls==0`, `store.events==[]`, `events.jsonl` absent | PASS |
| **AC3** ReadOnly short-circuits | `runtime.py:109-110` — `READ_ONLY` shares the short-circuit; only `evaluate_state` (which calls `memory.read_state` at L119) runs before the view. | `tests/test_runtime_full_closed_loop.py:224-231` — `/menu` → `ReadOnly`, `context_builder.calls==0`, no events | PASS |
| **AC4** accepted → `commit_domain_event`, 2nd guard inside | `runtime.py:141-151` builds `CommitRequest` and delegates to `commit.commit_domain_event` (L150); no direct `append_event`. Second `StateGuard.evaluate` is in `commit.py:113-119`. `CommitRejectedError` caught at `runtime.py:173`. | `tests/test_runtime_full_closed_loop.py:294-311` — second state (`fact_conflict`) → `CommitRejectedError` → `Blocked` view, `store.events==[]` | PASS |
| **AC5** retryable_error, max 1 retry | `runtime.py:159-183` — `for retry_count in range(2)`; `RETRYABLE_ERROR` at `retry_count==0` → `continue` (L177); at `retry_count==1` → `runtime_retry_exhausted` (L178). 2 total attempts. | `tests/test_runtime_full_closed_loop.py:250-270` — `ReviewerScript(["retryable_error","retryable_error"])`, `reviewer.calls==2`, no events | PASS |
| **AC6** blocking_error, no commit/retry | `runtime.py:179-180` — `BLOCKING_ERROR` returns `runtime_review_blocked` immediately; no commit, no `continue`. | `tests/test_runtime_full_closed_loop.py:261-269` — `reviewer.calls==1`, `store.events==[]` | PASS |
| **AC7** Forbidden-field draft rejected before reviewer | `runtime.py:162-164` — `validate_agent_draft` before `review_draft` (L165); invalid → `_blocked` returns. Gate recurses into `content` (`validation_gate.py:224-242`); `agent_draft.schema.json` `x-forbidden-fields = [next_state, state_change, transition, commit_intent, event_type]`. | `tests/test_runtime_full_closed_loop.py:233-248` — `BadAgent` injects `content["next_state"]`; `reviewer.calls==0`, `store.events==[]`, view `Blocked` | PASS |
| **AC8** fake closed loop | `fake_harness.py:20-64` (`FakeAgentHarness` / `FakeReviewerHarness`); `runtime.py:127-139` wires via `RuntimeDependencies`; `_handle_allowed` produces `events.jsonl` rows. | `tests/test_runtime_full_closed_loop.py:272-292` — `create_session` + `submit_answer`; `len(store.events)==2`, `events.jsonl` 2 lines, `validate_cli_view_model(second_view)==[]` | PASS |
| **AC9** No NL content from Runtime | `runtime.py:219-229` — `_view`: `current_question=None`, `report_path=None`, `feedback_summary` carries flags only (`has_feedback`/`score=None`/`reference_answer_available`), no prose. All text originates in `AgentDraft.content` (`fake_harness.py:67-84`) and is field-shuttled by `_event` (`runtime.py:207-217`). Message tokens are status codes, not user-facing prose. | Structural: `validate_cli_view_model` at `tests/test_runtime_full_closed_loop.py:290`; no runtime-generated prose asserted (negative property). | PASS |
| **AC10** 8 methods independently addressable | `runtime.py`: `handle_raw_command` (L103), `route_command` (L114), `evaluate_state` (L118), `build_context` (L122), `run_agent_task` (L127), `review_draft` (L131), `commit_domain_event` (L141), `rebuild_state` (L153) — distinct methods, not inlined. | `tests/test_runtime_full_closed_loop.py:168-199` — calls `route_command`, `evaluate_state`, `build_context`, `run_agent_task`, `review_draft`, `commit_domain_event`, `rebuild_state` independently and asserts delegation. | PASS |
| **AC11** CliViewModel forbidden fields | `runtime.py:219-229` — emitted fields are the `cli_view_model.v1` allowlist; no `event_type`/`state_change`/`DomainEvent`/`hidden_chain_of_thought`; no full resume/answer/story-card text. | `tests/test_runtime_full_closed_loop.py:290` — `validate_cli_view_model(second_view)==[]`; `cli_view_model_validate.py:39` `FORBIDDEN_FIELD_NAMES=("event_type","state_change","DomainEvent","hidden_chain_of_thought")` enforced recursively. | PASS |

---

## Boundary Check：逐条核对控制边界

| Invariant | Check | Evidence | Result |
| --- | --- | --- | --- |
| **FA-INV-01** Runtime is sole CONTROL_PLANE owner | Runtime orchestrates all 10 steps; `AgentHarness`/`ReviewerHarness`/`MemoryReadAdapter`/`ContextPackBuilder`/`SkillLoader` are injected `Protocol`s (`runtime.py:57-75`) and cannot decide flow. | `runtime.py:94-129`, `:157-183` | PASS |
| **FA-INV-02** Runtime is sole STATE owner | State mutation only via `commit_domain_event` (1-4); runtime caches `_last_state` but does not write state directly. | `runtime.py:141-151`; no direct `append_event` call (grep: 0 matches in `runtime.py`) | PASS |
| **FA-INV-03** Runtime is sole FLOW owner | Branch decisions (`BLOCKED`/`READ_ONLY`/`ALLOWED`, `accepted`/`retryable`/`blocking`) all live in `handle_raw_command` / `_handle_allowed`. | `runtime.py:106-112`, `:169-183` | PASS |
| **FA-INV-04** Agent Layer = EXECUTION only; draft must pass gate | `run_agent_task` returns `AgentDraft`; `validate_agent_draft` runs before any review/commit. | `runtime.py:127-129`, `:162-164` | PASS |
| **FA-INV-08** Framework output degraded to `AgentDraft`/`ToolResult`/`ReviewResult` before Runtime decides | Pipeline consumes only these contract objects; each is validated via the gate before influencing flow. | `runtime.py:161-168` | PASS |
| **Dependency direction** `cli -> runtime -> agents/context/storage/tools/skills` (no reverse) | `runtime.py` imports only from `superinterviewer.runtime.*`; `fake_harness.py` imports nothing from `runtime`; no `agents/`/`tools/`/`storage/` import of `runtime.runtime`. | `runtime.py:7-18`; `fake_harness.py:1-5` | PASS |
| **No re-implementation of 1-1..1-4 internals** | `StateGuard`, `route_command`, `RuntimeValidationGate`, `commit_domain_event` are imported and called, not re-defined. | `runtime.py:7-18`, `:115`, `:120`, `:162`/`166`, `:150` | PASS |
| **No direct `WorkspaceStore.append_event`** | Runtime routes through `commit_domain_event` only. | `runtime.py:141-151`; grep `append_event` in `runtime.py` → 0 matches | PASS |
| **fake/stub/real strategy** | 1-1/1-2/1-3/1-4 are **real** (imported); `ContextPackBuilder`/`SkillLoader`/`AgentHarness`/`ReviewerHarness` are **fake-allowed** `Protocol`s with fake impls in `superinterviewer/agents/fake_harness.py` (clearly marked "temporary fake for Story 1-5 integration tests; replace when Story 3-1..3-5 lands"). | `runtime.py:57-75`; `fake_harness.py:21,41` | PASS |
| **No natural-language generation** | Runtime produces no question/feedback/report prose; `_view` carries flags and status codes only. | `runtime.py:219-229` | PASS (see AC9) |

---

## Test Evidence：列出测试命令和结果

| Command | Result | Evidence |
| --- | --- | --- |
| `python -B -m unittest tests.test_runtime_full_closed_loop -v` | `Ran 6 tests ... OK` (6/6: public-method delegation, blocked/read-only short-circuit, forbidden-draft-before-reviewer, retryable+blocking no-commit, accepted-commits-valid-view-model, second-guard-rejection-no-append) | `tests/test_runtime_full_closed_loop.py:148-311` |
| `python -B -m unittest tests.test_state_guard tests.test_command_router tests.test_runtime_validation_gate tests.test_commit_domain_event tests.test_runtime_full_closed_loop -q` | `Ran 41 tests ... OK` (regression: 1-1~1-5) | Dev Agent Record regression confirmed |
| `python -B -m unittest discover -q` | `Ran 100 tests ... OK` (full suite) | Dev Agent Record full-suite confirmed |
| `python superinterviewer/contracts/validate.py` | `"ok": true` (all contract fixtures pass) | Contract validator output |
| `python -B -m compileall superinterviewer/runtime/runtime.py superinterviewer/agents/fake_harness.py tests/test_runtime_full_closed_loop.py` | Throughput OK, no syntax errors | compileall output |

---

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| Artifact | Field | Value | Consistent? |
| --- | --- | --- | --- |
| Story file `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md` | `Status:` | `review` | — (anchor) |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | `1-5-runtime-full-closed-loop` | `review` | ✅ matches Story body |
| Story Dev Agent Record | Preflight Verdict / Issue Handling / Debug Log / File List | Complete; lists 5 files; tests 6/6, 41/41, 100/100 | ✅ matches implementation |
| Story File List | 5 files | `1-5-runtime-full-closed-loop.md`, `sprint-status.yaml`, `runtime/runtime.py`, `agents/fake_harness.py`, `tests/test_runtime_full_closed_loop.py` | ✅ all exist on disk |
| `_bmad-output/implementation-artifacts/stories/story-index.md` | `1-5` row | `ready-for-dev` (line 41); summary counts `done=7`, `ready-for-dev=30` (lines 13-17) | ❌ snapshot lag — see P2-24 |

**Story Index consistency conclusion:** `story-index.md` is a generated index snapshot from 2026-07-02. It lags both the Story body (`review`) and `sprint-status.yaml` (`review`), and its summary counts predate `0-1`..`0-5` reaching `done`. Since the Story body and `sprint-status.yaml` are already consistent at `review`, this is purely a generated-index snapshot lag — it does **not** affect real execution gating (sprint-status is the authority for execution gating). Classified as `fix-during-status-registration` (P2-24); does not block `Done Eligibility: YES`.

---

## Ledger Issue Review

Source: `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`.

| Issue ID | 归属 Story | 触发时机 | Claimed by 1-5? | Evidence in 1-5? | Verdict | 建议台账更新 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 `done registration` | No — Dev Agent Record explicitly classifies it as `DEFERRED_NON_BLOCKING` ("done registration 阶段门禁，本 Story 目标是 review，不阻塞当前实现；本次未修改台账文件"). | This review report provides the evidence standard the gate requires (`Verdict=PASS`, `Done Eligibility=YES`, `Allowed Status Transition=review -> done`). Not yet consumed by done-registration. | Not triggered at `review` stage. Dev Agent's deferral is correct. **Does not block review → done eligibility.** | Keep `OPEN` as `PROCESS-GATE-ALL`. At `done registration`, the status agent must cite this review's `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` as the evidence standard (mirroring `1-1`..`1-4` done-registration reports). Update the Issue's `完成证据` column with the 1-5 done-registration report path once written. |
| `PHASE-ISSUE-002` | `1-2` | 1-2 stages | N/A (not 1-5) | N/A | `RESOLVED` (closed by 1-2). Not 1-5's responsibility. | No update. |
| `PHASE-ISSUE-005` | `1-4` | 1-4 stages | N/A | N/A | `CLOSED`. Relevant to 1-5 only as the commit pipeline 1-5 depends on; 1-5 uses the closed 1-4 interface correctly. | No update. |
| `PHASE-ISSUE-006` | `1-1` | 1-1 stages | N/A | N/A | `RESOLVED`. 1-5 consumes `StateGuard` correctly. | No update. |
| `PHASE-ISSUE-008` | `1-3` | 1-3 stages | N/A | N/A | `CLOSED`. 1-5 consumes `RuntimeValidationGate` correctly. | No update. |
| `PHASE-ISSUE-017` | `1-3` | 1-3 stages | N/A | N/A | `CLOSED`. 1-5's retry/blocking handling follows the documented soft-constraint (no new runtime validation), consistent with 1-3's decision. | No update. |
| `PHASE-ISSUE-003/004/007/009/010..016/018/019` | `5-1`/`2-1`/`7-1`/`4-1`/`6-3..6-9`/`3-5`/`7-1` | their own stages | N/A (not 1-5) | N/A | `OPEN`, owned by other stories. | No update. |

**Ledger conclusion:** No ledger issue is assigned to `1-5-runtime-full-closed-loop`. The only cross-cutting gate (`PHASE-ISSUE-001`) triggers at `done registration`, not at `review`; the Dev Agent correctly deferred it, and this review supplies the evidence standard the gate will consume. No false "resolved" claims without evidence. **台账建议：不更新台账文件**（本次为 review 阶段只读审计；`PHASE-ISSUE-001` 的 `完成证据` 列由后续 done-registration 报告引用本审计填充）。

---

## Required Fixes：给修复代理的最小修复清单

> 本审计为 `PASS` / `Done Eligibility: YES`，**无 P0/P1**，因此不阻塞 `review -> done`。以下为 P2 修复清单，按 disposition 分组，供后续修复代理在对应阶段处理。**本次审计不修改任何文件。**

### fix-before-integration（在 `7-2` / 真实 runtime / `3-5` / `5-1` / `2-1`-`2-2` 集成前修复）
1. **P2-02** `runtime.py:205,210,217` — 让 `task_id` / `event_id` 在同一 session 内对相同 intent 重复提交保持唯一（加入 `sequence` 或 session 计数器或 UUID），并与 `2-1` 的唯一性校验对齐。
2. **P2-01** `runtime.py:217`, `commit.py:138-139` — `sequence` 应从 commit 时刚读取的 `current_state` 派生（或在 `commit_domain_event` 内统一计算并校验 `sequence == current_state.last_sequence + 1`），消除 TOCTOU。
3. **P2-09** `runtime.py:135` — `review_draft` 应加载 review 契约 skill（如 `review_contract_v1`，按 `draft.output_type` 或 dedicated review skill id），而非 draft 的 generation `skill_id`。
4. **P2-05** `runtime.py:112,182,204,272` — 在 `handle_raw_command` 顶层捕获 `RuntimeConfigurationError` / `StateGuardConfigError` / `CommandRouterError`，返回 `Blocked` / 错误 `CliViewModel`，兑现 `-> CliViewModel` 契约（至少在接入真实 reviewer/CLI 前）。
5. **P2-06** `runtime.py:118-120` — 与 `5-1` 对齐 `MemoryReadAdapter.read_state` 对未知 `session_id` 的语义（返回初始态 or 显式异常），`create_session` / 只读命令不应在新建 session 时崩溃。
6. **P2-07** `runtime.py:138`, `commit.py:100-104` — 在 `validate_review_result`（1-3）或 runtime 内对 `accepted` review 强制 `review_id` 非空，消除"gate 放行 / commit 拒绝"的静默落差。
7. **P2-08** `validation_gate.py:94-95`, `runtime.py:214` — 对 `content` 增加按 `output_type` 的最小语义校验（或登记为 1-3/6-x 增强），拒绝 `content: {}`。
8. **P2-04** `commit.py:138-139` — `append_event` 成功后 `rebuild_state` 失败时的回滚/补偿（与 1-4 / 2-2 协调）。

### fix-before-wave-closeout
9. **P2-22** `superinterviewer/agents/` — 补 `__init__.py` 以与 `runtime/` 一致。

### fix-during-status-registration（状态登记阶段处理，不阻塞 done）
10. **P2-24** `story-index.md:41,13-17` — 同步 `1-5` 行为 `review`（及 done 后续登记为 `done`），刷新总览计数（`done`/`ready-for-dev`/`review`）。

### defer（记录为后续清洁度/已存在模式/fake 临时项，不阻塞）
- P2-03, P2-10, P2-11, P2-12, P2-13, P2-14, P2-15, P2-16, P2-17, P2-18, P2-19, P2-20, P2-21, P2-23 — 见 P2 Disposition 逐条理由。

---

## Status Registration Handoff：给状态登记代理的结论

- **Story Key：** `1-5-runtime-full-closed-loop`
- **Review Verdict：** PASS
- **Done Eligibility：** YES
- **P0 Count：** 0
- **P1 Count：** 0
- **P2 Count：** 24
- **P2 Disposition Summary：**
  - `fix-before-integration` (8): P2-01, P2-02, P2-04, P2-05, P2-06, P2-07, P2-08, P2-09
  - `fix-before-wave-closeout` (1): P2-22
  - `fix-during-status-registration` (1): P2-24
  - `defer` (14): P2-03, P2-10, P2-11, P2-12, P2-13, P2-14, P2-15, P2-16, P2-17, P2-18, P2-19, P2-20, P2-21, P2-23
  - `fix-before-next-story` (0)
  - Unclassified P2: 0
- **Blocking Codes：** 无
- **Allowed Status Transition：** review -> done

**状态登记代理执行清单：**
1. 本审计 `Verdict=PASS` 且 `Done Eligibility=YES` 且 `P0=0` 且 `P1=0`，允许 `review -> done`。
2. 登记 done 时必须按 `PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）写明证据标准：引用本审计报告路径 `_bmad-output/implementation-artifacts/audits/code-review/1-5-runtime-full-closed-loop-review-20260704-0132.md` 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，并在台账 `PHASE-ISSUE-001` 的 `完成证据` 列追加 1-5 done-registration 报告路径（与 `1-1`..`1-4` 一致）。
3. 同步 `story-index.md`（P2-24）：将 `1-5` 行更新为 `done`，刷新总览计数。
4. 不要要求修复 P2-01..P2-09、P2-22 才能登记 done —— 它们是 `fix-before-integration` / `fix-before-wave-closeout`，不影响当前 Story 的 done 资格；但必须在 `7-2`（及真实 runtime / `3-5` / `5-1` / `2-1`-`2-2`）集成前修复。建议在 `7-2` preflight 时复检 P2-01、P2-02（最关键的两条：sequence TOCTOU 与重复 event_id）。
5. 本次审计只读，未修改 Story 正文、`sprint-status.yaml`、台账、`story-index.md` 或任何代码/测试文件。
