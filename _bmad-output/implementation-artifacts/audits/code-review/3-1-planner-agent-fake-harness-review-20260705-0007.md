# Code Review — Story 3-1: PlannerAgent fake harness

- Review Date: 2026-07-05 00:07
- Story Key: `3-1-planner-agent-fake-harness`
- Story File: `_bmad-output/implementation-artifacts/stories/3-1-planner-agent-fake-harness.md`
- Baseline Commit: `2619943f2ae94f88e1aef4a65ca27b6b0b629840`
- Reviewer: bmad-code-review (GPT-5 Codex dev record; review run by code-review workflow)
- Review Mode: `full` (spec = Story file + contraction.md + epics_v2-1.md + execution_graph.md + final-architecture-v1.md)
- Read-only audit: no files modified.

## Verdict: PASS

## Done Eligibility: YES

## Done Blockers: 无

---

## Ledger Issue Review

| Issue ID | 归属 | 台账当前状态 | 本 Story 触发时机 | 本轮处理 | 证据 | 台账建议更新 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story 的 `done registration`（**review 阶段不触发**） | 不触发；review 只确认 `PASS` + `Done Eligibility=YES`，不登记 done | 本复审 `Verdict: PASS`、`Done Eligibility: YES`、`Allowed Status Transition: review -> done`；与 5-2/6-1 复审证据标准一致（`5-2-context-pack-builder-re-review-20260704-1746.md`、`6-1-skill-loader-and-enforcement-re-review-20260704-1953.md`） | 保持 `OPEN`；后续 `review -> done` 登记时引用本复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为证据标准 |
| `PHASE-ISSUE-025` | `2-1-event-store-append`（已 TRANSFERRED 至 5-1/EPIC 3） | `TRANSFERRED` | EPIC 3（`3-1`~`3-5`）preflight、dev | 3-1 范围内子项处理：不修改 `storage/`；确保 `PlannerAgentFakeHarness` 只消费 `ContextPack.source_refs` 并产出非空 `AgentDraft.source_refs`；无越权 import | `superinterviewer/agents/planner_agent.py:89-92`（`_source_refs` 非空保证）、`planner_agent.py:34,45,65`（顶层与每条 coverage 的 `source_refs` 均非空）、`tests/test_planner_agent_fake_harness.py:131-133,144-147`（真实片段 ID 与占位两条路径测试）；`git status --porcelain superinterviewer/agents/fake_harness.py` 空（未修改 storage 层与既有 fake 桩）；`superinterviewer/agents/harness.py:5-6`、`planner_agent.py:8-10` 仅 import `agents/`/`context/`/`contracts/` | 保持 `TRANSFERRED`；子项 (a) 顶层未知字段拒绝与子项 (c) runtime 富化上移仍留给后续集成 Story（`fix-before-integration`） |

台账绑定结论：3-1 声称处理的台账问题（`PHASE-ISSUE-001` 证据标准对齐、`PHASE-ISSUE-025` 3-1 范围内 source_refs 非空 + 不改 storage + 无越权 import）均有代码与测试证据，处理充分。`PHASE-ISSUE-001` 在 review 阶段不触发；`PHASE-ISSUE-025` 3-1 范围内子项已提供证据，子项 (a)/(c) 按台账原结论继续 TRANSFERRED。无"声称处理但无证据"情形。

---

## P0: 必须阻塞 done 的问题

无。

## P1: 必须修复后才能 done 的问题

无。

## P2: 可后续处理但需记录的问题

