# Code Review — Story 3-4: ConflictAgent fake harness

- Review Date: 2026-07-05 15:52
- Story Key: `3-4-conflict-agent-fake-harness`
- Story File: `_bmad-output/implementation-artifacts/stories/3-4-conflict-agent-fake-harness.md`
- Baseline Commit: `fbde22870929dfb3b97b6ac1bed041349e7e6e52`（Story frontmatter 声明；= 3-3 done-registration 提交，当前 HEAD）
- Reviewer: bmad-code-review（Dev 由 GPT-5 Codex 执行；复审由 code-review workflow 执行，三层并行：Blind Hunter / Edge Case Hunter / Acceptance Auditor）
- Review Mode: `full`（spec = Story 文件 + `epics_contract_binding.md` + `epics_v2-1.md` + `contraction.md` + `mvp_execution_design.md` + `final-architecture-v1.md` + `control-resolution-plan.md` + `phase-issue-ledger.md` + 3-1/3-2/3-3 复审报告 + 前置 Story 产物）
- Read-only audit: 未修改任何文件。

## Verdict: PASS

## Done Eligibility: YES

## Done Blockers: 无

---

## Ledger Issue Review

| Issue ID | 归属 | 台账当前状态 | 本 Story 触发时机 | 本轮处理 | 证据 | 台账建议更新 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story 的 `done registration`（**review 阶段不触发**） | 不触发；review 只确认 `PASS` + `Done Eligibility=YES`，不登记 done | 本复审 `Verdict: PASS`、`Done Eligibility: YES`、`Allowed Status Transition: review -> done`；与 3-1/3-2/3-3/5-2/6-1 复审证据标准一致（`3-1-planner-agent-fake-harness-review-20260705-0007.md`、`3-2-writer-agent-fake-harness-review-20260705-1324.md`、`3-3-evaluator-agent-fake-harness-review-20260705-1446.md`） | 保持 `OPEN`；后续 `review -> done` 登记时引用本复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为证据标准 |
| `PHASE-ISSUE-024` | `1-4-commit-domain-event`（已 TRANSFERRED 至 EPIC 3 `3-1`~`3-5`/`1-5`/`2-1`/`2-2`） | `TRANSFERRED` | EPIC 3（`3-1`~`3-5`）preflight、dev、review | 3-4 范围内子项处理：`ConflictAgentFakeHarness` 不 import `runtime`/`storage`/`tools`（直接 import 仅 `agents.harness`/`context`/`contracts.skill_contract_validate`），不进入 `commit.py`/`StateCommitAdapter`，不写事件，不做 flow/state 决策；只产出 `AgentDraft(output_type=conflict)` | `superinterviewer/agents/conflict_agent.py:8-10`（仅 import `agents.harness`/`context`/`contracts.skill_contract_validate`）；`conflict_agent.py:31-55`（`run` 纯组装 + 自检 + 返回，无 I/O、无事件写入、无状态迁移）；`tests/test_conflict_agent_fake_harness.py:182-193`（import 边界子串扫描断言，覆盖 `harness.py` 与 `conflict_agent.py`）；`git status --porcelain superinterviewer/agents/conflict_agent.py tests/test_conflict_agent_fake_harness.py` = 两个 `??`（新文件，未触碰 storage/tools/runtime） | 保持 `TRANSFERRED`；子项 (a) 适配器真实映射、(b) `accepted_review_id` 交叉验证、(c) commit+rebuild 真实重建集成测试、(d) 单一权威类型源、(e) 静态扫描扩面、(f) runtime 事件类型/payload 映射仍留给后续集成 Story（`fix-before-integration`，见 P2-3） |
| `PHASE-ISSUE-025` | `2-1-event-store-append`（已 TRANSFERRED 至 `5-1`/EPIC 3 `3-1`~`3-5`） | `TRANSFERRED` | `5-1` / EPIC 3（`3-1`~`3-5`）preflight、dev | 3-4 范围内子项处理：不修改 `storage/`；`AgentDraft.source_refs`（顶层 `conflict_agent.py:48` 与 `content.source_refs` `conflict_agent.py:37`）恒非空（`_source_refs` 占位 fallback `conflict_agent.py:62-66` 保证 ≥1）；`conflict_items[].evidence_refs` 恒绑定传入 `ContextPack` 已片段化 `SourceRef`；新增 agents 文件不直接 import `storage`/`tools`/`runtime` | `superinterviewer/agents/conflict_agent.py:13-18`（`FORBIDDEN_FIELDS`/`BLOCKING_SEMANTIC_FIELDS`/占位 warning 常量）；`conflict_agent.py:48,37`（顶层与 content `source_refs` 均由 `_json_list(_source_ref_dicts(source_refs))` 填充，恒非空）；`conflict_agent.py:86-95`（`_conflict_items` 每条 `evidence_refs` 来自 `_source_ref_dicts`，≥1）；`tests/test_conflict_agent_fake_harness.py:158,176-179`（顶层 `source_refs` 含 `conflict_status_001`；无冲突路径 `source_refs >= 1`）；`git status` 未列任何 `storage/` 文件 | 保持 `TRANSFERRED`；子项 (a) 顶层 `additionalProperties:false` 拒绝与子项 (c) `_runtime_event_record` 领域字段富化上移仍留给后续集成 Story（`fix-before-integration`，见 P2-3） |

