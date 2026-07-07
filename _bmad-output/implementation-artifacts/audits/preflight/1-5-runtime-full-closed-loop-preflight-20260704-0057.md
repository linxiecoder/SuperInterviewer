# Implementation Readiness Preflight — Story 1-5: runtime-full-closed-loop

- 生成时间：2026-07-04 00:57
- 工作区：D:\Code\SuperInterviewer
- 目标 Story：`1-5-runtime-full-closed-loop`
- 审计性质：只读预检（除本报告外未修改任何文件）

---

## Verdict: GO

## Story: 1-5-runtime-full-closed-loop

> Story 正文 `Status: ready-for-dev`（`_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:3`）。
> 这是 EPIC 1 的最终集成 Story，对应 `execution_graph.md` 关键路径 Story 7（`1-5-runtime-full-closed-loop.md:53`、`:177`）。
> 预检结论为 **GO**：四个必须 real 的 Runtime 前置（1-1/1-2/1-3/1-4）全部 `done` 且产物落地；其余 fake-allowed 前置虽未 done，但 Story 自身的 fake/stub/real 策略（`1-5-runtime-full-closed-loop.md:179-183`）已将其设计为可跑通闭环的验收路径（EPIC 1 AC8），不构成硬阻塞。

---

## Blocking Items

### P0
无。

### P1（记录但不阻塞——Story 自身已给出化解规则）
- **P1-1：Story 假设的 `command_role` token 与 1-1/1-2 实际落地命名漂移**。
  Story Dev Notes 第 78-80 行假设的 7 类 `command_role` 为：`create_session_candidate`、`answer_submission_candidate`、`readonly_menu`、`end_intent_candidate`、`readonly_exit`、`conflict_resolution_candidate`、`report_request_candidate`（`1-5-runtime-full-closed-loop.md:78-80`）。
  但 1-1/1-2 实际落地的权威命名（来自 0-1 `command.schema.json` 的 `x-raw-intent-to-command-role`）为：`create_session_candidate`、`submit_answer_candidate`、`read_only_menu`、`finish_intent`、`exit_or_resume_display`、`conflict_resolution_candidate`、`report_request_candidate`（`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md` Completion Notes；`_bmad-output/implementation-artifacts/stories/1-2-command-router.md` Completion Notes；`superinterviewer/runtime/command_router.py`）。
  四个 token 漂移：`answer_submission_candidate→submit_answer_candidate`、`readonly_menu→read_only_menu`、`end_intent_candidate→finish_intent`、`readonly_exit→exit_or_resume_display`。
  **不阻塞原因**：Story 第 141 行已明确给出化解规则——"若发现这些模块的接口签名与本 Story 假设不一致，应……优先以已落地的实际签名为准调整本 Story 的调用代码，而不是反向修改上游模块签名"。该规则使此漂移不影响实现判断，开发代理按实际落地命名调用即可。需在 Dev Agent Record 记录差异。

- **P1-2：Story 假设的 `commit_domain_event` 签名与 1-4 实际实现可能存在参数差异**。
  Story 第 94-96 行假设签名为 `commit_domain_event(event: DomainEvent, ...) -> SessionState`；但 1-4 AC3（`1-4-commit-domain-event.md:19`）要求一个 accepted review evidence 钩子（如 `accepted_review_id`），且 `superinterviewer/runtime/commit.py` 实际定义了自有 `SessionCommand`/`SessionState`/`WorkspaceStore` Protocol（`superinterviewer/runtime/commit.py:11-46`），并未从统一 contracts 模块 import。
  **不阻塞原因**：同上，Story 第 141 行化解规则覆盖此情况；开发代理以 `commit.py` 实际公开签名为准调用，不重新实现、不反向改上游签名。

### P2
无（台账无归属 1-5 的 P2 问题）。

---

## Preconditions Checked（前置 Story 状态与产物证据）

### 必须为 real 的 Runtime 前置（Story 第 182 行明确不允许 fake）

