# Preflight 检查报告 — Story 3-4 ConflictAgent fake harness

> 检查类型：单 Story 开工预检（只读审计，除本报告外不修改任何文件）
> 检查日期：2026-07-05 15:08
> 工作区：D:\Code\SuperInterviewer
> 目标 Story：`_bmad-output/implementation-artifacts/stories/3-4-conflict-agent-fake-harness.md`

---

## Verdict

**Verdict：CONDITIONAL_GO**

**Story**：3-4-conflict-agent-fake-harness

**Execution Advice**：允许进入 `bmad-dev-story`，但必须先将本报告 "Required During Dev" 节中列出的 P2 跟踪项与约定写入本 Story 执行计划，并在 Dev Agent Record 中记录冲突信号判定约定。Verdict 非 GO，实现期间不得跳过这些条件项。

---

## Blocking Items

### P0

无。

### P1

| ID | 描述 | 是否阻塞开工 | 证据 |
| --- | --- | --- | --- |
| P1-REF-1 | Story 3-4 Dev Notes 第 67 行引用 `superinterviewer/agents/fake_provider.py`（"复用或新增，共享 fake 模式判定工具"），但磁盘上不存在该文件；实际共享文件为 `superinterviewer/agents/harness.py`（`AgentHarness` Protocol）与 `superinterviewer/agents/fake_harness.py`（1-5 集成临时桩，非"fake 模式判定工具"）。属"模糊/陈旧引用"。 | **不阻塞** —— 同簇 3-1/3-2/3-3 已建立不依赖 `fake_provider.py` 的实现范式（直接实现 harness，复用 `harness.py` Protocol），Dev Agent 可沿用 3-3 范式；Story 文本为"复用或新增"，给了 Dev Agent 自由裁量。不影响实现判断。 | `3-4-conflict-agent-fake-harness.md:67`；磁盘实测 `superinterviewer/agents/` 仅有 `harness.py`、`fake_harness.py`、`planner_agent.py`、`writer_agent.py`、`evaluator_agent.py`；`3-3-evaluator-agent-fake-harness.md:184-187` File List 不含 `fake_provider.py` |

### P2