台账绑定结论：3-4 声称处理的台账问题（`PHASE-ISSUE-001` 证据标准对齐、`PHASE-ISSUE-024` 3-4 范围内不碰 commit/runtime/storage + 只产出 AgentDraft、`PHASE-ISSUE-025` 3-4 范围内 source_refs 非空 + evidence 绑定 source_refs + 不改 storage）均有代码与测试证据，处理充分。`PHASE-ISSUE-001` 在 review 阶段不触发；`PHASE-ISSUE-024`/`PHASE-ISSUE-025` 3-4 范围内子项已提供证据，其余子项按台账原结论继续 TRANSFERRED。无"声称处理但无证据"情形。

---

## P0: 必须阻塞 done 的问题

无。

> 复审三层并行中，Blind Hunter 一度报告 `tests/test_conflict_agent_fake_harness.py` 的 `list_field` 函数存在语法错误（P0）。经实测核对（`tests/test_conflict_agent_fake_harness.py:85-92`）该函数签名唯一、结构干净，无重复/损坏行；`python -B -m unittest tests.test_conflict_agent_fake_harness -v` 实测 `Ran 3 tests ... OK`。该 P0 系 Blind Hunter 输入侧的 diff 文本损坏所致，**实际文件不存在此问题**，予以否决。Edge Case Hunter 亦独立确认"`list_field` 单一干净签名，文件可导入"。

## P1: 必须修复后才能 done 的问题

无。

> Edge Case Hunter 报告两项 P1，经逐条核对降级为 P2（见 P2-7/P2-13 与 P2-10/P2-12），理由：
> 1. "`_has_conflict_signal` 仅识别 `fact_type="conflict_status"` 过窄"——Story Task 2.2（`3-4-conflict-agent-fake-harness.md:36`）明确允许"若上游契约未定义，Dev Agent 可自行约定一个最小判定方式…并在 Dev Agent Record 中记录约定"，Dev Agent Record（`3-4-conflict-agent-fake-harness.md:175`）已记录该约定；AC 9（`3-4-conflict-agent-fake-harness.md:27`）明确 fake harness "未执行真实冲突检测"，无冲突路径返回空数组 + warning 文本（`conflict_agent.py:17,35-36,50`）与 spec 逐字一致。属 spec 允许的占位约定，非违约；鲁棒性增量记为 P2-10。
> 2. "`superinterviewer.context` 传递依赖 `superinterviewer.storage`"——`conflict_agent.py:8-10` 直接 import 仅 `agents.harness`/`context`/`contracts.skill_contract_validate`，AC 10（直接 import 层面）满足；传递依赖是 `superinterviewer/context/__init__.py` re-export `memory_read_adapter` 符号的既有打包属性，与 3-1/3-2/3-3 共享、未被 3-4 引入或恶化。记为 P2-13。

## P2: 可后续处理但需记录的问题

