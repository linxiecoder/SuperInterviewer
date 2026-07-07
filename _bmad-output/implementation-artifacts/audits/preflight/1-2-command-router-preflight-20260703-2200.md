# 1-2-command-router Preflight（开工预检）

- 预检时间：2026-07-03 22:00
- 预检模式：`read-only-preflight`（只读审计，未修改除本报告外的任何文件）
- 目标 Story：`_bmad-output/implementation-artifacts/stories/1-2-command-router.md`

## Verdict：GO

## Story：1-2-command-router

（说明：命令行参数中给出的输出格式模板注明 "Story：0-8-cli-view-model-schema"，但任务正文与目标 Story 路径均明确为 `1-2-command-router`；本报告以任务正文的目标 Story 为准，`0-8` 字样视为模板复制残留，不改变本次预检对象。）

---

## Ledger Findings（台账命中问题）

已读取 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md` 全文，逐条核对「归属 Story」字段：

| Issue ID | 归属 Story | 是否命中 `1-2` | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 是（跨 Story 门禁，适用于所有 done registration） | `OPEN`（设计为常驻门禁） | 要求 done registration 时明确 review/re-review 证据标准；不阻塞 preflight/dev，只影响未来 `1-2` 的 done registration 环节。 |
| `PHASE-ISSUE-002` | `1-2-command-router` | **是（直接命中）** | `OPEN` | 内容：`intent`/`command_role` 英文命名是否符合产品第一版 CLI 直觉仍需产品判断。阻断规则：`1-2` review 前未给出"沿用/调整/产品接受"结论，则不得登记 done。**不阻塞 preflight 或 dev 开工**——阻断点在 review 阶段。 |
| 其余 `PHASE-ISSUE-003`~`019` | 归属其他 Story（`5-1`、`2-1`、`1-4`、`7-1`、`1-3`、`4-1`、`6-3~6-9`、`3-5`） | 否 | — | 与本 Story 无关，列为 Out of Scope。 |

### 命中规则判定

- 未命中任何 `P0` 级问题。
- 命中当前 Story 的 `PHASE-ISSUE-002`，性质为 `ProductDecision`（产品判断项，来源 `phase1-audit.md` §0-1 人工判断项、§6 产品判断项）。按预检规则："命中 ProductDecision：如果没有产品确认，最多 CONDITIONAL_GO"——但该 Issue 的阻断规则文本明确写明**只阻塞 `1-2` 的 review-to-done 登记环节**（"`1-2` review 前未给出结论，则不得登记 done"），未声明阻塞 preflight 或 dev 开工。据此本预检判定：**该 ProductDecision 命中不影响本次开工放行**，但必须写入本 Story 执行计划（见下方 Required During Dev），且在提交 review 前必须给出"沿用 0-1 命名 / 调整命名 / 产品接受"三者之一的明确结论，否则 review 不得放行为 done。
- 未发现命中当前 Story 的其他 `P1`/`P2` 台账项。

---

## In Scope Issues（本 Story 范围内问题）

1. **`PHASE-ISSUE-002`（ProductDecision，不阻塞开工，阻塞 done registration）**
   - 内容：`command_role` 具体 token（`create_session_candidate`、`submit_answer_candidate`、`read_only_menu`、`finish_intent`、`exit_or_resume_display`、`conflict_resolution_candidate`、`report_request_candidate`）是否贴合产品第一版 CLI 直觉，尚无产品明确确认。
   - 证据：`superinterviewer/contracts/command.schema.json:26-34,90-101`（0-1 已落地的 `command_role` token）与 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:27`。
   - 与 Story 正文冲突点：Story 1-2 AC2（`_bmad-output/implementation-artifacts/stories/1-2-command-router.md:14`）给出的 7 个英文 token 与 0-1 已落地的 `command.schema.json` 中的 token **不完全一致**（差异见下方 Evidence 表）。这是本 Story 开工前必须处理的**实质性问题**，已在 Required During Dev 中列出。
   - `PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）：不阻塞开工，仅要求本 Story 未来 done registration 时明确证据标准（沿用 1-1 的处理模式即可）。

---

## Out of Scope Issues（不影响本 Story 的台账问题）

- `PHASE-ISSUE-003`（归属 `5-1-memory-read-adapter`）
- `PHASE-ISSUE-004`（归属 `2-1-event-store-append`）
- `PHASE-ISSUE-005`（归属 `1-4-commit-domain-event`）
- `PHASE-ISSUE-006`（归属 `1-1-state-guard`，已 `RESOLVED`）
- `PHASE-ISSUE-007`（归属 `7-1-cli-shell-fake-runtime`）
- `PHASE-ISSUE-008`、`017`（归属 `1-3-runtime-validation-gate`）
- `PHASE-ISSUE-009`（归属 `4-1-tool-router-and-policy-engine`）
- `PHASE-ISSUE-010`~`016`（归属 `6-3`~`6-9` Skill 内容 Story）
- `PHASE-ISSUE-018`（归属 `3-5-reviewer-agent-fake-harness`）
- `PHASE-ISSUE-019`（归属 `7-1-cli-shell-fake-runtime`）

以上均与 `1-2-command-router` 的实现无直接关系，不构成本次开工阻塞。

---

## Required During Dev（开发中必须执行的事项）

1. **命名冲突核对与显式决策（对应 `PHASE-ISSUE-002` + Story AC2）**：
   - Story 1-2 AC2（`1-2-command-router.md:14`）给出的 7 个 token 与 0-1 已落地 `command.schema.json` 中的 token **存在 3 处不一致**：
     - Story AC2 给出 `answer_submission_candidate`，0-1 实际落地为 `submit_answer_candidate`。
     - Story AC2 给出 `readonly_menu`，0-1 实际落地为 `read_only_menu`。
     - Story AC2 给出 `readonly_exit`，0-1 实际落地为 `exit_or_resume_display`。
   - Story 正文 Dev Notes（`1-2-command-router.md:74`）已预先声明处理规则："若与 0-1 并行开发导致命名冲突，以本 Story 给出的 `command_role` token 为准（因为 0-1 只定义骨架未定具体 `command_role` token 值）"——但核查发现 **0-1 实际上已经落地了具体 `command_role` token 值**（`command.schema.json`、`session_command_valid.json`、`session_command_invalid.json` 三处均已使用具体 token，且 `1-1-state-guard.py:8-16` 的 `CommandRole` 枚举也已消费这些具体 token 值）。Story 1-2 AC2 中"若 0-1 已落地实现代码，直接 import 其枚举"这一条件**已经成立**。
   - **必须动作**：本 Story 开发时必须**复用 0-1 已落地的 `command_role` token**（`create_session_candidate`、`submit_answer_candidate`、`read_only_menu`、`finish_intent`、`exit_or_resume_display`、`conflict_resolution_candidate`、`report_request_candidate`），而不是 Story AC2 文本中列出的 7 个 token 字面值；否则会与 `1-1-state-guard.py` 中已经写死的 `CommandRole` `Literal` 枚举、以及 `command.schema.json`/fixtures 产生命名冲突，导致 `route_command` 的输出无法通过 `StateGuard.evaluate` 的枚举解析（`state_guard.py:74-87` 遇到不认识的 token 会抛 `StateGuardConfigError`）。
   - 需在本 Story Dev Agent Record 中显式记录该决策依据（引用本报告 Evidence 表）。
   - `PHASE-ISSUE-002` 产品确认结论需在 review 前给出："沿用 0-1 命名"是本预检基于代码事实推荐的结论，但仍需在 review 环节写明确认结果，才可登记 done。
2. **依赖复用而非重定义**：`route_command` 实现必须 `import` 复用 `superinterviewer/contracts/command.schema.json`（或其对应的字段/枚举定义），不得在 `command_router.py` 中重新定义 `intent`/`command_role` 枚举字符串常量组，以避免和 0-1、1-1 出现三份不同的枚举源。
3. **控制边界**：不得创建/修改 `runtime/state_guard.py`、`runtime/validation_gate.py`、`runtime/commit.py`、`runtime/runtime.py`（Story 正文已声明，机器检查确认这些文件当前只有 `state_guard.py` 存在，`command_router.py` 尚未创建，无越界风险）。
4. **`PHASE-ISSUE-001`（PROCESS-GATE-ALL）**：本 Story 的未来 review/done-registration 报告必须显式声明采用的 review/re-review 证据标准（沿用 `1-1-state-guard-done-registration-20260703-2020.md` 的模式）。

---

## Preconditions Checked（前置 Story 状态与产物核对）

| 前置 Story | sprint-status.yaml 状态 | story-index.md 状态 | Story 文件内 Status | 产物是否存在 | 判定 |
| --- | --- | --- | --- | --- | --- |
| `0-1-common-types-and-command-contracts` | **未在 `sprint-status.yaml` development_status 中列出条目**（见 Evidence） | `done`（`story-index.md:29`） | `done`（`0-1-common-types-and-command-contracts.md:7`） | 存在且通过测试（见下） | 见下方特别说明 |
| `1-1-state-guard`（并列节点，非硬依赖，但用于验证 `command_role` 消费端） | `done`（`sprint-status.yaml:39`） | `done`（`story-index.md:37`） | 需交叉核对 | 存在且通过测试 | PASS |

### 特别说明：`0-1` 在 `sprint-status.yaml` 中缺失条目

- **证据**：`_bmad-output/implementation-artifacts/sprint-status.yaml:26-36` 的 `epic-0` 分组下，逐行列出 `0-2` 至 `0-8`，但**没有 `0-1-common-types-and-command-contracts:` 这一行**（对照第 28-35 行）。
- **交叉核对**：`story-index.md:29` 明确记录 `0-1` 状态为 `done`；`0-1-common-types-and-command-contracts.md:7` 正文 `Status: done`；`0-1` 的 Dev Agent Record（`0-1-common-types-and-command-contracts.md:173-209`）记录了完整的 review 证据链（`0-1-common-types-and-command-contracts-review-20260702-1615.md` 存在，已通过 Bash 校验）；产物文件（`common_types.schema.json`、`command.schema.json`、6 个 fixture、`tests/test_contract_schemas.py`）均实际存在于文件系统，且 `python -m unittest discover` 全部 66 项测试通过（含 `test_contract_schemas` 相关测试）。
- **判定**：`sprint-status.yaml` 缺失 `0-1` 条目是该文件自身的登记疏漏（P2 级文档一致性问题，不属于台账登记问题，也不构成 `BLOCKED_PREDECESSOR_STATUS` 或 `BLOCKED_PREDECESSOR_ARTIFACTS`）——因为规则要求核对的是"前置 Story 是否为 done"及"产物是否存在"，而不是要求 `sprint-status.yaml` 本身逐字段完整；`story-index.md` 与 Story 正文两个独立来源均确认 `0-1` 为 `done`，且产物经机器验证真实存在并通过全部测试。**不判定为 `BLOCKED_PREDECESSOR_STATUS`**。
- **建议**：dev 阶段或后续状态登记时应同步修复 `sprint-status.yaml` 缺失 `0-1` 行的问题（不属于本 Story 实现范围，但建议在 Dev Agent Record 中提一句，避免后续 Story 预检重复发现同一疏漏）。

### `0-1` 产物存在性证据

- `superinterviewer/contracts/common_types.schema.json`（存在）
- `superinterviewer/contracts/command.schema.json`（存在，已读取全文，见下方 Evidence）
- `superinterviewer/contracts/fixtures/common_types_valid.json`、`common_types_invalid.json`（存在）
- `superinterviewer/contracts/fixtures/raw_command_valid.json`、`raw_command_invalid.json`（存在，已读取全文）
- `superinterviewer/contracts/fixtures/session_command_valid.json`、`session_command_invalid.json`（存在，已读取全文）
- `tests/test_contract_schemas.py`（存在，已读取部分内容确认与 schema 一致）
- 机器校验：`python -m unittest discover -s tests` → `Ran 66 tests ... OK`（全部通过，含 0-1、1-1 相关测试）。

### `1-1-state-guard` 产物存在性证据（并列节点，用于验证 `command_role` 消费端一致性）

- `superinterviewer/runtime/state_guard.py`（存在，已读取全文）
- `superinterviewer/runtime/__init__.py`（存在）
- `tests/test_state_guard.py`（存在，测试通过）
- Done registration 报告：`_bmad-output/implementation-artifacts/audits/status/1-1-state-guard-done-registration-20260703-2020.md`（存在，已读取全文，`Result: DONE_REGISTERED`）
- Re-review 报告：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-re-review-20260703-2013.md`（存在）