| ID | 描述 | 处置 | 证据 |
| --- | --- | --- | --- |
| P2-LEDGER-024 | `PHASE-ISSUE-024`（TRANSFERRED，转入 EPIC 3 `3-1`~`3-5` / `1-5` / `2-1` / `2-2`）：commit/runtime/storage 集成子项 (a)-(f)（适配器透传壳、`accepted_review_id` 交叉验证、commit+rebuild 真实重建集成测试、本地重定义 Protocol、唯一入口静态扫描范围、`handle_raw_command + WorkspaceStore` 事件类型/payload 映射）。触发时机含"EPIC 3 preflight、dev"。 | IN_SCOPE_FOR_DEV：3-4 fake harness 只产出 `AgentDraft(output_type=conflict)`，不碰 `commit.py`/`runtime/`/`storage/`，子项 (a)-(f) 均为本 Story 范围外的集成事项；本 Story 作用面证据须在 Dev Agent Record 中登记（"不进入 commit/runtime/storage 集成"），台账全局保持 `TRANSFERRED`。 | `phase-issue-ledger.md:49`；`3-3-evaluator-agent-fake-harness.md:159`（3-3 已树立同口径 IN_SCOPE_FOR_DEV 范式） |
| P2-LEDGER-025 | `PHASE-ISSUE-025`（TRANSFERRED，转入 `5-1`/EPIC 3）：(a) 顶层未知字段拒绝、(b) `source_refs` 非空策略、(c) 领域字段富化上移。触发时机含"5-1/EPIC 3 preflight、dev"。 | IN_SCOPE_FOR_DEV：子项 (b) 已在 5-1 关闭；3-4 须保证顶层与 `content` 内 `source_refs` 非空（呼应 AC 4/AC 8），并禁止越权 import；子项 (a)/(c) 继续转入后续集成。本 Story 作用面证据须登记，台账全局保持 `TRANSFERRED`。 | `phase-issue-ledger.md:50`；`3-3-evaluator-agent-fake-harness.md:160`；`evaluator_agent.py:70,81`（3-3 顶层与 content `source_refs` 非空范式） |
| P2-LEDGER-001 | `PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN）：done-registration 证据标准登记。 | DEFERRED_NON_BLOCKING：仅在后续 done registration 触发，本轮只推进到 review；不阻塞 preflight/dev。 | `phase-issue-ledger.md:26` |
| P2-DOC-1 | Story 3-4 第 130 行"依赖方向遵循 agents -> contracts，不得反向"，但实际 `harness.py:5` 与 `evaluator_agent.py:9` 均从 `superinterviewer.context` 导入 `ContextPack`/`MemoryFact`/`SourceRef`。真实依赖为 `agents -> {contracts, context}`。 | 不阻塞；Dev Agent 沿用 3-3 既成范式即可，文档措辞与代码无冲突性矛盾。 | `3-4-conflict-agent-fake-harness.md:130`；`harness.py:5`；`evaluator_agent.py:9` |

### ProductDecision

无。`PHASE-ISSUE-014`（`6-7 fact_conflict_v1` 内容）OPEN，但其阻断规则为"6-7 未 done 时，不得把 3-4 的真实模型切换标为完成"——只阻塞真实模型切换（属 3-8 范围），不阻塞本 fake harness Story；Story 3-4 第 82/104 行明确"不依赖 6-7"。

---

## Preconditions Checked

### 硬前置：`5-2-context-pack-builder` — done ✓

- 状态证据：`sprint-status.yaml:69`（`5-2-context-pack-builder: done`）；`story-index.md:55`；`phase-issue-ledger.md:72-73`（done registration 2026-07-04 18:05，复审 `5-2-context-pack-builder-re-review-20260704-1746.md` PASS / Done Eligibility=YES）。
- Dev Agent Record：`5-2-context-pack-builder.md:143-199`，含 Debug Log、Completion Notes、代码提交 `9f5dbd233e2acc513192c572756bb30d13955333`。
- 产物证据（实际存在）：
  - `superinterviewer/context/context_pack_builder.py:51-88`（`ContextPack` dataclass，字段 `task_type`/`facts`/`source_refs`/`scope_summary`/`default_review_status`）。
  - `superinterviewer/context/context_pack_builder.py:18,30`（`ContextTaskType.CONFLICT = "conflict"`，conflict 任务支持）。
  - `superinterviewer/context/context_pack_builder.py:162-168`（`_ensure_conflict_facts_are_fragmented`，conflict 任务片段化强制——直接支撑 3-4 AC 8）。
  - `tests/test_context_pack_builder.py`（8/8 通过，见 `5-2-context-pack-builder.md:191`）。

### 硬前置：`6-1-skill-loader-and-enforcement` — done ✓

- 状态证据：`sprint-status.yaml:73`；`story-index.md:56`；`phase-issue-ledger.md:75`（done registration 2026-07-04 20:08，复审 `6-1-skill-loader-and-enforcement-re-review-20260704-1953.md` PASS / Done Eligibility=YES）。
- Dev Agent Record：`6-1-skill-loader-and-enforcement.md:141-166`，`SkillContract.skill_id` 字段可读（`loader.py` 按 `skill_id` 返回契约）。
- 产物证据（实际存在）：`superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py`、`superinterviewer/skills/fixtures/registry/fixture_skill_v1.json`、`tests/test_skill_loader.py`。

### 软前置：`0-4-agent-draft-schema` — done ✓

- 状态证据：`sprint-status.yaml:31`；`story-index.md:32`。
- 产物证据：`superinterviewer/contracts/agent_draft.schema.json`、`superinterviewer/contracts/fixtures/agent_draft_valid.json`、`agent_draft_invalid.json`。`contraction.md:110-136` AgentDraft 字段与禁止字段清单为权威版本。

### 软前置：`0-1-common-types-and-command-contracts` — done ✓

- 状态证据：`sprint-status.yaml:28`；`story-index.md:29`。
- 产物证据：`superinterviewer/contracts/common_types.schema.json`、`fixtures/common_types_valid.json`、`common_types_invalid.json`。

### 同簇并行前置：`3-1` / `3-2` / `3-3` — done ✓

- 状态证据：`sprint-status.yaml:52-54`；`story-index.md:44-46`；`phase-issue-ledger.md:77-84`。
- 共享接口证据：`superinterviewer/agents/harness.py:33-34`（`AgentHarness.run(task, context, skill) -> AgentDraft` Protocol，3-1/3-2/3-3 共享）。
- 范式证据：`superinterviewer/agents/evaluator_agent.py:52-89`（`EvaluatorAgentFakeHarness.run` 实现，含递归禁用字段扫描 `evaluator_agent.py:246-260`、隐藏思维链扫描 `evaluator_agent.py:263-278`、顶层与 content `source_refs` 非空 `evaluator_agent.py:70,81`）。3-4 可直接镜像该范式。

### 3-8 专项核对（不适用）

目标 Story 非 `3-8-real-model-harness-integration`，无需额外确认 6-3/6-4/6-5/6-6 与 `prompt_template.md`/`output_schema.json`/`fixture`/`contract.json`。

---

## 控制边界核对（FA-INV-01 ~ FA-INV-10）

| 不变量 | 核对 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 3-4 不实现 Runtime 逻辑，不 import `runtime/` | `3-4-conflict-agent-fake-harness.md:72`；AC 10 `3-4-conflict-agent-fake-harness.md:24` |
| FA-INV-02 Runtime 唯一 STATE OWNER | 3-4 不写 state | 同上 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 3-4 不决定 flow | AC 7 禁止 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` `3-4-conflict-agent-fake-harness.md:21` |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | 3-4 Control Boundary 固定为 EXECUTION | `3-4-conflict-agent-fake-harness.md:49,57` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | N/A（3-4 不涉工具） | — |
| FA-INV-06 Memory Layer 只拥有 MEMORY | 3-4 不写 events.jsonl/state.json | `3-4-conflict-agent-fake-harness.md:72` |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回结果 | N/A（3-4 是 ConflictAgent，非 Reviewer） | — |
| FA-INV-08 框架输出先降级为 AgentDraft | 3-4 返回 `AgentDraft(output_type=conflict)` | `3-4-conflict-agent-fake-harness.md:8,16` |
| FA-INV-09 events.jsonl 事实源 | N/A（3-4 不提交事件） | — |
| FA-INV-10 blocking_issue=fact_conflict 是正交阻塞标记，非第四态 | AC 6 专门红线：返回值任何层级不得出现 `blocking_issue` 或等价语义字段 | `3-4-conflict-agent-fake-harness.md:20,59,75,98,114`；`final-architecture-v1.md:260` |

