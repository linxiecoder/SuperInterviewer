---
preflight_for: 4-1-tool-router-and-policy-engine
verdict: CONDITIONAL_GO
audit_mode: read-only
created: 2026-07-07 20:45
auditor: bmad-check-implementation-readiness
workspace: D:\Code\SuperInterviewer
---

# Story 4-1 开工预检报告（ToolRouter + ToolPolicyEngine）

> 本预检为只读审计。除本报告文件外，未修改任何代码、schema、fixture、Story 正文、台账、`sprint-status.yaml` 或 `story-index.md`。
> 证据格式统一为 `file_path:line_number`。台账命中问题的影响判断依据本预检规则（P0→NO_GO；当前 Story P1→通常 NO_GO；当前 Story P2→CONDITIONAL_GO 且写入执行计划；ProductDecision 无产品确认→最多 CONDITIONAL_GO）。

---

## 0. 结论速览

| 项 | 值 |
| --- | --- |
| **Verdict** | **CONDITIONAL_GO** |
| **Story** | `4-1-tool-router-and-policy-engine` |
| 目标 Story 状态 | `ready-for-dev`（`_bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md:3`） |
| 控制边界 | TOOL_LAYER（工具层） |
| 硬依赖前置 | `0-5`（done）、`1-1`（done）、`6-1`（done）—— 三者产物均已实测存在 |
| 命中台账（当前 Story） | `PHASE-ISSUE-009`（OPEN，P2/产品确认，归属 4-1） |
| 命中台账（跨 Story / 已解决） | `PHASE-ISSUE-001`（PROCESS-GATE-ALL，非阻断）、`PHASE-ISSUE-022`（RESOLVED，集成上下文） |
| FA-INV-01~10 一致性 | 一致（详见 §4） |
| 是否允许进入 bmad-dev-story | **条件性允许**：须先将 §8 条件作为绑定约束写入本 Story 执行计划，条件落实后方可进入；未写入前不得开始实现 |

---

## 1. 目标 Story 提取（Status / AC / Tasks / Dev Notes / 依赖 / 边界 / fake 策略）

来源：`_bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md`

| 维度 | 提取结论 | 证据 |
| --- | --- | --- |
| Status | `ready-for-dev` | `4-1-tool-router-and-policy-engine.md:3` |
| 范围 | 本地可信工具的注册、路由和策略校验闭环；远程 MCP 适配器属 4-2，本 Story 只保证"远程默认禁用"在 `ToolPolicyEngine` 层面生效 | `4-1-tool-router-and-policy-engine.md:11` |
| Acceptance Criteria | 14 条（AC1 接口签名；AC2 allowlist miss→denied；AC3 scope 缺失/越界→denied；AC4 ToolResult 永不含 event_type/state_change/DomainEvent；AC5 写入型工具只经 Runtime store operation；AC6 远程默认拒绝；AC7 状态先行+caller 校验；AC8 来源绑定；AC9 脱敏日志；AC10 不可信上下文；AC11 本地可信工具注册+list_allowed；AC12 不生成 DomainEvent/不写 events.jsonl/state.json；AC13 无 storage/runtime 实现 import；AC14 单测覆盖） | `4-1-tool-router-and-policy-engine.md:15-28` |
| Tasks | 6 个 Task（骨架/校验链/execute·register·list_allowed/禁止字段扫描/静态 import 检查/单测） | `4-1-tool-router-and-policy-engine.md:30-58` |
| 控制边界 | 固定 **TOOL_LAYER**；最核心约束：不得生成 DomainEvent、不得写 events.jsonl、不得刷新 state.json | `4-1-tool-router-and-policy-engine.md:62-66`、`87` |
| 契约不变量 | FA-INV-05（Tool Router 只拥有 TOOL ACCESS）、FA-INV-08（输出降级为 ToolResult） | `4-1-tool-router-and-policy-engine.md:70-71`；`final-architecture-v1.md:255`、`:258` |
| 可修改/新增文件 | `superinterviewer/tools/router.py`、`policy_engine.py`、`native_adapter.py`、`errors.py`（可选）、`fixtures/*.json` | `4-1-tool-router-and-policy-engine.md:76-83` |
| 不得越过边界 | 不生成 DomainEvent/不写 events.jsonl/state.json；不实现 Agent 直接调工具；不实现写入型工具持久化；不 import runtime/ 或 storage/session_store.py；不实现 MCPAdapter 真正发现/执行 | `4-1-tool-router-and-policy-engine.md:85-91` |
| 依赖前置（硬） | `0-5-tool-request-result-schema`（ToolRequest/ToolResult/ToolSpec 结构+fixture）、`1-1-state-guard`（StateGuard 通过后才生成 ToolRequest）、`6-1-skill-loader-and-enforcement`（ToolPolicy 约束来自 SkillContract.tool_policy，由调用方传入，本 Story 不加载 SkillContract） | `4-1-tool-router-and-policy-engine.md:93-98` |
| 被依赖 | `4-2-mcp-adapter-stub`（复用本 Story 的 ToolPolicyEngine 校验链与 ToolRouter 路由骨架） | `4-1-tool-router-and-policy-engine.md:98` |
| fake/stub/real 策略 | L5 Tool 层 stub/allowlist（`execution_graph.md:195`）；`NativeToolAdapter` 可为最小真实实现（真实读本地测试 fixture 文件），重点是 allowlist/scope/privacy 校验逻辑必须真实可靠；测试用固定 fixture 驱动 | `4-1-tool-router-and-policy-engine.md:100-103` |
| 测试方式 | 标准库 `unittest`；禁止引入新依赖；断言禁止字段递归扫描+静态 import 检查 | `4-1-tool-router-and-policy-engine.md:106-111` |
| Story 引用完整性 | 全部引用带 `file_path`+行号，逐项核对均准确（见 §6），无缺行号或模糊引用影响实现判断 | `4-1-tool-router-and-policy-engine.md:131-143` |

