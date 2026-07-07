# Phase 1 阶段验收审计：状态与事件骨架

> 审计范围：Phase 1「状态与事件骨架」功能实现审计 + Phase 0/Phase 1 Story 审计遗留问题二次审计。
> 审计模式：只读交叉核对。本次除本报告与 `phase-issue-ledger.md` 外未修改任何代码、Story、`sprint-status.yaml`、`story-index.md`、测试或其它文档。
> 审计日期：2026-07-04（Asia/Shanghai）。
> 基线：`phase1-audit.md`、`phase-issue-ledger.md`、`sprint-status.yaml`、`story-index.md`、各 Story 正文与 Dev Agent Record、各 preflight/code-review/re-review/fix/done-registration 报告、真实代码产物、真实 fixture/schema/test、本审计实跑测试输出。

---

## Verdict

**`CONDITIONAL_GO`**

一句话原因：Phase 1「状态与事件骨架」六个在审 Story（`1-1`/`1-2`/`1-3`/`1-4`/`2-1`/`2-2`）功能实现真实可用，控制边界（FA-INV-01~10）全部守住，本审计实跑 `python -B -m unittest discover -q` 得 `Ran 119 tests ... OK`；但 P2 二次审计发现一批 `fix-before-integration` / `fix-before-wave-closeout` 遗留 P2 此前未进入 `phase-issue-ledger.md`（本次已补录为 `PHASE-ISSUE-020`~`025`），且台账中 `PHASE-ISSUE-004/005/008/017` 使用了台账 §1 枚举之外的 `CLOSED` 状态（本次规范化为 `RESOLVED`）。这些遗留项均不阻塞 Phase 2 入口，但会在后续归属 Story / Wave 收尾 / 集成时触发，故为 `CONDITIONAL_GO` 而非 `GO`。

---

## Scope

### 审计范围一：Phase 1 功能实现审计

覆盖 Story（与用户指令一致，**不含 `1-5-runtime-full-closed-loop`**——`1-5` 是「完整闭环集成」而非「状态与事件骨架」，且本次验收触发条件为 `1-4=done` 与 `2-2=done`，`1-5` 不在骨架验收触发链上）：

- `1-1-state-guard`
- `1-2-command-router`
- `1-3-runtime-validation-gate`
- `1-4-commit-domain-event`
- `2-1-event-store-append`
- `2-2-event-store-replay-rebuild`

验收触发条件核对：

- `1-4-commit-domain-event` = `done`：`sprint-status.yaml:42`、`story-index.md:40`、Story 正文 `Status: done` 三处一致。✅
- `2-2-event-store-replay-rebuild` = `done`：`sprint-status.yaml:48`、`story-index.md:43`、Story 正文 `Status: done` 三处一致。✅

交叉核对来源：Story 正文、`story-index.md`、`sprint-status.yaml`、Dev Agent Record、File List、preflight 报告、code-review/re-review 报告、fix 报告、done-registration 报告、真实代码产物、真实 fixture/schema/test、本审计实跑测试输出（`Ran 119 tests ... OK`）。**未只看 `sprint-status.yaml`。**

### 审计范围二：Phase 0 与 Phase 1 Story 审计问题二次审计

- Phase 0：`0-1`~`0-8` 全部 8 个 Story。
- Phase 1：`1-1`/`1-2`/`1-3`/`1-4`/`2-1`/`2-2`（同上，不含 `1-5`）。

逐项检查内容：每个 Story 最近一次 code-review/re-review 的全部 P2、每个 fix 报告的 remaining/deferred/accepted、每个 done-registration 的 P2 disposition、`phase1-audit.md` 登记问题是否进入 ledger、ledger 中归属 Phase 0/1 Story 的问题是否有真实完成证据、是否存在错误关闭 / 错误实现 / 越权实现、是否存在未跟踪 P2。

---

## Evidence Summary

### 状态一致性（Story 正文 / sprint-status / story-index / Dev Agent Record / File List）

| Story | Story 正文 | sprint-status | story-index | Dev Agent Record | File List 实测 |
| --- | --- | --- | --- | --- | --- |
| `1-1` | done | done | done | 完整（1-1-state-guard.md:179-209） | 6 项全在 |
| `1-2` | done | done | done | 完整（1-2-command-router.md:129-177） | 在 |
| `1-3` | done | done | done | 完整（1-3-runtime-validation-gate.md:147-174） | 4 项全在 |
| `1-4` | done | done | done | 完整（1-4-commit-domain-event.md:152-194） | 4 项全在 |
| `2-1` | done | done | done | 完整（2-1-event-store-append.md:129-199） | 8 项全在 |
| `2-2` | done | done | done | 完整（2-2-event-store-replay-rebuild.md） | 4 项全在 |

`story-index.md` 此前存在的快照滞后（各 Story 标 `ready-for-dev`）已在各自 done-registration 阶段同步为 `done` 并刷新总览计数（`done=15`、`ready-for-dev=22`、`blocked=1`）。三处状态当前全部一致。

### 测试输出（本审计实跑，非引用）

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest discover -q` | `Ran 119 tests in 2.480s` `OK` |
| `python -B -m unittest tests.test_event_store_append tests.test_event_store_replay_rebuild -q` | 19 tests OK（2-1/2-2 聚焦） |
| Import 边界：`import superinterviewer.storage.workspace_store` 后 `sys.modules` 不含 `runtime.*` | 两行 `True`（与 2-1 re-review 一致） |
| `grep -rn "from superinterviewer.runtime" superinterviewer/storage` | 无命中（exit=1） |
| `grep -rn "append_event\|commit_domain_event\|DomainEvent" superinterviewer/agents` | 无命中（Agent 层不触碰事件提交） |

### Review / done-registration 证据链

六个 Story 的最终 review/re-review 结论均为 `Verdict=PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，P0=0、P1=0（`2-1` 原 P1-1「storage 传递加载 runtime」已真实修复并通过复审复跑）。done-registration 报告均为 `DONE_REGISTERED`，且每个均按 `PHASE-ISSUE-001`（PROCESS-GATE-ALL）声明了采用的复审证据标准。

