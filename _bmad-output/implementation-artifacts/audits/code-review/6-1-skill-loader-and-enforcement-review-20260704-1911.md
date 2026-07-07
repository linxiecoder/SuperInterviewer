# Code Review — Story 6-1: SkillLoader 加载与 SkillContract 版本/输入输出 schema/allowed_agents 强制校验

> 类型：单 Story 代码审计（只读）。除本报告外未修改任何文件。
> 工作区：D:\Code\SuperInterviewer
> 目标 Story：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
> Baseline commit：`9f5dbd233e2acc513192c572756bb30d13955333`（Story frontmatter `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:2`）
> 审计时间：2026-07-04 19:11
> 证据格式：`file_path:line_number`

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

---

## P1：必须修复后才能 done 的问题

无。

---

## P2：可后续处理但需记录的问题

- **P2-1**：`superinterviewer/skills/fixtures/skill_loader/valid_contract.json` 为未被任何测试引用的死 fixture。
  - 证据：仓库全量 grep `valid_contract` 仅命中 Story 文件 `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:67` 与 `:159`（File List 声明），无测试或实现代码引用；成功路径由注册表 fixture `superinterviewer/skills/fixtures/registry/fixture_skill_v1.json` 驱动（`tests/test_skill_loader.py:61-72` 的 `test_load_skill_contract_when_registered_returns_contract` 与 `:126-146` 的 combo 测试）。该文件内容与 `fixture_skill_v1.json` 完全重复（逐字段一致）。
  - 影响：纯清洁度问题，不影响 AC7（4 类失败 + 1 类成功 fixture 已由其它 fixture 满足）或后续 Story。
  - 不阻塞 done。

- **P2-2**：`story-index.md` 状态快照滞后。`_bmad-output/implementation-artifacts/stories/story-index.md:56` 将 `6-1-skill-loader-and-enforcement` 列为 `ready-for-dev`，且总览计数（`:14`、`:116`）仍为「done=17 / ready-for-dev=20」未含 6-1 的 `review`；而 Story 正文（`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:7`）与 `sprint-status.yaml:73` 均为 `review`，两者已一致。
  - 影响：仅索引快照滞后，不影响真实执行门禁（Story 正文与 sprint 一致）。
  - 不阻塞 done。

- **P2-3**：`SkillLoader.load` 未检测注册表中 `skill_id` 重复。当多个 registry 文件声明同一 `skill_id` 时，`superinterviewer/skills/loader.py:29-39` 按 `sorted(glob("*.json"))` 顺序返回首个匹配，静默丢弃其余，与 AC1「唯一对应」(`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:19`) 的字面强度存在张力。
  - 影响：6-1 范围内 fixture 受控，无重复；但 6-3~6-9 将基于本 loader 注册真实 Skill，若误重名将静默取首个，行为难诊断。
  - 不阻塞 6-1 done；影响下游 6-3~6-9 的 loader 契约鲁棒性。

- **P2-4**：`DEFAULT_REGISTRY_DIR` 指向占位目录 `superinterviewer/skills/fixtures/registry/`（`superinterviewer/skills/loader.py:15`），而 0-6 的 7 个内置 Skill 骨架 fixture 位于 `superinterviewer/contracts/fixtures/skill_contract/`（preflight `_bmad-output/implementation-artifacts/audits/preflight/6-1-skill-loader-and-enforcement-preflight-20260704-1840.md:32`）。两者路径不同；6-3~6-9 落地真实 Skill 内容时，需明确是覆盖 `skills/fixtures/registry/`、还是把 loader 指向 `contracts/fixtures/skill_contract/`、或由调用方注入 `registry_dir`。
  - 影响：6-1 AC9 只要求占位 fixture 驱动 fake harness（已满足）；但下游 6-3~6-9 依赖本 loader，注册路径契约当前留白。
  - 不阻塞 6-1 done；影响下游 6-3~6-9 开工预检的产物路径与接口契约。

