# Story 3-1 Preflight（开工预检，只读审计）

- 目标 Story：`3-1-planner-agent-fake-harness`
- 审计类型：单 Story 开工预检（read-only，除本报告外不修改任何文件）
- 审计时间：2026-07-04 23:01
- 工作区：`D:\Code\SuperInterviewer`

---

## Verdict：CONDITIONAL_GO

> 命中当前 Story 触发时机的 P2（`PHASE-ISSUE-025` 子项 (a)/(c) 设计气味 + 既有 `agents/fake_harness.py` 临时文件收敛），按规则可 CONDITIONAL_GO；前置 Story 全部 `done` 且产物存在；控制边界与 FA-INV-01~10 一致。详见下方 Blocking Items 与 Required During Dev。在把 P2 项写入本 Story 执行计划后，可进入 `bmad-dev-story`。

---

## Story

`3-1-planner-agent-fake-harness`（EPIC 3 Agent Execution Layer，控制边界 EXECUTION；Status: `ready-for-dev`）

> 注：命令参数模板里 "Story：0-8-cli-view-model-schema" 为模板残留，本次实际目标 Story 为 `3-1-planner-agent-fake-harness`。

---

## Blocking Items

### P0
无。

### P1
无。当前 Story 无 P1 级台账命中，且 Story 引用均带具体行号、控制边界与 FA-INV 一致，无影响实现判断的模糊引用。

### P2（需写入本 Story 执行计划，不阻塞开工）

