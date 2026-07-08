---
review_for: 4-1-tool-router-and-policy-engine
audit_mode: read-only
created: 2026-07-07 21:43
auditor: bmad-code-review
workspace: D:\Code\SuperInterviewer
baseline_commit: 94d6e38bf77018deb7433985250f86fdae528d5a
---

# Story 4-1 Code Review（ToolRouter + ToolPolicyEngine）

> 本次审计为只读。除本报告文件外，未修改任何代码、schema、fixture、测试、Story 正文、台账、`sprint-status.yaml`、`story-index.md` 或其他审计文件。
> 所有证据格式为 `file_path:line_number`。判定依据为本 Story 的 AC、Tasks、Dev Notes、File List、Dev Agent Record，以及 `final-architecture-v1.md` FA-INV-01~10、`contraction.md` TOOL CONTRACTS、`mvp_execution_design.md` Tool Interface、`execution_graph.md` 边界与台账。

---

## Verdict：CHANGES_REQUESTED

## Done Eligibility：NO

## Done Blockers

- `BLOCKED_P1_TOOL_RESULT_ERROR_FIELD_TYPE`（见 P1-1）

---

## 0. 结论速览

| 项 | 值 |
| --- | --- |
| Story | `4-1-tool-router-and-policy-engine` |
| Story 正文状态 | `review`（`4-1-tool-router-and-policy-engine.md:7`） |
| sprint-status.yaml | `review`（`sprint-status.yaml:67`） |
| 控制边界 | TOOL_LAYER |
| 前置依赖 | `0-5`（done）、`1-1`（done）、`6-1`（done）—— 产物实测存在，接口匹配 |
| 命中台账（当前 Story） | `PHASE-ISSUE-009`（OPEN，归属 4-1） |
| 命中台账（跨 Story / 已解决） | `PHASE-ISSUE-001`（PROCESS-GATE-ALL）、`PHASE-ISSUE-022`（RESOLVED，4-1 须遵循） |
| P0 Count | 0 |
| P1 Count | 1 |
| P2 Count | 7（全部已登记、已分类） |
| 测试证据 | 聚焦 11/11 OK；全量 247/247 OK；`contracts.validate` ok；`compileall` clean |
| 是否允许状态进入 done | **否**（P1 未修复） |

实现整体结构正确、边界守得住、14 条 AC 的行为层面基本落地，测试通过。但存在 1 条 P1：`ToolRouter.execute` 合成的 `denied`/`error` 结果把 `ToolResult.error` 写成字符串（如 `"allowlist_miss"`、`"native_tool_error"`），违反 0-5 权威 schema `tool.schema.json:167-172`（`error` 必须为 `object|null`）与本 Story 对 `FA-INV-08` 的绑定解释（`4-1-tool-router-and-policy-engine.md:75`「ToolRouter.execute 的返回值必须严格符合 0-5 定义的 ToolResult schema」）。该缺陷在所有 `denied`/`error` 路径恒成立，当前运行期校验器未捕获（latent），但属绑定不变量违反，不得放行。

---

## P0：必须阻塞 done 的问题

无。

---

## P1：必须修复后才能 done 的问题

### P1-1：`ToolResult.error` 字段类型违反 0-5 schema 契约（FA-INV-08 绑定）

- **问题**：`ToolRouter.execute` 在 allowlist miss、policy denied、adapter 异常、禁止字段、`source_refs_required` 降级等所有 `denied`/`error` 分支，通过 `_base_result` 把 `error` 字段写成**字符串**错误码。
  - `superinterviewer/tools/router.py:83`：`"error": error`，其中 `error` 为 `str`（来自 `_denied_result(request, "allowlist_miss")` `router.py:65-66`、`_error_result(request, "native_tool_error")` `router.py:69-70` 等）。
  - 0-5 权威 schema：`superinterviewer/contracts/tool.schema.json:167-172` 规定 `error` 为 `{"type": ["object", "null"]}`。
  - 0-5 权威 fixture：`superinterviewer/contracts/fixtures/tool_result/valid.json:23` 为 `"error": null`。
  - 测试将字符串 `error` 固化为预期：`tests/test_tool_router_and_policy_engine.py:169` `self.assertEqual("native_tool_error", result["error"])`。