| P2 ID | 描述 | 证据 | 分类 |
| --- | --- | --- | --- |
| P2-1 | `story-index.md` 对 3-1 状态投影滞后：显示 `ready-for-dev`，而 Story 正文（`3-1-planner-agent-fake-harness.md:7` = `review`）与 `sprint-status.yaml:52`（`3-1-planner-agent-fake-harness: review`）均已一致为 `review`。属生成索引快照滞后，不影响真实执行门禁。 | `story-index.md:44`（`ready-for-dev`）、`3-1-planner-agent-fake-harness.md:7`（`review`）、`sprint-status.yaml:52`（`review`） | `fix-during-status-registration` |
| P2-2 | 既有 `superinterviewer/agents/fake_harness.py` 临时桩 `FakeAgentHarness` 仍被 `tests/test_runtime_full_closed_loop.py` 与 `tests/test_skill_loader.py` 使用；3-1 新增正式 `PlannerAgentFakeHarness` 但未切换 1-5 调用面（Dev Agent Record 明确将调用面切换留给后续集成 Story）。影响 1-5/3-8 集成调用面，不影响 3-1 自身验收。 | `superinterviewer/agents/fake_harness.py:14-31`（`FakeAgentHarness` 仍在位，文件 `git status` 空＝未修改）；`3-1-planner-agent-fake-harness.md:189,227`（Dev 声明不触碰未授权文件） | `fix-before-integration` |
| P2-3 | `PHASE-ISSUE-025` 子项 (a) 顶层 `additionalProperties:false` 未执行、子项 (c) `_runtime_event_record` 领域字段富化上移未完成，按台账结论继续留给集成 Story。3-1 范围内已闭合"不改 storage + source_refs 非空"部分。 | `phase-issue-ledger.md:50`（台账条目）；`superinterviewer/storage/event_validation.py`、`superinterviewer/storage/workspace_store.py:48-65`（证据保留，未恶化） | `fix-before-integration` |
| P2-4 | Dev Notes 第 73 行声称"依赖 `superinterviewer/contracts/`（…`ContextPack`…）"，但 `ContextPack` 实际从 `superinterviewer.context`（EPIC 5 MEMORY_LAYER）导入。该依赖被 `execution_graph.md` 依赖表 L4.A1→L2.M2（"L4.A1-L4.A4 Generation Agents | L2.M2、L3.S2"）明确允许，未违反 FORBIDDEN DEPENDENCIES（禁列仅 `runtime/`/`storage/`/`tools/`），代码正确，仅 Dev Notes 措辞不精确。 | `3-1-planner-agent-fake-harness.md:73`；`superinterviewer/agents/planner_agent.py:9`（`from superinterviewer.context import ...`）；`execution_graph.md:143`（L4.A1→L2.M2） | `defer` |
| P2-5 | 测试文件本地重复定义 `JsonValue`（`test:15`）与 `FORBIDDEN_FIELDS`（`test:16`），未复用 `superinterviewer/contracts/skill_contract_validate.py` 与 `planner_agent.FORBIDDEN_FIELDS`；若生产侧禁用字段集合调整，测试侧可能漂移。同时 `_skill_id` 防御性拒绝分支（`AgentHarnessContractError`）无测试覆盖（AC 11 只要求可读 `skill_id`，已覆盖；防御分支为额外守护，非 AC）。 | `tests/test_planner_agent_fake_harness.py:15-16`；`superinterviewer/agents/planner_agent.py:78-86` | `defer` |
| P2-6 | `AgentHarnessContractError` 以 `@dataclass(frozen=True, slots=True)` 继承 `Exception` 的写法非常规（dataclass + Exception + slots 交互在极端子类化场景有边界），功能正常但风格非主流。 | `superinterviewer/agents/planner_agent.py:23-29` | `defer` |

## P2 Disposition

- P2-1 → `fix-during-status-registration`：`story-index.md` 仅快照滞后，Story 正文与 `sprint-status.yaml` 已一致 `review`，按硬性规则留给状态登记阶段刷新，不阻塞当前 `Done Eligibility: YES`。
- P2-2 → `fix-before-integration`：影响 1-5/3-8 调用面切换，不影响 3-1 登记 done；Dev 已在 Dev Agent Record 声明留给后续集成 Story。
- P2-3 → `fix-before-integration`：台账 `PHASE-ISSUE-025` 子项 (a)/(c) 影响集成/真实 runtime 路径，不影响 3-1 登记 done；保持台账 `TRANSFERRED`。
- P2-4 → `defer`：Dev Notes 措辞不精确，代码与执行图一致，不影响后续 Story 开工或集成。
- P2-5 → `defer`：测试侧重复定义与防御分支未测，非阻塞清洁度问题，不影响后续 Story 开工或集成。
- P2-6 → `defer`：异常类风格非主流但功能正常，不影响后续 Story 开工或集成。