- **P2-5**：`tests/test_skill_loader.py:42,177` 在辅助函数 `_fixture_object` / `_task_from` 中直接 `unittest.TestCase()` 裸实例化作为 `require_object` / `require_string` 的 `self` 入参，依赖 `tests/test_skill_contract` 的断言辅助在无 runner 上下文下可工作。属测试写法气味，非缺陷。
  - 影响：仅测试可读性/惯用性。
  - 不阻塞 done。

---

## P2 Disposition

- **P2-1** → `defer`：死 fixture 清洁度问题，不影响后续 Story 开工、产物路径、接口契约或测试证据；可在 wave closeout 或后续清洁轮统一清理。
- **P2-2** → `fix-during-status-registration`：`story-index.md` 仅表现为当前 Story 状态快照滞后，且 Story 正文（`review`）与 `sprint-status.yaml`（`review`）已一致，按硬性规则归类为 `fix-during-status-registration`，不阻塞 `Done Eligibility：YES`。
- **P2-3** → `fix-before-next-story`：影响 6-3~6-9 开工预检的 loader 契约（`skill_id` 唯一性强制），无法在 status-registration-only 范围内修复，需在 6-3~6-9 开工前补重复检测（如重名抛 `SkillContractIncompleteError` 或新增 `DuplicateSkillError`）。
- **P2-4** → `fix-before-next-story`：影响 6-3~6-9 开工预检的产物路径与接口契约（真实 Skill 注册位置），需在 6-3~6-9 开工前明确 `DEFAULT_REGISTRY_DIR` 与 `contracts/fixtures/skill_contract/` 的关系（文档化或调整默认路径）。
- **P2-5** → `defer`：测试写法气味，不影响后续 Story 开工或集成。