- **违反的绑定**：
  - `FA-INV-08` 绑定解释：`4-1-tool-router-and-policy-engine.md:75`「ToolRouter.execute 的返回值必须严格符合 0-5 定义的 ToolResult schema」。
  - AC4 的 schema 一致性框架：`4-1-tool-router-and-policy-engine.md:22`「复用 0-5 已定义的 schema 约束，本 Story 在运行期实现该约束的强制执行」。
- **影响**：`ok` 路径合规（`native_adapter.py:57` `error: None`），但所有 `denied`/`error` 结果不合规。当前运行期校验器 `RuntimeValidationGate.validate_tool_result`（`superinterviewer/runtime/validation_gate.py:126-138`）委托 `validate_tool_result_contract`（`superinterviewer/contracts/tool_validate.py:119-142`），后者**不检查 `error` 字段类型**（仅查禁止字段、`data` 为对象、`warnings`、`source_refs`），故当前不抛错（latent）。但任何按 JSON schema 严格校验 `ToolResult` 的下游消费者（含未来 Runtime 集成）会拒绝这些 `denied`/`error` 结果。
- **为什么是 P1 而非 P2**：本 Story 的核心交付物就是「产出 schema 合规的 `ToolResult`」，且 Story 明确把「严格符合 0-5 schema」绑定到核心不变量 `FA-INV-08`。`denied`/`error` 路径恒不合规，是可验证、恒成立的契约违反，不是「可后续处理」的清洁度问题。审计规则要求「不得因为实现看起来合理就放行」——字符串错误码看起来合理，但违反绑定 schema。
- **failure scenario**：Runtime 调用 `ToolRouter.execute(unregistered_tool_request)` → `router.py:43-45` 返回 `_denied_result(..., "allowlist_miss")` → `result["error"] == "allowlist_miss"`（字符串）→ 对该结果按 `tool.schema.json` 校验失败（`error` 期望 `object|null`，实际 `string`）。

---

## P2：可后续处理但需记录的问题

- **P2-1**：`story-index.md` 状态快照滞后。表格仍标 `ready-for-dev`（`story-index.md:57`），总览仍写 `Status = review | 0`（`story-index.md:16`）；Story 正文（`review`）与 `sprint-status.yaml`（`review`）已一致。索引自述为投影（`story-index.md:18`）。
- **P2-2**：AC5（写入型工具只经 Runtime store operation 路径）无显式测试；`ToolPolicyEngine`/`ToolRouter` 未对 `write_capability=true` 工具做专门护栏（默认 adapter 只读，未注册写入工具，store operation 路径按 Story 明确属范围外 `4-1-tool-router-and-policy-engine.md:23`）。AC5 要求的「ToolRouter 自身不提交事实」已满足，缺的是覆盖与潜在护栏。
- **P2-3**：AC10（不可信上下文）无显式行为测试。性质由构造保证：`ToolPolicyEngine.evaluate(request, spec)`（`policy_engine.py:32-55`）从不读取 `ToolResult.data`，策略不被工具输出影响。
- **P2-4**：AC11 默认本地读工具 `read_resume_fragment`/`read_job_fragment`（`native_adapter.py:29-41`）无端到端测试（测试统一注入 `"read_session_events"` handler，如 `tests/test_tool_router_and_policy_engine.py:73`）；其 `source_refs[].path` 指向不存在的 `superinterviewer/tools/fixtures/{label}.json`（`native_adapter.py:67`，该目录不存在）。Dev Notes 称 NativeToolAdapter「可以是最小化的真实实现（真实读取本地测试 fixture 文件）」（`4-1-tool-router-and-policy-engine.md:106`），实现实为合成 source_refs，未读文件。「可以」为允许性表述，不构成硬违反，但路径虚构为数据质量瑕疵。
- **P2-5**：`_resource_ids_allowed` 仅对 `scope_type == "current_session"` 校验 `resource_ids` 与 `session_id` 一致（`policy_engine.py:80-87`），其他 scope_type 直接返回 `True`。MVP 仅使用 `current_session`（`tool_spec/valid.json:16-18`），其他 scope_type 会在 `scope_type not in allowed_scopes` 处被拒（`policy_engine.py:75`），故当前无实际绕过；属未来多 scope 类型下的潜在契约缺口。
- **P2-6**：`superinterviewer/tools/` 缺 `__init__.py`（namespace package）。与 `contracts/`、`skills/`（均 done、均无 `__init__.py`）一致，但与 `runtime/`/`storage/`/`context/`/`agents/`（均有 `__init__.py`）不一致。`agents/__init__.py` 曾由 `PHASE-ISSUE-028` 专门补齐。测试通过，非阻断。
- **P2-7**：合成的 `denied`/`error` 结果绕过 `validate_tool_result`（`router.py:43-45` 在 `policy_engine.evaluate` 之前短路 allowlist miss）。对结构非法的 allowlist-miss 请求，`request_id`/`created_at` 可能为空字符串（`router.py:77,85`），违反 schema `minLength: 1`（`tool.schema.json:136-139,177-180`）。仅在请求畸形时触发（Runtime 预期发送合法 `ToolRequest`），属 P1-1 同一根因（合成结果未保证 schema 合规）的次要、条件性表现。