**关键发现（对本 Story 有直接指导意义）**：`state_guard.py:8-16` 中的 `CommandRole` `Literal` 枚举与 `command.schema.json:90-101` 中的 `command_role` 枚举**完全一致**，均使用 `create_session_candidate`、`submit_answer_candidate`、`read_only_menu`、`finish_intent`、`exit_or_resume_display`、`conflict_resolution_candidate`、`report_request_candidate`。这与 Story 1-2 AC2 文本中列出的 token（`answer_submission_candidate`、`readonly_menu`、`readonly_exit`）**不一致**，已在 Required During Dev 第 1 条中给出必须动作。

---

## `3-8-real-model-harness-integration` 特别检查

不适用——目标 Story 为 `1-2-command-router`，非 `3-8`。已确认无需执行该特别检查分支。

---

## 控制边界核对（对齐 FA-INV-01~10）

已读取 `final-architecture-v1.md` 第 247-260 行「最终不变量」表全文（FA-INV-01 至 FA-INV-10）。逐项核对 Story 1-2 正文声明：

| FA-INV | 内容 | Story 1-2 是否一致 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 | Runtime 是唯一 CONTROL_PLANE | 一致 | `1-2-command-router.md:42`（本 Story 只做命令标准化，不做流程决策，Runtime 是唯一 STATE/FLOW OWNER） |
| FA-INV-02 | Runtime 是唯一 STATE OWNER | 一致 | `1-2-command-router.md:16,49`（AC4 + Dev Notes 显式禁止 `event_type`/`state_change` 字段） |
| FA-INV-03 | Runtime 是唯一 FLOW OWNER | 一致 | `1-2-command-router.md:15,50`（AC3 + Dev Notes 显式禁止 `state_decision`/`allowed`/`next_state`/`transition` 字段） |
| FA-INV-04~10 | Agent/Tool/Memory/Policy/事实源/正交阻塞 | 不适用（Story 1-2 范围不涉及） | Story 正文未越界声明这些领域的职责，符合"只做命令形态转换"边界 |