P2 分类统计：`defer`=2（P2-1、P2-5）、`fix-during-status-registration`=1（P2-2）、`fix-before-next-story`=2（P2-3、P2-4）、`fix-before-wave-closeout`=0、`fix-before-integration`=0。无未分类 P2。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 `SkillLoader.load(skill_id) -> SkillContract` 按 0-6 结构从本地注册表解析唯一契约 | `superinterviewer/skills/loader.py:28-39`（`load` 按 `skill_id` 匹配返回 `JsonObject`，复用 0-6 `SKILL_CONTRACT_FIELDS`，不重定义字段）；`superinterviewer/skills/loader.py:7`（`from superinterviewer.contracts.skill_contract_validate import ... SKILL_CONTRACT_FIELDS`）；0-6 结构定义 `superinterviewer/contracts/skill_contract_validate.py:124-143` | `tests/test_skill_loader.py:61-72`（注册 ID 返回契约，断言 `skill_id`/`version`/`PLACEHOLDER_ONLY`） | 满足。返回类型为 `JsonObject`（`dict[str, JsonValue]`），即 0-6 materialized 的 `SkillContract`（0-6 未提供 dataclass，仅 JSON Schema + validator，见 `superinterviewer/contracts/skill_contract_validate.py:124`） |
| AC2 version 不一致抛 `SkillVersionMismatchError`，不进入 Agent 执行 | `superinterviewer/skills/loader.py:35-37`（version != expected → 抛 `SkillVersionMismatchError`）；`superinterviewer/skills/errors.py:14-21` | `tests/test_skill_loader.py:81-87`（`fixture_skill_v1` v2 → 抛 `SkillVersionMismatchError`）；fixture `superinterviewer/skills/fixtures/skill_loader/version_mismatch.json:3`（`"version": "skill_contract.v2"`） | 满足 |
| AC3 缺 12 必需字段之一抛配置错误 | `superinterviewer/skills/loader.py:32-34`（`_missing_fields` 非空 → 抛 `SkillContractIncompleteError`）；`superinterviewer/skills/loader.py:71-72`（`_missing_fields` 遍历 `SKILL_CONTRACT_FIELDS`）；12 字段集 `superinterviewer/contracts/skill_contract_validate.py:21-23` 与 AC3 列表逐一对应 | `tests/test_skill_loader.py:89-95`（缺字段 → 抛 `SkillContractIncompleteError`）；fixture `superinterviewer/skills/fixtures/skill_loader/missing_required_field.json` 缺 `prompt_template`（对比 `:24` 跳过该字段） | 满足 |
| AC4 `check_allowed_agent` 越权返回拒绝，不静默放行 | `superinterviewer/skills/enforcement.py:22-25`（`agent_id` 不在 `allowed_agents` → `EnforcementResult(allowed=False, reason="agent_not_allowed")`） | `tests/test_skill_loader.py:99-110`（`WriterAgent` 不在 `["PlannerAgent"]` → 拒绝）；fixture `superinterviewer/skills/fixtures/skill_loader/disallowed_agent.json:5,34` | 满足 |
| AC5 `check_output_schema` 不匹配返回 `retryable_error`，不自行提交/篡改 | `superinterviewer/skills/enforcement.py:27-33`（不匹配 → `EnforcementResult(allowed=False, reason="output_schema_mismatch", signal="retryable_error")`，不抛异常、不写事件） | `tests/test_skill_loader.py:112-124`（content `{"draft": ...}` 缺 `coverage_focus` → `retryable_error`）；fixture `superinterviewer/skills/fixtures/skill_loader/output_schema_mismatch.json:10` | 满足。语义对齐 `contraction.md:521` |
| AC6 纯校验/纯声明：不调 Agent/Tool、不写 events.jsonl/state.json、不存用户事实 | `superinterviewer/skills/enforcement.py:20-33`、`superinterviewer/skills/loader.py:19-47`（均无 Agent/Tool/event/state 调用；仅 `json.load` 读 fixture）；AST 扫描确认 `skills/*.py` 不 import `storage/tools/runtime`（见 Boundary Check） | `tests/test_skill_loader.py:149-172`（AST import 边界扫描）；fixture 全部 `PLACEHOLDER_ONLY` 占位文本，无真实简历/岗位/回答正文 | 满足 |
| AC7 ≥4 类失败 fixture + ≥1 类成功 fixture，均为结构占位 | 失败：`version_mismatch.json`、`missing_required_field.json`、`disallowed_agent.json`、`output_schema_mismatch.json`；成功：`registry/fixture_skill_v1.json`（+ 未用的 `valid_contract.json`，见 P2-1）；全部 `PLACEHOLDER_ONLY`（`fixture_skill_v1.json:24` 等） | 上述 fixture 被 `tests/test_skill_loader.py` 各场景引用 | 满足（4 失败 + 1 成功） |
| AC8 单测覆盖 AC1-9 + `skills/` 不 import `storage/tools/runtime` | 见各行实现证据 | `tests/test_skill_loader.py` 共 8 个测试方法（`:61,73,81,89,99,112,126,149`），全部通过；AST 扫描 `tests/test_skill_loader.py:149-172` | 满足 |
| AC9 fake 场景下 `SkillLoader`+`SkillContractEnforcer` 组合可独立驱动 fake harness | `superinterviewer/agents/fake_harness.py:20-37`（无真实模型调用） | `tests/test_skill_loader.py:126-146`（load → check_allowed_agent → `FakeAgentHarness().run` → check_output_schema 全绿） | 满足。无需 6-3~6-9 真实 Skill 内容 |

---

## Boundary Check

控制边界：**POLICY_LAYER**（`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:45`；`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md:175`）。