---

## Phase 1 Functional Implementation Audit

### 1. 状态判断是否真实可用（StateGuard）

- **Allowed / Blocked / ReadOnly 三态判定**：`superinterviewer/runtime/state_guard.py:50-69`，`StateGuard.evaluate` 按 `command_role` + `lifecycle_state` + `blocking_issue` 三输入穷尽 `match`，未覆盖分支用 `assert_never`。✅
- **fact_conflict 阻塞继续模拟与报告生成**：`state_guard.py:62-69`，`submit_answer_candidate`/`finish_intent`/`report_request_candidate` 在 `_has_fact_conflict` 时返回 `BLOCKED`；`conflict_resolution_candidate` 放行。✅
- **/menu、/exit 只读**：`state_guard.py:56-57`，`read_only_menu`/`exit_or_resume_display` 直接返回 `READ_ONLY`。✅
- **/done 只是结束意图，不由 CLI/事件层决定流程**：`/done` → `finish_intent`（`command.schema.json` x-raw-intent-to-command-role 映射），StateGuard 对其在无冲突时返回 `ALLOWED`、有冲突时 `BLOCKED`；StateGuard 只产出三态决策，不产生 `next_state`/`transition`/`state_change`，流程编排权在 Runtime（`runtime.py`）。✅
- **报告请求单次语义**：`state_guard.py:116-121`，`report_request_candidate` 仅在 `pending_report` 时 `ALLOWED`，`in_progress`/`completed` 时 `BLOCKED`。✅
- 清洁度缺口（不阻塞）：`create_session_candidate + fact_conflict` 组合未显式测试（1-1 re-review P2-5，已补录为 `PHASE-ISSUE-021` 范围外，见 P2 Residue Sweep）。

### 2. 命令标准化是否真实可用（CommandRouter）

- **RawCommand → SessionCommand**：`superinterviewer/runtime/command_router.py:47-58`，`route_command` 产出 `SessionCommand` TypedDict（`raw_text`/`raw_intent`/`command_role`/`normalized_payload`）。✅
- **未知 intent 拒绝**：`command_router.py:85-88`，不在 `COMMAND_ROLE_BY_INTENT` 即抛 `CommandRouterError`。✅
- **禁止状态写入字段拒绝**：`command_router.py:44,99-102`，`FORBIDDEN_STATE_FIELDS={event_type,state_change}` 命中即拒。✅
- **CommandRouter 不引入流程决策权**：`SessionCommand` TypedDict 仅 4 字段，无 `state_decision`/`allowed`/`next_state`/`transition`（`command_router.py:17-21`；测试 `tests/test_command_router.py:19,102-103` 断言 `FLOW_DECISION_FIELDS.isdisjoint`）。✅
- **命名沿用 0-1**：`command_router.py:123-143` 从 `command.schema.json` 的 `x-raw-intent-to-command-role` 读取 7 类映射，未在运行时重定义 token，与 `state_guard.py:8-16` 消费端一致（`PHASE-ISSUE-002` 已 RESOLVED）。✅

### 3. RuntimeValidationGate 是否守住边界

- **AgentDraft / ToolResult / ReviewResult 不能携带越权字段**：AgentDraft 走 `agent_draft.schema.json` 的 `x-forbidden-fields`（`validation_gate.py:69-71,224-242` 递归扫描 `next_state/state_change/transition/commit_intent/event_type`）；ToolResult 委托 `tool_validate`（`TOOL_RESULT_FORBIDDEN_FIELDS`，`validation_gate.py:126-128`）；ReviewResult 委托 `review_result_validate`。✅
- **隐藏思维链策略有可执行检查**：`validation_gate.py:25-41,73-75,245-269`，策略=结构化键名（8 键）+ 显式标签前缀（5 标签）精确/ASCII 冒号前缀匹配，不做 NLP；符合 AC4 最小实现。✅（鲁棒性增量：全角冒号/子串未覆盖，见 `PHASE-ISSUE-021`。）
- **校验失败阻止进入提交路径**：`runtime.py:162-168`，`validate_agent_draft`/`validate_review_result` 任一 `valid=False` 即 `_blocked` 返回，不进入 `commit_domain_event`。✅
- 测试证据缺口（不阻塞）：AC1 禁止字段仅测 2/5、AC2/AC7 必需字段缺失非穷尽（1-3 review P2-1/P2-2，已补录 `PHASE-ISSUE-021`）；`source_refs_required` 例外读取 ToolResult 不拥有字段为死路径（1-3 review P2-3，已补录 `PHASE-ISSUE-022`）；每次调用读 schema 文件（1-3 review P2-7，已补录 `PHASE-ISSUE-022`）。

### 4. commit_domain_event 是否是唯一提交入口

