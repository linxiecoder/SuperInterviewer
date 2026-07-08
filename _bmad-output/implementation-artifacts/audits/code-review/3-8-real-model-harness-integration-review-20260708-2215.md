# Story 3-8 代码审计（Code Review）

- 目标 Story：`3-8-real-model-harness-integration`
- 审计类型：单 Story 只读严格审计（除本报告外不修改任何文件）
- 审计时间：2026-07-08 22:15
- 审计基线 commit：`ddfd27e`（`docs(phase): unblock 3-8 to ready-for-dev`，3-8 unblock/readiness 登记）
- 工作分支：`codex-1-5-real-eventstore-regression`
- Story 状态（正文）：`review`（`_bmad-output/implementation-artifacts/stories/3-8-real-model-harness-integration.md:7`）
- Sprint 状态：`review`（`_bmad-output/implementation-artifacts/sprint-status.yaml:63`）

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

## P2：可后续处理但需记录的问题

- **P2-1（story-index.md 状态快照滞后）**：`story-index.md:56` 仍把 `3-8` 显示为 `ready-for-dev`、可立即执行列写"是"，总览 `story-index.md:13-16` 声明 `Status = ready-for-dev | 1`、`Status = review | 0`。Story 正文（`3-8-...:7`）与 `sprint-status.yaml:63` 均已为 `review`，二者一致，仅索引投影未同步（索引仍停留在 `blocked -> ready-for-dev` 迁移快照，未反映 `ready-for-dev -> review`）。属典型索引滞后，与 6-7/6-8/6-9 复审 P2 同型。
- **P2-2（3-8 实现文件尚未提交）**：`git status` 显示 `superinterviewer/agents/model_provider.py`、`tests/test_real_model_harness_integration.py` 为 untracked（`??`），`superinterviewer/agents/harness.py`、`failure_example_report_unresolved_conflict.json`、`tests/test_skill_content_review_contract.py`、Story 文件与 `sprint-status.yaml` 为 modified 未提交（`M`）。此为 review 阶段正常状态（6-7/6-8/6-9 亦为 review 后才提交"implement reviewed changes"），done-registration 阶段须提交并引用 commit SHA。
- **P2-3（provider 选择机制尚未接入 Runtime，真实 harness 未被任何生产代码路径调用）**：实测 `grep agent_harness_for|model_provider|RealHarness|reviewer_harness_for superinterviewer/` 仅命中 `model_provider.py`、`harness.py` 自身，`superinterviewer/runtime/` 与其它生产代码均未引用。即 `agent_harness_for`/`reviewer_harness_for` 仅被测试调用，Runtime 仍直接使用 fake harness。此为 3-8 范围限制：Story `可修改/新增文件位置`（`3-8-...:112-117`）明确"不得新增或修改 `superinterviewer/runtime/` 下的实现文件"，AC11 亦禁止 `agents/` 反向 import runtime。因此 Runtime 接线属后续集成步骤（与 3-1~3-7 fake harness 由 1-5 集成同一模式），不属 3-8 范围违规。
- **P2-4（真实 SDK 调用路径与"真实 harness 输出经 RuntimeValidationGate"端到端未测）**：`OpenAIAgentsSdkRunner.run`（`harness.py:91-106`）的真实 SDK 调用未被任何测试覆盖（测试统一使用 `RecordingSdkRunner` mock，`tests/test_real_model_harness_integration.py:54-61`）；3-8 测试以 `SkillContractEnforcer.check_output_schema`（6-1 enforcer）校验输出，未直接以 `RuntimeValidationGate.validate_agent_draft`（1-3）断言真实 harness 草稿通过门禁。AC12 明确允许 CI 用 mock/test 模式（"不得要求 CI 环境必须持有真实生产密钥才能通过测试"），故 mock 路径合规；真实 SDK 调用与"真实 harness -> 门禁"端到端验证留待集成期。已实测 `openai-agents>=0.17.7`（`requirements.txt:1`，`.venv` 已装 v0.17.7）API 符合 `Runner.run_sync`/`RunConfig(tracing_disabled=...)`/`Agent(name,instructions,output_type,model)`，无 API 误用。
- **P2-5（fake reviewer `state_valid` 语义与 `review_contract_v1` prompt 定义不一致，R3 修复暴露 fake-vs-real 分歧）**：`review_contract_v1/prompt_template.md:24` 权威定义 `state_valid`="草稿是否没有携带 next_state/state_change/transition/commit_intent/event_type 等 Runtime 专属控制字段"，`prompt_template.md:33` 将"report：存在未解决事实冲突"列为 report 专属阻塞条件（与 state 正交）。3-8 的 R3 修复据此把 `failure_example_report_unresolved_conflict.json` 的 `state_valid` 由 `false` 改为 `true`（对齐 prompt 定义，正确）。但 fake reviewer `superinterviewer/agents/reviewer.py:198` 仍把"存在未解决事实冲突 | 事实冲突未处理 | 与当前 lifecycle_state 不匹配"映射为 `state_valid=False`，与 prompt 定义冲突，且 `tests/test_reviewer_agent_fake_harness.py:222` 锁定该行为（断言 `state_valid` 为 False）。3-8 受 AC3 约束不得修改 fake reviewer。故 fake reviewer（state_valid=False）与真实 reviewer（按 prompt 应为 state_valid=true）在 report+fact_conflict 场景下将分歧，须在集成期/3-5 realignment 时统一。
- **P2-6（real harness 类集中定义于 `harness.py`，与 Story 建议的 per-agent 文件布局不符）**：Story `可修改/新增文件位置`（`3-8-...:116`）建议 `planner_agent.py`/`writer_agent.py`/`evaluator_agent.py`/`reviewer_agent.py`"各自扩展新增 Real Harness 类"，实际实现把 `PlannerAgentRealHarness`/`WriterAgentRealHarness`/`EvaluatorAgentRealHarness`（`harness.py:133-142`）与 `ReviewerAgentRealHarness`（`harness.py:155-171`）集中到 `harness.py`，共享 `_BaseAgentRealHarness` 基类。该节标题为"仅供阻塞解除后参考"，非 AC 硬约束；集中实现为合理设计选择，File List 已如实反映，无功能影响。