| 不变量 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 一致。enforcement 仅产出信号，不决策放行/重试/提交 | `superinterviewer/skills/enforcement.py:22-33`；`final-architecture-v1.md:251` |
| FA-INV-02 Runtime 唯一 STATE OWNER | 一致。不写 `state.json` | `superinterviewer/skills/loader.py:19-47`、`enforcement.py:20-33` 无 state 写入；AST 扫描不 import `storage` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 一致。不控流程 | 同上；`6-1-skill-loader-and-enforcement.md:43-50` |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | 一致。不代替 Agent 生成问题/点评 | `enforcement.py` 仅校验 `AgentDraft.content` 结构，不产出推理 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 一致。不引入 `ToolRequest`/`ToolRouter` | AST 扫描 `skills/*.py` 不 import `tools`；`6-1-skill-loader-and-enforcement.md:69` |
| FA-INV-06 Memory Layer 只拥有 MEMORY | 一致。不读写 Memory | `loader.py` 仅 `json.load` 本地 fixture，不触达 Memory/EventStore |
| FA-INV-07 Policy 由 Runtime 强制执行 | 一致。产出 `EnforcementResult` 信号，Runtime 决定强制；不替代 Reviewer | `enforcement.py:22-33` 返回 `EnforcementResult`，不产 `ReviewResult`；`6-1-skill-loader-and-enforcement.md:50,71` |
| FA-INV-08 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | 一致。enforcement 不产 `DomainEvent`，只产中间校验信号 | `enforcement.py` 返回 `EnforcementResult`（非 `DomainEvent`）；`6-1-skill-loader-and-enforcement.md:50` |
| FA-INV-09 events.jsonl 事实源 / state.json 可重建 | 一致。不写 events.jsonl/state.json | 实现与 AST 扫描均无 event/state 写入 |
| FA-INV-10 fact_conflict 正交阻塞标记 | 不适用。6-1 不处理生命周期状态或阻塞标记 | `6-1-skill-loader-and-enforcement.md` 范围不含 state lifecycle |

import 边界硬验证（AST 扫描 `superinterviewer/skills/*.py`）：
- `errors.py` imports：`__future__`、`dataclasses`（无 superinterviewer 模块）
- `loader.py` imports：`__future__`、`json`、`pathlib`、`typing`、`superinterviewer.contracts.skill_contract_validate`、`superinterviewer.skills.errors`（仅 contracts 类型 + 自身）
- `enforcement.py` imports：`__future__`、`dataclasses`、`typing`、`superinterviewer.contracts.skill_contract_validate`
- 命中 `superinterviewer.runtime/storage/tools`：无。满足 AC8（`6-1-skill-loader-and-enforcement.md:22`）。

注：测试文件 `tests/test_skill_loader.py:11` import `superinterviewer.agents.fake_harness.FakeAgentHarness`。AC8 边界仅约束 `superinterviewer/skills/` 目录代码（`6-1-skill-loader-and-enforcement.md:22`），不约束 `tests/`；且 `agents` 不在禁用列表（`storage/tools/runtime`）内。`FakeAgentHarness` 为 1-5 既存 fake（`superinterviewer/agents/fake_harness.py:21` 注释），无真实模型调用，符合 AC9「fake 场景」要求。不构成边界违反。

fake/stub/real runtime 策略：本 Story 全程使用本地 JSON fixture + 1-5 既存 `FakeAgentHarness`，无真实模型调用、无 stub 冒充 real。`fixture_skill_v1` 显式 `PLACEHOLDER_ONLY`（`superinterviewer/skills/fixtures/registry/fixture_skill_v1.json:24`），不冒充 0-6 的 7 个内置 Skill。

---