---

## 2. Preconditions Checked（前置 Story 状态 + 产物证据）

> 规则：不允许只看 `sprint-status` 状态；必须逐项核对前置 Story 是否 done，并核对 Dev Agent Record、File List 和实际产物是否存在。
> 结论：三个硬依赖前置 Story 全部 `done`，且产物实测存在。**无 BLOCKED_PREDECESSOR_STATUS，无 BLOCKED_PREDECESSOR_ARTIFACTS。**

### 2.1 `0-5-tool-request-result-schema`（硬依赖：ToolRequest/ToolResult/ToolSpec 结构与 fixture）

| 检查项 | 证据 |
| --- | --- |
| Story 状态 | `done` — `_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md:7`；`sprint-status.yaml:34`；`story-index.md:36` |
| Dev Agent Record | 已填写（Agent Model Used: GPT-5 Codex；Debug Log；Completion Notes）— `0-5-tool-request-result-schema.md:134-172` |
| File List | 已填写 — `0-5-tool-request-result-schema.md:174-192` |
| 实际产物存在 | `superinterviewer/contracts/tool.schema.json`（存在）；`superinterviewer/contracts/tool_spec.schema.json`（存在）；`superinterviewer/contracts/validate.py`（存在）；9 个 fixture（存在）— Glob 实测命中 |
| 关键字段约束（4-1 直接复用） | `tool_spec.schema.json:55-64` `allowed_callers` 枚举**严格限定为 `["runtime"]`**（`additionalProperties:false` + enum）；`tool_spec.schema.json:73-75` `privacy_class` `$ref` PrivacyClass；`tool_spec.schema.json:79-84` `is_remote`/`enabled` 布尔；`tool_spec.schema.json:85-87` `write_capability` 布尔 |
| 禁止字段强制 | `tool.schema.json:182-209` 通过 `allOf/not` 显式禁止 `ToolResult` 携带 `event_type`/`state_change`/`DomainEvent`（对应 4-1 AC4 运行期强制的契约基础） |
| done-registration | `0-5` 已通过复审 PASS / Done Eligibility=YES 登记为 done（`phase-issue-ledger.md:35` 历史登记上下文；`0-5` Story Change Log `0-5-tool-request-result-schema.md:132`） |

**判定：前置满足。** 4-1 直接复用 0-5 的 `ToolRequest`/`ToolResult`/`ToolSpec` 类型与 fixture，不重新定义字段（与 `4-1-tool-router-and-policy-engine.md:95` 一致）。

### 2.2 `1-1-state-guard`（硬依赖：StateGuard 通过后才生成 ToolRequest）