---

## P2 Disposition

| P2 | 分类 | 理由 |
| --- | --- | --- |
| P2-1（story-index 快照滞后） | `fix-during-status-registration` | Story 正文与 `sprint-status.yaml` 均为 `review` 且一致；索引自述为投影（`story-index.md:18`），仅状态快照滞后，不影响真实执行门禁。按硬性规则，此类必须归 `fix-during-status-registration`，不得归 `fix-before-next-story`。 |
| P2-2（AC5 写入工具覆盖/护栏缺） | `defer` | AC5 要求的「ToolRouter 自身不提交事实」已满足；store operation 路径明确属本 Story 范围外（`4-1-tool-router-and-policy-engine.md:23`）。写入工具护栏属未来 store-operation Story 职责，不影响 4-2 开工预检、前置产物路径、接口契约或测试证据。 |
| P2-3（AC10 不可信上下文无显式测试） | `defer` | 性质由 `evaluate(request, spec)` 签名构造保证，不读 `ToolResult.data`；行为测试将冗余。不影响后续 Story。 |
| P2-4（默认读工具未端到端测试 + 虚构 path） | `defer` | `source_refs` 非空（AC8 满足）；默认 handler 为可选最小实现；虚构 path 为数据质量瑕疵，不触边界、不影响 4-2（4-2 复用 `ToolPolicyEngine`/`ToolRouter`，不复用这两个读 handler）。 |
| P2-5（resource_ids 仅校验 current_session） | `defer` | MVP 仅 `current_session`，其他 scope_type 在 scope_type 校验处被拒，无实际绕过；多 scope 类型为未来契约扩展点。 |
| P2-6（tools/ 缺 `__init__.py`） | `defer` | namespace package 可工作，测试通过；与 `contracts/`/`skills/` 先例一致；非阻断清洁度问题。 |
| P2-7（合成结果畸形请求下 request_id/created_at 可空） | `defer` | 仅条件性触发（请求畸形），Runtime 预期发送合法 `ToolRequest`；与 P1-1 同根因，P1-1 修复时一并处理即可。 |

> 所有 P2 已登记、已分类为允许的五类之一。无未分类 P2，不触发 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。但因存在 P1-1，`Done Eligibility` 仍为 `NO`（P2 合规不能抵消 P1）。

---

## AC Trace Matrix