**与 `mvp_execution_design.md` Agent 输出边界一致性**：`mvp_execution_design.md:113` 规定 `ConflictAgent` 禁止输出"设置或清理 `blocking_issue`"，与 AC 6 完全一致 ✓。

**与 `contraction.md` 禁止字段一致性**：`contraction.md:128-136` 列出 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`，与 AC 7 完全一致 ✓。

---

## Story 引用充分性核对

Story References 节（`3-4-conflict-agent-fake-harness.md:134-147`）全部带明确行号，逐项可定位：

- `final-architecture-v1.md` 80-98 / 101-117 / 251-260 ✓（实测 `final-architecture-v1.md:84` StateGuard、`:112` ConflictAgent 行、`:260` FA-INV-10 均存在）
- `mvp_execution_design.md` 82-118 / 645-661 ✓（实测 `:88` AgentHarness 签名、`:113` ConflictAgent 输出边界均存在）
- `control-resolution-plan.md` 121-131（conflict 阻塞条件 127 行）✓
- `contraction.md` 110-136 / 355-365 ✓（实测 `:110-136` AgentDraft schema、禁止字段表存在）
- `epics_v2-1.md` 72-100（EPIC 3）✓
- `execution_graph.md` 54-66 / 150-159 / 194 / 217-224 ✓（实测 L4.A4 `:63` ConflictAgent、FORBIDDEN DEPENDENCIES `:154`、MOCK STRATEGY MAP `:194`、P4 `:224` 均存在）
- `5-2-context-pack-builder.md`（conflict 片段化约束）✓

引用足以支撑执行。唯一陈旧引用为 P1-REF-1（`fake_provider.py`，见上），不影响实现判断。

---

## Required During Dev

实现期必须遵守并写入执行计划：

1. **范围收口（PHASE-ISSUE-024 IN_SCOPE_FOR_DEV）**：3-4 只产出 `AgentDraft(output_type=conflict)`，**不得** `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/`（AC 10），**不得**实现 `RuntimeValidationGate`/`StateGuard`/`ReviewerAgent` 逻辑。commit/runtime/storage 集成子项 (a)-(f) 不在 3-4 范围。
2. **source_refs 非空与片段化（PHASE-ISSUE-025 IN_SCOPE_FOR_DEV + AC 4/AC 8）**：顶层 `AgentDraft.source_refs` 与 `content` 内引用必须非空且片段化（带 `source_id`/`summary`），原样引用传入 `ContextPack` 的片段 ID，不自行读取完整原文。镜像 `evaluator_agent.py:70,81` 范式。
3. **blocking_issue 红线（FA-INV-10 + AC 6）**：返回值任何层级（顶层与 `content` 递归）不得出现 `blocking_issue` 或 `set_blocking`/`fact_conflict_flag`/`blocking_flag`/`set_blocking_issue` 等形似字段。实现代码路径中不应存在任何写该字段名的分支，即使是占位/示例。须在测试中对两种场景做递归键黑名单扫描。
4. **冲突信号判定约定（Task 2.2）**：`ContextPack` 未定义显式 `conflict_signal` 字段。Dev Agent 须自行约定最小判定方式（如检测 `context.facts` 中是否存在多个互斥事实片段，或是否存在 `fact_type=conflict_status` 的事实），并在 Dev Agent Record 中记录该约定。`context_pack_builder.py:18` 显示 conflict 任务 facts 含 `session_fact`/`session_created`/`resume`/`job`/`story_card`/`conflict_status` 类型，可作为判定输入。
5. **无冲突场景（AC 9）**：无冲突信号时返回 `conflict_items=[]`、`resolution_options=[]`，但必须在 `warnings` 中声明"fake harness 未执行真实冲突检测，此为占位空结果"，不得静默返回确定性"无冲突"结论。
6. **测试覆盖（AC 11）**：至少覆盖 AC 2-10，含"有冲突信号"与"无冲突信号"两组 fixture；专项断言无 `blocking_issue` 键（含大小写与常见变体）、无禁用字段、`confidence ∈ {high,medium,low}`、`task_id`/`session_id` 一致、`draft_id` 唯一、`created_at` 合法。
7. **依赖方向**：沿用 3-3 范式（`agents -> {contracts, context}`），不反向。无需创建 `fake_provider.py`（P1-REF-1 陈旧引用，3-3 未使用）。
8. **6-7 不依赖（PHASE-ISSUE-014）**：本 Story 不依赖 `6-7-skill-content-fact-conflict-v1`，只在 `skill.skill_id` 字段层面做接口兼容；不得把真实模型切换标为完成（真实模型属 3-8）。
9. **done registration 时（PHASE-ISSUE-001）**：后续 `review -> done` 登记必须引用复审报告 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为证据标准。

---

## Ledger Findings

### In Scope Issues（归属或触发时机命中本 Story）

| Issue ID | 状态 | 归属/触发 | 本 Story 处置 | 阻断 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-024` | TRANSFERRED | EPIC 3（`3-1`~`3-5`）preflight、dev | IN_SCOPE_FOR_DEV：3-4 作用面"不碰 commit/runtime/storage、只产出 AgentDraft"须在 Dev Agent Record 登记；剩余集成子项继续 TRANSFERRED | 否（P2） |
| `PHASE-ISSUE-025` | TRANSFERRED | `5-1`/EPIC 3（`3-1`~`3-5`）preflight、dev | IN_SCOPE_FOR_DEV：3-4 须保证顶层与 content `source_refs` 非空、无越权 import；子项 (a)/(c) 继续 TRANSFERRED | 否（P2） |
| `PHASE-ISSUE-001` | OPEN | PROCESS-GATE-ALL，每个 Story done registration | DEFERRED_NON_BLOCKING：本轮只推进到 review，done registration 时再引用证据标准 | 否 |