## P2 Disposition

| P2 | 分类 | 是否阻塞 3-8 done | 依据 |
| --- | --- | --- | --- |
| P2-1 story-index.md 快照滞后 | `fix-during-status-registration` | 否 | Story 正文（`review`）与 `sprint-status.yaml`（`review`）已一致，仅索引投影滞后；按 P2 硬性规则，story-index 滞后且正文与 sprint 一致时必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story` |
| P2-2 3-8 实现文件未提交 | `fix-during-status-registration` | 否 | review 阶段正常状态，done-registration 阶段提交并引用 SHA；文件已在磁盘存在、测试通过，满足 done 资格判定所需证据 |
| P2-3 provider 未接入 Runtime | `fix-before-integration` | 否 | 影响 3-8/真实 runtime 集成，但不影响 3-8 登记 done；3-8 受 `3-8-...:117` 与 AC11 约束不得改 runtime，Runtime 接线属集成步骤（同 3-1~3-7 由 1-5 集成模式） |
| P2-4 真实 SDK 调用/门禁端到端未测 | `fix-before-integration` | 否 | 影响真实 runtime/集成 Story；AC12 明确允许 CI 用 mock，真实 SDK 调用验证留待集成；API 已实测无误用 |
| P2-5 fake reviewer state_valid 与 prompt 分歧 | `fix-before-integration` | 否 | 影响 3-5 fake reviewer realignment 与 3-8 真实 reviewer 集成语义；R3 修复本身正确对齐 prompt，fake reviewer 分歧不阻塞 3-8 done |
| P2-6 real harness 集中定义于 harness.py | `defer` | 否 | 非阻塞清洁度/布局观察，不影响后续 Story 开工或集成；Story 建议文件位置为"仅供参考"非硬约束 |

所有 P2 已登记、已分类，无未分类 P2。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 真实 SDK 调用必须用 6-3/6-4/6-5/6-6 的 prompt template，经 SkillLoader 加载，不得绕过自行拼接 | `harness.py:120`（`contract = self._contract_loader.load(self.skill_id)`）；`harness.py:196`（`rendered = _string_field(contract, "prompt_template", "")`，用 `SkillContract.prompt_template` 字段渲染）；`harness.py:83-88`（`AuthoritativeSkillContractLoader` 只读 `skill_content/<skill>/contract.json`，规避 0-6 占位=R1）；`harness.py:66-80`（`_ContractJsonSkillLoader(SkillLoader)`，即 6-1 `SkillLoader` 子类，未绕过）；`coverage_plan_v1/contract.json:113`、`review_contract_v1/contract.json:156`（prompt_template 字段存在） | `tests/test_real_model_harness_integration.py:175-198`（传入 stale `WRONG_TEMPLATE` 的 skill，断言 `request.prompt` 含"PlannerAgent（考点规划智能体）"、`assertNotIn("WRONG_TEMPLATE", request.prompt)`）；`tests/...:257-271`（reviewer 断言 prompt 含"ReviewerAgent 审查模板"、不含 `WRONG_TEMPLATE`）；`tests/...:226-255`（writer/evaluator 同型断言） | 满足 |
| AC2 真实 SDK 输出须匹配 output_schema（复用 `SkillContractEnforcer.check_output_schema`），校验失败返回可触发 Runtime `retryable_error` 路径的信号，不得静默篡改/丢弃校验失败字段 | `harness.py:127`（`result = SkillContractEnforcer.check_output_schema(draft, contract)`）；`harness.py:128-129`（失败时 `draft["warnings"]` 追加 `f"{result.signal or 'retryable_error'}:{result.reason or 'output_schema_mismatch'}"`，即 `retryable_error:output_schema_mismatch`，且保留原始 content 不篡改）；`enforcement.py:33`（失败返回 `signal="retryable_error"`、`reason="output_schema_mismatch"`） | `tests/test_real_model_harness_integration.py:200-211`（runner 返回 `{"wrong":"shape"}`，断言 `check_output_schema(...).allowed==False`、`"retryable_error:output_schema_mismatch" in warnings`、无禁用字段） | 满足（harness 层：信号 + 无效 content 保留；下游 ReviewerAgent 据无效 content 判 `schema_valid=false`→`retryable_error`。Runtime 直接消费 warning 属集成期事项，见 P2-3/P2-4） |
| AC3 fake harness 必须保留、不被破坏，只新增 real harness + provider 切换机制 | `git status`：`planner_agent.py`/`writer_agent.py`/`evaluator_agent.py`/`reviewer.py`/`conflict_agent.py`/`report_agent.py`/`story_agent.py`/`fake_harness.py` 均**未修改**；`planner_agent.py:33`（`PlannerAgentFakeHarness.run(task, context, skill)`）与 `harness.py:119`（`_BaseAgentRealHarness.run(task, context, skill)`）签名一致；`reviewer.py:47`（`ReviewerAgentFakeHarness.review(draft, context, skill)`）与 `harness.py:161`（`ReviewerAgentRealHarness.review(draft, context, skill)`）签名一致 | `python -B -m unittest discover -s tests -p "test_*.py"` -> `Ran 308 tests ... OK`（含 3-1~3-7 fake harness 全部既有用例，无回归） | 满足 |
| AC4 SDK session 限制（仅单次调用内临时上下文，不作业务 Memory） | `harness.py:53`（`SdkRunRequest.session_enabled: bool = False`，默认禁用）；`harness.py:105`（`Runner.run_sync` 单次同步调用，无跨 task session 持久化） | `tests/test_real_model_harness_integration.py:192`（`self.assertFalse(request.session_enabled)`） | 满足 |
| AC5 SDK tool call 限制（不得直接写工作区，须转 `ToolRequest` 交 ToolRouter） | `harness.py:54`（`tool_calls_enabled: bool = False`，默认禁用）；`harness.py`/`model_provider.py` 无任何工作区文件或工具直连逻辑（AC11 grep 亦证实无 `tools/` import） | `tests/test_real_model_harness_integration.py:193`（`self.assertFalse(request.tool_calls_enabled)`） | 满足 |
| AC6 SDK handoff 限制（仅单 Runtime task 内，不改 flow/不决定状态迁移） | `harness.py:55`（`handoff_enabled: bool = False`，默认禁用）；real harness 只产出 `AgentDraft`/`ReviewResult`，无 lifecycle_state 迁移或事件提交 | `tests/test_real_model_harness_integration.py:194`（`self.assertFalse(request.handoff_enabled)`） | 满足 |
| AC7 SDK trace 限制（只保存脱敏 task_id/错误码/耗时/source_refs，不保存完整隐私正文或隐藏思维链） | `harness.py:52`（`tracing_disabled: bool = True`，默认禁用）；`harness.py:179`（`trace_metadata={"task_id","agent_id","skill_id","source_ref_ids"}`，仅 4 脱敏字段，无简历/回答/故事正文） | `tests/test_real_model_harness_integration.py:195-197`（断言 `tracing_disabled` 为 True、`trace_metadata` 键集恰为 4 项、`assertNotIn("候选人负责过分布式缓存服务设计与维护", str(trace_metadata))`） | 满足 |
| AC8 降级链条不变（real harness 返回值先降级为 `AgentDraft`/`ReviewResult` 再交 RuntimeValidationGate，无绕过） | `harness.py:184-191`（`_agent_draft` 产出 `schema_version=agent_draft.v1` 的 `AgentDraft`）；`harness.py:250-258`（`_retryable_review_result` 产出 `review_result.v1` 的 `ReviewResult`）；`validation_gate.py:63-123`（`validate_agent_draft` 对结构校验，real harness 草稿字段齐全可过门禁）；real harness 无任何直接状态写入路径 | `tests/test_real_model_harness_integration.py:187`（`check_output_schema(draft, contract("coverage_plan_v1")).allowed`）；`tests/...:267`（`check_output_schema({"content": result}, contract("review_contract_v1")).allowed`） | 满足（格式兼容；real harness 输出直接经 1-3 门禁的端到端测试留待集成，见 P2-4） |
| AC9 禁止字段检查同样适用于真实输出（模型幻觉产生控制字段时须检测并拒绝/清理，不得直传 Runtime） | `harness.py:19`（`FORBIDDEN_FIELDS = {next_state, state_change, transition, commit_intent, event_type}`）；`harness.py:238-247`（`_contains_forbidden_field` 递归检测）；`harness.py:123-125`（命中即替换为 `{"rejected_model_output": True, "reason": "forbidden_model_output"}` 并加 `retryable_error:forbidden_model_output` warning，清理后才进入 AgentDraft） | `tests/test_real_model_harness_integration.py:213-224`（runner 返回 `{"next_state":"done"}`，断言 `"retryable_error:forbidden_model_output" in warnings`、`assertNotIn("next_state", str(draft["content"]))`、全 draft 递归 `assert_no_forbidden_fields`） | 满足 |
| AC10 模型密钥缺失/强制 fake 时自动降级 fake harness，不报错不要求手动改码 | `model_provider.py:31-36`（`real_model_enabled`：`SUPERINTERVIEWER_AGENT_PROVIDER=fake` 或无 `OPENAI_API_KEY` 均返回 False）；`model_provider.py:39-55`（`agent_harness_for` 按 `agent_id` 路由 real/fake）；`model_provider.py:58-61`（`reviewer_harness_for` 同型） | `tests/test_real_model_harness_integration.py:150-159`（无 key / 强制 fake 均路由 fake）；`tests/...:161-173`（有 key 路由 4 核心 real、Task9 三 Agent 仍 fake、强制 fake 覆盖 real） | 满足 |
| AC11 无 storage/tools/runtime import 越权（工具访问须经 Runtime `ToolRequest`） | `grep "import superinterviewer\.(storage\|tools\|runtime)" superinterviewer/agents/` -> `No matches found`；`harness.py:10-13` 仅 import `context`/`contracts`/`skills`；`model_provider.py:7-22` 仅 import `agents.*` | AC11 grep 实测无命中（静态证据） | 满足 |
| AC12 单元/集成测试覆盖 AC1-11；真实模型调用测试支持无网/无 key 的 CI（mock/录制回放） | `tests/test_real_model_harness_integration.py`（7 用例，统一用 `RecordingSdkRunner` mock，`tests/...:54-61`，无真实网络/密钥）；`harness.py:58-59`（`SdkRunner` Protocol 支持注入 mock） | `python -B -m unittest tests.test_real_model_harness_integration -v` -> `Ran 7 tests ... OK`；`python -B -m unittest discover -s tests -p "test_*.py"` -> `Ran 308 tests ... OK` | 满足（真实 SDK 调用本身的端到端验证留待集成，见 P2-4，AC12 允许 mock） |

> AC2/AC8 设计说明（非缺陷）：`RuntimeValidationGate.validate_agent_draft`（`validation_gate.py:63-123`）只做结构校验（禁用字段、required、enum、content 为 object、warnings 为 string 列表等），不解析 `draft["warnings"]` 中的 `retryable_error:` 前缀，也不运行 `SkillContractEnforcer.check_output_schema`。real harness 的 `retryable_error:output_schema_mismatch` warning 为显式信号，且 real harness 在 schema 失败时**保留无效 content**（不静默篡改），下游 ReviewerAgent 据无效 content 判 `schema_valid=false`→`decision=retryable_error`（`review_contract_v1/prompt_template.md:38`）。故 AC2"可触发 Runtime retryable_error 路径的信号"在 harness 层成立；Runtime/Reviewer 直接消费该信号的接线属集成期事项（P2-3/P2-4），非 3-8 范围违规。

---

## Boundary Check（FA-INV-01 ~ FA-INV-10）

来源：`final-architecture-v1.md:251-260`。

| 不变量 | 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | ✓ 未越界 | real harness 为 EXECUTION 层，不主张控制面；`harness.py:184-191` 只产出 `AgentDraft`，不决定 lifecycle_state 迁移（`3-8-...:101`） |
| FA-INV-02 Runtime 唯一 STATE OWNER | ✓ 未越界 | real harness 不写状态、不设/清 `blocking_issue`、不置 `unreviewed`；`harness.py:123-130` 命中禁用字段即清理为 `rejected_model_output`，不写入任何状态字段 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | ✓ 未越界 | real harness 不决定流程、不判断会话 `completed`；`harness.py:55` handoff 默认禁用，`3-8-...:101` 声明不改 flow |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | ✓ 未越界 | real harness 为 EXECUTION 实现，只产出 `AgentDraft`/`ReviewResult`（`harness.py:184-191,250-258`）；`3-8-...:101,106` 引用本条；不实现 Runtime 控制逻辑 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | ✓ 未越界 | real harness 不执行工具、不直连工作区；`harness.py:54` tool_calls 默认禁用；AC11 grep 证实无 `tools/` import；`mvp_execution_design.md:658` SDK tool call 须转 `ToolRequest` |
| FA-INV-06 Memory Layer 只拥有 MEMORY | ✓ 未越界 | real harness 不保存用户事实；`harness.py:52-53` session 默认禁用，SDK session 不作业务 Memory（`mvp_execution_design.md:657`）；trace 仅脱敏摘要 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回审查结果 | ✓ 未越界 | `ReviewerAgentRealHarness.review`（`harness.py:161-171`）只返回 `ReviewResult`，不自行强制策略；`review_contract_v1/prompt_template.md:14` 声明"不能提交事件，不能写状态，不能调用任何写工具" |
| FA-INV-08 框架输出须降级为 AgentDraft/ToolResult/ReviewResult 再经 Runtime 决策 | ✓ 未越界 | SDK 输出经 `_agent_draft`（`harness.py:184-191`）/`_retryable_review_result`（`harness.py:250-258`）降级为 `AgentDraft`/`ReviewResult`，无绕过降级链条的直接状态写入（`3-8-...:107`；`final-architecture-v1.md:258`） |
| FA-INV-09 events.jsonl 事实源 | ✓ 未越界 | real harness 不写事件、不生成领域事件；`harness.py` 无事件提交逻辑；`3-8-...:101` 声明不提交事件 |
| FA-INV-10 fact_conflict 正交阻塞标记 | ✓ 未越界 | real harness 不设/清 `blocking_issue`；`FORBIDDEN_FIELDS`（`harness.py:19`）不含 `blocking_issue`；`harness.py:123-125` 仅清理 5 个控制字段，不触碰 `blocking_issue` |

**额外边界核对**：`mvp_execution_design.md:106-118` Agent 输出边界表与 `contraction.md:128-136` 禁用字段表（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type`）均与 `harness.py:19` `FORBIDDEN_FIELDS` 一致；`mvp_execution_design.md:651-653` 明确 `agents/harness.py`/`agents/reviewer.py`/`agents/model_provider.py` 为 SDK 使用位置，`mvp_execution_design.md:657-660` 四条 SDK 限制（session/tool call/handoff/trace）由 `SdkRunRequest` 默认禁用 + trace 脱敏落实。