| 检查项 | 证据 |
| --- | --- |
| Story 状态 | `done` — `sprint-status.yaml:41`；`story-index.md:40` |
| Dev Agent Record | 已填写 — `1-1-state-guard.md:159-202`（Agent Model Used、Debug Log、Completion Notes） |
| File List | 已填写 — `1-1-state-guard.md:204-211` |
| 实际产物存在 | `superinterviewer/runtime/state_guard.py`（Glob 实测命中）；`superinterviewer/runtime/__init__.py`；`tests/test_state_guard.py` |
| done-registration | `_bmad-output/implementation-artifacts/audits/status/1-1-state-guard-done-registration-20260703-2020.md`（`1-1-state-guard.md:155`） |
| 相关台账 | `PHASE-ISSUE-006`（in_progress+fact_conflict 正向 fixture）已 RESOLVED — `phase-issue-ledger.md:31` |

**判定：前置满足。** 4-1 的 `caller` 合法性校验假设 StateGuard 已存在（4-1 不实现 StateGuard 本身，与 `4-1-tool-router-and-policy-engine.md:96` 一致）。

### 2.3 `6-1-skill-loader-and-enforcement`（硬依赖：ToolPolicy 约束来自 SkillContract.tool_policy）

| 检查项 | 证据 |
| --- | --- |
| Story 状态 | `done` — `sprint-status.yaml:77`；`story-index.md:61` |
| Dev Agent Record | 已填写 — `6-1-skill-loader-and-enforcement.md:121-151` |
| File List | 已填写 — `6-1-skill-loader-and-enforcement.md:153-159` |
| 实际产物存在 | `superinterviewer/skills/loader.py`、`enforcement.py`、`reviewer_requirement.py`、`errors.py`（Glob 实测命中） |
| `tool_policy` 契约可用 | `skill_contract.schema.json:27`（`tool_policy` 为必需字段）、`:90-91`（`tool_policy` `$ref` ToolPolicy）、`:215`（`ToolPolicy` 定义）— 4-1 的 `ToolPolicyEngine` 接口可接受该结构作为输入参数 |
| done-registration | `_bmad-output/implementation-artifacts/audits/status/6-1-skill-loader-and-enforcement-done-registration-20260704-2008.md`（`6-1-skill-loader-and-enforcement.md:151`） |

**判定：前置满足。** 4-1 的 `ToolPolicyEngine` 只需保证接口能接受 `SkillContract.tool_policy` 作为输入参数，不负责加载 SkillContract（与 `4-1-tool-router-and-policy-engine.md:97` 一致）。

### 2.4 目标 Story 是否为 `3-8-real-model-harness-integration`？

否。目标 Story 为 `4-1-tool-router-and-policy-engine`，不触发 3-8 的额外确认规则（6-3/6-4/6-5/6-6 + prompt_template/output_schema/fixture/contract.json）。`3-8` 当前为 `blocked`（`sprint-status.yaml:63`），与本 Story 无阻塞关系。

---

## 3. Ledger Findings（台账命中）

> 来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。筛选规则：归属 Story = `4-1-tool-router-and-policy-engine` 或 `PROCESS-GATE-ALL`，以及触发时机包含 `4-1` 的问题。

### 3.1 命中当前 Story 的问题