1. **`PHASE-ISSUE-025`（TRANSFERRED，触发时机含 `EPIC 3（3-1~3-5） preflight、dev`）——storage 层设计气味**
   - 证据：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:50`（触发时机列）；`superinterviewer/storage/workspace_store.py:48-65`、`superinterviewer/storage/event_validation.py`（保留证据，未恶化）。
   - 子项 (a) `additionalProperties:false` 顶层未知字段拒绝未执行；子项 (c) `_runtime_event_record` 领域字段富化位置违反 storage 只拥有 MEMORY 的边界意图。
   - 阻断规则原文："不阻塞 Phase 2 入口；5-1/EPIC 3 集成前未处理，领域字段富化位置违反 storage 只拥有 MEMORY 的边界意图（设计气味）"。
   - 对 3-1 的影响：**所需动作 (a)/(c) 均在 `storage/` 层，不在 3-1 的 `agents/` 范围内**。3-1 实现时若消费 `ContextPack`/`source_refs`，只需保持与契约一致，不触碰 storage。子项 (a)/(c) 仍需在 EPIC 3 后续集成 Story 处理。
   - 处置：写入执行计划——3-1 不修改 `storage/`；如发现 storage 层字段富化影响 AgentDraft 字段形态，登记为新 issue 或转交后续集成 Story，不在 3-1 内擅自修改 storage。

2. **既有 `superinterviewer/agents/fake_harness.py` 临时文件需收敛（Story "可修改/新增文件位置"未列出该文件）**
   - 证据：`superinterviewer/agents/fake_harness.py:21`（注释 `ponytail: temporary fake for Story 1-5 integration tests; replace when Story 3-1..3-5 lands.`）；`superinterviewer/agents/fake_harness.py:11-17`（本地 `AgentTask` Protocol）、`superinterviewer/agents/fake_harness.py:22-37`（`FakeAgentHarness.run` 返回 `JsonObject` 占位结构，`coverage_plan` 分支仅返回 `{"coverage_focus": ["backend"]}`，`superinterviewer/agents/fake_harness.py:79-80`）。
   - 影响：该文件是 Story 1-5 闭环集成的临时桩，明确标注"3-1~3-5 落地时替换"。3-1 的 AC3（≥3 个后端考点）、AC4（考点语境）、AC5（动态回填）、AC6（source_refs 非空）均不被该临时桩满足。Story 3-1 文件位置清单（`3-1-planner-agent-fake-harness.md:65-69`）列出 `harness.py`/`planner_agent.py`/`fake_provider.py`，但**未提及 `fake_harness.py` 的替换/合并**。
   - 处置：写入执行计划——Dev Agent 在落地 `PlannerAgentFakeHarness` 时，必须决定 `fake_harness.py` 的去留：要么由 3-1 起新 `harness.py`+`planner_agent.py` 取代其 `FakeAgentHarness` 的 `coverage_plan` 路径，要么显式说明 1-5 集成测试如何过渡；不得留下两个互相冲突的 fake 实现。同时，3-1 应从 `superinterviewer/contracts/` 引入 `AgentTask`/`AgentDraft` 类型，**不复用** `fake_harness.py:11-17` 的本地 `AgentTask` Protocol（对齐 `PHASE-ISSUE-024` 子项 (d) 单一权威类型源意图，虽然 024 触发于集成时序、不在 3-1 范围）。

### ProductDecision
无。3-1 不命中产品判断类 issue（`PHASE-ISSUE-007`/`019` 属 7-1，`010`~`016` 属 6-3~6-9 且只阻塞 3-8/3-4/3-6/3-7 的真实模型切换，不阻塞 3-1 fake harness）。

---

## Preconditions Checked（前置 Story 状态与产物证据）

| 前置 Story | 依赖类型 | 状态 | 产物证据 | 结论 |
| --- | --- | --- | --- | --- |
| `5-2-context-pack-builder` | 硬依赖 | `done` | Dev Agent Record 完整（`_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md:203-221`，含 Completion Notes 与 File List）；产物 `superinterviewer/context/context_pack_builder.py` 实际存在（Glob 命中 `superinterviewer\context\context_pack_builder.py`）；复审 PASS 证据 `_bmad-output/implementation-artifacts/audits/code-review/5-2-context-pack-builder-re-review-20260704-1746.md`；done-registration `_bmad-output/implementation-artifacts/audits/status/5-2-context-pack-builder-done-registration-20260704-1805.md` | 通过（无 BLOCKED_PREDECESSOR_STATUS / ARTIFACTS） |
| `6-1-skill-loader-and-enforcement` | 硬依赖 | `done` | Dev Agent Record 完整（`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:141-166`，含 File List）；产物 `superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py` 实际存在（Glob 命中）；复审 PASS 证据 `_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-re-review-20260704-1953.md`；done-registration `_bmad-output/implementation-artifacts/audits/status/6-1-skill-loader-and-enforcement-done-registration-20260704-2008.md` | 通过 |
| `0-4-agent-draft-schema` | 软依赖（接口对齐） | `done` | `sprint-status.yaml:31`、`story-index.md:32`；产物 `superinterviewer/contracts/agent_draft_validate.py`（Glob 命中）；契约字段权威定义见 `contraction.md:110-136`（含禁用字段表 128-136） | 通过（Story 3-1 软依赖策略：若 contracts 已可导入则直接 import，否则按 Story 字段名手写等价本地数据类——`3-1-planner-agent-fake-harness.md:82`） |
| `0-1-common-types-and-command-contracts` | 软依赖（`Confidence`、`SourceRef`） | `done` | `sprint-status.yaml:28`；类型定义见 `mvp_execution_design.md:176-188`、`contraction.md:22-26` | 通过 |

> 未出现前置 Story 未 done（`BLOCKED_PREDECESSOR_STATUS`）或产物缺失（`BLOCKED_PREDECESSOR_ARTIFACTS`）情形。
> 目标 Story 非 `3-8-real-model-harness-integration`，故 6-3/6-4/6-5/6-6 + prompt_template/output_schema/fixture/contract.json 的额外 NO_GO 检查不适用（`3-8` 自身仍为 `blocked`，`sprint-status.yaml:59`）。

---

## Ledger Findings（台账命中分析）

### In Scope Issues（归属当前 Story 或触发时机命中 3-1）

| Issue ID | 归属 | 触发时机 | 级别 | 命中判定 | 对 3-1 的影响 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 `done registration` | P2（跨 Story 门禁） | 命中触发时机，但**触发于 done registration，非 preflight 阻断** | 非阻断。3-1 开工阶段仅需知悉：done 登记时须引用复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准（`phase-issue-ledger.md:26`） |
| `PHASE-ISSUE-025` | `2-1-event-store-append`（TRANSFERRED 至 `5-1` / EPIC 3 `3-1`~`3-5`） | `5-1` / EPIC 3（`3-1`~`3-5`） preflight、dev | P2（设计气味） | **命中 3-1 preflight 触发时机** | 非阻断。所需动作 (a)/(c) 在 `storage/` 层，不在 3-1 `agents/` 范围；3-1 保持契约一致即可，子项转交后续集成 Story。详见 Blocking Items P2 #1 |

### Out of Scope Issues（归属其他 Story，不命中 3-1 触发时机）

| Issue ID | 归属 Story | 为何 Out of Scope |
| --- | --- | --- |
| `PHASE-ISSUE-002` | `1-2-command-router` | RESOLVED；属 1-2，与 3-1 无关 |
| `PHASE-ISSUE-003` | `5-1-memory-read-adapter` | RESOLVED；属 5-1 |
| `PHASE-ISSUE-004` | `2-1-event-store-append` | RESOLVED |
| `PHASE-ISSUE-005` | `1-4-commit-domain-event` | RESOLVED |
| `PHASE-ISSUE-006` | `1-1-state-guard` | RESOLVED |
| `PHASE-ISSUE-007` | `7-1-cli-shell-fake-runtime` | 属 7-1，触发于 7-1 preflight/dev/review |
| `PHASE-ISSUE-008` | `1-3-runtime-validation-gate` | RESOLVED |
| `PHASE-ISSUE-009` | `4-1-tool-router-and-policy-engine` | 属 4-1 |
| `PHASE-ISSUE-010`~`016` | `6-3`~`6-9` | 属 Skill 内容 Story；只阻塞 `3-8`（及 3-4/3-6/3-7 的真实模型切换），**不阻塞 3-1 fake harness**（`3-1-planner-agent-fake-harness.md:83`、`106` 明确不依赖 6-3） |
| `PHASE-ISSUE-017` | `1-3-runtime-validation-gate` | RESOLVED |
| `PHASE-ISSUE-018` | `3-5-reviewer-agent-fake-harness` | 属 3-5，非 3-1 |
| `PHASE-ISSUE-019` | `7-1-cli-shell-fake-runtime` | 属 7-1 |
| `PHASE-ISSUE-020` | `0-1-common-types-and-command-contracts` | 触发于"下次任何 Story 触碰 `session_created` 的 `persona` 字段"；3-1 不触碰 `session_created` 事件，Out of Scope |
| `PHASE-ISSUE-021` | `1-3-runtime-validation-gate` | 触发于 Phase 2 Wave 收尾；3-1 fake harness 不负责 validation gate 测试补齐 |
| `PHASE-ISSUE-022` | `1-3-runtime-validation-gate`（TRANSFERRED 至 `1-5`/`4-1`） | 触发于 `1-5`/`4-1` preflight、dev；非 3-1 |
| `PHASE-ISSUE-023` | `1-4-commit-domain-event` | 触发于 Phase 2 Wave 收尾 |
| `PHASE-ISSUE-024` | `1-4-commit-domain-event`（TRANSFERRED 至 EPIC 3 `3-1`~`3-5` / `1-5` / `2-1` / `2-2`） | 触发时机为"**集成时序**"（`phase-issue-ledger.md:49`），非 3-1 fake-harness dev；所需动作 (a)~(f) 全部围绕 commit/runtime/EventStore 集成，不在 3-1 `agents/` 范围。3-1 只需遵循"从 contracts 引入类型、不重定义"（对齐子项 (d)），这一点 Story 已内置（`3-1-planner-agent-fake-harness.md:69`）。3-1 完成后该 issue 仍 TRANSFERRED，由后续集成 Story 处理 |
| `PHASE-ISSUE-026` | `5-2-context-pack-builder` | RESOLVED |

---

## Control Boundary Verification（与 FA-INV-01~10 一致性）

Story 3-1 声明 Control Boundary = **EXECUTION**（`3-1-planner-agent-fake-harness.md:51`）。逐项核对：

| 不变量 | 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | ✓ | 3-1 不持有控制面；`PlannerAgentFakeHarness` 只返回 `AgentDraft`（`3-1-planner-agent-fake-harness.md:53`） |
| FA-INV-02 Runtime 唯一 STATE OWNER | ✓ | AC8/AC9 禁止 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`；不写 `events.jsonl`/`state.json`（`3-1-planner-agent-fake-harness.md:53`、`61`） |
| FA-INV-03 Runtime 唯一 FLOW OWNER | ✓ | AC9：只给 `rationale`，不含下一步动作/流程跳转（`3-1-planner-agent-fake-harness.md:23`、`54`） |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | ✓ | Story 显式引用 FA-INV-04（`3-1-planner-agent-fake-harness.md:59`）；`final-architecture-v1.md:254` 原文一致 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | ✓ | 3-1 不触碰 tools；AC10 禁止 import `tools/`（`3-1-planner-agent-fake-harness.md:24`） |
| FA-INV-06 Memory Layer 只拥有 MEMORY | ✓ | 3-1 只读消费 `ContextPack`，不写记忆；不 import `storage/`（`3-1-planner-agent-fake-harness.md:24`、`68`） |
| FA-INV-07 Policy 由 Runtime 强制；ReviewerAgent 只返回结果 | ✓ | 3-1 是 PlannerAgent，不实现 ReviewerAgent 逻辑（`3-1-planner-agent-fake-harness.md:75`） |
| FA-INV-08 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | ✓ | Story 显式引用 FA-INV-08（`3-1-planner-agent-fake-harness.md:60`）；`final-architecture-v1.md:258` 一致；fake harness 返回值即降级产物 |
| FA-INV-09 events.jsonl 事实源、state.json 快照 | ✓ | 3-1 不写事件/状态 |
| FA-INV-10 blocking_issue=fact_conflict 正交标记 | ✓ | 3-1 不设置/清理 blocking_issue |