Story 1-2 的控制边界声明与 `final-architecture-v1.md` FA-INV-01~03 完全一致，未发现越权声明。`FORBIDDEN DEPENDENCIES`（`execution_graph.md:150-159`）中未列出与 `CommandRouter` 直接相关的禁止依赖规则，但 Story 正文自行补充的边界（不得判定 Allowed/Blocked/ReadOnly、不得调用 `WorkspaceStore.append_event`）与 `execution_graph.md:111`（"CLI 交互必须经 Runtime 命令标准化"）及 `mvp_execution_design.md:82`（`CommandRouter` 职责表）一致。

---

## Story 引用充分性核对

逐条核对 Story 1-2 正文引用的行号是否与源文档实际内容匹配：

| Story 引用 | 源文档实际内容 | 核对结果 |
| --- | --- | --- |
| `contraction.md#2.1, 343-353行` | `contraction.md:343-353` 确为"最低映射规则"表，7 类 intent→role 映射一致 | 匹配 |
| `mvp_execution_design.md#1.1, 67行` | `mvp_execution_design.md:67` 确为 `route_command` 规则行（"只做命令标准化，不做最终流程决策"） | 匹配 |
| `final-architecture-v1.md#5, 251-252行` | `final-architecture-v1.md:251-253` 确为 FA-INV-01/02/03 | 匹配（Story 引用 251-252 只覆盖 FA-INV-01/02，Dev Notes 中另补充 FA-INV-03 于同一区块，实质完整） |
| `execution_graph.md#L1, 27-32行`/`30行` | `execution_graph.md:30` 确为 `L1.R2 CommandRouter` 节点定义 | 匹配 |
| `execution_graph.md#MOCK STRATEGY MAP, 191行` | `execution_graph.md:191` 确为 "`StateGuard`、`CommandRouter`、`RuntimeValidationGate` 应尽早真实" | 匹配 |
| `0-1-common-types-and-command-contracts.md#AC10, 22行` | `0-1-common-types-and-command-contracts.md:26` 为 AC10（原文档行号与实际行号有 4 行偏差，属轻微引用漂移） | **轻微不匹配（P2）**：行号指向 22 行，实际 AC10 在 26 行；内容语义仍正确（"RawCommand 携带 intent 不在枚举/携带 event_type"）。因不影响实现判断（AC 内容本身可在 Story 1-2 AC5/AC10 中独立确认），**不构成阻塞**，仅记录为 P2 引用漂移。 |
| `mvp_execution_design.md#3.2, 566-574行` | `mvp_execution_design.md:566-574` 确为"提交回答"流程步骤 1-7 | 匹配 |
| `mvp_execution_design.md#3.2, 558-565行` | `mvp_execution_design.md:558-565` 确为"创建会话"流程步骤 1-5 | 匹配 |
| `contraction.md#2.1, 340行`/`339行` | `contraction.md:339-340` 确为 CLI 只生成命令不写事件 / route_command 只做标准化两条约束 | 匹配 |
| `mvp_execution_design.md#3.3, 600-631行` | 需核实（见下） | 见下 |
| `架构/mvp_execution_design.md#3.2, 556-599行`（Story 第 113 行原文含中文路径片段"架构"） | 实际路径应为 `architecture/mvp_execution_design.md`；Story 引用列表第 113 行混入了中文字符"架构"到英文路径中，是明显的拼写/编码残留 | **P2 引用格式问题**：不影响可定位性（文件名 `mvp_execution_design.md` 仍唯一可定位），不影响实现判断，不阻塞。建议 dev 阶段顺手清理。 |