| AC | 要求 | 代码证据 | 测试证据 | 判定 |
| --- | --- | --- | --- | --- |
| AC1 | 接口签名与 `mvp_execution_design.md:125-129` 一致 | `router.py:32`（register）、`:38`（list_allowed）、`:41`（execute）；签名与 `mvp_execution_design.md:125-129` 逐字一致 | `tests/...:63-67`（router_with/register）、`:194`（list_allowed 调用） | PASS |
| AC2 | allowlist miss → denied，不执行底层工具 | `router.py:43-45`（spec None 短路）、`policy_engine.py:41-42`（tool_name 不匹配） | `tests/...:83-93` 断言 `calls == []`（adapter 未被调用） | PASS |
| AC3 | scope 缺失/越界 → denied | `policy_engine.py:70-77`（scope None/scope_type 缺失或越界）、`:80-87`（current_session resource_id 不匹配） | `tests/...:95-105`（scope 越界）、`:107-120`（resource_id 不匹配） | PASS（注 P2-5：resource_ids 仅校验 current_session） |
| AC4 | ToolResult 永不含 event_type/state_change/DomainEvent | `router.py:56-57,94-101`（递归扫描）、`tool_validate.py:130-132,16`（禁止字段集合） | `tests/...:172-184`（嵌套禁止键被拒） | PASS（AC4 显式要求=禁止字段，已满足；error 字段类型属 P1-1，非 AC4 显式范围） |
| AC5 | 写入型工具只经 Runtime store operation；ToolRouter 自身不提交事实 | 无持久化调用；默认 adapter 只读 `native_adapter.py:29-41`；store operation 明确范围外 | 无显式测试 | PASS（行为满足；覆盖缺口见 P2-2） |
| AC6 | 远程 MCP 默认拒绝 | `policy_engine.py:43-44`（is_remote=true 且 enabled!=true → denied） | `tests/...:122-133` | PASS |
| AC7 | 状态先行 + caller 合法性校验 | `policy_engine.py:47-48`（caller not in allowed_callers）、`tool_validate.py:97-98`（caller must be runtime）、`tool_spec.schema.json:55-64`（allowed_callers 枚举锁 runtime） | `tests/...:135-145`（unknown caller 被拒） | PASS |
| AC8 | 来源绑定：ok 必有 source_refs；required 缺失降级 | `router.py:60-61`（ok + required + 空 source_refs → denied）、`policy_engine.py:66-67`（requires_source_refs 从 request/spec 读） | `tests/...:147-155` | PASS（遵循 `PHASE-ISSUE-022`：从输入读，不从 ToolResult 读） |
| AC9 | 脱敏日志：error/日志不含完整简历/回答/故事正文 | `router.py:53-54`（NativeToolError → error="native_tool_error"）、`:83-84`（privacy_summary）；无 `logging`/`print`（grep 无命中） | `tests/...:157-170` 断言 `"full resume body"` 不泄漏 | PASS（内容脱敏满足；error 字段类型属 P1-1，非内容问题） |
| AC10 | 不可信上下文：工具输出不得改变策略判定 | `policy_engine.py:32-55` `evaluate(request, spec)` 从不读 `ToolResult.data` | 无显式测试（构造保证） | PASS（构造满足；覆盖缺口见 P2-3） |
| AC11 | 本地可信工具注册 + list_allowed 过滤 | `router.py:32-36`（register）、`:38-39`（list_allowed）、`native_adapter.py:29-41`（默认 read_resume_fragment/read_job_fragment） | `tests/...:63-67`（register）、`:186-197`（list_allowed 过滤） | PASS（register/list_allowed 测试充分；默认读 handler 未端到端测试见 P2-4） |
| AC12 | 不生成 DomainEvent、不写 events.jsonl/state.json | 代码无相关调用；grep `tools/` 无命中 | `tests/...:201-218`（边界扫描测试） | PASS |
| AC13 | 无 storage/runtime 实现 import | 仅 import `superinterviewer.contracts.tool_validate`、`superinterviewer.tools.*`、stdlib；grep 无命中 | `tests/...:201-218` | PASS |
| AC14 | 单测覆盖 AC2-13（成功 + 4 类失败路径） | 11 个测试 | `tests/...:70-218` | PASS（5 类必测路径齐全；AC5/AC10/部分 AC11 覆盖缺口见 P2-2/P2-3/P2-4） |