## Test Evidence

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_skill_loader -v` | `Ran 8 tests` / `OK`（8/8 通过） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | `Ran 141 tests` / `OK`（141/141 通过，含 0-6 既有测试与全回归） |
| `python -B -m superinterviewer.contracts.validate` | `"ok": true`（所有 0-6 fixture expected/actual matched） |
| `python -B -m compileall superinterviewer/skills tests/test_skill_loader.py -q` | 通过（无编译错误） |
| AST 扫描 `skills/*.py` 不 import `runtime/storage/tools` | 命中 0（见 Boundary Check） |

测试质量评估：
- 成功路径：`test_load_skill_contract_when_registered_returns_contract`（AC1）、combo 测试（AC4/AC5/AC9 成功侧）覆盖。
- 失败路径：`SkillNotFoundError`（未注册）、`SkillVersionMismatchError`（v2）、`SkillContractIncompleteError`（缺 `prompt_template`）、`agent_not_allowed`、`output_schema_mismatch` → `retryable_error`，5 类失败均覆盖。
- 边界路径：AST import 边界扫描覆盖 AC8；`FakeAgentHarness` 产出 `coverage_focus: ["backend"]` 与 `content_schema` 正好匹配（`superinterviewer/agents/fake_harness.py:79-80` vs `fixture_skill_v1.json:13-22`）。
- 行为而非实现细节：测试断言 `EnforcementResult.allowed/reason/signal` 与异常类型，未断言内部私有函数；`_matches_schema` 递归逻辑通过 fixture 行为间接验证。
- 覆盖缺口（非阻塞）：`_matches_schema` 对 `schema_type` 缺失分支、`additionalProperties` 不强制、`output_type` 一致性不校验（AC5 仅要求 content 匹配，见 `6-1-skill-loader-and-enforcement.md:23`，不在 AC 范围）。

---

## Status Consistency

| 项 | 值 | 证据 | 一致性 |
| --- | --- | --- | --- |
| Story 正文状态 | `review` | `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:7` | — |
| `sprint-status.yaml` | `review` | `_bmad-output/implementation-artifacts/sprint-status.yaml:73` | 与 Story 正文一致 ✓ |
| Dev Agent Record | 齐全（Agent Model=GPT-5 Codex、Debug Log、Completion Notes、File List） | `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:110-164` | 与 Story 状态一致 ✓ |
| File List | 13 项全部在盘 | `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:153-164`；实测 `superinterviewer/skills/{errors,loader,enforcement}.py`、5 个 `fixtures/skill_loader/*.json`、`fixtures/registry/fixture_skill_v1.json`、`tests/test_skill_loader.py` 均存在 | 一致 ✓（注：`valid_contract.json` 在盘但未用，见 P2-1） |
| `story-index.md` | `ready-for-dev`（滞后） | `_bmad-output/implementation-artifacts/stories/story-index.md:56` | 滞后（Story 正文与 sprint 已为 `review`）→ P2-2 `fix-during-status-registration` |
| 工作区 git 状态 | `superinterviewer/skills/` 与 `tests/test_skill_loader.py` 为未跟踪新文件；Story/sprint 为已修改未提交 | `git status --short` 实测 | 符合 `review` 阶段（dev 完成、待提交/待登记），不阻塞 |

`story-index.md` 一致性判定：仅状态快照滞后（`:56` 仍 `ready-for-dev`，总览计数 `:14,:116` 未含 6-1 `review`），Story 正文与 `sprint-status.yaml` 已一致为 `review`，不影响真实执行门禁。按硬性规则归类为 `fix-during-status-registration`。

---

## Ledger Issue Review

台账来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

筛选：归属 Story = `6-1-skill-loader-and-enforcement`，或 `PROCESS-GATE-ALL` 且触发时机命中 review。

| Issue ID | 归属 | 触发时机 | 命中 6-1 review | 证据 / 结论 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 `done registration` | 否（命中 done-registration，不命中 review） | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`；当前为 review 阶段，非 done-registration，不阻塞本轮 review。done-registration 阶段须引用本 Issue 并写明证据标准（复审 PASS / Done Eligibility=YES / Allowed Status Transition=review -> done），否则降级 `BLOCKED_LEDGER_OPEN`。台账建议：保持 `OPEN`，不在本轮 review 写入。 |
| `PHASE-ISSUE-010`~`016` | `6-3`~`6-9` | 各自 preflight/dev/review/done | 否 | 归属具体 Skill 内容 Story；6-1 仅搭框架不定义内容（`6-1-skill-loader-and-enforcement.md:11`）。台账建议：保持各自 `OPEN`，6-1 不解除 3-8 硬阻塞。 |
| `PHASE-ISSUE-020` | `0-1` | 触碰 `session_created` `persona` 字段或集成验证时 | 否 | 6-1 不触碰 `session_created`/`persona`（AST 扫描 `skills/*.py` 不 import `contracts.command` 或 storage/runtime）。台账建议：保持 `OPEN`，6-1 无关。 |
| `PHASE-ISSUE-022`/`024` | 1-3/1-4 转入 1-5/4-1/EPIC 3 | 1-5/4-1/EPIC 3 集成时序 | 否 | 6-1 enforcement 只产出中间信号，不实现 `validate_tool_result`/commit 适配器/事件映射；后续 1-5/4-1/EPIC 3 集成时若消费 `EnforcementResult` 需与这些转入项对齐。台账建议：保持 `TRANSFERRED`，6-1 无关。 |
| `PHASE-ISSUE-025` | 2-1 转入 5-1/EPIC 3 | 5-1/EPIC 3 preflight/dev | 否 | 6-1 不触碰 EventStore 顶层额外字段拒绝或 runtime 富化上移。台账建议：保持 `TRANSFERRED`。 |
| 其它（`002`~`009`,`017`~`019`,`021`~`023`,`026`） | 各归属 Story | — | 否 | 已 RESOLVED 或归属其它 Story，与 6-1 无关。 |

Story 自身 Issue：Story Dev Agent Record 声明「Story Issue IDs：无」（`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:147`）。preflight P2-1（fixture `skill_id` 命名与 0-6 enum 张力）已由实现决策处理：fixture 使用 `fixture_skill_v1` 占位命名、放在 `superinterviewer/skills/fixtures/` 自有目录、显式 `PLACEHOLDER_ONLY`、不在 6-1 内跑 0-6 enum 校验、复用 0-6 `SKILL_CONTRACT_FIELDS` 不扩展 enum（`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:145`；`superinterviewer/skills/loader.py:7,15`）。处理为 `RESOLVED_PENDING_REVIEW`。本轮 review 确认证据充分：loader 不对 fixture 跑 0-6 全量 enum 校验（`loader.py:28-39` 仅检查 `skill_id` 匹配 + `SKILL_CONTRACT_FIELDS` 完整性 + version），`fixture_skill_v1` 不被 `superinterviewer.contracts.validate` 拾取（位于 `skills/fixtures/registry/` 而非 `contracts/fixtures/skill_contract/`，实测 `validate` `ok: true` 未含该 fixture），不冒充 7 个内置 Skill。建议台账状态：`RESOLVED_PENDING_REVIEW` → `RESOLVED`（done-registration 阶段回写）。

台账建议更新汇总：
- `PHASE-ISSUE-001`：保持 `OPEN`（PROCESS-GATE-ALL，待 6-1 done-registration 处理）。
- preflight P2-1（fixture 命名张力）：`IN_SCOPE_FOR_DEV` → `RESOLVED_PENDING_REVIEW`（本轮 review 确认证据充分，建议 done-registration 回写为 `RESOLVED`）。
- 无当前 Story 台账 Issue 需以本轮 review 关闭；无 `BLOCKED_LEDGER_OPEN` / `CONDITIONAL_LEDGER_OPEN` 触发。

是否允许状态进入 done：允许（前提：done-registration 阶段按 `PHASE-ISSUE-001` 写明证据标准）。

---

## Required Fixes

给修复代理的最小修复清单（均非阻塞当前 done，按 P2 Disposition 排期）：

1. **P2-2（fix-during-status-registration）**：在 done-registration 阶段同步 `_bmad-output/implementation-artifacts/stories/story-index.md:56` 将 `6-1-skill-loader-and-enforcement` 由 `ready-for-dev` 改为 `done`（与 sprint-status 最终状态一致），并刷新总览计数 `:14`、`:116`。
2. **P2-3（fix-before-next-story）**：在 `superinterviewer/skills/loader.py:29-39` 增加重复 `skill_id` 检测（如多个 registry 文件声明同一 `skill_id` 时抛 `SkillContractIncompleteError` 或新增 `DuplicateSkillError`），6-3~6-9 开工前落地。配套测试：注册表含两个同 `skill_id` 文件 → 断言抛错。
3. **P2-4（fix-before-next-story）**：在 6-3~6-9 开工前，于 `superinterviewer/skills/loader.py:15` 或 6-1 Dev Notes 明确 `DEFAULT_REGISTRY_DIR` 与 `superinterviewer/contracts/fixtures/skill_contract/` 的关系（文档化默认路径语义，或调整默认指向 contracts 目录，或明确由调用方注入 `registry_dir`）。
4. **P2-1（defer）**：删除 `superinterviewer/skills/fixtures/skill_loader/valid_contract.json`（与 `registry/fixture_skill_v1.json` 重复且未被引用），并从 Story File List `:67,:159` 移除。可在 wave closeout 清洁轮处理。
5. **P2-5（defer）**：`tests/test_skill_loader.py:42,177` 的 `unittest.TestCase()` 裸实例化改为直接断言或 `self` 透传，提升测试惯用性。可在 wave closeout 处理。

注：本轮 review 未要求修复实现逻辑（enforcement/loader 行为正确，AC1-9 全覆盖、测试全绿）。P2-3/P2-4 为下游契约鲁棒性增强，非当前 Story 缺陷。

---

## Status Registration Handoff

- **Story Key**：`6-1-skill-loader-and-enforcement`
- **Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：0
- **P1 Count**：0
- **P2 Count**：5
- **P2 Disposition Summary**：
  - P2-1（`valid_contract.json` 死 fixture）→ `defer`
  - P2-2（`story-index.md` 状态快照滞后）→ `fix-during-status-registration`
  - P2-3（loader 未检测重复 `skill_id`）→ `fix-before-next-story`
  - P2-4（`DEFAULT_REGISTRY_DIR` 与真实 Skill 注册路径关系留白）→ `fix-before-next-story`
  - P2-5（测试 `TestCase()` 裸实例化写法气味）→ `defer`
- **Blocking Codes**：无
- **Allowed Status Transition**：`review -> done`

依据：`Verdict=PASS`、`Done Eligibility=YES`、`P0 Count=0`、`P1 Count=0`、测试证据完整（8/8 + 141/141 + contracts validate `ok:true`）、AC1-9 全部代码+测试证据齐备、控制边界 FA-INV-01~10 一致、fake/stub 策略合规、台账无 P0/P1 命中且 preflight P2-1 证据充分。P2-2 为 `fix-during-status-registration` 不阻塞 done；P2-3/P2-4 为下游 6-3~6-9 开工前修复项，不阻塞 6-1 登记 done；P2-1/P2-5 为 `defer` 清洁度项。

done-registration 阶段须：引用 `PHASE-ISSUE-001` 并写明采用本复审报告 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为本次完成证据标准；同步 `story-index.md`（P2-2）；回写 preflight P2-1 台账状态为 `RESOLVED`。

---

## Files Read（本次审计实际读取）

- `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/audits/preflight/6-1-skill-loader-and-enforcement-preflight-20260704-1840.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `superinterviewer/skills/errors.py`
- `superinterviewer/skills/loader.py`
- `superinterviewer/skills/enforcement.py`
- `superinterviewer/skills/fixtures/registry/fixture_skill_v1.json`
- `superinterviewer/skills/fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json`
- `superinterviewer/contracts/skill_contract_validate.py`
- `superinterviewer/agents/fake_harness.py`
- `tests/test_skill_loader.py`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（481-525 行）

本次审计未修改任何文件。