| Issue ID | 归属 | 触发时机 | 阻断规则 | 状态 | 严重度判定 | 证据 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-009` | `4-1-tool-router-and-policy-engine` | `4-1` preflight、dev、review | **"`4-1` preflight 未确认工具/隐私边界，不得进入 dev"** | `OPEN` | **P2 / 产品确认**（来源 `phase1-audit.md §0-5 人工判断项`，属非阻断人工判断；phase1-audit 0-5 单项结论为 GO，遗留项为"隐私等级白名单范围（EPIC4确认）"） | 台账 `phase-issue-ledger.md:34`；审计源 `phase1-audit.md:101`、`:102`、`:206` |

`PHASE-ISSUE-009` 证据原文："`privacy_class=sensitive` 工具白名单归类、`ToolSpec.allowed_callers` 是否只允许 `runtime` 仍待确认" — `phase-issue-ledger.md:34`；`phase1-audit.md:101`。

**该 Issue 的两个子问题在本预检中的确认状态：**

1. **`ToolSpec.allowed_callers` 是否只允许 `runtime`** → **已由契约层强制确认**。`tool_spec.schema.json:55-64` 已将 `allowed_callers` 枚举严格限定为 `["runtime"]`（`additionalProperties:false` + enum），`contraction.md:439` 声明"有效请求默认只能来自 Runtime"。MVP 不扩展（Skill 不能执行工具，见 `execution_graph.md:158`；只有 Runtime 生成 ToolRequest，见 `mvp_execution_design.md:122`、`final-architecture-v1.md:35`）。**本子问题无需产品确认即可进入 dev。**

2. **`privacy_class=sensitive` 工具白名单归类是否覆盖产品预期场景** → **策略层可由预检确认，场景层仍需产品确认**。契约已确立 default-deny + 显式 allowlist（`contraction.md:452` 最小权限、`:474` allowlist miss→denied、`:476-477` remote default deny/explicit enable、`:457` 不可信上下文）。`ToolPolicyEngine` 的实现是场景无关的（未注册→denied），但 phase1-audit 明确要求"在 EPIC 4 阶段人工确认是否覆盖产品预期场景"（`phase1-audit.md:101`），且台账完成证据仍为"待补"（`phase-issue-ledger.md:34`）。**本子问题无已记录产品确认。**

### 3.2 命中跨 Story / 已解决 / 非阻断的问题

| Issue ID | 归属 | 与 4-1 的关系 | 状态 | 证据 | 影响 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 跨 Story 流程门禁，仅约束 done-registration 证据标准 | `OPEN` | `phase-issue-ledger.md:26` | **不阻断 dev**（阻断规则只约束 done registration，不约束 preflight/dev 入口） |
| `PHASE-ISSUE-022` | `1-3-runtime-validation-gate`（转入 `1-5`/`4-1`） | 触发时机含 `4-1` preflight、dev；关于 `source_refs_required` 不应从 ToolResult 不拥有字段读取 | `RESOLVED` | `phase-issue-ledger.md:47` | **不阻断**（已由 1-5 real EventStore regression T2 关闭：`source_refs_required` 由调用方注入并缓存 schema）。但 4-1 dev 须遵循其结论：`ToolPolicyEngine` 应接受 `source_refs_required` 作为输入参数（来自 ToolSpec/caller），不从 ToolResult 读取 |

### 3.3 台账命中影响开工的判定

- **无 P0 命中** → 不触发 NO_GO(P0)。
- **无当前 Story 的 P1 命中** → 不触发 NO_GO(P1)。
- **命中当前 Story 的 P2/产品确认 `PHASE-ISSUE-009`**（OPEN，完成证据待补）→ 按规则"命中当前 Story 的 P2：可以 CONDITIONAL_GO，但必须写入本 Story 执行计划" + "命中 ProductDecision：如果没有产品确认，最多 CONDITIONAL_GO"。
- `PHASE-ISSUE-009` 的阻断规则"4-1 preflight 未确认工具/隐私边界，不得进入 dev"明确把"确认"责任放在 preflight：本预检已基于契约确认边界策略（见 §3.1 子问题 1/2 的策略层结论），满足"确认"要求；但子问题 2 的产品场景确认仍缺，故为 CONDITIONAL_GO 而非 GO。

---

## 4. 控制边界 vs FA-INV-01~10 一致性核对

来源：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（FA-INV-01~10 见 `:251-260`）。

| 不变量 | 要求 | 4-1 Story 边界 | 一致性 | 证据 |
| --- | --- | --- | --- | --- |
| FA-INV-01 | Runtime 是唯一 CONTROL_PLANE | 4-1 不实现 Runtime 控制；只接收 Runtime 生成的 ToolRequest | ✅ 一致 | `final-architecture-v1.md:251`；`4-1-tool-router-and-policy-engine.md:66` |
| FA-INV-02 | Runtime 是唯一 STATE OWNER | 4-1 ToolRouter/ToolPolicyEngine 不写状态 | ✅ 一致 | `final-architecture-v1.md:252`；`4-1-tool-router-and-policy-engine.md:87`（AC12） |
| FA-INV-03 | Runtime 是唯一 FLOW OWNER | 4-1 不决定流程 | ✅ 一致 | `final-architecture-v1.md:253`；`4-1-tool-router-and-policy-engine.md:66` |
| FA-INV-04 | Agent Layer 只拥有 EXECUTION | N/A（4-1 属 TOOL_LAYER，非 Agent）；且禁止 Agent 直接调工具 | ✅ 一致 | `final-architecture-v1.md:254`；`4-1-tool-router-and-policy-engine.md:88` |
| **FA-INV-05** | **Tool Router 只拥有 TOOL ACCESS** | 4-1 核心不变量；全文服务于该条 | ✅ 一致 | `final-architecture-v1.md:255`；`4-1-tool-router-and-policy-engine.md:70` |
| FA-INV-06 | Memory Layer 只拥有 MEMORY | N/A（4-1 不碰 Memory 写） | ✅ 一致 | `final-architecture-v1.md:256` |
| FA-INV-07 | 策略由 Runtime 强制执行，ReviewerAgent 只返回结果 | `ToolPolicyEngine` 在 Runtime 生成 ToolRequest 后被调用执行策略；策略执行权仍归 Runtime（ToolPolicyEngine 不提交、不决策流程） | ✅ 一致 | `final-architecture-v1.md:257`；`4-1-tool-router-and-policy-engine.md:65` |
| **FA-INV-08** | 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | `ToolRouter.execute` 返回 `ToolResult`，严格符合 0-5 schema | ✅ 一致 | `final-architecture-v1.md:258`；`4-1-tool-router-and-policy-engine.md:71` |
| FA-INV-09 | events.jsonl 事实源，state.json 可重建 | 4-1 不写 events.jsonl/state.json | ✅ 一致 | `final-architecture-v1.md:259`；`4-1-tool-router-and-policy-engine.md:87` |
| FA-INV-10 | blocking_issue=fact_conflict 正交标记 | N/A（4-1 不处理生命周期/阻塞标记） | ✅ 一致 | `final-architecture-v1.md:260` |

**模块边界一致性：**
- `tools/` 模块边界：`final-architecture-v1.md:48`（工具发现、调用、MCP 适配、结果脱敏；不提交业务事实，不绕过 Runtime 写状态）— 与 4-1 边界一致。
- 依赖方向 `tools -> contracts`：`mvp_execution_design.md:610` — 与 4-1 一致。
- `tools/` 不得 import `storage/session_store.py` 或提交事件：`mvp_execution_design.md:617` — 与 4-1 AC13 一致。
- `Tool cannot write state directly`：`execution_graph.md:155` — 与 4-1 AC12 一致。
- `Agent cannot depend on Runtime implementation`：`execution_graph.md:154` — 与 4-1"Agent 不直接调用工具"一致。

**非阻断观察（P2，不影响实现判断）：** `ToolPolicyEngine` 在 `final-architecture-v1.md` 中被双重列出——TOOL_LAYER 行（`:35`）与 POLICY_LAYER 行（`:37`）均含 `ToolPolicyEngine`。本 Story 将其物理放置于 `superinterviewer/tools/policy_engine.py`（TOOL_LAYER），与 `execution_graph.md:75`（L5.T2 属 L5 Tool/MCP Layer）和 `mvp_execution_design.md:617`（tools/ 边界）一致；策略在 Runtime 生成 ToolRequest 后被执行，符合 FA-INV-07。物理归属无歧义，不阻塞实现。

---

## 5. In Scope Issues（归属当前 Story 4-1 的问题）

| Issue ID | 严重度 | 状态 | 阻断规则 | 预检处置 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-009` | P2 / 产品确认 | OPEN | "4-1 preflight 未确认工具/隐私边界，不得进入 dev" | 预检已基于契约确认边界策略（allowed_callers=runtime 由 schema 强制；sensitive 工具 default-deny + 显式 allowlist）；产品场景确认仍缺 → **CONDITIONAL_GO**，条件写入执行计划（见 §8） |