所有 P2 已登记并分类为五类之一，无未分类 P2。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 判定 |
| --- | --- | --- | --- |
| AC 1 接口签名 `AgentHarness.run(task,context,skill)->AgentDraft` | `superinterviewer/agents/harness.py:33-34`（`AgentHarness` Protocol + `run` 签名）；`superinterviewer/agents/planner_agent.py:32-33`（`PlannerAgentFakeHarness.run` 同签名） | `tests/test_planner_agent_fake_harness.py:100`（`harness: AgentHarness = PlannerAgentFakeHarness()` 赋值通过类型检查，`run` 调用成功） | ✅ |
| AC 2 `output_type="coverage_plan"`、`agent_id="PlannerAgent"` | `planner_agent.py:41,43`（`agent_id="PlannerAgent"`、`output_type="coverage_plan"`） | `test:110-111`（`assertEqual("PlannerAgent", ...)`、`assertEqual("coverage_plan", ...)`） | ✅ |
| AC 3 `content.coverage` >= 3，每条含 6 字段 | `planner_agent.py:15-20`（4 条考点）、`planner_agent.py:55-68`（每条组装 `coverage_id`/`name`/`weight`/`rationale`/`initial_status`/`source_refs`） | `test:122-129`（`assertGreaterEqual(len(coverage), 3)`、6 字段 `issubset`、`initial_status=="not_started"`） | ✅ |
| AC 4 考点语境固定后端/服务端工程 | `planner_agent.py:15-20`（分布式系统设计/数据库与存储/并发与性能/系统架构与技术选型） | `test:127`（`name` ∈ 白名单 4 项） | ✅ |
| AC 5 动态回填 `draft_id`/`task_id`/`session_id`/`skill_id`/`created_at` | `planner_agent.py:38-40,42,49`（`draft_id=f"draft_{uuid4().hex}"`、`task_id`/`session_id` 取自 `task`、`skill_id` 取自 `skill`、`created_at=datetime.now(tz=UTC).isoformat()`） | `test:112-118`（`task_id`/`session_id`/`skill_id` 一致、两次 `draft_id` 不同、`confidence` ∈ 枚举、`datetime.fromisoformat(created_at)` 可解析） | ✅ |
| AC 6 顶层与每条 `source_refs` 非空，引用 ContextPack 实际片段 ID；缺则占位 + warning | `planner_agent.py:34,45,65,89-92`（`_source_refs`：有则复制 `context.source_refs`，无则占位 `resume_snippet_placeholder` + warning） | `test:131-133`（含真实 ID 时断言非空且含 `resume_fragment_001`/`job_fragment_001`）；`test:144-147`（无 ref 时断言含占位 + warning 文本） | ✅ |
| AC 7 `confidence` ∈ {high,medium,low}（fake 固定 medium），`audit_summary` 不含隐藏思维链 | `planner_agent.py:46,48`（`confidence="medium"`、`audit_summary="此为 fake harness 固定输出，未调用真实模型。"`） | `test:116-117`（`confidence` ∈ 枚举、`audit_summary` 含 "fake harness"） | ✅ |
| AC 8 禁止字段递归扫描（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type`） | `planner_agent.py:13`（`FORBIDDEN_FIELDS` frozenset）、`planner_agent.py:51,105-119`（返回前 `_ensure_no_forbidden_fields` 递归自检，命中即 raise `AgentHarnessContractError`） | `test:16,62-74`（`assert_no_forbidden_keys` 递归断言）、`test:134,148`（两条路径均断言） | ✅ |
| AC 9 不决定流程（无 `next_state`/流程跳转，只给 `rationale`） | `planner_agent.py:13` + `51`（禁用字段含 `next_state`/`transition` 等并自检）；`planner_agent.py:63`（仅 `rationale` 推荐理由字段） | `test:134,148`（`assert_no_forbidden_keys` 覆盖 `next_state`/`transition` 等） | ✅ |
| AC 10 `agents/` 新增代码不 import `storage/`/`tools/`/`runtime/` | `harness.py:5-6`（仅 import `superinterviewer.context`、`superinterviewer.contracts.skill_contract_validate`）；`planner_agent.py:8-10`（仅 import `agents.harness`、`context`、`contracts.skill_contract_validate`） | `test:150-161`（读取两文件源码，`assertNotIn` `superinterviewer.storage`/`superinterviewer.tools`/`superinterviewer.runtime`） | ✅ |
| AC 11 `skill: SkillContract` 参数仅用于回填 `skill_id`，接受参数并读取字段 | `planner_agent.py:42`（`"skill_id": _skill_id(skill)`）；`planner_agent.py:78-86`（`_skill_id` 读取 `skill.get("skill_id")`，非空字符串校验） | `test:114`（`assertEqual(task.skill_id, first["skill_id"])`，传入 `{"skill_id":"coverage_plan_v1"}` 后回填一致） | ✅ |
| AC 12 单元测试覆盖 AC 2-10 | `tests/test_planner_agent_fake_harness.py:97-165`（3 个测试方法，覆盖 AC 2-10 全部断言） | `python -B -m unittest tests.test_planner_agent_fake_harness -v` → `Ran 3 tests ... OK` | ✅ |

AC 覆盖结论：12/12 AC 全部有代码与测试证据。

---

## Boundary Check

| 控制边界 | 核对 | 证据 | 结论 |
| --- | --- | --- | --- |
| FA-INV-04（Agent Layer 只拥有 EXECUTION） | `PlannerAgentFakeHarness.run` 仅返回 `AgentDraft`，不写 `events.jsonl`/`state.json`、不决定 `lifecycle_state` 迁移、不调用 `ToolRequest`/`ToolRouter` | `planner_agent.py:32-52`（纯组装 + 自检 + 返回，无任何 I/O 或状态写入）；无 `runtime`/`storage`/`tools` import | ✅ 未越权 |
| FA-INV-08（框架输出必须先降级为 `AgentDraft`/`ToolResult`/`ReviewResult` 再经 Runtime 决策） | `run()` 返回值即降级后的 `AgentDraft` 字典；不直接触发 Runtime 流程 | `planner_agent.py:36-50`（返回 `AgentDraft` 字典，13 字段齐备） | ✅ |
| FORBIDDEN DEPENDENCIES（`agents/` 不得 import `runtime/`/`storage/`/`tools/` 实现；依赖表 L4.A1→L2.M2/L3.S2 允许 ContextPack/SkillContract） | 实际 import 仅 `agents.harness`、`context`（ContextPack/SourceRef/SourceSpan，对应 L2.M2）、`contracts.skill_contract_validate`（JsonObject/JsonValue） | `harness.py:5-6`、`planner_agent.py:8-10`；`execution_graph.md:143,151` | ✅ 未违反 |
| AgentDraft 禁用字段（contraction.md L128-136） | 实现 `FORBIDDEN_FIELDS` 与 contraction 清单完全一致（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type`），返回前递归自检 | `planner_agent.py:13` 与 `contraction.md:132-136` 逐项一致 | ✅ |
| AgentDraft schema（`additionalProperties:false` + 13 required fields） | 产出 draft 恰好 13 字段，无多余键，满足 `agent_draft.schema.json` 顶层 closed content | `planner_agent.py:36-50` 与 `superinterviewer/contracts/agent_draft.schema.json:74-88,40` 逐字段对齐 | ✅ |
| source_refs 非空规则（`x-source-refs-rule`） | 顶层 `source_refs` 与每条 coverage 的 `source_refs` 均至少 1 条；缺 ContextPack ref 时用占位并 warning | `planner_agent.py:34,45,65,89-92`；`agent_draft.schema.json:136-142`（minItems:1） | ✅ |
| audit_summary 隐私规则（不含 hidden chain-of-thought） | `audit_summary` 为固定中文短句，无任何推理链 | `planner_agent.py:48` | ✅ |
| fake/stub/real runtime 策略（本 Story 仅 fake provider，不接真实模型，不依赖 6-3） | `run` 为纯函数，无网络/模型调用；未 import 6-3 Skill 内容；未 import OpenAI Agents SDK | `planner_agent.py:1-10`（仅 stdlib + contracts/context/agents）；无 `openai`/`agents.sdk` import | ✅ |
| 不实现 RuntimeValidationGate 拒绝分支（属 1-3） | 3-1 只做源头保证（自检 raise），未实现 Runtime 校验门 | `planner_agent.py:51,105-119`（仅 local 自检，不调用 1-3 门） | ✅ |
| 不实现 ReviewerAgent 逻辑（属 3-5） | 未新增 reviewer 相关代码 | `superinterviewer/agents/` 仅 `harness.py`/`planner_agent.py`/既有 `fake_harness.py` | ✅ |
| 不修改 `storage/`/`tools/`/`runtime/` 与未授权 `fake_harness.py` | `git status` 空（fake_harness.py 未改）；storage/tools/runtime 未触碰 | `git status --porcelain superinterviewer/agents/fake_harness.py` 空；新增仅 `harness.py`/`planner_agent.py`/test | ✅ |