| P2 ID | 描述 | 证据 | 分类 |
| --- | --- | --- | --- |
| P2-1 | `story-index.md` 对 3-4 状态投影滞后：显示 `ready-for-dev`（`story-index.md:47`），顶部计数 `ready-for-dev=15`/`done=22` 未反映 3-4 进入 `review`。Story 正文（`3-4-conflict-agent-fake-harness.md:7` = `review`）与 `sprint-status.yaml:55`（`3-4-conflict-agent-fake-harness: review`）均已一致为 `review`。属生成索引快照滞后，不影响真实执行门禁。 | `story-index.md:47`、`story-index.md:13-14`、`3-4-conflict-agent-fake-harness.md:7`、`sprint-status.yaml:55` | `fix-during-status-registration` |
| P2-2 | 既有 `superinterviewer/agents/fake_harness.py` 临时桩 `FakeAgentHarness` 仍被 `tests/test_runtime_full_closed_loop.py` 与 `tests/test_skill_loader.py` 使用；3-4 新增正式 `ConflictAgentFakeHarness` 但未切换 1-5 调用面（Dev Agent Record 未声明切换，与 3-1/3-2/3-3 一致留给后续集成 Story）。影响 1-5/3-8 集成调用面，不影响 3-4 自身验收。 | `superinterviewer/agents/fake_harness.py`（`FakeAgentHarness` 仍在位，`git status` 未列＝未修改）；`3-4-conflict-agent-fake-harness.md:184-189`（File List 仅含 `conflict_agent.py`/test/Story/sprint-status，未触碰 `fake_harness.py`） | `fix-before-integration` |
| P2-3 | `PHASE-ISSUE-024` 子项 (a)/(b)/(c)/(d)/(e)/(f) 与 `PHASE-ISSUE-025` 子项 (a) 顶层 `additionalProperties:false` 拒绝、子项 (c) `_runtime_event_record` 领域字段富化上移未完成，按台账结论继续留给集成 Story。3-4 范围内已闭合"不改 storage + source_refs 非空 + evidence 绑定 + 不碰 commit/runtime"部分。 | `phase-issue-ledger.md:49-50`（台账条目）；`superinterviewer/runtime/commit.py`、`superinterviewer/storage/event_validation.py`、`superinterviewer/storage/workspace_store.py:48-65`（证据保留，未恶化） | `fix-before-integration` |
| P2-4 | 测试文件本地重复定义 `JsonValue`（`test:15`）、`FORBIDDEN_FIELDS`（`test:16-21`）与 `BLOCKING_FIELDS`（`test:22-27`），未复用 `superinterviewer/contracts/skill_contract_validate.py` 与 `conflict_agent.FORBIDDEN_FIELDS`/`BLOCKING_SEMANTIC_FIELDS`；若生产侧禁用字段集合调整，测试侧可能漂移。同时 `_skill_id` 防御性拒绝分支（`AgentHarnessContractError`）无测试覆盖（AC 11 只要求可读 `skill_id`，已覆盖 `test:134`；防御分支为额外守护，非 AC）。与 3-1 P2-5/3-2 P2-4/3-3 P2-4 同形。 | `tests/test_conflict_agent_fake_harness.py:15-27`；`superinterviewer/agents/conflict_agent.py:13-16,120-128` | `defer` |
| P2-5 | `AgentHarnessContractError` 以 `@dataclass(frozen=True, slots=True)` 继承 `Exception` 的写法非常规（dataclass 生成的 `__init__` 不调用 `super().__init__()`，`self.args` 未被填充，外部若 `e.args` 内省可能得空 tuple；`__str__` 已覆写故 `str(e)` 正常），功能正常但风格非主流。与 3-1 P2-6/3-2 P2-5/3-3 P2-5 同形。 | `superinterviewer/agents/conflict_agent.py:21-27` | `defer` |
| P2-6 | Dev Notes 第 71 行声明"可修改/新增 `superinterviewer/agents/fake_provider.py`（复用或新增，与 3-1/3-2/3-3 共享）"，但 Dev Agent Record 未明确决策不新增 `fake_provider.py`（3-4 只有一个调用面，无复用收益），实现亦未新增。代码与决策一致，仅 Dev Notes"可修改"清单与最终决策措辞不精确。与 3-1 P2-4/3-2 P2-6/3-3 P2-6 同形。 | `3-4-conflict-agent-fake-harness.md:71`；`git status` 未列 `fake_provider.py` | `defer` |
| P2-7 | `_ensure_no_forbidden_fields` 对两组禁用字段大小写策略不一致：`FORBIDDEN_FIELDS`（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type`）按原始 `key` 大小写敏感匹配，`BLOCKING_SEMANTIC_FIELDS`（`blocking_issue` 等）按 `key.lower()` 大小写不敏感匹配（`conflict_agent.py:136-137`）。因此 `Next_State`/`EVENT_TYPE`/`Commit_Intent` 等大小写变体可绕过递归扫描。测试侧 `FORBIDDEN_FIELDS.isdisjoint(data)`（`test:98`）同样大小写敏感，无法捕获。实现中所有硬编码键均为小写、且不存在任何写入这些字段的代码路径，真实风险近零；属鲁棒性缺口。与 3-3 P2 同形。 | `superinterviewer/agents/conflict_agent.py:13,136-137`；`tests/test_conflict_agent_fake_harness.py:16-21,98` | `defer` |
| P2-8 | 缺少对 `_ensure_no_forbidden_fields` 守卫的**负向测试**：没有任何用例向 `ConflictAgentFakeHarness` 输入会触发禁用字段的路径并断言 `AgentHarnessContractError` 被抛出。当前 `assert_no_forbidden_keys`（`test:95-101`）仅在 fake 输出（构造上不含禁用字段）上做正递归扫描，若有人删除或反转 `conflict_agent.py:137` 的守卫条件，该正路径测试仍会通过——守卫契约实质未被测试。AC 6/AC 7 的"输出不含禁用字段"已被覆盖（`test:161,180`），但"守卫会抛错"未被覆盖。与 3-3 P2 同形。 | `superinterviewer/agents/conflict_agent.py:131-146`；`tests/test_conflict_agent_fake_harness.py:95-101,161,180` | `defer` |
| P2-9 | `_source_ref_dicts`（`conflict_agent.py:79-83`）按 `source_id` 去重（`refs_by_id.setdefault(source_ref.source_id, ...)`），若两条 `SourceRef` 合法共享同一 `source_id` 但 `path`/`span`/`summary` 不同（例如同一 session 的两个 span），第二条会被静默丢弃。对"证据收集"型 Agent 而言静默丢证据是正确性风险。fake harness 场景影响低（测试构造的三个 ref 均不同 id），真实模型路径需复核。 | `superinterviewer/agents/conflict_agent.py:79-83`；`tests/test_conflict_agent_fake_harness.py:115-122`（三 ref 不同 id，未触发碰撞） | `defer` |
| P2-10 | `_source_refs`（`conflict_agent.py:62-66`）三分支——(a) `context.source_refs` 非空、(b) fallback 到 facts 的 `source_refs`、(c) 双空时占位 `conflict_context_placeholder`——中 (b)/(c) 未被测试覆盖。测试 `context_pack` 助手（`test:43-49`）恒从 facts 派生 `source_refs`，故 `context.facts == ()`（空 facts → 占位）与 `context.source_refs == ()` + facts 无 ref（→ 占位）路径从未执行。AC 8 由代码满足，但占位 fallback 回归无保护。同时 `_has_conflict_signal` 仅识别 `fact_type="conflict_status"`（`conflict_agent.py:58-59`）的约定虽 spec 允许，但对"有矛盾事实但无 `conflict_status` 标记"的 conflict task pack 会返回空结果 + warning（spec 允许的占位行为，非违约，但鲁棒性可改进）。 | `superinterviewer/agents/conflict_agent.py:58-66`；`tests/test_conflict_agent_fake_harness.py:43-49,112-180` | `defer` |
| P2-11 | 测试对 `source_refs`/`conflict_items` 内容使用弱字符串子串断言：`assertIn("conflict_status_001", str(list_field(first, "source_refs")))`（`test:158`）、`assertIn("source_id", str(conflict_items))`（`test:159`）、`assertIn("summary", str(conflict_items))`（`test:160`）。这些断言对 `str(list/dict)` 做子串匹配，即便 `source_refs` 为畸形 dict 列表、或 `conflict_items` 描述字段中恰含字面串 `"source_id"` 也会通过。应改为结构化索引断言（如 `first["source_refs"][0]["source_id"] == "conflict_status_001"`）。 | `tests/test_conflict_agent_fake_harness.py:158-160` | `defer` |
| P2-12 | 有冲突信号路径未断言 `warnings == []`（`conflict_agent.py:50` 在 `has_conflict_signal=True` 时返回空列表，测试 `test:112-161` 未断言）；无冲突信号路径未显式断言 `content.source_refs` 非空（`test:179` 只断言顶层 `source_refs >= 1`，而 `content.source_refs` 由 `conflict_agent.py:37` 同源填充，结构上非空但未被测试覆盖）。回归保护缺口。 | `superinterviewer/agents/conflict_agent.py:37,50`；`tests/test_conflict_agent_fake_harness.py:112-161,163-180` | `defer` |
| P2-13 | import 边界测试（`test:182-193`）以 `Path("superinterviewer/agents/...").read_text()` + `assertNotIn("superinterviewer.storage"/.tools/.runtime, source)` 子串扫描实现：(a) 使用相对 `Path`，依赖 cwd，从非仓库根目录运行会 `FileNotFoundError`；(b) 子串扫描只能证明 `conflict_agent.py`/`harness.py` 源码无直接 import 文本，不能反映传递 import 图——`superinterviewer/context/__init__.py:7-17` re-export `memory_read_adapter` 符号，而 `superinterviewer/context/memory_read_adapter.py:7-9` 直接 `from superinterviewer.storage.event_validation/session_store/state_rebuilder import ...`，故导入 `conflict_agent` 传递地加载 `superinterviewer.storage.*`。AC 10（直接 import 层面）满足，传递耦合是 `context` 包既有打包属性，与 3-1/3-2/3-3 共享、未被 3-4 引入或恶化；测试措辞"do not import storage/tools/runtime"略超出其实际验证力。 | `tests/test_conflict_agent_fake_harness.py:182-193`；`superinterviewer/context/__init__.py:7-17`；`superinterviewer/context/memory_read_adapter.py:7-9`；`superinterviewer/agents/conflict_agent.py:8-10` | `defer` |

## P2 Disposition

- P2-1 → `fix-during-status-registration`：`story-index.md` 仅快照滞后（状态行与计数均未刷新 3-4 的 `review`），Story 正文与 `sprint-status.yaml` 已一致 `review`，按硬性规则留给状态登记阶段刷新，不阻塞当前 `Done Eligibility: YES`。
- P2-2 → `fix-before-integration`：影响 1-5/3-8 调用面切换，不影响 3-4 登记 done；与 3-1/3-2/3-3 一致留给后续 EPIC 3 集成 Story。
- P2-3 → `fix-before-integration`：台账 `PHASE-ISSUE-024`/`PHASE-ISSUE-025` 剩余子项影响集成/真实 runtime 路径，不影响 3-4 登记 done；保持台账 `TRANSFERRED`。
- P2-4 → `defer`：测试侧重复定义常量与 `_skill_id` 防御分支未测，非阻塞清洁度问题，不影响后续 Story 开工或集成。
- P2-5 → `defer`：异常类风格非主流但功能正常（`__str__` 已覆写），不影响后续 Story 开工或集成。
- P2-6 → `defer`：Dev Notes"可修改"清单措辞与最终决策不精确，代码与决策一致，不影响后续 Story 开工或集成。
- P2-7 → `defer`：大小写敏感缺口在当前实现无写入路径、硬编码键均小写，真实风险近零；与 3-3 同形，非阻塞。
- P2-8 → `defer`：守卫负向测试缺失，AC 6/AC 7"输出不含禁用字段"已被正递归扫描覆盖；守卫"会抛错"未测为非阻塞清洁度缺口。
- P2-9 → `defer`：`source_id` 去重丢证据风险在 fake harness 场景不触发，真实模型路径由 3-8 复核；非阻塞。
- P2-10 → `defer`：占位 fallback 分支与冲突信号约定鲁棒性可改进，但 spec 允许当前占位行为；非阻塞。
- P2-11 → `defer`：弱子串断言为测试质量清洁度问题，不影响后续 Story 开工或集成。
- P2-12 → `defer`：`warnings==[]`/`content.source_refs` 非空未断言为回归保护缺口，不影响后续 Story 开工或集成。
- P2-13 → `defer`：import 边界测试的 cwd 依赖与子串扫描局限为测试质量问题；传递 import 耦合是 `context` 包既有属性，与 3-1/3-2/3-3 共享、未被 3-4 引入或恶化，AC 10 直接 import 层面满足；非阻塞。

所有 P2 已登记并分类为五类之一，无未分类 P2。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 判定 |
| --- | --- | --- | --- |
| AC 1 接口签名 `AgentHarness.run(task,context,skill)->AgentDraft`，与 3-1/3-2/3-3 共享抽象 | `superinterviewer/agents/harness.py:33-34`（`AgentHarness` Protocol + `run` 签名）；`superinterviewer/agents/conflict_agent.py:30-31`（`ConflictAgentFakeHarness.run` 同签名） | `tests/test_conflict_agent_fake_harness.py:114`（`harness: AgentHarness = ConflictAgentFakeHarness()` 赋值通过类型检查，`run` 调用成功） | ✅ |
| AC 2 `output_type="conflict"`、`agent_id="ConflictAgent"` | `conflict_agent.py:44,46`（`agent_id="ConflictAgent"`、`output_type="conflict"`） | `test:130-131`（`assertEqual("ConflictAgent", ...)`、`assertEqual("conflict", ...)`） | ✅ |
| AC 3 冲突项字段齐备：`conflict_items`（含 `conflict_id`/`description`/`evidence_refs`）、`resolution_options`（含 `option_id`/`description`/`impact_summary`）；有冲突时长度 ≥1，无冲突时空数组结构合法 | `conflict_agent.py:34-38`（`content` 三字段，无冲突分支 `35-36` 返回 `[]`）；`conflict_agent.py:86-95`（`_conflict_items` 单条含三字段）；`conflict_agent.py:98-110`（`_resolution_options` 两条，各含 `option_id`/`description`/`impact_summary`） | `test:140-143`（`conflict_items`/`resolution_options` 长度 ≥1）；`test:147-149`（每条 `conflict_id`/`description`/`evidence_refs`）；`test:152-156`（每条 `option_id`/`description`/`impact_summary`）；`test:176-177`（无冲突路径 `[]`/`[]`） | ✅ |
| AC 4 每条 `conflict_items[].evidence_refs` 非空，引用片段 source_ref | `conflict_agent.py:86-95`（`evidence_refs = _source_ref_dicts(source_refs)`，`_source_refs` 占位 fallback `62-66` 保证 ≥1）；`conflict_agent.py:79-83`（dedup 后仍 ≥1） | `test:149`（`assertGreaterEqual(len(list_field(item_object, "evidence_refs")), 1)`） | ✅ |
| AC 5 每条 `resolution_options[].impact_summary` 非空字符串 | `conflict_agent.py:103,108`（两条 `impact_summary` 均为非空固定模板文本） | `test:155-156`（`assertIsInstance(impact_summary, str)` + `assertNotEqual("", strip())`） | ✅ |
| AC 6 **绝不设置 `blocking_issue`**（EXTRA 红线，必须专门覆盖） | `conflict_agent.py:14-16`（`BLOCKING_SEMANTIC_FIELDS` 含 `blocking_issue`/`blocking_flag`/`set_blocking`/`set_blocking_issue`/`fact_conflict_flag`）；`conflict_agent.py:131-146`（`_ensure_no_forbidden_fields` 递归扫描，`normalized_key=key.lower()` 大小写不敏感匹配 blocking 字段，命中即 raise，返回前 `54` 调用）；`conflict_agent.py:51`（`audit_summary` 显式声明"不设置或清理冲突阻塞状态"）；生产源码中 `blocking_issue` 字面仅出现在黑名单常量 `14-16`，无任何写入路径 | `test:22-27`（`BLOCKING_FIELDS` 五变体集合）；`test:95-101`（`assert_no_forbidden_keys` 递归扫描，`BLOCKING_FIELDS.isdisjoint({key.lower() for key in data})` 大小写不敏感）；`test:161,180`（两种场景均递归断言） | ✅ |
| AC 7 禁止字段：顶层与 `content` 递归扫描不含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` | `conflict_agent.py:13`（`FORBIDDEN_FIELDS` 五字段）；`conflict_agent.py:131-146`（递归扫描，返回前 `54` 调用）；`conflict_agent.py:34-38`（`content` 也在 `draft` 内被一同扫描） | `test:16-21`（`FORBIDDEN_FIELDS` 五字段）；`test:95-99,161,180`（`assert_no_forbidden_keys` 递归断言，两路径均覆盖） | ✅ |
| AC 8 `source_refs` 片段化：顶层与 `content` 引用均为片段化（带 `source_id`/`summary`），复用传入 `ContextPack` 已片段化 ref，不读完整原文 | `conflict_agent.py:48,37`（顶层与 `content.source_refs` 均由 `_json_list(_source_ref_dicts(source_refs))` 填充）；`conflict_agent.py:62-66`（`_source_refs` 优先复用 `context.source_refs`/facts ref，双空时占位 `69-76` 带 `source_id`+`summary`）；`conflict_agent.py:69-76`（占位 `SourceRef` 含 `source_id="conflict_context_placeholder"`+`summary`） | `test:158`（顶层 `source_refs` 含 `conflict_status_001`）；`test:159-160`（`conflict_items` 内含 `source_id`/`summary`）；`test:179`（无冲突路径 `source_refs >= 1`） | ✅ |
| AC 9 无冲突场景空数组 + warning 声明，不静默返回确定性结论 | `conflict_agent.py:35-36,50`（`has_conflict_signal=False` 时 `conflict_items=[]`/`resolution_options=[]`/`warnings=[NO_CONFLICT_WARNING]`）；`conflict_agent.py:17`（warning 文本逐字匹配 spec："fake harness 未执行真实冲突检测，此为占位空结果"） | `test:176-178`（`[]`/`[]` + warning 含"fake harness 未执行真实冲突检测，此为占位空结果"） | ✅ |
| AC 10 新增代码不 import `storage/`/`tools/`/`runtime/` | `conflict_agent.py:8-10`（仅 import `agents.harness`、`context`、`contracts.skill_contract_validate`）；`harness.py:5-6`（仅 import `context`、`contracts.skill_contract_validate`） | `test:182-193`（读取两文件源码，`assertNotIn` `superinterviewer.storage`/`superinterviewer.tools`/`superinterviewer.runtime`） | ✅（直接 import 层面；传递耦合见 P2-13） |
| AC 11 单元测试覆盖 AC 2-10，含"有冲突信号"与"无冲突信号"两组场景 | `tests/test_conflict_agent_fake_harness.py:112-198`（3 个测试方法：有冲突主路径 `112-161`、无冲突空结果 `163-180`、import 边界 `182-193`） | `python -B -m unittest tests.test_conflict_agent_fake_harness -v` → `Ran 3 tests ... OK` | ✅ |