> 14 条 AC 在行为层面均 PASS。P1-1 不属任何单条 AC 的显式文本，而属 Story 对 `FA-INV-08` 的绑定解释（`4-1-tool-router-and-policy-engine.md:75`「严格符合 0-5 schema」）与 AC4 的 schema 一致性框架。

---

## Boundary Check

### FA-INV-01~10（`final-architecture-v1.md:251-260`）

| 不变量 | 要求 | 4-1 实现 | 判定 |
| --- | --- | --- | --- |
| FA-INV-01 | Runtime 是唯一 CONTROL_PLANE | 4-1 不实现 Runtime 控制；只接收 Runtime 生成的 ToolRequest | 一致 |
| FA-INV-02 | Runtime 是唯一 STATE OWNER | `tools/` 无状态写入（grep 无命中，边界测试通过） | 一致 |
| FA-INV-03 | Runtime 是唯一 FLOW OWNER | ToolRouter/ToolPolicyEngine 不做流程决策 | 一致 |
| FA-INV-04 | Agent Layer 只拥有 EXECUTION | 4-1 属 TOOL_LAYER；未实现 Agent 直连工具入口 | 一致 |
| FA-INV-05 | Tool Router 只拥有 TOOL ACCESS | 全文服务于工具访问与策略校验 | 一致 |
| FA-INV-06 | Memory Layer 只拥有 MEMORY | 4-1 不碰 Memory 写 | 一致 |
| FA-INV-07 | 策略由 Runtime 强制执行 | `ToolPolicyEngine` 在 Runtime 生成 ToolRequest 后被调用；不提交、不决策流程 | 一致 |
| **FA-INV-08** | 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | 降级模式满足（返回 ToolResult）；**但 Story 绑定解释「严格符合 0-5 schema」（`4-1-...:75`）在 denied/error 路径违反**（P1-1） | **部分违反（P1-1）** |
| FA-INV-09 | events.jsonl 事实源，state.json 可重建 | 4-1 不写两者 | 一致 |
| FA-INV-10 | blocking_issue=fact_conflict 正交标记 | N/A（4-1 不处理生命周期/阻塞标记） | 一致 |

### TOOL_LAYER 控制边界（逐条）

| 边界 | 要求 | 证据 | 判定 |
| --- | --- | --- | --- |
| 不生成 DomainEvent | `epics_v2-1.md:115` | grep `tools/` 无 `DomainEvent` 命中 | 满足 |
| 不写 events.jsonl / state.json | `epics_v2-1.md:115`、`execution_graph.md:155` | grep 无命中；边界测试 `tests/...:201-218` | 满足 |
| 不 import runtime/ 实现 / storage/session_store.py | `mvp_execution_design.md:617` | `router.py:5-16`、`policy_engine.py:7-15`、`native_adapter.py:6-8`、`errors.py:1-4` 仅 import contracts/tools/stdlib；grep 无命中 | 满足 |
| 不实现 Agent 直接调工具路径 | `mvp_execution_design.md:122` | 无 Agent 入口；`ToolRouter.execute` 只接 ToolRequest | 满足 |
| 不实现写入型工具持久化 / store operation | `4-1-...:23` | 未实现；默认 adapter 只读 | 满足（范围外） |
| 不实现 MCPAdapter 真正发现/执行 | `4-1-...:95` | 仅 `ToolPolicyEngine` 层面对 `is_remote=true` 默认拒绝（`policy_engine.py:43-44`） | 满足 |
| 依赖方向 tools → contracts | `mvp_execution_design.md:610` | import 仅向 contracts/tools/stdlib | 满足 |
| ToolResult 禁止字段递归强制 | AC4、`contraction.md:479` | `router.py:56-57,94-101` | 满足 |
| ToolResult 严格符合 0-5 schema | `FA-INV-08` 绑定（`4-1-...:75`） | `error` 字段类型违反（P1-1） | **违反（P1-1）** |