- **accepted ReviewResult 后仍执行二次 StateGuard**：`superinterviewer/runtime/commit.py:113-129`，`commit_domain_event` 在 `_StateCommitAdapter.to_domain_event` 之后、`append_event` 之前再次调用 `StateGuard.evaluate`，`BLOCKED|READ_ONLY` 抛 `CommitRejectedError`。✅
- **不得绕过 Runtime 直接调用底层 append**：`commit.py:1-5` docstring 声明 + `tests/test_commit_domain_event.py:200-217` 静态扫描 `agents/tools/cli/context` 无 `append_event(` 调用。本审计 `grep` 确认 `superinterviewer/agents/`、`superinterviewer/storage/`（除 storage 内部 `WorkspaceStore→SessionStore` 委托外）无对 `commit_domain_event`/`DomainEvent` 的越层调用；Runtime 侧 `runtime.py:141-151` 通过 `commit_domain_event` 提交。✅
  - **强制力缺口（不阻塞）**：静态扫描目录仅 `agents/tools/cli/context`，未覆盖 `storage/` 与未来其它 `runtime/` 模块；`append_event` 是 `WorkspaceStore` Protocol 方法，结构上任何持有 store 的调用方均可触达。Story 1-4 AC1/Task 3 接受「docstring + 静态扫描」为最小证据（1-4 review P2-6，已补录 `PHASE-ISSUE-024`）；2-1 落地真实 store 后未扩展扫描范围（未关闭）。
- **只提交合法 DomainEvent**：`commit.py:19-25,131-160` 递归扫描 `_FORBIDDEN_PAYLOAD_FIELDS`；`commit.py:99-105` 校验 `accepted_review_id` 非空；`commit.py:138-139` 先 `append_event` 后 `rebuild_state`。✅
- **Runtime 仍是唯一 STATE OWNER / FLOW OWNER**：`runtime.py` 集中编排 route→evaluate→context→agent→review→commit→rebuild→view，Agent/Tool/Memory 均为 Protocol 注入，不自行控流。✅
- 适配器透传（不阻塞）：`_StateCommitAdapter.to_domain_event` 当前仅校验 `accepted_review_id` 后原样返回事件，未做 (draft, review)→DomainEvent 字段映射（1-4 review P2-2，Story Task 1.1 明确允许延后至 EPIC 3，已补录 `PHASE-ISSUE-024`）。

### 5. EventStore 是否可信

- **events.jsonl append-only**：`superinterviewer/storage/session_store.py:39` `path.open("a", ...)`；读用 `open("r")`（`session_store.py:67`）。✅
- **不得覆盖/重排已有事件**：追加模式 + `validate_event_stream_rules` 校验 sequence 严格递增（`event_validation.py:142-144`）、`report_generated` 幂等（`event_validation.py:146-153`）。✅
- **非法 sequence / event_type / payload 拒绝**：`event_validation.py:107-133`（shape）、`:136-153`（stream rules）；`PAYLOAD_REQUIRED_FIELDS` 覆盖全部 16 种 `event_type`（`event_validation.py:195-198,303`）。✅
- **重复 event_id 或空 event_id 拒绝**：重复 → `DUPLICATE_EVENT_ID`（`event_validation.py:138-140`）；空 → `required field is missing` / `must be a non-empty string`（`event_validation.py:108-110,264-267`）。✅（`PHASE-ISSUE-004` 已 RESOLVED，证据充分。）
- **state.json 只是 replay/rebuild 快照**：`workspace_store.py:38-45` `rebuild_state` 从 `read_events_for_session` 重放后覆盖写 `state.json`；`state_rebuilder.py:49-66` 纯派生，无第二事实源。✅
- **replay 多次确定性**：`state_rebuilder.py:54` 按 `sequence` 排序折叠，`:65` `updated_at` 取末条 `occurred_at`，无 `datetime.now`/随机/IO；2-2 AC1 测试 `tests/test_event_store_replay_rebuild.py:170-201` 三次重建 `assertEqual`。✅
- 设计气味（不阻塞）：`workspace_store.py:48-65` `_runtime_event_record` 在 storage 层富化 `occurred_at`/`actor`/`audit_summary` 等领域字段（2-1 review P2-3，已补录 `PHASE-ISSUE-025`）；`additionalProperties:false` 与 `x-source-refs-policy` 非空策略未执行（2-1 review P2-1/P2-2，已补录 `PHASE-ISSUE-025`）。

### 6. 控制边界是否守住

| 不变量 | 核对 | 证据 | 结论 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | Runtime 编排全链路；storage/agent 不决策 | `runtime.py:103-183`；`session_store.py:31` 返回 None | ✅ |
| FA-INV-02 Runtime 唯一 STATE OWNER | `state.json` 派生自 `events.jsonl`；commit 唯一写事件入口 | `commit.py:1-5,138`；`state_rebuilder.py:49-66` | ✅ |
| FA-INV-03 Runtime 唯一 FLOW OWNER | StateGuard/validation_gate/storage 均不产出 `next_action`/`transition`/`state_change` | `state_guard.py`；`validation_gate.py:44-48`；`state_rebuilder.py:94-113,148-149` | ✅ |
| FA-INV-04 Agent 只拥有 EXECUTION | `agents/fake_harness.py` 仅返回 AgentDraft/ReviewResult JSON，不 import `commit`/`DomainEvent`/`append_event` | `fake_harness.py` 全文；`grep` 无命中 | ✅ |
| FA-INV-05 Tool 只拥有 TOOL ACCESS | 本阶段无 Tool 实现；`tools/` 目录不存在 | — | ✅（N/A） |
| FA-INV-06 Memory 只拥有 MEMORY | `storage/` 不 import `runtime.*`（2-1 P1-1 已修复）；不做流程决策 | `grep` 无命中；import 边界测试 | ✅ |
| FA-INV-07 Policy 由 Runtime 强制 | 二次 StateGuard + 禁止字段防线在提交前由 Runtime 强制 | `commit.py:113-136`；`validation_gate.py` | ✅ |
| FA-INV-08 框架输出降级为 Draft/Result | RuntimeValidationGate 是第一道机器闸门 | `validation_gate.py:62-149` | ✅ |
| FA-INV-09 events.jsonl 事实源、state.json 快照 | append-only + replay 只读 + state 派生 | `session_store.py:39,67`；`workspace_store.py:38-45` | ✅ |
| FA-INV-10 fact_conflict 正交阻塞标记 | `blocking_issue` 独立于 `lifecycle_state` 三态 | `state_guard.py:18,62-69`；`state_rebuilder.py:99,144-147` | ✅ |