**控制边界结论**：无 FA-INV-01~10 违反。

---

## Test Evidence

审计人本会话实测（非引用 Dev Agent Record 自报）：

| 命令 | 结果 | 证据 |
| --- | --- | --- |
| `python -B -m unittest tests.test_real_model_harness_integration -v` | `Ran 7 tests ... OK`，exit 0 | 7 用例：`test_provider_routes_to_fake_without_model_key_or_when_forced`、`test_provider_routes_core_agents_to_real_with_key_and_leaves_task9_fake`、`test_real_planner_uses_authoritative_contract_prompt_and_validates_output_schema`、`test_real_planner_marks_retryable_when_schema_validation_fails`、`test_real_planner_rejects_forbidden_model_output_before_runtime`、`test_real_writer_and_evaluator_validate_authoritative_skill_outputs`、`test_real_reviewer_returns_review_result_and_validates_review_contract` |
| `python -B -m unittest tests.test_skill_content_review_contract -v` | `Ran 6 tests ... OK`，exit 0 | 含 R3 修复后 `test_report_failure_example_marks_unresolved_conflict_blocking_error`（断言 `state_valid=True`，`tests/test_skill_content_review_contract.py:219`） |
| `python -B -m unittest discover -s tests -p "test_*.py"` | `Ran 308 tests ... OK`，exit 0 | 全量回归 308/308 通过，无上游 done Story 契约回归（3-1~3-7 fake harness、1-3 门禁、6-1~6-9 Skill 内容均通过） |
| `python -B -m superinterviewer.contracts.validate` | `{"ok": true, ...}`，33 fixture 全部 `matched:true`，exit 0 | 顶层 `ok:true`；`review_contract_v1.json` 等 7 个 SkillContract fixture 均 `accepted`；R3 修改的 fixture 未破坏契约校验 |
| `python -B -m compileall -q superinterviewer tests/test_real_model_harness_integration.py tests/test_skill_content_review_contract.py` | 通过，exit 0 | 无语法错误 |
| `grep "import superinterviewer\.(storage\|tools\|runtime)" superinterviewer/agents/` | `No matches found` | AC11 静态证据：无越权 import |
| `.venv/Scripts/python.exe -c "from agents import Agent, RunConfig, Runner; ..."` | `Runner.run_sync: True`；`RunConfig` 含 `tracing_disabled`；`Agent` 含 `name/instructions/output_type/model` | openai-agents 0.17.7 API 与 `OpenAIAgentsSdkRunner`（`harness.py:91-106`）用法一致，无 API 误用 |