**禁止依赖边界**：与 `execution_graph.md:154`（Agent cannot depend on Runtime implementation）、`mvp_execution_design.md:616`（`agents/` 不得 import `storage/`、`tools/`、`runtime/`）、`epics_v2-1.md:91`（AC）一致。Story AC10（`3-1-planner-agent-fake-harness.md:24`）与 Dev Notes（`3-1-planner-agent-fake-harness.md:73`）均显式约束。

**Agent 输出边界表**：Story AC2/AC9 与 `mvp_execution_design.md:110`（PlannerAgent 允许"考点分布、下一步动作候选、推荐理由"，禁止"next_state、流程跳转、事件提交"）一致；与 `final-architecture-v1.md:109` 一致。

**禁用字段清单**：Story AC8 与 `contraction.md:128-136`（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type` → 直接 `blocking_error`）一致。

> 未发现控制边界违规。3-1 与 FA-INV-01~10 全部一致。

---

## Story 引用充分性

Story References（`3-1-planner-agent-fake-harness.md:143-155`）均带具体行号，核对结果：

| 引用 | 行号 | 核对 |
| --- | --- | --- |
| `final-architecture-v1.md` §3.2 Agent Architecture | 101-117 | ✓ `final-architecture-v1.md:101-117` 存在且语义匹配 |
| `final-architecture-v1.md` §5 FA-INV-04、FA-INV-08 | 251-258 | ✓ `final-architecture-v1.md:254`（FA-INV-04）、`258`（FA-INV-08）匹配 |
| `mvp_execution_design.md` §1.2 Agent Interface | 82-118 | ✓ `mvp_execution_design.md:87-88`（`AgentHarness.run` 签名）、`110`（输出边界表）、`118`（禁用字段）匹配 |
| `mvp_execution_design.md` §4.1 OpenAI Agents SDK | 645-661 | ✓ `mvp_execution_design.md:645-661` 匹配 |
| `contraction.md` §1.4 AgentDraft schema | 110-136 | ✓ `contraction.md:110-136` 匹配；禁用字段表 `128-136` |
| `contraction.md` §2.2 AgentTask | 355-365 | ✓ `contraction.md:355-365` 匹配 |
| `epics_v2-1.md` EPIC 3 AC | 72-100 | ✓ `epics_v2-1.md:72-100` 匹配；AC 第 `86-91` 行 |
| `execution_graph.md` L4.A1 | 54-66 | ✓ `execution_graph.md:60`（L4.A1 PlannerAgent）匹配 |
| `execution_graph.md` FORBIDDEN DEPENDENCIES | 150-159 | ✓ `execution_graph.md:154` 匹配 |
| `execution_graph.md` MOCK STRATEGY MAP | 194 | ✓ `execution_graph.md:194`（L4 Agent fake/stub）匹配 |
| `execution_graph.md` P4 Parallel | 217-224 | ✓ `execution_graph.md:224`（P4 Agent variants）匹配 |
| `prd-rewritten-v2.1.md` FR-4 | 148-156 | ⚠ 未在必读输入清单内，未实测；但行号具体、引用目的明确（"每会话≥3 后端考点""不得脱离后端/服务端语境"），不构成影响实现判断的模糊引用，按规则不记 P1 |
| `6-3-skill-content-coverage-plan-v1.md`（与 3-8 关系） | — | ✓ Story 明确"本 Story 不依赖其内容"（`3-1-planner-agent-fake-harness.md:155`），仅供对齐 |

> 无影响实现判断的缺行号或模糊引用。`prd-rewritten-v2.1.md` 引用未实测但不阻塞（行号具体、语义明确）。

---

## Files Read（实际读取文件）

- `_bmad-output/implementation-artifacts/stories/3-1-planner-agent-fake-harness.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
- `_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md`（前置产物证据核对）
- `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（前置产物证据核对）
- `superinterviewer/agents/fake_harness.py`（既有临时文件核对）
- Glob `superinterviewer/**/*.py`（前置产物存在性核对）

---

## Evidence（证据索引，file_path:line_number）

- Story 状态：`_bmad-output/implementation-artifacts/stories/3-1-planner-agent-fake-harness.md:3`（`Status: ready-for-dev`）
- 前置 5-2 done：`_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md:7`；File List `_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md:214-221`；产物存在 `superinterviewer/context/context_pack_builder.py`（Glob 命中）
- 前置 6-1 done：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:7`；File List `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:153-166`；产物存在 `superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py`（Glob 命中）
- sprint-status：`_bmad-output/implementation-artifacts/sprint-status.yaml:52`（3-1 ready-for-dev）、`:68-69`（5-1/5-2 done）、`:73-74`（6-1/6-2 done）、`:59`（3-8 blocked）
- 控制边界 FA-INV-04：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:254`
- 控制边界 FA-INV-08：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:258`
- AgentHarness.run 签名：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:87-88`
- PlannerAgent 输出边界：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:110`
- AgentDraft 禁用字段：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:128-136`
- FORBIDDEN DEPENDENCIES：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:154`
- P4 并行簇：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:224`
- 台账 `PHASE-ISSUE-025` 触发时机：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:50`
- 台账 `PHASE-ISSUE-024` 触发时机（集成时序，Out of Scope）：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:49`
- 台账 `PHASE-ISSUE-001`（PROCESS-GATE-ALL，非阻断）：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`
- 既有临时文件：`superinterviewer/agents/fake_harness.py:21`（替换标注）、`superinterviewer/agents/fake_harness.py:11-17`（本地 AgentTask Protocol）、`superinterviewer/agents/fake_harness.py:79-80`（coverage_plan 占位分支）
- Story 可修改文件位置：`_bmad-output/implementation-artifacts/stories/3-1-planner-agent-fake-harness.md:65-69`
- Story fake/stub/real 策略：`_bmad-output/implementation-artifacts/stories/3-1-planner-agent-fake-harness.md:86-101`
- Story 与 3-8 关系（不依赖 6-3）：`_bmad-output/implementation-artifacts/stories/3-1-planner-agent-fake-harness.md:103-107`