控制边界结论：无越界。Agent 不生成/提交 DomainEvent；CLI 不直接写事件（CLI 层未建）；Memory/EventStore 不控流；Runtime 是唯一状态与流程控制点。

---

## Product Semantics Check

- **三态生命周期 + fact_conflict 正交**：`state.schema.json` 三态 + `blocking_issue` 独立字段；`session_state_valid.json` 含 `session_20260703_fact_conflict` 正向 fixture（`PHASE-ISSUE-006` 已 RESOLVED）；StateGuard 与 state_rebuilder 一致地把 `fact_conflict` 当正交阻塞标记而非第四态。✅
- **/done 语义**：`/done`→`finish_intent`，是结束意图，不是流程决策；Runtime 在 accepted review 后才提交 `session_ended`/`report_generated` 等事件。✅
- **命令命名**：7 类 `command_role` token 由 0-1 契约落地、1-1 消费、1-2 沿用，无第三份命名源（`PHASE-ISSUE-002` RESOLVED）。产品直觉判断空间已收窄至 0-1，不回溯阻断。✅
- **retry/blocking 语义**：0-7 schema 无 `retry_count`/`blocking_reason` 字段，1-3 沿用文档软约束（`PHASE-ISSUE-017` RESOLVED）；Runtime `_handle_allowed` 用 `range(2)` 实现一次重试上限（`runtime.py:159`），与「retryable 限一次重试」一致。✅
- **隐藏思维链**：结构化键名 + 显式标签前缀检测，不做 NLP（`PHASE-ISSUE-008` RESOLVED）。✅
- 产品待确认项（不阻塞 Phase 2，归属后续 Story）：`fact_conflict` CLI 文案（`PHASE-ISSUE-007`，7-1）、CliViewModel 措辞粒度（`PHASE-ISSUE-019`，7-1）、SourceRef 六字段长期够用性（`PHASE-ISSUE-003`，5-1）、敏感工具白名单（`PHASE-ISSUE-009`，4-1）、Reviewer 阻塞原因呈现（`PHASE-ISSUE-018`，3-5）、7 个 Skill 内容质量（`PHASE-ISSUE-010`~`016`，6-3~6-9）。均已在 ledger 跟踪且触发时机未到。

---

## Event Source Check

- **事实源**：`events.jsonl` 是唯一事实源；append-only、不可覆盖/重排；非法 sequence/event_type/payload/重复 event_id/空 event_id 全部拒绝。✅
- **快照**：`state.json` 由 `rebuild_state` 从事件流重放得出，覆盖写、不回写 `events.jsonl`；多次 replay 确定性。✅
- **事件内容生成权**：DomainEvent 的 `payload`/`source_refs` 由上游（Runtime `_event`）准备，`commit_domain_event` 不构造内容（`commit.py:108-139`）；storage 层 `_runtime_event_record` 仅富化审计字段（`occurred_at`/`actor`/`audit_summary`），不生成业务 payload。✅（富化位置是设计气味，见 `PHASE-ISSUE-025`。）
- **重建一致性**：`rebuild_session_state` 折叠 16 种事件类型，`last_event_id`/`last_sequence` 取末条，`updated_at` 取末条 `occurred_at`；2-2 AC1-AC5b 全部有正向测试。✅
- 集成测试缺口（不阻塞）：`commit_domain_event` 返回的 `SessionState.last_event_id`/`last_sequence` 与刚提交事件的一致性，目前仅在 fake store 下人为配置验证，未在真实 `WorkspaceStore` 上做集成测试（1-4 review P2-4，已补录 `PHASE-ISSUE-024`）。

---

## Boundary Check

见上文「Phase 1 Functional Implementation Audit §6」与 FA-INV-01~10 表。补充 import 边界与写权限：

- **Import 边界**：`import superinterviewer.storage.workspace_store` 后 `sys.modules` 不含 `runtime`/`agents`/`cli`；`storage/` 仅依赖 `storage/` 内部与 `contracts/`（`event_validation.py`）。与 2-1 P1-1 修复一致。✅
- **写权限**：`rebuild_state` 仅覆盖写 `state.json`（允许，因 `state.json` 定义即「可重建快照」）；`events.jsonl` 仅 `append`，绝不覆盖/重排。✅
- **Agent/Tool 边界**：`agents/fake_harness.py` 不 import `commit`/`DomainEvent`，不调用 `append_event`；`tools/` 不存在。✅
- **CLI 边界**：`cli/` 不存在，CLI 层未建；无直接写事件路径。✅（N/A）

---

## Phase 0 and Phase 1 Story Audit Issue Re-Audit

### phase1-audit.md 登记 → ledger 核对

`phase1-audit.md` §4/§6 登记 P2 #1~#7 + 产品判断项，已全部进入 `phase-issue-ledger.md`：