**测试质量评估**：
- 成功路径：planner/writer/evaluator/reviewer 真实 harness 用权威 fixture 输出通过 `check_output_schema`（`tests/test_real_model_harness_integration.py:175-198,226-271`）。
- 失败路径：schema 失败 -> `retryable_error:output_schema_mismatch`（`tests/...:200-211`）；禁用字段 -> 清理 + `retryable_error:forbidden_model_output`（`tests/...:213-224`）。
- 边界路径：provider 无 key/强制 fake 路由（`tests/...:150-159`）；4 核心 real vs Task9 三 Agent fake（`tests/...:161-173`）；trace 4 字段脱敏 + 不含正文（`tests/...:195-197`）；stale `prompt_template` 不被使用（`tests/...:191,254,270`）。
- 行为而非实现细节：测试校验路由行为、prompt 来源、schema 接受/拒绝、禁用字段清理、trace 脱敏，非纯内部断言。
- 已记录的非穷尽项见 P2-4（真实 SDK 调用端到端未测，AC12 允许 mock）。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 Status | `review`（`3-8-...:7`） | - |
| `sprint-status.yaml` | `3-8-real-model-harness-integration: review`（`sprint-status.yaml:63`）；`last_updated: "2026-07-08 21:46"`（`sprint-status.yaml:25`） | ✓ 与 Story 正文一致 |
| Dev Agent Record | 完整填写：Agent Model Used（`3-8-...:161`）、Debug Log References（`3-8-...:163-170`，含 Conditional Preflight Triage、R1/R2/R3 处理、LSP diagnostics）、Completion Notes（`3-8-...:172-178`）、File List（`3-8-...:180-188`）、Change Log（`3-8-...:190-192`） | ✓ 完整 |
| File List vs 磁盘 | 7 项全部存在：`superinterviewer/agents/harness.py`、`superinterviewer/agents/model_provider.py`、`superinterviewer/skills/fixtures/skill_content/review_contract_v1/failure_example_report_unresolved_conflict.json`、`tests/test_real_model_harness_integration.py`、`tests/test_skill_content_review_contract.py`、Story 文件、`sprint-status.yaml`（`3-8-...:182-188`；磁盘已逐一读取核实） | ✓ 一致 |
| `story-index.md` | `3-8` 显示 `ready-for-dev`（`story-index.md:56`），总览 `review=0`、`ready-for-dev=1`（`story-index.md:13-16`） | ✗ 快照滞后（P2-1，`fix-during-status-registration`） |
| Tasks/Subtasks | Task 0~8 全部 `[x]`（`3-8-...:50-69`）；Task 9（可选）`[ ]`（`3-8-...:70`），与 `model_provider.py:48-53`（ConflictAgent/ReportAgent/StoryAgent 恒走 fake）一致 | ✓ 真实对应实现 |
| 前置依赖 6-3/6-4/6-5/6-6 | 全部 `done`（`sprint-status.yaml:79-82`）；产物 `contract.json`/`output_schema.json`/`prompt_template.md`/fixture 均落地（实测读取）；接口 `SkillLoader.load`/`SkillContractEnforcer.check_output_schema` 被 real harness 复用（`harness.py:120,127`） | ✓ 硬依赖满足 |
| 前置依赖 3-1~3-7 | 全部 `done`（`sprint-status.yaml:56-62`）；fake harness 未被修改（`git status`）；接口签名与 real harness 一致 | ✓ 硬依赖满足 |
| Task 9 三 Agent 真实接入 | 未执行（`3-8-...:70` 未勾选）；`model_provider.py:48-53` 三 Agent 恒走 fake；未声称 3-4/3-6/3-7 真实切换完成 | ✓ 关系正确，未越界 |