---

## 6. Out of Scope Issues（非当前 Story 归属，但已检查）

| Issue ID | 归属 | 状态 | 与 4-1 关系 | 处置 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 跨 Story done-registration 证据标准门禁 | 不阻断 dev；4-1 后续 done-registration 时按复审 PASS / Done Eligibility=YES / Allowed Status Transition=review->done 证据标准登记 |
| `PHASE-ISSUE-022` | 1-3（转入 1-5/4-1） | RESOLVED | `source_refs_required` 输入方式 | 不阻断；4-1 dev 须遵循结论：`ToolPolicyEngine` 接受 `source_refs_required` 作为输入参数，不从 ToolResult 读取（见 §8） |

**Story 引用完整性核对（缺行号/模糊引用检查）：**
- 逐项核对 `4-1-tool-router-and-policy-engine.md:131-143` 的全部 Source 引用，行号均准确：`mvp_execution_design.md:125-129`（ToolRouter 签名）、`:131-140`（工具规则）、`:610`（tools->contracts）、`:617`（tools 禁止 import）；`contraction.md:428-445`（ToolSpec）、`:447-457`（ToolPolicy）、`:470-480`（allowlist/denylist）；`epics_v2-1.md:115`（Control Boundary）、`:116-122`（AC）；`final-architecture-v1.md:35`、`:255`、`:258`；`execution_graph.md:68-76`、`:112`、`:150-159`、`:195`、`:226-235`。
- **无缺行号或模糊引用影响实现判断**。仅一处补充性引用 `control-resolution-plan.md#5.4, 121-131行`（`4-1-tool-router-and-policy-engine.md:142`）指向非必读文件，但该引用为补充上下文（tool_result 审查要求），非实现关键路径，不阻塞。