| phase1-audit 项 | ledger Issue | 状态 |
| --- | --- | --- |
| 0-1 done-registration 漂移 / 证据标准 | `PHASE-ISSUE-001` | OPEN（PROCESS-GATE-ALL，Phase 1 各 Story 证据标准均已登记） |
| 0-2 event_id 空 fixture | `PHASE-ISSUE-004` | CLOSED→本次规范化 RESOLVED |
| 0-3 in_progress+fact_conflict 正向 fixture | `PHASE-ISSUE-006` | RESOLVED |
| 0-4 隐藏思维链缺失败 fixture | `PHASE-ISSUE-008` | CLOSED→本次规范化 RESOLVED |
| 0-6 Skill 内容空白占位 | `PHASE-ISSUE-010`~`016` | OPEN（6-3~6-9 触发时机未到） |
| 0-7 retry/blocking 软约束 | `PHASE-ISSUE-017` | CLOSED→本次规范化 RESOLVED |
| 0-8 CliViewModel 措辞 | `PHASE-ISSUE-019` | OPEN（7-1 触发时机未到） |
| 0-1 SourceRef 六字段 | `PHASE-ISSUE-003` | OPEN（5-1 触发时机未到） |
| 0-3 fact_conflict CLI 文案 | `PHASE-ISSUE-007` | OPEN（7-1 触发时机未到） |
| 0-1 command_role 命名 | `PHASE-ISSUE-002` | RESOLVED |

无遗漏。✅

### ledger 归属 Phase 0/1 问题完成证据二次核对

| Issue | 归属 | 台账原状态 | 完成证据实测核对 | 本次动作 |
| --- | --- | --- | --- | --- |
| 001 | PROCESS-GATE-ALL | OPEN | 六个 Story done-registration 均声明复审证据标准；2-2 记录已于 13:37 追加 | 保持 OPEN；追加 phase audit 记录 |
| 002 | 1-2 | RESOLVED | `command_router.py:123-143` 从 schema 读取映射；测试 7 类映射+未知拒绝+禁字段拒绝 | 保持 RESOLVED |
| 003 | 5-1 | OPEN | 5-1 未启动，触发时机未到 | 保持 OPEN |
| 004 | 2-1 | CLOSED | `event_validation.py` 空/重复 event_id 拒绝；测试 145-157,225-241 | 规范化 → RESOLVED |
| 005 | 1-4 | CLOSED | preflight 矩阵 + `commit.py:19-25,131-160` + 测试 155-198 | 规范化 → RESOLVED |
| 006 | 1-1 | RESOLVED | `session_state_valid.json` 含 fact_conflict 正向 fixture；测试 126-142 | 保持 RESOLVED |
| 007 | 7-1 | OPEN | 7-1 未启动 | 保持 OPEN |
| 008 | 1-3 | CLOSED | `validation_gate.py:25-41,245-269`；测试 141-156 | 规范化 → RESOLVED |
| 009 | 4-1 | OPEN | 4-1 未启动 | 保持 OPEN |
| 010~016 | 6-3~6-9 | OPEN | 6-3~6-9 未启动 | 保持 OPEN |
| 017 | 1-3 | CLOSED | Story 沿用 0-7 文档软约束；0-7 schema 无对应字段 | 规范化 → RESOLVED |
| 018 | 3-5 | OPEN | 3-5 未启动 | 保持 OPEN |
| 019 | 7-1 | OPEN | 7-1 未启动 | 保持 OPEN |

**未发现错误关闭**：004/005/006/008/017 的完成证据经实测均真实存在（代码 + 测试 + 报告路径齐备），仅状态值 `CLOSED` 不在台账 §1 枚举内，本次规范化为 `RESOLVED` 并在 §4 记录。**未发现错误实现 / 越权实现 / 修错 Story**：各 Story 代码均落在其 File List 内，2-1 的 P1 越界依赖已真实修复。

### 未跟踪 P2 遗留项发现（本次新增录入）

二次审计发现以下 P2 此前仅在其 Story 的 done-registration「Remaining P2」中记录，未进入 `phase-issue-ledger.md`。按本次规则补录（均不阻塞 Phase 2 入口）：

- `PHASE-ISSUE-020`：0-1 fixture `persona` vs `persona_id` 不一致（1-2 P2-5）。实测 `raw_command_valid.json:9`、`session_command_valid.json:10` 仍为 `persona`，与 `events.schema.json`/`state.schema.json`/`state_rebuilder.py:128` 要求的 `persona_id` 不一致。1-4/1-5 已 done 未修复。归属 `0-1`，OPEN。
- `PHASE-ISSUE-021`：1-3 Wave 收尾测试证据（1-3 P2-1/P2-2/P2-6）：AC1 禁止字段仅测 2/5、AC2/AC7 必需字段缺失非穷尽、AC4 隐藏思维链文本检测窄于「包含」（全角冒号/子串）。归属 `1-3`，OPEN。
- `PHASE-ISSUE-022`：1-3 集成前修复（1-3 P2-3/P2-7）：`source_refs_required` 例外读取 ToolResult 不拥有字段（死路径）、`validate_agent_draft` 每次调用读 schema 文件（瓶颈节点）。TRANSFERRED 至 `1-5`/`4-1`。
- `PHASE-ISSUE-023`：1-4 Wave 收尾测试证据（1-4 P2-1）：`commit_domain_event` 的 READ_ONLY 拒绝路径未测。归属 `1-4`，OPEN。
- `PHASE-ISSUE-024`：1-4 集成前修复（1-4 P2-2/P2-3/P2-4/P2-5/P2-6）：`_StateCommitAdapter` 真实映射、`accepted_review_id` 与真实 ReviewResult 交叉验证、commit+rebuild 真实重建一致性集成测试、本地类型定义统一、AC1 唯一入口静态扫描范围扩展。TRANSFERRED 至 EPIC 3 / `1-5` / `2-1` / `2-2`（其中 2-1/2-2 已 done 但相关子项未关闭，见 §Required Fixes）。
- `PHASE-ISSUE-025`：2-1 集成前修复（2-1 P2-1/P2-2/P2-3）：`additionalProperties:false`、`x-source-refs-policy` 非空策略、`_runtime_event_record` 领域字段富化上移。TRANSFERRED 至 `5-1`/EPIC 3。