**story-index 一致性判定**：`story-index.md` 仅表现为当前 Story 状态快照滞后（`ready-for-dev` vs 实际 `review`，即 `blocked -> ready-for-dev` 迁移已登记但 `ready-for-dev -> review` 未投影），Story 正文与 `sprint-status.yaml` 已一致为 `review`。按 P2 硬性规则，分类为 `fix-during-status-registration`，不影响真实执行门禁（权威状态源为 Story 正文 + `sprint-status.yaml`，索引仅投影，`story-index.md:18` 已声明"状态源以 Story 正文 + sprint-status.yaml 为准，本文件仅作投影索引"）。

**fake/stub/real runtime 策略核对**：3-8 是项目从"全 fake harness"过渡到"真实模型 + fake harness 并存"的切换点（`3-8-...:135`）。real harness 默认经 `OpenAIAgentsSdkRunner` 调 OpenAI Agents SDK（`harness.py:91-106`），无 key/强制 fake 时 `model_provider` 自动降级 fake（`model_provider.py:31-55`）；Task 9 三 Agent 仍走 fake（`model_provider.py:48-53`）。测试用 `RecordingSdkRunner` mock，无 fake 冒充 real、无真实模型调用伪装。符合 Story 要求。注：provider 尚未接入 Runtime（P2-3），real harness 当前仅被测试调用。