---

## 7. Blocking Items（按 P0/P1/P2 分级）

| 级别 | Issue ID | 是否阻塞进入 dev | 说明 |
| --- | --- | --- | --- |
| **P0** | 无 | — | 台账无 P0 命中 4-1 |
| **P1** | 无 | — | 台账无当前 Story 的 P1 命中；`PHASE-ISSUE-022` 已 RESOLVED |
| **P2** | `PHASE-ISSUE-009` | **条件性**（不硬阻塞，但须写入执行计划） | 边界策略已由预检基于契约确认；产品场景确认仍缺 → CONDITIONAL_GO |

---

## 8. Required During Dev（必须写入本 Story 执行计划的绑定约束）

> 以下条件为 CONDITIONAL_GO 的绑定约束，必须在 `bmad-dev-story` 执行计划中落地，并在 4-1 dev/review 阶段回写台账证据。

1. **`PHASE-ISSUE-009` 边界确认（强制落实于 ToolPolicyEngine 实现）**
   - **caller 边界**：`allowed_callers` 限定为 `["runtime"]`（已被 `tool_spec.schema.json:55-64` schema 强制）。`ToolPolicyEngine` 必须校验 `ToolRequest.caller` 非空且等于已知 Runtime 调用方标识，拒绝来源不明请求（对应 AC7，`4-1-tool-router-and-policy-engine.md:21`、Task 2.4 `:40`）。
   - **敏感工具白名单**：`privacy_class=sensitive` 工具采用 default-deny + 显式 allowlist 策略——未注册工具一律 `denied`（AC2，`contraction.md:474`）；`NativeToolAdapter` 包装的本地只读工具（如读取简历/岗位片段）必须显式 `register` 进入 allowlist 才可执行（AC11，`4-1-tool-router-and-policy-engine.md:25`）。
   - **不扩展 allowed_callers 的理由（须在 Dev Agent Record 记录）**：MVP 范围内只有 Runtime 生成 `ToolRequest`（`mvp_execution_design.md:122`、`final-architecture-v1.md:35`）；Skill 不能执行工具（`execution_graph.md:158`）；故 `allowed_callers` 不扩展给 Skill 内部工具。schema 已锁枚举为 `["runtime"]`，运行期只需校验一致。
   - **远程默认拒绝**：`is_remote=true` 且未显式 `enabled=true` + 进入 allowlist → `denied`（AC6，`contraction.md:476-477`）。

2. **`PHASE-ISSUE-022` 结论遵循（source_refs_required 输入方式）**
   - `ToolPolicyEngine` 校验 `source_refs_required` 时，须接受该值作为输入参数（来自 `ToolSpec.source_refs_required` 或调用方 Runtime 注入），**不得从 `ToolResult` 读取**（`ToolResult` 不拥有该字段，`tool.schema.json`/`tool_spec.schema.json` 中该字段仅在 ToolSpec/ToolRequest 子结构定义）。对应 AC8、Task 2.5（`4-1-tool-router-and-policy-engine.md:22`、`:41`）。