`defer` 类 P2（2-1 P2-4~P2-8、2-2 P2-2~P2-4、1-1 P2-5）为 MVP 接受的清洁度/性能/鲁棒性增量，已在各自 done-registration「Remaining P2」登记并分类，不阻塞任何后续 Story 入口，**不录入 ledger**（避免把非绑定后续 Stage 的问题塞进台账）。理由：ledger §1 定位为「跨 Story 门禁与跟踪」，`defer` 项无跨 Story 触发点。

---

## P2 Residue Sweep

### 汇总指标

| 指标 | 值 |
| --- | --- |
| P2 总数（Phase 1 六 Story + 1-1 re-review） | 39 |
| 已正确关闭数量（fixed-during-reg + RESOLVED ledger issue） | 15 |
| 已录入 ledger 数量（本次审计前，P2→既有 Issue 映射） | 8 |
| 新增 ledger issue 数量 | 6（`PHASE-ISSUE-020`~`025`） |
| 错误关闭 / 错误实现数量 | 0 |
| 对 Phase 2 入口是否构成阻塞 | **否** |

### 逐项 P2 处置表

| Story | Source Report | Original P2 | Current Disposition | Evidence | Ledger Action | Blocks Phase 2 |
| --- | --- | --- | --- | --- | --- | --- |
| 1-1 | re-review-2013 | P2-1 story-index 滞后 | fixed during reg | done-reg-2020 已同步 story-index | 已关闭（既有 001 流程） | NO |
| 1-1 | re-review-2013 | P2-2 PHASE-ISSUE-006 台账 | RESOLVED | fixture+test 126-142 | 006 RESOLVED | NO |
| 1-1 | re-review-2013 | P2-3 PHASE-ISSUE-001 证据标准 | OPEN（process gate） | 六 Story done-reg 均声明 | 001 保持 OPEN | NO |
| 1-1 | re-review-2013 | P2-4 command_role 命名属 1-2 | RESOLVED | 1-2 review 确认沿用 0-1 | 002 RESOLVED | NO |
| 1-1 | re-review-2013 | P2-5 create_session+fact_conflict 未测 | defer | 代码行为正确，非阻塞 | 不录入（defer） | NO |
| 1-2 | review-2114 | P2-1 story-index 滞后 | fixed during reg | done-reg-2209 已同步 | 已关闭 | NO |
| 1-2 | review-2114 | P2-2 PHASE-ISSUE-001 | OPEN（process gate） | done-reg 声明 | 001 保持 OPEN | NO |
| 1-2 | review-2114 | P2-3 PHASE-ISSUE-002 | RESOLVED | command_router.py:123-143 | 002 RESOLVED | NO |
| 1-2 | review-2114 | P2-4 Change Log 缺失 | fixed during reg | Story 已补 ## Change Log | 已关闭 | NO |
| 1-2 | review-2114 | P2-5 persona vs persona_id | fix-before-integration | 实测 fixture 仍为 `persona` | **新增 020** | NO |
| 1-3 | review-0003 | P2-1 禁止字段 2/5 | fix-before-wave-closeout | validation_gate.py:224-242 逻辑统一 | **新增 021** | NO |
| 1-3 | review-0003 | P2-2 必需字段缺失非穷尽 | fix-before-wave-closeout | validation_gate.py:217-221 | **新增 021** | NO |
| 1-3 | review-0003 | P2-3 source_refs_required 死路径 | fix-before-integration | validation_gate.py:130-133 | **新增 022** | NO |
| 1-3 | review-0003 | P2-4 台账 008/017 回写 | RESOLVED | review+code+test | 008/017 规范化 RESOLVED | NO |
| 1-3 | review-0003 | P2-5 story-index 滞后 | fixed during reg | done-reg-0011 已同步 | 已关闭 | NO |
| 1-3 | review-0003 | P2-6 隐藏思维链文本检测窄 | fix-before-wave-closeout | validation_gate.py:262-267 | **新增 021** | NO |
| 1-3 | review-0003 | P2-7 schema 每次读盘 | fix-before-integration | validation_gate.py:67-68,152-158 | **新增 022** | NO |
| 1-4 | review-0046 | P2-1 READ_ONLY 拒绝路径未测 | fix-before-wave-closeout | commit.py:120-129 逻辑统一 | **新增 023** | NO |
| 1-4 | review-0046 | P2-2 适配器透传未映射 | fix-before-integration | commit.py:97-105；Task 1.1 允许延后 | **新增 024** | NO |
| 1-4 | review-0046 | P2-3 accepted_review_id 仅非空 | fix-before-integration | commit.py:99-105 | **新增 024** | NO |
| 1-4 | review-0046 | P2-4 重建一致性集成测试 | fix-before-integration | 2-2 测 rebuild 直接，未测 commit+rebuild | **新增 024** | NO |
| 1-4 | review-0046 | P2-5 本地类型定义待统一 | fix-before-integration | commit.py:28-50 与 state_guard.py:23-29 两套 Protocol | **新增 024** | NO |
| 1-4 | review-0046 | P2-6 AC1 静态扫描范围 | fix-before-integration | 2-1 done 未扩展扫描至 storage/ | **新增 024** | NO |
| 1-4 | review-0046 | P2-7 story-index 滞后 | fixed during reg | done-reg-0052 已同步 | 已关闭 | NO |
| 1-4 | review-0046 | P2-8 PHASE-ISSUE-005 台账 | RESOLVED | preflight+commit.py:19-25,131-160+test 155-198 | 005 规范化 RESOLVED | NO |
| 2-1 | re-review-0234 | P2-1 additionalProperties:false | fix-before-integration | event_validation 未执行顶层额外字段拒绝 | **新增 025** | NO |
| 2-1 | re-review-0234 | P2-2 x-source-refs-policy 非空 | fix-before-integration | 5-1 落地前补 | **新增 025** | NO |
| 2-1 | re-review-0234 | P2-3 _runtime_event_record 富化上移 | fix-before-integration | workspace_store.py:48-65 | **新增 025** | NO |
| 2-1 | re-review-0234 | P2-4 AC7 必需字段测试非穷尽 | defer | 逻辑统一 | 不录入（defer） | NO |
| 2-1 | re-review-0234 | P2-5 event_validation 245 LOC 警戒 | defer | 可读可维护 | 不录入（defer） | NO |
| 2-1 | re-review-0234 | P2-6 每次 append 全量读 | defer | MVP 接受 | 不录入（defer） | NO |
| 2-1 | re-review-0234 | P2-7 payload 类型检查 4/16 | defer | required 字段已全 16 覆盖，类型检查 4/16 | 不录入（defer） | NO |
| 2-1 | re-review-0234 | P2-8 非事务写入 | defer | MVP 接受 | 不录入（defer） | NO |
| 2-1 | re-review-0234 | P2-9 story-index 滞后 | fixed during reg | done-reg-0241 已同步 | 已关闭 | NO |
| 2-1 | re-review-0234 | P2-10 PHASE-ISSUE-004 台账 | RESOLVED | event_validation 空/重复 event_id 拒绝+test 145-157,225-241 | 004 规范化 RESOLVED | NO |
| 2-2 | review-1333 | P2-1 story-index 滞后 | fixed during reg | done-reg-1337 已同步 | 已关闭 | NO |
| 2-2 | review-1333 | P2-2 AC5 假设未注释 | defer | 行为正确 | 不录入（defer） | NO |
| 2-2 | review-1333 | P2-3 空 events.jsonl 边界 | defer | 行为合理（抛 StateReplayError） | 不录入（defer） | NO |
| 2-2 | review-1333 | P2-4 state_rebuilder 246 LOC | defer | 可读可维护 | 不录入（defer） | NO |