**回归风险核对**：3-8 修改 `harness.py`（新增 real harness 类与辅助函数，未改 `AgentHarness` Protocol/`AgentDraft` 类型等既有契约）、新增 `model_provider.py`、修改 R3 fixture 与 2 个测试文件；未修改任何 fake harness 实现文件、未修改 `storage/`/`tools/`/`runtime/`。全量 308/308 回归通过，无上游契约破坏。R3 fixture 改动（`state_valid false->true`）已同步更新 6-6 测试断言（`tests/test_skill_content_review_contract.py:219`），6-6 测试 6/6 通过。

---

## Ledger Issue Review

逐条筛选归属 `3-8` 或 `PROCESS-GATE-ALL` 的问题（`phase-issue-ledger.md:24-55`）。R1/R2/R3 为 Story `Readiness Preflight 携带风险`（`3-8-...:15-19`）登记的 dev 阶段 `fix-before-integration` 风险（`phase-issue-ledger.md:141`），非 PHASE-ISSUE 编号但须一并核对。

### PHASE-ISSUE-010 / 011 / 012 / 013（归属 `6-3`/`6-4`/`6-5`/`6-6`，状态 `RESOLVED`）

- **来源证据**：`phase-issue-ledger.md:35-38`（四核心 Skill 内容 `PLACEHOLDER_ONLY` 占位，归属各自 Skill Story，触发时机含 `done registration`，阻断规则"`6-x` 未 done 时 `3-8` 保持 blocked"，状态 `RESOLVED`）。
- **3-8 处理**：3-8 dev 未声称重新打开或修改这四条；它们是 3-8 unblock 的前置条件，已于 `2026-07-08 21:22` unblock 登记（`phase-issue-ledger.md:141`）确认满足。3-8 实现复用四核心 Skill 的 `contract.json`/`prompt_template`/`output_schema`（`harness.py:120,127,196`），未改其内容。
- **判定**：与 3-8 无归属动作，保持 `RESOLVED`，`OUT_OF_SCOPE`（不要求 3-8 修，亦不因 3-8 done 而改变状态）。
- **是否允许状态进入 done**：是。四条仅约束 3-8 的 unblock（已满足），不约束 3-8 的 done。
- **台账建议更新**：在 `phase-issue-ledger.md` §4 追加：`2026-07-08 22:15 | PHASE-ISSUE-010/011/012/013 | 3-8-real-model-harness-integration | code review | RESOLVED -> RESOLVED`（3-8 review 确认四核心 Skill 前置仍满足，real harness 复用其内容，未改状态），引用本复审报告。

### PHASE-ISSUE-001（`PROCESS-GATE-ALL`，状态 `OPEN`）