| 前置 Story | 状态 | sprint-status 证据 | Story Dev Agent Record / File List | 实际产物（磁盘） | 结论 |
| --- | --- | --- | --- | --- | --- |
| `1-1-state-guard` | done | `sprint-status.yaml:39` | `_bmad-output/implementation-artifacts/stories/1-1-state-guard.md` File List 含 `superinterviewer/runtime/state_guard.py`；Dev Agent Record 完整 | `superinterviewer/runtime/state_guard.py` 存在（3736 字节） | ✅ done + 产物存在 |
| `1-2-command-router` | done | `sprint-status.yaml:40` | `_bmad-output/implementation-artifacts/stories/1-2-command-router.md` File List 含 `superinterviewer/runtime/command_router.py`；Dev Agent Record 完整 | `superinterviewer/runtime/command_router.py` 存在（4326 字节） | ✅ done + 产物存在 |
| `1-3-runtime-validation-gate` | done | `sprint-status.yaml:41` | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:178-183` File List 含 `superinterviewer/runtime/validation_gate.py` + `tests/test_runtime_validation_gate.py` | `superinterviewer/runtime/validation_gate.py` 存在（10282 字节）+ `tests/test_runtime_validation_gate.py` 存在 | ✅ done + 产物存在 |
| `1-4-commit-domain-event` | done | `sprint-status.yaml:42` | `_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:191-196` File List 含 `superinterviewer/runtime/commit.py` + `tests/test_commit_domain_event.py` | `superinterviewer/runtime/commit.py` 存在（4790 字节）+ `tests/test_commit_domain_event.py` 存在 | ✅ done + 产物存在 |

四个必须 real 的 Runtime 前置全部 `done`，产物均落地，Dev Agent Record 与 File List 完整。**未触发 `BLOCKED_PREDECESSOR_STATUS`，未触发 `BLOCKED_PREDECESSOR_ARTIFACTS`**。

### fake-allowed 前置（Story 第 179-183 行允许 fake，对应 execution_graph.md MOCK STRATEGY MAP）

| 前置 Story | 状态 | sprint-status 证据 | Story 允许的 fake 应对（`1-5-runtime-full-closed-loop.md:160-175`） | 结论 |
| --- | --- | --- | --- | --- |
| `2-1-event-store-append` | ready-for-dev（未 done） | `sprint-status.yaml:47` | 通过 1-4 间接依赖；1-4 已用 `WorkspaceStore` Protocol + fake 壳层对接（`1-4-commit-domain-event.md:165`、`superinterviewer/runtime/commit.py:38-43`），本 Story 集成测试沿用同一 fake | ⚠️ 未 done，但 fake 策略覆盖 |
| `2-2-event-store-replay-rebuild` | ready-for-dev（未 done） | `sprint-status.yaml:48` | 同上，通过 1-4 间接依赖 | ⚠️ 未 done，但 fake 策略覆盖 |
| `5-2-context-pack-builder`（依赖 5-1） | ready-for-dev（未 done） | `sprint-status.yaml:69` | 用 fake `ContextPack`（固定最小结构）替代，Dev Agent Record 标注（`1-5-runtime-full-closed-loop.md:168`） | ⚠️ 未 done，但 fake 策略覆盖 |
| `6-1-skill-loader-and-enforcement` | ready-for-dev（未 done） | `sprint-status.yaml:73` | 用 fake `SkillContract`（固定最小结构）替代（`1-5-runtime-full-closed-loop.md:169`） | ⚠️ 未 done，但 fake 策略覆盖 |
| `6-2-reviewer-requirement-fixtures` | ready-for-dev（未 done） | `sprint-status.yaml:74` | fake ReviewerHarness 直接返回固定 `accepted`，不查阅真实阻塞条件（`1-5-runtime-full-closed-loop.md:170`） | ⚠️ 未 done，但 fake 策略覆盖 |
| `3-1`~`3-5` Agent/Reviewer fake harness | ready-for-dev（未 done） | `sprint-status.yaml:52-56` | 本 Story 自建最小 fake，落位于 `superinterviewer/agents/fake_harness.py`（`1-5-runtime-full-closed-loop.md:142, 171-175`） | ⚠️ 未 done，但 fake 策略覆盖 |

> 说明：本预检未把 fake-allowed 前置的"未 done"判为 `BLOCKED_PREDECESSOR_STATUS`，因为 Story 自身的 fake/stub/real 策略（`1-5-runtime-full-closed-loop.md:179-183`）已将其设计为可跑通闭环的验收路径——EPIC 1 AC8（`1-5-runtime-full-closed-loop.md:20`）即"给定 fake Agent Harness、fake Memory Adapter、fake Store，能跑通……闭环"，且 `execution_graph.md` MOCK STRATEGY MAP 明确"L4 Agent：fake/stub"、"L2 Memory：fake replay"。`story-index.md:41` 也将本 Story 标为 `ready-for-dev` 而非 `blocked`。开发代理必须按本报告"Required During Dev"执行 fake 落位与登记。

### 3-8 特殊规则核对
本 Story 目标为 `1-5`，非 `3-8-real-model-harness-integration`，3-8 的 6-3/6-4/6-5/6-6 硬阻塞核对规则不适用。`3-8` 当前 `blocked`（`sprint-status.yaml:59`），不影响本 Story。

---

## Ledger Findings（台账命中）

逐条核对 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:24-44`：