---

## Required During Dev（须写入本 Story 执行计划）

1. **`PHASE-ISSUE-025` P2 处置**：3-1 不修改 `superinterviewer/storage/`；若实现中发现 storage 层字段富化（`workspace_store.py:48-65`、`event_validation.py`）影响 AgentDraft/source_refs 形态，登记为新 issue 或转交后续 EPIC 3 集成 Story，不在 3-1 内擅自改 storage。子项 (a) `additionalProperties:false` 与 (c) runtime 富化上移保持 TRANSFERRED，3-1 不负责关闭。
2. **既有 `agents/fake_harness.py` 收敛**：Dev Agent 必须在实现 `PlannerAgentFakeHarness`（`superinterviewer/agents/planner_agent.py`）时显式决定 `fake_harness.py` 的去留——由新 `harness.py`+`planner_agent.py` 取代其 `coverage_plan` 路径，或说明 1-5 集成测试如何过渡；不得保留两个互相冲突的 fake 实现。该文件 Story 文件位置清单未列出，属 P2 引用缺口，需在执行计划补登记。
3. **类型源统一**：3-1 从 `superinterviewer/contracts/` 引入 `AgentTask`/`AgentDraft`/`ContextPack`/`SkillContract` 类型定义，**不复用** `fake_harness.py:11-17` 的本地 `AgentTask` Protocol（对齐 `PHASE-ISSUE-024` 子项 (d) 意图，虽 024 触发于集成时序不在 3-1 范围）。若 contracts 尚不可导入，按 `3-1-planner-agent-fake-harness.md:82` 软依赖策略手写等价本地数据类并待上游落地后切换。
4. **fake/stub/real 边界**：3-1 只做 fake provider，不接入 OpenAI Agents SDK（真实模型属 `3-8`）；不依赖 6-3（`3-1-planner-agent-fake-harness.md:106`）；与 3-2/3-3/3-4 同属 P4 并行簇，互不阻塞。
5. **done 登记前置**：3-1 后续 done registration 须引用复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准（`PHASE-ISSUE-001`，PROCESS-GATE-ALL）。

---

## Execution Advice（是否允许进入 bmad-dev-story）

**允许进入 `bmad-dev-story`**（CONDITIONAL_GO）。

- 前置 Story 5-2、6-1 均 `done` 且产物存在；软依赖 0-4、0-1 均 `done`。
- 控制边界与 FA-INV-01~10 一致；Story 引用带具体行号、无影响实现判断的模糊引用。
- 无 P0/P1 命中；P2（`PHASE-ISSUE-025` storage 设计气味 + `fake_harness.py` 收敛 + 类型源统一）已写入 Required During Dev，须 Dev Agent 在执行计划中承载。
- 目标 Story 非 3-8，6-3/6-4/6-5/6-6 额外 NO_GO 检查不适用。

**前置条件**：Dev Agent 开工前须把上述 Required During Dev 5 项纳入执行计划，特别是显式处置既有 `superinterviewer/agents/fake_harness.py`。