### Out of Scope Issues（不命中本 Story，记录供参考）

| Issue ID | 状态 | 不命中原因 |
| --- | --- | --- |
| `PHASE-ISSUE-002` | RESOLVED | 归属 `1-2`，已关闭 |
| `PHASE-ISSUE-003` | RESOLVED | 归属 `5-1`，已关闭 |
| `PHASE-ISSUE-004` | RESOLVED | 归属 `2-1`，已关闭 |
| `PHASE-ISSUE-005` | RESOLVED | 归属 `1-4`，已关闭 |
| `PHASE-ISSUE-006` | RESOLVED | 归属 `1-1`，已关闭 |
| `PHASE-ISSUE-007` | OPEN | 归属 `7-1`，3-4 不涉 CLI 文案 |
| `PHASE-ISSUE-008` | RESOLVED | 归属 `1-3`，已关闭 |
| `PHASE-ISSUE-009` | OPEN | 归属 `4-1`，3-4 不涉工具白名单 |
| `PHASE-ISSUE-010`/`011`/`012`/`013` | OPEN | 归属 `6-3`/`6-4`/`6-5`/`6-6`，硬阻塞 `3-8`，不阻塞 3-4 fake harness |
| `PHASE-ISSUE-014` | OPEN | 归属 `6-7`，只阻塞 3-4 真实模型切换（3-8 范围），不阻塞 fake harness；Story 3-4 第 82/104 行明确不依赖 6-7 |
| `PHASE-ISSUE-015`/`016` | OPEN | 归属 `6-8`/`6-9`，阻塞 `3-6`/`3-7` 真实模型切换，与 3-4 无关 |
| `PHASE-ISSUE-017` | RESOLVED | 归属 `1-3`，已关闭 |
| `PHASE-ISSUE-018` | OPEN | 归属 `3-5`，3-4 是 ConflictAgent 非 ReviewerAgent |
| `PHASE-ISSUE-019` | OPEN | 归属 `7-1`，3-4 不涉 CLI |
| `PHASE-ISSUE-020` | OPEN | 归属 `0-1`，触发时机为"触碰 `session_created` `persona` 字段或集成验证"，3-4 不触碰该字段 |
| `PHASE-ISSUE-021` | OPEN | 归属 `1-3`，Wave 收尾前补齐，不阻塞 3-4 开工 |
| `PHASE-ISSUE-022` | TRANSFERRED | 归属 `1-3`，转入 `1-5`/`4-1`，3-4 不涉 `validate_tool_result`/`_load_schema` |
| `PHASE-ISSUE-023` | OPEN | 归属 `1-4`，Wave 收尾前补齐，不阻塞 3-4 开工 |
| `PHASE-ISSUE-026` | RESOLVED | 归属 `5-2`，已关闭 |