| Issue ID | 归属 Story | 状态 | 是否命中 1-5 | 影响 1-5 开工？ |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | OPEN | 命中（跨 Story 流程门禁） | **不阻塞 dev**——其触发时机为"每个 Story 的 done registration"（台账第 26 行），阻断规则只阻断 done 登记，不阻断 dev 开工。开发代理在 done-registration 阶段引用本 Issue 并写明 review/re-review 证据标准即可。 |
| `PHASE-ISSUE-002` | `1-2` | RESOLVED | 不命中 1-5 | — |
| `PHASE-ISSUE-003` | `5-1` | OPEN | 不命中 1-5（1-5 对 5-1 仅通过 5-2 间接，且允许 fake） | — |
| `PHASE-ISSUE-004` | `2-1` | OPEN | 不命中 1-5 | — |
| `PHASE-ISSUE-005` | `1-4` | CLOSED | 不命中 1-5 | — |
| `PHASE-ISSUE-006` | `1-1` | RESOLVED | 不命中 1-5 | — |
| `PHASE-ISSUE-007` | `7-1` | OPEN | 不命中 1-5 | — |
| `PHASE-ISSUE-008` | `1-3` | CLOSED | 不命中 1-5 | — |
| `PHASE-ISSUE-009` | `4-1` | OPEN | 不命中 1-5 | — |
| `PHASE-ISSUE-010`~`016` | `6-3`~`6-9`/`3-x` | OPEN | 不命中 1-5（这些只硬阻塞 `3-8`/`3-4`/`3-6`/`3-7` 真实模型切换，台账 35-41 行） | — |
| `PHASE-ISSUE-017` | `1-3` | CLOSED | 不命中 1-5 | — |
| `PHASE-ISSUE-018` | `3-5` | OPEN | 不命中 1-5（1-5 对 3-5 用 fake ReviewerHarness，不消费真实 3-5 产出） | — |
| `PHASE-ISSUE-019` | `7-1` | OPEN | 不命中 1-5 | — |