---

## Human Acceptance Checklist

产品负责人需确认以下「测试通过不能代表产品验收通过」的项（均不阻塞 Phase 2 入口，但需在对应后续 Story review 前签字）：

- [ ] `fact_conflict` 在 CLI 一屏的文案与动作收窄（`PHASE-ISSUE-007`，7-1 review 前）
- [ ] CliViewModel `success_full.json` 措辞粒度（`reason` null、`source_refs.summary` 粒度、`card_paths` 隐私可接受性、`message` 语气）（`PHASE-ISSUE-019`，7-1 review 前）
- [ ] SourceRef 六字段长期是否够用（`PHASE-ISSUE-003`，5-1 preflight 前）
- [ ] 敏感工具白名单归类与 `allowed_callers` 边界（`PHASE-ISSUE-009`，4-1 preflight 前）
- [ ] ReviewerAgent 阻塞原因呈现方式（`PHASE-ISSUE-018`，3-5 review 前）
- [ ] 7 个 Skill 内容是否覆盖第一版训练闭环（`PHASE-ISSUE-010`~`016`，6-3~6-9）
- [ ] 0-1 fixture `persona`→`persona_id` 是否回写（`PHASE-ISSUE-020`，下次触碰 session_created persona 字段时）

技术验收（已由本审计实跑确认）：

- [x] `python -B -m unittest discover -q` → 119 tests OK
- [x] storage 不传递加载 runtime（import 边界两行 True）
- [x] agents 不 import commit/DomainEvent/append_event
- [x] events.jsonl append-only、state.json 派生快照、replay 确定性
- [x] FA-INV-01~10 控制边界全部守住

---

## Phase 2 Entry Decision

**允许进入 Phase 2。**

理由：

1. Phase 1「状态与事件骨架」六个在审 Story 全部 `done`，三处状态一致，review/re-review 全 PASS，P0/P1=0（2-1 P1-1 已真实修复）。
2. 功能实现真实可用：StateGuard 三态判定、CommandRouter 标准化、RuntimeValidationGate 边界守卫、commit_domain_event 唯一提交入口（含二次 StateGuard）、EventStore append-only + 确定性 replay 全部经代码 + 测试 + 本审计实跑验证（119 tests OK）。
3. 控制边界 FA-INV-01~10 全部守住：Runtime 是唯一 STATE OWNER / FLOW OWNER / CONTROL_PLANE；Agent/Tool/CLI/Memory/EventStore 均不控流、不越层提交。
4. ledger 中无阻塞 Phase 2 入口的 OPEN / IN_PROGRESS issue：新增 `PHASE-ISSUE-020`~`025` 均为非阻塞（Wave 收尾测试证据 / 集成前修复 / TRANSFERRED 至后续 Story），且 Phase 2 各 Story（`3-1`~`3-7`、`4-1`、`5-1`、`6-1`、`7-1`）的入口均不依赖这些 issue 的关闭。
5. 故为 `CONDITIONAL_GO`：可进入 Phase 2，但 ledger 中仍有不阻塞 Phase 2、会在后续归属 Story / Wave 收尾 / 集成时触发的问题。