---

## Test Evidence

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_tool_router_and_policy_engine -v` | 11/11 OK（`ToolRouterPolicyTests` 10 + `ToolLayerBoundaryTests` 1） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 247/247 OK（全量回归，与 Dev Agent Record 一致；上游已 done Story 契约未被破坏） |
| `python -B -m superinterviewer.contracts.validate` | `ok: true`（全部契约 fixture accepted/rejected 与预期一致） |
| `python -B -m compileall superinterviewer tests -q` | clean（无输出） |
| 静态 grep `tools/`：`superinterviewer\.(runtime\|storage)\|append_event\|rebuild_state\|events\.jsonl\|state\.json\|commit_domain_event\|DomainEvent\|import logging\|print(` | No matches found |

> 测试全部通过。P1-1 未被测试捕获的原因：测试将字符串 `error` 固化为预期（`tests/...:169`），且运行期校验器 `validate_tool_result` 不检查 `error` 类型（`tool_validate.py:119-142`）。合成 `denied`/`error` 结果绕过 `validate_tool_result`（`router.py:43-45` 短路在 `policy_engine.evaluate` 之前），故无任何现有测试或校验门禁会拒绝这些结果。

---

## Status Consistency

| 项 | 值 | 证据 | 一致性 |
| --- | --- | --- | --- |
| Story 正文状态 | `review` | `4-1-tool-router-and-policy-engine.md:7` | 与 sprint-status 一致 |
| sprint-status.yaml | `review` | `sprint-status.yaml:67` | 与 Story 正文一致 |
| Dev Agent Record | 已填写（Agent Model、Preflight Triage、Issue Handling、Debug Log、Completion Notes、File List、Suggested Ledger Status） | `4-1-...:153-223` | 完整 |
| File List | 列 4 个 tools 文件 + 测试 + story + sprint-status | `4-1-...:211-217` | 与实际产物一致（`errors.py`/`native_adapter.py`/`policy_engine.py`/`router.py`/`test_tool_router_and_policy_engine.py` 均存在；无 `__init__.py`、无 `fixtures/`，与实际一致） |
| story-index.md | 表格 `ready-for-dev`、总览 `review\|0` | `story-index.md:57`、`:16` | **滞后**（索引投影未更新；Story 正文与 sprint-status 已一致）→ P2-1 `fix-during-status-registration` |
| git 范围 | 4-1 代码为未跟踪新文件：`superinterviewer/tools/{errors,native_adapter,policy_engine,router}.py` + `tests/test_tool_router_and_policy_engine.py`；`superinterviewer/`、`tests/` 无已跟踪改动 | `git ls-files --others`、`git diff --stat 94d6e38 -- superinterviewer tests` 为空 | 干净（未修改 contracts/runtime/storage/agents，无上游回归） |

> Story 正文、sprint-status、Dev Agent Record、File List 四者一致。story-index 仅状态快照滞后（P2-1），不影响真实执行门禁（索引自述为投影，`story-index.md:18`）。

---

## Ledger Issue Review

### PHASE-ISSUE-009（归属 4-1，OPEN）

- **台账原文**：`phase-issue-ledger.md:34`「`privacy_class=sensitive` 工具白名单归类、`ToolSpec.allowed_callers` 是否只允许 `runtime` 仍待确认」。阻断规则：「`4-1` preflight 未确认工具/隐私边界，不得进入 dev」。
- **4-1 处理声明**：Dev Agent Record 分类 `IN_SCOPE_FOR_DEV`，建议 `RESOLVED_PENDING_REVIEW`（`4-1-...:164-168,221`）。
- **证据核对**：
  1. **caller 边界**：`ToolPolicyEngine` 校验 `caller` 属于 `allowed_callers`（`policy_engine.py:47-48`）；`validate_tool_request` 强制 `caller == "runtime"`（`tool_validate.py:97-98`）；schema 枚举锁 `allowed_callers` 为 `["runtime"]`（`tool_spec.schema.json:55-64`）。测试 `tests/...:135-145`。
  2. **敏感工具 default-deny + 显式 allowlist**：未注册工具 → denied（`router.py:43-45`）；`privacy_class` 请求与 spec 必须一致（`policy_engine.py:53-54`）；`enabled=true` 才放行（`policy_engine.py:43-46`）。
  3. **不扩展 `allowed_callers` 的理由**：已记录（`4-1-...:181`）—— MVP 只有 Runtime 生成 ToolRequest，Skill 不执行工具。
  4. **远程默认拒绝**：`policy_engine.py:43-44`；测试 `tests/...:122-133`。
- **判定**：caller/隐私/allowlist/远程 四项「必须动作」均有代码 + 测试证据，证据充分。产品场景层面的 sensitive 白名单覆盖范围确认仍缺（Story 自承「建议 review 前由产品确认」`4-1-...:182`），但该子项为产品确认（非代码证据），且台账阻断规则仅约束「进入 dev」（已被 preflight `CONDITIONAL_GO` 满足，`4-1-...-preflight-20260707-2045.md:21`），不约束 done 登记。
- **建议台账状态**：`OPEN -> RESOLVED_PENDING_REVIEW`（代码证据维度充分；产品场景确认作为 `defer` P2 继续跟踪，不阻塞 done）。
- **是否阻塞 done**：单独不阻塞（阻断规则只约束 dev 入口）。当前 done 阻塞来自 P1-1，非本 Issue。

### PHASE-ISSUE-022（转入 4-1，RESOLVED）

- **台账原文**：`phase-issue-ledger.md:47`「`source_refs_required` 应由调用方参数传入或由 ToolSpec 传播，不读 ToolResult 不拥有的字段」。已由 1-5 real EventStore regression T2 关闭（`phase-issue-ledger.md:106`）。
- **4-1 遵循证据**：`ToolPolicyEngine.requires_source_refs(request, spec)` 从 `request`/`spec` 读（`policy_engine.py:66-67`）；`router.py:60` 用 `requires_source_refs(request, spec)`，从不读 `ToolResult`。测试 `tests/...:147-155`。
- **判定**：遵循结论，未重新打开。建议保持 `RESOLVED`。

### PHASE-ISSUE-001（PROCESS-GATE-ALL，OPEN）

- **台账原文**：`phase-issue-ledger.md:26`。跨 Story done-registration 证据标准门禁。
- **4-1 关系**：本审计为 4-1 的 review 证据。结论为 `CHANGES_REQUESTED` / `Done Eligibility: NO` / `Allowed Status Transition: none`，故 4-1 当前不可登记 done。
- **建议台账状态**：保持 `OPEN`（PROCESS-GATE-ALL 属性），登记本审计结论作为 4-1 的 review 证据标准。

### 台账建议更新（Suggested Ledger Status Changes）

- `PHASE-ISSUE-009`：`OPEN -> RESOLVED_PENDING_REVIEW`。证据：`policy_engine.py:43-48,53-54`、`router.py:43-45`、`tool_validate.py:97-98`、`tool_spec.schema.json:55-64`、`tests/test_tool_router_and_policy_engine.py:122-145,186-197`、`4-1-...:181`。产品场景确认作为 `defer` P2 跟踪。
- `PHASE-ISSUE-022`：保持 `RESOLVED`。证据：`policy_engine.py:66-67`、`router.py:60`。
- `PHASE-ISSUE-001`：保持 `OPEN`（PROCESS-GATE-ALL）。4-1 done 登记因 P1-1 未修复而不具备条件；本审计结论为 4-1 的 review 证据标准。

---

## Required Fixes（给修复代理的最小修复清单）

> 仅修复 P1-1 即可解除 done 阻塞。P2 全部 `defer` 或 `fix-during-status-registration`，不要求本次修复。

### P1-1：使合成 `denied`/`error` ToolResult 严格符合 0-5 schema

1. **`superinterviewer/tools/router.py` `_base_result`（`:73-86`）**：将 `error` 字段从字符串改为 schema 合规形态。两种可选方案：
   - 方案 A（推荐）：`"error": {"code": error}`（object，符合 `tool.schema.json:167-172` `object|null`）。
   - 方案 B：`"error": None`，并将错误码移入 `warnings: [error]`（`warnings` 为 `array of string`，`tool.schema.json:161-166`）。
   - 任选其一，保持 `ok` 路径 `error: None`（`native_adapter.py:57`）不变。
2. **更新受影响测试** `tests/test_tool_router_and_policy_engine.py:169`：将 `self.assertEqual("native_tool_error", result["error"])` 改为对应新形态（如 `self.assertEqual("native_tool_error", result["error"]["code"])`）。
3. **（顺带处理 P2-7，可选）** 确保合成结果对畸形 allowlist-miss 请求也 schema 合规：对 `request_id`/`created_at` 缺失或空的情况，回退到非空占位（如 `request_id` 回退 `"unknown"` 已在 `:76` 部分 doing；`created_at` 需保证非空且为 date-time 格式），或在 allowlist-miss 前先调用 `validate_tool_request` 以 `invalid_tool_request` 拒绝畸形请求。
4. **新增/强化断言（建议）**：对至少一个 `denied`/`error` 结果调用 `validate_tool_result`（`tool_validate.py:119`）或对照 `tool.schema.json` 断言 `error` 字段类型合规，防止回归。
5. **回归**：`python -B -m unittest tests.test_tool_router_and_policy_engine -q` 与全量 `python -B -m unittest discover -s tests -p "test_*.py" -q`、`python -B -m superinterviewer.contracts.validate`、`python -B -m compileall superinterviewer tests -q`。

> 修复后需 re-review 确认 `Verdict: PASS` / `Done Eligibility: YES` 方可进入 done 登记。

---

## Status Registration Handoff

- **Story Key**：`4-1-tool-router-and-policy-engine`
- **Review Verdict**：`CHANGES_REQUESTED`
- **Done Eligibility**：`NO`
- **P0 Count**：0
- **P1 Count**：1
- **P2 Count**：7
- **P2 Disposition Summary**：
  - P2-1（story-index 快照滞后）：`fix-during-status-registration`
  - P2-2（AC5 写入工具覆盖/护栏缺）：`defer`
  - P2-3（AC10 不可信上下文无显式测试）：`defer`
  - P2-4（默认读工具未端到端测试 + 虚构 path）：`defer`
  - P2-5（resource_ids 仅校验 current_session）：`defer`
  - P2-6（tools/ 缺 `__init__.py`）：`defer`
  - P2-7（合成结果畸形请求下 request_id/created_at 可空）：`defer`
- **Blocking Codes**：`BLOCKED_P1_TOOL_RESULT_ERROR_FIELD_TYPE`
- **Allowed Status Transition**：`none`

> 依据硬性规则：存在 P1，`Verdict` 必须为 `CHANGES_REQUESTED`，`Done Eligibility` 必须为 `NO`，`Allowed Status Transition` 必须为 `none`。状态登记代理不得将 4-1 推进至 `done`。需修复 P1-1 并通过 re-review（`PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`）后方可登记。

---

## 本次审计未修改声明

本审计为只读。除创建本报告文件外，未修改任何代码、schema、fixture、测试、Story 正文、台账、`sprint-status.yaml`、`story-index.md` 或其他审计文件。台账 `PHASE-ISSUE-009` 仍为 `OPEN`（本报告建议 `RESOLVED_PENDING_REVIEW`，待修复代理/状态登记代理按流程回写）。