**台账命中结论**：仅有 `PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）触及本 Story，且其阻断规则明确只阻塞 done-registration，不阻塞 dev 开工。无 P0、无归属 1-5 的 P1/P2、无 ProductDecision 命中。符合 GO 条件。

---

## In Scope Issues（本 Story 范围内、开发期须闭环）

1. **接口签名漂移化解**（对应 P1-1、P1-2）：开发代理必须以 1-1/1-2/1-3/1-4 实际落地签名为准调用，不得反向修改上游模块签名（`1-5-runtime-full-closed-loop.md:141`）。具体：
   - `command_role` token 使用 0-1/1-1/1-2 权威命名（`submit_answer_candidate`、`read_only_menu`、`finish_intent`、`exit_or_resume_display` 等），不使用 Story 第 78-80 行的旧假设。
   - `commit_domain_event` 按 `superinterviewer/runtime/commit.py` 实际公开签名调用，传入其要求的 accepted review evidence 字段。
2. **fake 组件落位与登记**（Task 3，`1-5-runtime-full-closed-loop.md:42-43, 142`）：若 3-1~3-5 未产出 fake harness，本 Story 在 `superinterviewer/agents/fake_harness.py` 自建最小 fake，明确标注"临时 fake，供 1-5 集成测试使用，待 3-1~3-5 落地后替换或复用"。fake `ContextPack`/`SkillContract`/`Store` 同样在 Dev Agent Record 标注临时性质。
3. **控制边界不越界**：不重新实现 1-1/1-2/1-3/1-4 内部逻辑；不直接调用 `WorkspaceStore.append_event`（必须经 `commit_domain_event`）；不生成自然语言正文；依赖方向 `cli -> runtime -> agents`、`runtime -> context -> storage`、`runtime -> tools`、`runtime -> skills` 不可逆（`1-5-runtime-full-closed-loop.md:146-154`）。
4. **10 步编排顺序与短路分支**：严格按 AC1 的 10 步顺序，Blocked/ReadOnly 短路、RuntimeValidationGate 初检先于 Reviewer 审查、retryable_error 最多 1 次重试、blocking_error 不提交（`1-5-runtime-full-closed-loop.md:13-23`）。
5. **CliViewModel 禁止字段**：返回值不得含 `event_type`/`state_change`/`DomainEvent`/`hidden_chain_of_thought`/完整正文（AC11，`1-5-runtime-full-closed-loop.md:23`）。

## Out of Scope Issues（不属本 Story、开发期无须处理）

- `PHASE-ISSUE-003`（5-1 SourceRef 字段数）→ 归属 5-1，1-5 用 fake MemoryReadAdapter 不消费真实 5-1。
- `PHASE-ISSUE-004`（2-1 event_id 空 fixture）→ 归属 2-1，1-5 通过 1-4 间接依赖，不直接实现 append。
- `PHASE-ISSUE-007`/`019`（7-1 CLI 文案/样张）→ 归属 7-1，1-5 不实现 CLI 真实交互。
- `PHASE-ISSUE-009`（4-1 工具白名单）→ 归属 4-1，1-5 不直接执行工具。
- `PHASE-ISSUE-010`~`016`（6-3~6-9 Skill 内容）→ 只硬阻塞 3-8/3-4/3-6/3-7 真实模型切换，1-5 用 fake SkillContract 不受影响。
- `PHASE-ISSUE-018`（3-5 三态样例）→ 归属 3-5，1-5 用 fake ReviewerHarness 返回固定 accepted。

---

## Required During Dev（写入本 Story 执行计划）

1. **fake 策略落位**：在 `superinterviewer/agents/fake_harness.py`（新增）搭建最小 fake `AgentHarness.run` 与 `ReviewerHarness.review`；fake `ContextPack`/`SkillContract`/`MemoryReadAdapter`/`Store` 可复用 1-4 已建立的 `WorkspaceStore` Protocol fake 壳层模式（`superinterviewer/runtime/commit.py:38-43`、`tests/test_commit_domain_event.py`）。所有 fake 须标注临时性质。
2. **签名对齐**：调用 1-1/1-2/1-3/1-4 时以实际落地签名为准；在 Dev Agent Record 记录与 Story 假设的差异（command_role token、commit_domain_event 参数），按 `1-5-runtime-full-closed-loop.md:141` 规则不反向改上游。
3. **集成测试隔离**：用 `tempfile.TemporaryDirectory()` 隔离工作区，断言 `events.jsonl` 内容与 `CliViewModel` 结构（AC8，`1-5-runtime-full-closed-loop.md:189`）。fake Store 须能产出可验证的 `events.jsonl` 内容。
4. **单元测试覆盖**：7 个内部方法逐一测试以验证"委托而非重实现"（AC10），并覆盖 Blocked/ReadOnly/二次守卫/非法草稿/retryable/blocking 路径（`1-5-runtime-full-closed-loop.md:190-196`）。
5. **done-registration 阶段**：完成本 Story 后须引用 `PHASE-ISSUE-001` 并写明采用的 review/re-review 证据标准（台账第 26 行阻断规则），否则 done 登记须降级为 `BLOCKED_LEDGER_OPEN`。
6. **范围声明**：本 Story 不实现真实 CLI（EPIC 7）、真实 Agent 模型（3-8）、真实 Tool（EPIC 4）；不修改 `state_guard.py`/`command_router.py`/`validation_gate.py`/`commit.py` 内部实现（`1-5-runtime-full-closed-loop.md:141`）。

---

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md`
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md`
7. `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md`
8. `_bmad-output/implementation-artifacts/stories/1-1-state-guard.md`
9. `_bmad-output/implementation-artifacts/stories/1-2-command-router.md`
10. `superinterviewer/runtime/commit.py`（核对公开接口）
11. 磁盘 listing：`superinterviewer/runtime/`、`superinterviewer/contracts/`、`superinterviewer/storage/`（不存在）、`superinterviewer/agents/`（不存在）、`tests/`

> 备注：必读输入中的 `mvp_execution_design.md`、`execution_graph.md`、`epics_v2-1.md`、`contraction.md`、`epics_contract_binding.md` 的相关行号已通过 Story 1-5 正文与上游 Story（1-1~1-4、story-index）的 Source 引用间接核对（Story 1-5 References 段 `1-5-runtime-full-closed-loop.md:220-249` 全部带行号），未发现缺失行号或模糊引用。

---

## Evidence（证据索引，file_path:line_number）

- 目标 Story 状态与策略：`_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:3`（Status）、`:13-23`（AC1-AC11）、`:42-45`（Tasks）、`:141`（签名漂移化解规则）、`:146-154`（控制边界）、`:160-175`（依赖前置与 fake 应对）、`:179-183`（fake/stub/real 策略）、`:190-196`（测试方式）。
- 关键路径定位：`_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:53`、`:177`。
- 前置状态（sprint-status）：`_bmad-output/implementation-artifacts/sprint-status.yaml:39-42`（1-1~1-4 done）、`:43`（1-5 ready-for-dev）、`:47-48`（2-1/2-2）、`:52-56`（3-1~3-5）、`:69`（5-2）、`:73-74`（6-1/6-2）、`:59`（3-8 blocked）。
- story-index 1-5 行：`_bmad-output/implementation-artifacts/stories/story-index.md:41`（ready-for-dev，关键路径汇合点）。
- 前置产物（磁盘）：`superinterviewer/runtime/state_guard.py`、`superinterviewer/runtime/command_router.py`、`superinterviewer/runtime/validation_gate.py`、`superinterviewer/runtime/commit.py`、`tests/test_state_guard.py`、`tests/test_command_router.py`、`tests/test_runtime_validation_gate.py`、`tests/test_commit_domain_event.py` 均存在（见 Files Read #11 listing）。
- 1-1 File List：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md`（File List 段，含 `superinterviewer/runtime/state_guard.py`）。
- 1-2 File List：`_bmad-output/implementation-artifacts/stories/1-2-command-router.md`（File List 段，含 `superinterviewer/runtime/command_router.py`）。
- 1-3 File List：`_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:178-183`。
- 1-4 File List：`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:191-196`。
- 1-4 commit.py 公开接口：`superinterviewer/runtime/commit.py:11-46`（`SessionCommand`/`SessionState`/`WorkspaceStore` Protocol）、文件头 docstring 声明"Only this module may call WorkspaceStore.append_event"。
- FA-INV-01~10：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251-260`。
- FA-INV 与本 Story 控制边界对齐：`_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:55-61`（FA-INV-01/02/03/04/08 显式引用）、`:146-154`（不越界条款覆盖 FA-INV-05/06/07/09/10）。
- 台账规则与命中：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`（PHASE-ISSUE-001，PROCESS-GATE-ALL，只阻塞 done-registration）、`:18-21`（阻断总则）。
- fake 策略授权来源：`_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:20`（EPIC 1 AC8）、`:179-183`（MOCK STRATEGY MAP 引用）。
- control-resolution-plan.md 存在性确认：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`（存在，Story 1-5 第 230-232 行引用有效）。

---

## Execution Advice

**允许进入 `bmad-dev-story`。**

理由总结：
1. 四个必须 real 的 Runtime 前置（1-1/1-2/1-3/1-4）全部 `done` 且产物、Dev Agent Record、File List 均落地——未触发 `BLOCKED_PREDECESSOR_STATUS` 或 `BLOCKED_PREDECESSOR_ARTIFACTS`。
2. fake-allowed 前置（2-1/2-2/5-2/6-1/6-2/3-1~3-5）虽未 done，但 Story 自身的 fake/stub/real 策略已将其设计为可跑通闭环的验收路径（EPIC 1 AC8 + execution_graph.md MOCK STRATEGY MAP），`story-index` 与 `sprint-status` 均标 1-5 为 `ready-for-dev`。
3. 台账无 P0、无归属 1-5 的 P1/P2、无 ProductDecision 命中；唯一触及的 `PHASE-ISSUE-001` 仅阻塞 done-registration，不阻塞 dev。
4. 控制边界与 FA-INV-01~10 一致；References 全部带行号，无影响实现判断的模糊引用。
5. 记录的两条 P1（command_role token 漂移、commit_domain_event 签名差异）已被 Story 第 141 行化解规则覆盖，不影响实现判断，不阻塞。

开发代理进入 `bmad-dev-story` 时须把本报告"Required During Dev"六条纳入执行计划，并在 Dev Agent Record 中记录接口签名差异与 fake 组件临时性质。