---

## Required Fixes

> 以下均为非阻塞项，按触发时机处理；本次审计不修改代码/测试/Story，仅登记到 ledger。

### 进入 Phase 2 前必须处理（阻塞 Phase 2 入口的项）

无。Phase 2 入口无阻塞项。

### Phase 2 Wave 收尾前处理（`fix-before-wave-closeout`，不阻塞各 Story 开工）

- `PHASE-ISSUE-021`（1-3）：补 AC1 禁止字段 3/5（`state_change`/`transition`/`commit_intent`）fixture+单测；补 AC2/AC7 必需字段缺失穷尽测试；`_find_hidden_chain_marker` 增强全角冒号/子串匹配。
- `PHASE-ISSUE-023`（1-4）：补 `commit_domain_event` READ_ONLY 拒绝路径 fixture+单测（`read_only_menu`/`exit_or_resume_display`）。

### 集成前处理（`fix-before-integration`，TRANSFERRED）

- `PHASE-ISSUE-020`（0-1）：将 `raw_command_valid.json`/`session_command_valid.json` 的 `persona` 回写为 `persona_id`。下次任何 Story 触碰 session_created persona 字段或做 session_created 集成验证时处理。
- `PHASE-ISSUE-022`（1-3 → 1-5/4-1）：明确 `source_refs_required` 来源（调用方参数或 ToolSpec 传播）；`_load_schema` 改模块级缓存。
- `PHASE-ISSUE-024`（1-4 → EPIC 3/1-5/2-1/2-2）：`_StateCommitAdapter` 真实映射；`accepted_review_id` 与真实 ReviewResult 交叉验证；commit+rebuild 真实重建一致性集成测试；`DomainEvent`/`SessionState`/`SessionCommand`/`WorkspaceStore` 单一权威类型源；AC1 静态扫描扩展至 `storage/` 与其它 `runtime/` 模块。注：2-1/2-2 已 done，但 P2-4（commit+rebuild 集成测试）与 P2-6（AC1 扫描扩展）的子项尚未关闭，需在 1-5/EPIC 3 集成时序中补齐。
- `PHASE-ISSUE-025`（2-1 → 5-1/EPIC 3）：`additionalProperties:false`；`x-source-refs-policy` 非空策略；`_runtime_event_record` 领域字段富化上移至 runtime/commit。

### 台账规范化（本次已执行）

- 将 `PHASE-ISSUE-004/005/008/017` 的状态由 `CLOSED`（不在台账 §1 枚举内）规范化为 `RESOLVED`，完成证据保持不变，§4 追加处理记录。

---

## Issue Ledger Updates

本次 `phase-issue-ledger.md` 改动涉及的 Issue ID：

| Issue ID | 改动类型 | 改动说明 |
| --- | --- | --- |
| `PHASE-ISSUE-001` | 证据追加 | 保持 OPEN（PROCESS-GATE-ALL）；追加 phase audit 记录，确认 Phase 1 六 Story 证据标准均已登记，继续约束 Phase 2 done registration |
| `PHASE-ISSUE-004` | 状态规范化 | CLOSED → RESOLVED（证据不变） |
| `PHASE-ISSUE-005` | 状态规范化 | CLOSED → RESOLVED（证据不变） |
| `PHASE-ISSUE-008` | 状态规范化 | CLOSED → RESOLVED（证据不变） |
| `PHASE-ISSUE-017` | 状态规范化 | CLOSED → RESOLVED（证据不变） |
| `PHASE-ISSUE-020` | 新增 | 0-1 fixture `persona` vs `persona_id` 不一致，OPEN，不阻塞 Phase 2 |
| `PHASE-ISSUE-021` | 新增 | 1-3 Wave 收尾测试证据（禁止字段/必需字段/隐藏思维链文本），OPEN，不阻塞 Phase 2 |
| `PHASE-ISSUE-022` | 新增 | 1-3 集成前修复（source_refs_required 死路径/schema 缓存），TRANSFERRED 至 1-5/4-1 |
| `PHASE-ISSUE-023` | 新增 | 1-4 Wave 收尾测试证据（READ_ONLY 拒绝路径），OPEN，不阻塞 Phase 2 |
| `PHASE-ISSUE-024` | 新增 | 1-4 集成前修复（适配器映射/accepted_review_id/重建一致性集成测试/类型统一/AC1 扫描），TRANSFERRED 至 EPIC 3/1-5/2-1/2-2 |
| `PHASE-ISSUE-025` | 新增 | 2-1 集成前修复（additionalProperties/source_refs_policy/字段富化上移），TRANSFERRED 至 5-1/EPIC 3 |

未改动：`PHASE-ISSUE-002`（RESOLVED）、`003`（OPEN，5-1）、`006`（RESOLVED）、`007`（OPEN，7-1）、`009`（OPEN，4-1）、`010`~`016`（OPEN，6-3~6-9）、`018`（OPEN，3-5）、`019`（OPEN，7-1）。

---

**最终判定：`CONDITIONAL_GO`——Phase 1「状态与事件骨架」功能实现真实可用、控制边界守住、测试全绿（119 tests OK），允许进入 Phase 2；ledger 中存在非阻塞的 Wave 收尾/集成前/TRANSFERRED 遗留项（`PHASE-ISSUE-020`~`025`）及 4 条 `CLOSED`→`RESOLVED` 规范化，将在后续归属 Story / Wave 收尾 / 集成时触发。本次审计未修改任何代码、Story、`sprint-status.yaml`、`story-index.md`、测试或其它文档。**