---

## Boundary Check

| 控制边界 | 核对 | 证据 | 判定 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 是唯一 CONTROL_PLANE | `ConflictAgentFakeHarness` 不做命令路由/状态决策/流程编排，只返回 `AgentDraft` | `conflict_agent.py:31-55`（`run` 纯组装 + 自检 + 返回，无路由/门禁/流程调用） | ✅ |
| FA-INV-02 Runtime 是唯一 STATE OWNER | 返回值无任何状态迁移字段；不写 `state.json`/`events.jsonl` | `conflict_agent.py:13,131-146`（`FORBIDDEN_FIELDS` 含状态迁移字段 + 递归自检）；无 `storage`/`state_rebuilder` 直接 import | ✅ |
| FA-INV-03 Runtime 是唯一 FLOW OWNER | 不决定下一步动作、不调用 `commit_domain_event`、不触发其他 Agent | `conflict_agent.py:8-10`（无 `runtime`/`commit` 直接 import）；`run` 体内无流程调用 | ✅ |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | 仅产出 `AgentDraft(output_type=conflict)`，不保存冲突项、不设置/清理 `blocking_issue` | `conflict_agent.py:44-55`；`mvp_execution_design.md:113`（ConflictAgent 输出边界表） | ✅ |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 不调用任何工具，不直接 import `tools/` | `conflict_agent.py:8-10`；`test:182-193` | ✅ |
| FA-INV-06 Memory Layer 只拥有 MEMORY | 不写 Memory/EventStore，只读 `ContextPack`（5-2 提供的只读输入） | `conflict_agent.py:8-10`（仅 import `context` 公共 API，不写存储）；`git status` 未列 `storage/` | ✅ |
| FA-INV-07 Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果 | 本 Story 不实现 ReviewerAgent；`ConflictAgent` 不做 policy 决策，仅输出冲突候选草稿供后续 Reviewer/Runtime 审查 | `conflict_agent.py:31-55`（无 policy/review 逻辑） | ✅ |
| FA-INV-08 框架输出必须先降级为 `AgentDraft`/`ToolResult`/`ReviewResult` 再经 Runtime 决策 | 输出即 `AgentDraft`，无绕过 | `conflict_agent.py:39-55`（`draft: AgentDraft = {...}` 后返回） | ✅ |
| FA-INV-09 `events.jsonl` 是事实源，`state.json` 是可重建快照 | 不写事件、不写状态 | `conflict_agent.py:8-10`；无 `event_store`/`workspace_store` 直接 import | ✅ |
| FA-INV-10 `blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态 | **不设置/清除 `blocking_issue`，不在 `AgentDraft` 输出该字段或任何等价语义字段**——这是 ConflictAgent 相较其他 Agent 的额外红线 | `conflict_agent.py:14-16`（`BLOCKING_SEMANTIC_FIELDS` 五变体黑名单）；`conflict_agent.py:131-146`（递归扫描大小写不敏感匹配，命中即 raise，返回前 `54` 调用）；`conflict_agent.py:51`（`audit_summary` 显式声明"不设置或清理冲突阻塞状态"）；生产源码中 `blocking_issue` 字面仅出现在黑名单常量，无写入路径；`mvp_execution_design.md:113`（ConflictAgent 输出边界表）；`test:22-27,95-101,161,180`（五变体递归断言，两场景覆盖） | ✅ |
| Agent 输出边界（mvp 第 113 行）：ConflictAgent 禁止"设置或清理 blocking_issue"，只返回冲突候选 | 无 `blocking_issue` 写入路径；`BLOCKING_SEMANTIC_FIELDS` 递归自检 | `conflict_agent.py:14-16,51,131-146`；`test:22-27,161,180` | ✅ |
| 6-2 conflict 阻塞条件（control-resolution-plan 第 127 行）：无冲突证据、处理选项无影响说明、绕过 `blocking_issue` | evidence_refs 非空（`86-95`）、impact_summary 非空（`103,108`）、无 blocking_issue 写入路径（`14-16,131-146`） | `conflict_agent.py:86-95,98-110,14-16,131-146`；`test:149,155-156,161,180` | ✅ |
| contraction.md 禁止字段清单（L128-136） | `FORBIDDEN_FIELDS` 含五字段 | `conflict_agent.py:13`；`test:16-21` | ✅ |

---

## Test Evidence

| 命令 | 结果 | 来源 |
| --- | --- | --- |
| `python -B -m unittest tests.test_conflict_agent_fake_harness -v` | `Ran 3 tests ... OK`（3/3） | 本轮实测 |
| `python -B -m unittest tests.test_planner_agent_fake_harness tests.test_writer_agent_fake_harness tests.test_evaluator_agent_fake_harness tests.test_conflict_agent_fake_harness -q` | `Ran 14 tests ... OK`（14/14） | 本轮实测 |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | `Ran 160 tests ... OK`（160/160） | 本轮实测 |
| `python -B -m superinterviewer.contracts.validate` | `ok: true`（exit 0；全部 fixture `matched: true`） | 本轮实测 |

---

## Status Consistency

| 维度 | 状态 | 一致性 | 判定 |
| --- | --- | --- | --- |
| Story 文件正文 | `Status: review`（`3-4-conflict-agent-fake-harness.md:7`） | — | ✅ |
| `sprint-status.yaml` | `3-4-conflict-agent-fake-harness: review`（`sprint-status.yaml:55`） | 与 Story 正文一致 | ✅ |
| Dev Agent Record | 完整：Agent Model（GPT-5 Codex）、Debug Log、Conditional Preflight Triage、Red/Green 回归、Completion Notes、File List、Change Log（`3-4-conflict-agent-fake-harness.md:153-193`） | File List 与 `git status` 一致（`conflict_agent.py` + test + Story + sprint-status，均为新增/修改） | ✅ |
| File List | `conflict_agent.py`、`test_conflict_agent_fake_harness.py`、Story、`sprint-status.yaml`（`3-4-conflict-agent-fake-harness.md:186-189`） | `git status --porcelain` 列 `?? superinterviewer/agents/conflict_agent.py`、`?? tests/test_conflict_agent_fake_harness.py`、`M _bmad-output/implementation-artifacts/sprint-status.yaml`，匹配 | ✅ |
| `story-index.md` | `ready-for-dev`（`story-index.md:47`），计数 `ready-for-dev=15`/`done=22` 未刷新 | 仅生成索引快照滞后，Story 正文与 `sprint-status.yaml` 已一致 `review` → P2-1 `fix-during-status-registration`，不阻塞 done | ⚠️（P2-1） |
| 前置依赖 | `5-2-context-pack-builder`（done）、`6-1-skill-loader-and-enforcement`（done）、`0-4-agent-draft-schema`（done）、`0-1-common-types-and-command-contracts`（done）、`3-1-planner-agent-fake-harness`（done）、`3-2-writer-agent-fake-harness`（done）、`3-3-evaluator-agent-fake-harness`（done） | sprint-status 与 story-index 均为 done；产物 `superinterviewer/context/context_pack_builder.py`、`superinterviewer/context/memory_read_adapter.py`、`superinterviewer/contracts/skill_contract_validate.py`、`superinterviewer/agents/harness.py` 均存在；`AgentHarness` 抽象接口与 3-1/3-2/3-3 共享，签名匹配（`harness.py:33-34`） | ✅ |

`story-index.md` 滞后属生成索引快照问题，不影响真实执行门禁（Story 正文与 sprint-status 已一致 `review`），按硬性规则分类为 `fix-during-status-registration`，不阻塞 `Done Eligibility: YES`。

---

## Required Fixes

无 P0/P1，无阻塞修复项。给修复代理的最小修复清单为空。

可选（非阻塞，P2 范围，不要求本轮处理）：
- 状态登记阶段刷新 `story-index.md` 第 47 行 3-4 状态为 `review`/`done` 并同步顶部计数（P2-1，`fix-during-status-registration`）。
- 后续集成 Story 切换 1-5 调用面由 `fake_harness.py` 桩到正式 `ConflictAgentFakeHarness`（P2-2，`fix-before-integration`）。
- 后续集成 Story 闭合 `PHASE-ISSUE-024`/`PHASE-ISSUE-025` 剩余子项（P2-3，`fix-before-integration`）。
- 测试质量增量（P2-4/7/8/9/10/11/12/13，均 `defer`）：可补守卫负向测试、占位 fallback 分支测试、结构化 source_refs 断言、`warnings==[]`/`content.source_refs` 非空断言、大小写不敏感 `FORBIDDEN_FIELDS` 匹配、复用生产侧常量、`source_id` 去重碰撞用例、import 边界测试改用 `sys.modules`/`importlib` 结构化检查。

---

## Status Registration Handoff

- Story Key：`3-4-conflict-agent-fake-harness`
- Review Verdict：`PASS`
- Done Eligibility：`YES`
- P0 Count：0
- P1 Count：0
- P2 Count：13
- P2 Disposition Summary：
  - P2-1 → `fix-during-status-registration`（`story-index.md` 快照滞后，Story 正文与 sprint-status 已一致 `review`）
  - P2-2 → `fix-before-integration`（`fake_harness.py` 临时桩未切换 1-5 调用面，影响 1-5/3-8 集成）
  - P2-3 → `fix-before-integration`（`PHASE-ISSUE-024`/`PHASE-ISSUE-025` 剩余集成子项，保持 TRANSFERRED）
  - P2-4 → `defer`（测试侧重复定义常量 + `_skill_id` 防御分支未测）
  - P2-5 → `defer`（`AgentHarnessContractError` dataclass+Exception 风格非主流）
  - P2-6 → `defer`（Dev Notes `fake_provider.py` 措辞与决策不精确）
  - P2-7 → `defer`（`FORBIDDEN_FIELDS` 大小写敏感 vs `BLOCKING_SEMANTIC_FIELDS` 不敏感的不对称）
  - P2-8 → `defer`（`_ensure_no_forbidden_fields` 守卫负向测试缺失）
  - P2-9 → `defer`（`_source_ref_dicts` 按 `source_id` 去重静默丢证据）
  - P2-10 → `defer`（占位 fallback 分支与冲突信号约定鲁棒性可改进）
  - P2-11 → `defer`（`source_refs`/`conflict_items` 弱子串断言）
  - P2-12 → `defer`（`warnings==[]`/`content.source_refs` 非空未断言）
  - P2-13 → `defer`（import 边界测试 cwd 依赖 + 子串扫描局限；传递 import 耦合为 `context` 包既有属性，与 3-1/3-2/3-3 共享）
- Blocking Codes：无
- Allowed Status Transition：`review -> done`