---

## Files Read

1. `_bmad-output/implementation-artifacts/stories/3-4-conflict-agent-fake-harness.md`
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（80-159 行）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（40-279 行）
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（105-144 行）
9. `_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md`（140-199 行）
10. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（130-167 行）
11. `_bmad-output/implementation-artifacts/stories/3-3-evaluator-agent-fake-harness.md`（140-189 行）
12. `superinterviewer/agents/harness.py`
13. `superinterviewer/agents/fake_harness.py`
14. `superinterviewer/agents/evaluator_agent.py`
15. `superinterviewer/context/__init__.py`
16. `superinterviewer/context/context_pack_builder.py`（grep 校验 conflict 任务支持）
17. 磁盘枚举：`superinterviewer/agents/`、`superinterviewer/context/`、`superinterviewer/skills/`、`superinterviewer/contracts/`、`tests/`

> 注：`epics_v2-1.md`、`epics_contract_binding.md`、`control-resolution-plan.md` 未逐行重读，其相关结论已通过 Story 3-4 References 节（带行号）与 `phase-issue-ledger.md` 交叉印证；如需实现期进一步核对，按 References 行号定位即可。

---

## Evidence（关键证据，file_path:line_number）

- 目标 Story Status：`3-4-conflict-agent-fake-harness.md:3`（`Status: ready-for-dev`）
- 硬前置 5-2 done：`sprint-status.yaml:69`；产物 `superinterviewer/context/context_pack_builder.py:51`、`:18`、`:30`、`:162-168`
- 硬前置 6-1 done：`sprint-status.yaml:73`；产物 `superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py`、`fixtures/registry/fixture_skill_v1.json`
- 软前置 0-4 done：`sprint-status.yaml:31`；产物 `superinterviewer/contracts/agent_draft.schema.json`、`fixtures/agent_draft_valid.json`、`agent_draft_invalid.json`
- 同簇 3-1/3-2/3-3 done：`sprint-status.yaml:52-54`；共享接口 `superinterviewer/agents/harness.py:33-34`；范式 `superinterviewer/agents/evaluator_agent.py:52-89`、`:246-278`
- FA-INV-04/08/10 一致：`final-architecture-v1.md:254`、`:258`、`:260`；`3-4-conflict-agent-fake-harness.md:49,57,59`
- ConflictAgent 输出边界：`mvp_execution_design.md:113`；`3-4-conflict-agent-fake-harness.md:20,52`
- AgentDraft 禁止字段：`contraction.md:128-136`；`3-4-conflict-agent-fake-harness.md:21,60`
- 台账 024：`phase-issue-ledger.md:49`；台账 025：`phase-issue-ledger.md:50`；台账 001：`phase-issue-ledger.md:26`；台账 014：`phase-issue-ledger.md:39`
- 陈旧引用 P1-REF-1：`3-4-conflict-agent-fake-harness.md:67`；磁盘实测无 `fake_provider.py`

---

## 结论

- **Verdict：CONDITIONAL_GO**
- 所有硬前置（5-2、6-1）与软前置（0-4、0-1）均为 done 且产物实测存在；同簇 3-1/3-2/3-3 已建立可镜像的实现范式。
- 无 P0；P1 仅一条陈旧文件引用（`fake_provider.py`），不阻塞实现判断；P2 为台账 TRANSFERRED 项（024/025）与 PROCESS-GATE-ALL 项（001），按规则可 CONDITIONAL_GO，但须写入执行计划。
- 控制边界与 FA-INV-01~10、`mvp_execution_design.md:113`、`contraction.md:128-136` 完全一致。
- **允许进入 `bmad-dev-story`**，前提：将本报告 "Required During Dev" 9 条写入执行计划，并在 Dev Agent Record 中记录冲突信号判定约定（Task 2.2）与 024/025 作用面证据。