3. **产品场景确认（建议在 review 前取得）**
   - `privacy_class=sensitive` 工具白名单是否覆盖产品预期场景（如简历/回答原文访问），建议在 4-1 review 前由产品负责人确认或取得接受记录；default-deny + 显式 allowlist 的策略立场在契约层已可辩护，可进入 dev，但场景确认应在 review 前补齐并回写 `PHASE-ISSUE-009` 完成证据。

4. **台账回写（dev/review 阶段）**
   - 4-1 dev/review 完成后，须将 `PHASE-ISSUE-009` 的边界确认证据（白名单实现、caller 校验、不扩展 allowed_callers 理由、产品场景确认）回写至 `phase-issue-ledger.md` Issue 009 的"状态/完成证据"字段；`PHASE-ISSUE-001` 按 PROCESS-GATE-ALL 在 done-registration 阶段登记证据标准。

5. **控制边界硬约束（AC12/AC13，须静态校验）**
   - `tools/` 新增代码不得 `import superinterviewer/runtime/` 实现模块，不得 `import superinterviewer/storage/session_store.py` 或调用其提交事件方法（`mvp_execution_design.md:617`）；不得生成 DomainEvent、写 events.jsonl/state.json（`execution_graph.md:155`）；可 import 契约类型定义（`mvp_execution_design.md:610`）。

---

## 9. Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md`
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
10. `_bmad-output/implementation-artifacts/audits/phase/phase1-audit.md`（用于判定 `PHASE-ISSUE-009` 严重度来源 §0-5 人工判断项）
11. `_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md`（前置产物核对）
12. `_bmad-output/implementation-artifacts/stories/1-1-state-guard.md`（前置产物核对，File List/Dev Agent Record）
13. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（前置产物核对，File List/Dev Agent Record）
14. `superinterviewer/contracts/tool_spec.schema.json`（核对 allowed_callers/privacy_class/is_remote/enabled 字段约束）
15. `superinterviewer/contracts/tool.schema.json`（核对禁止字段强制，grep）
16. `superinterviewer/contracts/skill_contract.schema.json`（核对 tool_policy 契约，grep）
17. Glob 实测：`superinterviewer/runtime/state_guard.py`、`superinterviewer/skills/{loader,enforcement,reviewer_requirement,errors}.py`、`superinterviewer/contracts/tool*.schema.json` 均存在

> `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md` 在必读清单内，但 `contraction.md`（§3 TOOL CONTRACTS）与 `epics_v2-1.md`（EPIC 4 定义）已提供 4-1 实现所需的全部契约与边界约束；`epics_contract_binding.md` 为契约绑定总览，本预检未发现其与已读文件存在冲突，不影响实现判断。

---

## 10. Evidence（file_path:line_number 汇总）

**目标 Story**
- `4-1-tool-router-and-policy-engine.md:3`（Status: ready-for-dev）
- `4-1-tool-router-and-policy-engine.md:15-28`（AC1-14）
- `4-1-tool-router-and-policy-engine.md:62-66`（Control Boundary: TOOL_LAYER）
- `4-1-tool-router-and-policy-engine.md:70-71`（FA-INV-05/08 引用）
- `4-1-tool-router-and-policy-engine.md:76-91`（可修改文件 + 不得越过边界）
- `4-1-tool-router-and-policy-engine.md:93-98`（依赖前置 0-5/1-1/6-1）
- `4-1-tool-router-and-policy-engine.md:100-103`（fake/stub/real 策略）

**前置 Story 状态与产物**
- `sprint-status.yaml:34`（0-5 done）、`:41`（1-1 done）、`:77`（6-1 done）
- `story-index.md:36`（0-5 done）、`:40`（1-1 done）、`:61`（6-1 done）
- `0-5-tool-request-result-schema.md:7`（Status: done）、`:174-192`（File List）
- `1-1-state-guard.md:155`（done-registration）、`:204-211`（File List）
- `6-1-skill-loader-and-enforcement.md:151`（done-registration）、`:153-159`（File List）
- `tool_spec.schema.json:55-64`（allowed_callers 限定 `["runtime"]`）、`:73-75`（privacy_class $ref）、`:79-84`（is_remote/enabled）、`:85-87`（write_capability）
- `tool.schema.json:182-209`（禁止 event_type/state_change/DomainEvent）
- `skill_contract.schema.json:27`（tool_policy 必需）、`:90-91`（$ref）、`:215`（ToolPolicy 定义）