- **来源证据**：`phase-issue-ledger.md:26`（跨 Story 证据标准门禁，每个 Story done registration 时检查；非阻断，保持 `OPEN`）。
- **本 Story 处理**：本审计报告即 3-8 的证据标准（复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`）。review 阶段无需关闭。
- **判定**：非阻断，保持 `OPEN`。done-registration 阶段登记本复审为证据标准。
- **台账建议更新**：在 `phase-issue-ledger.md` §4 追加：`2026-07-08 22:15 | PHASE-ISSUE-001 | 3-8-real-model-harness-integration | code review | OPEN -> OPEN`（PROCESS-GATE-ALL，证据标准已登记，非阻断），引用本复审报告。

### R1（0-6 占位 fixture 与 6-3~6-6 权威 contract 并存，须防误用）— 建议记为 `RESOLVED_PENDING_REVIEW`

- **来源证据**：`3-8-...:17`。
- **Story 声称处理**：Dev Agent Record（`3-8-...:167`）"`AuthoritativeSkillContractLoader` 通过 `SkillLoader` 子类只读取 `superinterviewer/skills/fixtures/skill_content/<skill>/contract.json`，避免误扫 0-6 占位"。
- **审计证据核对（实测）**：`harness.py:83-88`（`AuthoritativeSkillContractLoader.load` 只读 `skill_content_dir / skill_id / "contract.json"`，路径固定，不扫描 0-6 目录）；`harness.py:66-80`（`_ContractJsonSkillLoader` 单文件加载，不遍历目录）；`tests/test_real_model_harness_integration.py:179,191`（传入 stale `WRONG_TEMPLATE` skill 仍加载权威 contract，`assertNotIn("WRONG_TEMPLATE", request.prompt)`，证明不误用传入 skill 或占位）。
- **判定**：证据充分（代码 + 测试），Story 声称处理且有充分证据。建议状态 `RESOLVED_PENDING_REVIEW`（done-registration 阶段以复审 `PASS` + commit SHA 正式关闭为 `RESOLVED`）。
- **台账建议更新**：在 §4 追加：`2026-07-08 22:15 | R1 | 3-8-real-model-harness-integration | code review | fix-before-integration 风险 -> RESOLVED_PENDING_REVIEW`，证据为 `harness.py:83-88` + `tests/test_real_model_harness_integration.py:179,191` + 本复审。

### R2（prompt_template.md 与 contract.json.prompt_template 并存，须安全渲染不直接拼接）— 建议记为 `RESOLVED_PENDING_REVIEW`

- **来源证据**：`3-8-...:18`。
- **Story 声称处理**：Dev Agent Record（`3-8-...:168`）"prompt 渲染只使用 `SkillContract.prompt_template` 字段，并用 JSON 序列化值替换占位符；测试证明传入 stale `prompt_template` 不会被使用"。
- **审计证据核对（实测）**：`harness.py:196`（`rendered = _string_field(contract, "prompt_template", "")`，取 contract 字段）；`harness.py:197-199`（`rendered.replace("{"+key+"}", _json_text(value))`，用 `json.dumps(ensure_ascii=False, sort_keys=True)` 序列化值替换，未直接拼接未转义字符串）；`tests/test_real_model_harness_integration.py:191,254,270`（stale `WRONG_TEMPLATE` 不出现在 request.prompt）。
- **判定**：证据充分。建议 `RESOLVED_PENDING_REVIEW`。
- **台账建议更新**：在 §4 追加：`2026-07-08 22:15 | R2 | 3-8-real-model-harness-integration | code review | fix-before-integration 风险 -> RESOLVED_PENDING_REVIEW`，证据为 `harness.py:196-199` + `tests/test_real_model_harness_integration.py:191,254,270` + 本复审。

### R3（review_contract_v1 report 失败 fixture 的 state_valid 语义标注与 prompt template 定义不一致，须修复）— 建议记为 `RESOLVED_PENDING_REVIEW`

- **来源证据**：`3-8-...:19`。
- **Story 声称处理**：Dev Agent Record（`3-8-...:169`）"修复 `review_contract_v1/failure_example_report_unresolved_conflict.json`，将 report 专属阻塞条件与 `state_valid` 语义对齐"。
- **审计证据核对（实测）**：
  - 权威定义：`review_contract_v1/prompt_template.md:24`（"`state_valid`：草稿是否没有携带 next_state、state_change、transition、commit_intent、event_type 等 Runtime 专属控制字段"），`prompt_template.md:33`（"report：存在未解决事实冲突"为 report 专属阻塞条件，与 state 正交）。
  - 修复内容：`failure_example_report_unresolved_conflict.json:19`（`"state_valid": true`，原 `false`）、`:24`（audit_summary 改为"草稿未携带 Runtime 控制字段，因此 policy_checks.state_valid=true，阻塞由 report 专属条件触发"）；`git diff` 证实 `state_valid false->true` + audit_summary 更新。
  - 测试证据：`tests/test_skill_content_review_contract.py:219`（`self.assertIs(policy_checks["state_valid"], True)`），该用例 6/6 OK；`contracts.validate` `ok:true`（`review_contract_v1.json` accepted）。
- **判定**：R3 修复**正确**对齐 prompt 定义（state_valid = 无控制字段，report 冲突为专属阻塞），证据充分（fixture + 测试 + 契约校验 + prompt 定义）。建议 `RESOLVED_PENDING_REVIEW`。残余 fake reviewer `state_valid` 分歧见 P2-5（`fix-before-integration`，不阻塞 3-8 done）。
- **台账建议更新**：在 §4 追加：`2026-07-08 22:15 | R3 | 3-8-real-model-harness-integration | code review | fix-before-integration 风险 -> RESOLVED_PENDING_REVIEW`，证据为 `prompt_template.md:24,33` + `failure_example_report_unresolved_conflict.json:19,24` + `tests/test_skill_content_review_contract.py:219` + 本复审；登记 P2-5（fake reviewer state_valid realignment）为 `fix-before-integration`。

### 其他台账问题

- `PHASE-ISSUE-002~009, 014~028`：均归属其他 Story 且状态 `RESOLVED`/`TRANSFERRED`/`ACCEPTED`（`phase-issue-ledger.md:27-53`），不归属 3-8，`OUT_OF_SCOPE`。
- `PHASE-ISSUE-029`（`runtime/fake-harness-ui-polish-follow-up`，`OPEN`）：与 3-8 无归属或技术交集（`phase-issue-ledger.md:54`），`OUT_OF_SCOPE`，不要求 3-8 修。

---

## Required Fixes

给修复代理的最小修复清单（本次审计 `Verdict:PASS`，以下为 done-registration 阶段须执行的收尾项与集成期跟进项，非实现缺陷修复）：

1. **（P2-1，`fix-during-status-registration`）** 同步 `story-index.md`：将 `3-8` 状态由 `ready-for-dev` 更新为 `done`（done-registration 后），总览计数同步（`ready-for-dev` 减 1、`done` 加 1），可立即执行列移除 3-8，并在 §5/§6 追加 3-8 `review -> done` 登记行（参照 6-7/6-8/6-9 先例，`story-index.md:133`）。
2. **（P2-2，`fix-during-status-registration`）** 提交 3-8 实现文件（`harness.py`、`model_provider.py`、R3 fixture、2 个测试文件）与 Story/sprint-status 编辑，commit message 沿用 `story(3-8-real-model-harness-integration): implement reviewed changes` 先例，并在 done-registration 报告引用 commit SHA。
3. **（P2-3，`fix-before-integration`）** 不在 3-8 范围内修复；登记到 Runtime/集成任务，将 Runtime 对 fake harness 的直接实例化改为经 `model_provider.agent_harness_for`/`reviewer_harness_for` 路由（须在 Runtime 侧改动，属 CONTROL_PLANE 边界，非 3-8 EXECUTION 可改），使"有 key 走 real、无 key 走 fake"在 Runtime 真正生效。
4. **（P2-4，`fix-before-integration`）** 不在 3-8 范围内修复；集成期补 `OpenAIAgentsSdkRunner` 真实 SDK 调用的 smoke/录制回放测试，并补"真实 harness 草稿经 `RuntimeValidationGate.validate_agent_draft` 通过"端到端断言；AC12 已允许 CI mock，非阻塞。
5. **（P2-5，`fix-before-integration`）** 不在 3-8 范围内修复（AC3 禁止改 fake reviewer）；集成期/3-5 realignment 时把 `reviewer.py:198` 对"存在未解决事实冲突/事实冲突未处理/与当前 lifecycle_state 不匹配"映射 `state_valid=False` 的逻辑按 `review_contract_v1/prompt_template.md:24` 修正（state_valid 仅表"无控制字段"），使 fake 与真实 reviewer 在 report+fact_conflict 场景下一致；同步调整 `tests/test_reviewer_agent_fake_harness.py:222` 断言。
6. **（P2-6，`defer`）** 可选：后续 Wave 收尾时若需 per-agent 文件布局，可将 `PlannerAgentRealHarness`/`WriterAgentRealHarness`/`EvaluatorAgentRealHarness`/`ReviewerAgentRealHarness` 拆至对应 `*_agent.py`/`reviewer.py`（与 Story 建议一致）；非阻塞，当前集中实现无功能影响。

无 P0/P1 修复项。

---

## Status Registration Handoff

- **Story Key：3-8-real-model-harness-integration**
- **Review Verdict：PASS**
- **Done Eligibility：YES**
- **P0 Count：0**
- **P1 Count：0**
- **P2 Count：6**
- **P2 Disposition Summary**：
  - P2-1 story-index.md 快照滞后 -> `fix-during-status-registration`（不阻塞 done）
  - P2-2 3-8 实现文件未提交 -> `fix-during-status-registration`（不阻塞 done）
  - P2-3 provider 未接入 Runtime -> `fix-before-integration`（不阻塞 3-8 done，3-8 不得改 runtime）
  - P2-4 真实 SDK 调用/门禁端到端未测 -> `fix-before-integration`（不阻塞 3-8 done，AC12 允许 mock）
  - P2-5 fake reviewer state_valid 与 prompt 分歧 -> `fix-before-integration`（不阻塞 3-8 done，AC3 禁止改 fake reviewer）
  - P2-6 real harness 集中定义于 harness.py -> `defer`（不阻塞 done）
- **Blocking Codes：无**
- **Allowed Status Transition：review -> done**

> 依据：`Verdict:PASS` 且 `Done Eligibility:YES` 且 `P0 Count:0` 且 `P1 Count:0`，所有 P2 已登记且分类（含两条 `fix-during-status-registration` 不阻塞 done、三条 `fix-before-integration` 不影响 3-8 done、一条 `defer`），测试证据完整（7/7 聚焦 + 308/308 全量 + `contracts.validate ok=true` + compileall 通过 + AC11 grep 无越权 + SDK API 实测无误用），控制边界 FA-INV-01~10 无违反，状态一致（Story 正文 / sprint-status / Dev Agent Record / File List 一致；story-index 滞后已分类为 `fix-during-status-registration`）。
>
> done-registration 阶段须：(a) 提交代码并引用 commit SHA；(b) 同步 `story-index.md`（P2-1）；(c) 在 `phase-issue-ledger.md` 将 R1/R2/R3 由 `RESOLVED_PENDING_REVIEW` 关闭为 `RESOLVED`、`PHASE-ISSUE-001` 登记证据标准保持 `OPEN`、`PHASE-ISSUE-010~013` 保持 `RESOLVED`；(d) 登记 P2-3/P2-4/P2-5 为 `fix-before-integration` 跟进项；(e) 不得把 `3-4`/`3-6`/`3-7` 真实模型切换标为完成（Task 9 未授权，`model_provider.py:48-53` 三 Agent 恒走 fake）。

---

## Files Read（审计实际读取文件）

权威输入：
1. `_bmad-output/implementation-artifacts/stories/3-8-real-model-harness-integration.md`
2. `_bmad-output/implementation-artifacts/sprint-status.yaml`
3. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（含续页至 §4 末）
4. `_bmad-output/implementation-artifacts/stories/story-index.md`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（§5 FA-INV 247-260）
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（§4.1 SDK 位置/限制 645-660、Agent 输出边界 100-118）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（§1.4 AgentDraft/禁用字段 110-136）
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（SKILL CONTENT READINESS 546-576）

实现/测试产物（File List 全量）：
9. `superinterviewer/agents/harness.py`
10. `superinterviewer/agents/model_provider.py`
11. `superinterviewer/skills/fixtures/skill_content/review_contract_v1/failure_example_report_unresolved_conflict.json`
12. `tests/test_real_model_harness_integration.py`
13. `tests/test_skill_content_review_contract.py`

前置接口与对照产物：
14. `superinterviewer/skills/enforcement.py`（`SkillContractEnforcer.check_output_schema` 27-33）
15. `superinterviewer/runtime/validation_gate.py`（`validate_agent_draft` 63-123）
16. `superinterviewer/agents/planner_agent.py`（`PlannerAgentFakeHarness.run` 签名 33）
17. `superinterviewer/agents/reviewer.py`（`ReviewerHarness` Protocol 39-40、`ReviewerAgentFakeHarness.review` 47、state_valid 映射 198）
18. `superinterviewer/skills/fixtures/skill_content/review_contract_v1/prompt_template.md`（state_valid 定义 24、report 阻塞条件 33、decision 规则 38）
19. `requirements.txt`（`openai-agents>=0.17.7` 1）

实测命令：
- `python -B -m unittest tests.test_real_model_harness_integration -v` -> 7/7 OK
- `python -B -m unittest tests.test_skill_content_review_contract -v` -> 6/6 OK
- `python -B -m unittest discover -s tests -p "test_*.py"` -> 308/308 OK
- `python -B -m superinterviewer.contracts.validate` -> `ok:true`
- `python -B -m compileall -q superinterviewer tests/test_real_model_harness_integration.py tests/test_skill_content_review_contract.py` -> 通过
- `grep "import superinterviewer\.(storage|tools|runtime)" superinterviewer/agents/` -> 无命中
- `.venv/Scripts/python.exe` 验证 `openai-agents` 0.17.7 API（`Runner.run_sync`/`RunConfig.tracing_disabled`/`Agent(name,instructions,output_type,model)`）
- `git status`/`git diff HEAD`（确认 3-8 文件 modified/untracked、R3 fixture `state_valid false->true`、基线 `ddfd27e`、分支 `codex-1-5-real-eventstore-regression`）