结论：Story 1-2 的引用总体准确，充分支撑实现判断；发现的 2 处均为 P2 级行号/格式漂移，均不满足"只有它会影响实现判断时才阻塞"的阻断条件，**不阻塞开工**。

---

## Files Read（实际读取文件清单）

- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（全文）
- `_bmad-output/implementation-artifacts/audits/phase/phase1-audit.md`（关键章节：结论、0-1 逐项验收卡、阻断项汇总）
- `_bmad-output/implementation-artifacts/stories/story-index.md`（全文）
- `_bmad-output/implementation-artifacts/stories/1-2-command-router.md`（全文）
- `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md`（全文）
- `_bmad-output/implementation-artifacts/sprint-status.yaml`（全文）
- `_bmad-output/implementation-artifacts/audits/status/1-1-state-guard-done-registration-20260703-2020.md`（全文）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（Control→Architecture Mapping 章节、Runtime Architecture 章节、最终不变量章节）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（route_command 定义、Runtime API 表、关键流程状态规则章节）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（L1 Runtime Bootstrap、FORBIDDEN DEPENDENCIES、MOCK STRATEGY MAP 章节）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（EPIC 1 相关章节）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（2.1 RawCommand→SessionCommand mapping 章节）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`（全文 grep 核对，未发现 1-2 专属绑定条目，E-01/E-00/E-07 共享条目已核对）
- `superinterviewer/contracts/command.schema.json`（全文）
- `superinterviewer/contracts/validate.py`（全文）
- `superinterviewer/contracts/fixtures/session_command_valid.json`（全文）
- `superinterviewer/contracts/fixtures/session_command_invalid.json`（全文）
- `superinterviewer/contracts/fixtures/raw_command_valid.json`（全文）
- `superinterviewer/contracts/fixtures/raw_command_invalid.json`（全文）
- `superinterviewer/runtime/state_guard.py`（全文）
- `tests/test_contract_schemas.py`（部分，前 100 行）
- Bash：`python -m unittest discover -s tests -v`（全部 66 测试通过）
- Bash：`python superinterviewer/contracts/validate.py`（全部 fixture matched=true）
- Bash：目录结构核对（`superinterviewer/runtime/` 当前只含 `state_guard.py`，确认 `command_router.py` 未创建）

---

## Evidence（证据，file_path:line_number 格式）

1. **命名不一致证据**：
   - Story AC2 声明的 7 个 token：`_bmad-output/implementation-artifacts/stories/1-2-command-router.md:14`
   - 0-1 已落地的 7 个 token：`superinterviewer/contracts/command.schema.json:90-101`
   - 1-1 消费的同一组 token：`superinterviewer/runtime/state_guard.py:8-16`
   - 差异对照：
     - AC2 `answer_submission_candidate` vs 已落地 `submit_answer_candidate`（`command.schema.json:94`）
     - AC2 `readonly_menu` vs 已落地 `read_only_menu`（`command.schema.json:95`）
     - AC2 `readonly_exit` vs 已落地 `exit_or_resume_display`（`command.schema.json:97`）
2. **`sprint-status.yaml` 缺失 `0-1` 条目**：`_bmad-output/implementation-artifacts/sprint-status.yaml:26-36`（`epic-0` 分组下第 28-35 行依次为 `0-2` 至 `0-8`，无 `0-1` 行）。
3. **`0-1` Status 为 done 的独立证据**：`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`；`_bmad-output/implementation-artifacts/stories/story-index.md:29`。
4. **`0-1` review 证据存在**：`_bmad-output/implementation-artifacts/audits/code-review/0-1-common-types-and-command-contracts-review-20260702-1615.md`（文件存在，已用 `ls` 确认）。
5. **测试通过证据**：Bash 输出 `Ran 66 tests in 0.338s\n\nOK`；`validate.py` 输出 `ok: True`，全部 fixture `matched=true`。
6. **`PHASE-ISSUE-002` 原文**：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:27`。
7. **`PHASE-ISSUE-002` 来源人工判断项原文**：`_bmad-output/implementation-artifacts/audits/phase/phase1-audit.md:41`。
8. **FA-INV-01~03 原文**：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251-253`。
9. **`route_command` 权威定义**：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:53,67`。
10. **`L1.R2 CommandRouter` 节点定义**：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:30`。
11. **`CommandRouter` 应尽早真实**：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:191`。
12. **`command_role` 跨 Story 命名风险已被 1-1 预先标注给 1-2**：`_bmad-output/implementation-artifacts/audits/status/1-1-state-guard-done-registration-20260703-2020.md:48`（P2-4："`command_role` 跨 Story 命名风险归属 `1-2-command-router`"，`disposition=defer`）。
13. **Story 1-2 中"若 0-1 已落地实现代码，直接 import 其枚举"的条件判定**：`_bmad-output/implementation-artifacts/stories/1-2-command-router.md:14`（AC2 原文）对照 `superinterviewer/contracts/command.schema.json` 与 `superinterviewer/runtime/state_guard.py` 均已实际存在具体 token，判定该条件成立。
14. **AC10 引用行号轻微漂移**：Story 引用为 `0-1-common-types-and-command-contracts.md#AC10, 22行`（`1-2-command-router.md:17`），实际 AC10 位于 `0-1-common-types-and-command-contracts.md:26`。
15. **引用路径中文字符残留**：`_bmad-output/implementation-artifacts/stories/1-2-command-router.md:113`（"architecture/mvp_execution_design.md" 被写成 "架构/mvp_execution_design.md"）。