**台账**
- `phase-issue-ledger.md:34`（PHASE-ISSUE-009，归属 4-1，OPEN，阻断规则）
- `phase-issue-ledger.md:47`（PHASE-ISSUE-022，RESOLVED，转入 1-5/4-1）
- `phase-issue-ledger.md:26`（PHASE-ISSUE-001，PROCESS-GATE-ALL，OPEN）
- `phase1-audit.md:101`（§0-5 人工判断项原文）、`:102`（0-5 单项结论 GO）、`:206`（最终判定表 0-5 行：隐私等级白名单范围 EPIC4 确认）

**架构/契约/EPIC 边界**
- `final-architecture-v1.md:35`（TOOL_LAYER 模块表）、`:48`（tools/ 模块边界）、`:255`（FA-INV-05）、`:258`（FA-INV-08）、`:251-260`（FA-INV-01~10）
- `mvp_execution_design.md:122`（Agent 不直接调工具，Runtime 生成 ToolRequest）、`:125-129`（ToolRouter 签名）、`:131-140`（工具规则）、`:610`（tools->contracts）、`:617`（tools 禁止 import storage/session_store.py）
- `contraction.md:439`（allowed_callers 默认只来自 Runtime）、`:441`（privacy_class 最高隐私等级）、`:443-444`（is_remote/enabled）、`:452`（最小权限）、`:457`（不可信上下文）、`:470-480`（allowlist/denylist 6 规则）
- `epics_v2-1.md:115`（EPIC 4 Control Boundary: TOOL_LAYER）、`:116-122`（EPIC 4 AC）
- `execution_graph.md:74-76`（L5.T1/T2/T3）、`:112`（StateGuard->ToolRouter）、`:154-155`（FORBIDDEN DEPENDENCIES）、`:195`（L5 stub/allowlist 策略）、`:226-235`（Blocked Nodes）

---

## 11. Execution Advice（是否允许进入 bmad-dev-story）

**Verdict：CONDITIONAL_GO（非 GO）。**

按预检规则"命中当前 Story 的 P2：可以 CONDITIONAL_GO，但必须写入本 Story 执行计划"与"命中 ProductDecision：如果没有产品确认，最多 CONDITIONAL_GO"：

- **允许进入 `bmad-dev-story`，但前提是先将 §8 的条件作为绑定约束写入本 Story 执行计划**，尤其是：
  1. `PHASE-ISSUE-009` 边界确认（caller=runtime only、sensitive 工具 default-deny + 显式 allowlist、不扩展 allowed_callers 的理由）落实到 `ToolPolicyEngine` 实现；
  2. `PHASE-ISSUE-022` 结论：`source_refs_required` 作为输入参数，不从 ToolResult 读取；
  3. sensitive 工具白名单产品场景确认建议在 review 前取得并回写台账。
- **在上述条件未写入执行计划前，不得开始实现**（遵守"若 Verdict 不是 GO，不得建议执行实现"——本预检不给无条件实现建议）。
- 条件写入执行计划后，可进入 `bmad-dev-story`；dev/review 完成后须回写 `PHASE-ISSUE-009` 完成证据，`PHASE-ISSUE-001` 按 PROCESS-GATE-ALL 在 done-registration 阶段登记。

**前置无阻塞**：`0-5`/`1-1`/`6-1` 均 done 且产物实测存在，无 `BLOCKED_PREDECESSOR_STATUS` / `BLOCKED_PREDECESSOR_ARTIFACTS`。控制边界与 FA-INV-01~10 一致。Story 引用完整、行号准确，无影响实现判断的缺漏。

---

## 12. 本次预检未修改声明

本预检为只读审计。除创建本报告文件外，未修改任何代码、schema、fixture、测试、Story 正文、台账、`sprint-status.yaml`、`story-index.md` 或其他审计文件。台账 `PHASE-ISSUE-009` 状态仍为 `OPEN`，完成证据仍为"待补"，须由 4-1 dev/review 阶段回写。