边界核对结论：FA-INV-01~10 中与 3-1 相关的不变量（FA-INV-04、FA-INV-08）与 FORBIDDEN DEPENDENCIES、AgentDraft 禁用字段、schema closed content、source_refs 非空、fake/real 策略全部一致，无越权。

---

## Test Evidence

本轮实跑（read-only，未修改任何文件）：

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_planner_agent_fake_harness -v` | `Ran 3 tests ... OK`（3/3：接口与动态字段、占位 ref + warning、import 边界） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | `Ran 149 tests ... OK`（含 1-5 `test_runtime_full_closed_loop`、6-1 `test_skill_loader`、5-2 `test_context_pack_builder` 回归全绿） |
| `python -B -m superinterviewer.contracts.validate` | `ok: true`（fixture 全部 `matched: true`，含 `agent_draft` schema） |
| `python -B -m compileall -q superinterviewer\agents tests\test_planner_agent_fake_harness.py` | 通过（无输出） |
| `python .../check-no-excuse-rules.py superinterviewer/agents/harness.py superinterviewer/agents/planner_agent.py tests/test_planner_agent_fake_harness.py` | `no violations in 3 file(s)` |
| `git diff --check -- superinterviewer/agents/harness.py superinterviewer/agents/planner_agent.py tests/test_planner_agent_fake_harness.py` | exit 0（无 whitespace error） |
| LOC（纯非空非注释） | `harness.py=21` / `planner_agent.py=98` / `test=126`，均 < 250 上限 |

测试质量：成功路径（有 ref）、失败/边界路径（无 ref → 占位 + warning）、边界路径（import 子串扫描、禁用字段递归扫描）均覆盖；测试断言行为（字段值、非空、枚举、ID 一致、draft_id 唯一、ISO 8601 可解析、禁用键缺失）而非实现细节。回归未破坏 1-5/5-2/6-1 已 done Story 契约（149/149 全绿）。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 Status | `review`（`3-1-planner-agent-fake-harness.md:7`） | — |
| `sprint-status.yaml` | `3-1-planner-agent-fake-harness: review`（`sprint-status.yaml:52`） | ✅ 与正文一致，**未提前 done** |
| Dev Agent Record | 完整（Agent Model、Preflight Triage、Story Issue IDs、Issue Handling Summary、Debug Log References、Completion Notes、File List、Suggested Ledger Status Changes、Change Log 全在位，`3-1-planner-agent-fake-harness.md:161-231`） | ✅ 齐全 |
| File List | `harness.py` + `planner_agent.py` + `test_planner_agent_fake_harness.py` + Story + sprint-status（`3-1-planner-agent-fake-harness.md:215-222`） | ✅ 与实测产物一致（三文件均在工作区在位，前两者为未跟踪新文件） |
| `story-index.md` | `ready-for-dev`（`story-index.md:44`） | ⚠️ 滞后（P2-1，`fix-during-status-registration`，不阻塞） |
| 前置 5-2 状态/产物 | `done` / `context_pack_builder.py` + `context/__init__.py` 在位 | ✅ 满足硬依赖 |
| 前置 6-1 状态/产物 | `done` / `superinterviewer/skills/loader.py` 在位；`SkillContract` 真实返回面 `JsonObject` 可用 | ✅ 满足硬依赖 |
| 软依赖 0-4 / 0-1 | `done` / `agent_draft.schema.json`、`common_types.schema.json`、`skill_contract_validate.py` 在位 | ✅ 满足 |
| 台账 `PHASE-ISSUE-001` | `OPEN`（PROCESS-GATE-ALL，review 阶段不触发） | ✅ 保持 `OPEN` 正确 |
| 台账 `PHASE-ISSUE-025` | `TRANSFERRED`（3-1 范围内子项已提供证据，(a)/(c) 继续 TRANSFERRED） | ✅ 与 Dev 建议一致 |
| 工作区文件状态 | `harness.py`/`planner_agent.py`/`test` 为未跟踪新文件；既有 `fake_harness.py` 未修改 | ✅ 与 `review` 阶段一致（待 done-registration 阶段提交） |

一致性结论：Story 正文 / sprint-status / Dev Agent Record / File List 一致；sprint-status 当前仍为 `review`，未提前 `done`。`story-index.md` 滞后为 P2-1，按分类留给 status-registration 阶段刷新，不阻塞。

Story Index 一致性判定：`story-index.md` 仅表现为当前 Story 状态快照滞后（生成索引未刷新 3-1 的 `review`），Story 正文与 `sprint-status.yaml` 已一致为 `review`，按硬性规则分类为 `fix-during-status-registration`，不影响真实执行门禁，不阻塞 `Done Eligibility: YES`。

---

## Required Fixes

给修复代理的最小修复清单（本 Story 已 `PASS`，下列均为非阻塞 P2，状态登记阶段或后续 Story 处理）：

1. **P2-1（`fix-during-status-registration`）**：状态登记阶段将 `story-index.md:44` 的 `3-1` 由 `ready-for-dev` 刷新为 `review`（与 `sprint-status.yaml` 一致），并同步顶部计数。
2. **P2-2（`fix-before-integration`）**：后续 EPIC 3 集成 Story（或 3-8 real model 阶段）切换 1-5/6-1 调用面，将 `FakeAgentHarness` 替换为 `PlannerAgentFakeHarness`，并登记调用面切换或删除 `fake_harness.py` 临时桩条件。
3. **P2-3（`fix-before-integration`）**：台账 `PHASE-ISSUE-025` 子项 (a)/(c) 在集成 Story 中处理（顶层未知字段拒绝、runtime 富化上移），保持台账 `TRANSFERRED`。
4. **P2-4/P2-5/P2-6（`defer`）**：可选清洁度项——Dev Notes 措辞校准（ContextPack 来源）、测试复用 `FORBIDDEN_FIELDS`/`JsonValue` 并补 `_skill_id` 拒绝分支测试、`AgentHarnessContractError` 风格归一化；不影响 3-1 验收。

无 P0/P1 修复项。

---

## Status Registration Handoff

- **Story Key**: `3-1-planner-agent-fake-harness`
- **Review Verdict**: `PASS`
- **Done Eligibility**: `YES`
- **P0 Count**: 0
- **P1 Count**: 0
- **P2 Count**: 6
- **P2 Disposition Summary**:
  - P2-1 → `fix-during-status-registration`（story-index 状态快照滞后）
  - P2-2 → `fix-before-integration`（fake_harness.py 调用面切换留给集成 Story）
  - P2-3 → `fix-before-integration`（PHASE-ISSUE-025 子项 (a)/(c) 留给集成 Story）
  - P2-4 → `defer`（Dev Notes ContextPack 来源措辞）
  - P2-5 → `defer`（测试侧重复定义 + 防御分支未测）
  - P2-6 → `defer`（AgentHarnessContractError 风格）
- **Blocking Codes**: 无
- **Allowed Status Transition**: `review -> done`

> 依据硬性判定规则：`Verdict: PASS`、`Done Eligibility: YES`、`P0 Count: 0`、`P1 Count: 0`，所有 P2 已登记并分类为五类之一（无未分类 P2），测试证据完整（3/3 + 149/149 回归 + `ok: true`）。状态登记代理可将 `3-1` 由 `review` 推进为 `done`，登记时引用本复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为 `PHASE-ISSUE-001` 证据标准，并刷新 `story-index.md`（P2-1）。`PHASE-ISSUE-001` 保持 `OPEN`；`PHASE-ISSUE-025` 保持 `TRANSFERRED`。P2-2/P2-3 留给后续集成 Story。