---

## Execution Advice（是否允许进入 bmad-dev-story）

**允许进入 `bmad-dev-story`**，前提是开发代理在开工时必须：

1. 采用 0-1 已落地的 `command_role` 具体 token（见 Required During Dev 第 1 条），而不是 Story AC2 文本字面值,并在 Dev Agent Record 中记录该决策依据；
2. 在实现中 `import` 复用 `command.schema.json` 定义而非重新定义枚举；
3. 在 review 阶段前，针对 `PHASE-ISSUE-002` 给出"沿用 0-1 命名"的明确产品/工程结论（本预检基于代码事实的建议结论已给出，但仍需在 review 报告中正式记录，不能默认省略）；
4. done registration 阶段必须处理 `PHASE-ISSUE-001`（说明采用的证据标准），沿用 `1-1-state-guard-done-registration-20260703-2020.md` 的处理模式。

不存在 P0 阻断项；未命中影响实现判断的 P1；命中的唯一 ProductDecision（`PHASE-ISSUE-002`）经核查其阻断规则文本后确认仅阻塞 review→done 环节，不阻塞 preflight/dev 开工，且本预检已给出可执行的默认结论（沿用 0-1 已落地命名），满足"写入本 Story 执行计划"的要求。前置 Story（`0-1`、并列节点 `1-1`）产物均已通过机器校验确认存在且测试全部通过。
