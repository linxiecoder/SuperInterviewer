# EXECUTION GRAPH AUDIT REPORT

## PASS / FAIL

FAIL

审计对象 `execution_graph.md` 已把 `epics_v2-1.md`、`contraction.md` 与 `epics_contract_binding.md` 的主要控制边界编译为 Execution Graph（执行图）。静态节点级 DAG（Directed Acyclic Graph，有向无环图）可以拓扑排序，Contract Layer（契约层）和 Mock Strategy（模拟策略）总体完整，也未发现直接 control-plane violation（控制面违规）。

但它尚不能进入 Story generation（故事生成阶段）。阻断原因不是 EPIC（史诗）能力缺失，而是 Story Execution Order Candidate List（故事执行顺序候选表）与自身 Node-Level Dependency（节点级依赖）/ DAG Adjacency List（有向边列表）不一致，导致 `L1.R3 RuntimeValidationGate` 和 `L1.R4 commit_domain_event` 被后续 Story 提前消费。这个问题会让 Story generator（故事生成器）生成不可稳定执行的早期故事。

## CRITICAL ISSUES（阻断Story生成）

### CRIT-01: Story 3 消费尚未交付的 `L1.R4 commit_domain_event`

- 证据：`execution_graph.md:32` 定义 `L1.R4 commit_domain_event`，它属于 L1 Runtime Bootstrap Layer（运行时引导层）。
- 证据：`execution_graph.md:134` 的 DAG Adjacency List（有向边列表）声明 `L1.R4` 依赖 `L0.C1`、`L0.C2`、`L1.R1`。
- 证据：`execution_graph.md:208` 中 Story 3 的就绪条件是 `Story 1 + L1.R4 提交入口可用`。
- 问题：Story 2 只交付 `L1.R1 StateGuard` 和 `L1.R2 CommandRouter`（见 `execution_graph.md:207`），没有交付 `L1.R4`。Story 7 才声明 `L1.R3 RuntimeValidationGate + L1 full closed loop`（见 `execution_graph.md:212`），但它在 Story 3 之后。
- 判定：execution order（执行顺序）不稳定。Story 3 不能在没有明确 `L1.R4` story 或前置产物的情况下作为 EventStore（事件存储）实现入口。

### CRIT-02: Story 4 / Story 6 依赖 `L1.R3 RuntimeValidationGate`，但 `L1.R3` 被安排到 Story 7

- 证据：`execution_graph.md:139` 声明 `L3.S2 SkillContract enforcement` 依赖 `L3.S1` 和 `L1.R3`。
- 证据：`execution_graph.md:209` 把 `L3.S1-L3.S3 SkillLoader / SkillContract enforcement / ReviewerRequirement` 放入 Story 4，Ready When（就绪条件）仅为 Story 1 完成。
- 证据：`execution_graph.md:142` 声明 `L4.A5 ReviewerAgent` 依赖 `L3.S3` 和 `L1.R3`。
- 证据：`execution_graph.md:211` 把包含 ReviewerAgent（审查智能体）的 L4 Agent fake/stub harness（假实现/桩执行壳）放入 Story 6，但 Ready When 只要求 Story 4 + Story 5 完成。
- 问题：`L1.R3` 在 Story 7 才交付，反而被 Story 4 和 Story 6 提前消费。
- 判定：存在 hidden dependency（隐式依赖）。如果按当前 Story 候选表生成故事，会出现“Story 4/6 需要 Story 7 的 RuntimeValidationGate，但 Story 7 又等待 Story 6”的调度断裂。

### CRIT-03: `Reviewer before commit` 在规则文本中成立，但未被 Story 调度显式锁定

- 证据：`contraction.md:503` 声明 `ReviewResult.accepted` 只是提交前置条件，不直接写状态。
- 证据：`contraction.md:504` 声明 Runtime 在 accepted review 后必须二次执行 StateGuard，才生成 `DomainEvent`。
- 证据：`execution_graph.md:159` 和 `execution_graph.md:262` 也声明 Reviewer（审查器）必须先于最终 `commit_domain_event`。
- 问题：Story 3 为 EventStore 提前要求 `L1.R4 commit_domain_event`，但 ReviewerAgent（审查智能体）直到 Story 6 才出现，完整 Runtime closed loop（运行时闭环）直到 Story 7 才出现。
- 判定：规则层表达正确，但 Story schedule（故事调度）没有把 “Reviewer -> StateGuard -> commit” 固化为可执行前置关系。进入 Story generation 会让提交入口和最终提交语义混在一起。

## HIGH ISSUES（需修复）

### HIGH-01: EPIC 到 Graph Node 的映射是可推断的，但不是机器显式的

- `epics_v2-1.md` 的最终 EPIC 集合是 `E-00` 到 `E-07`，见 `epics_v2-1.md:275` 到 `epics_v2-1.md:357`。
- `execution_graph.md` 通过 L0-L6 分层覆盖同一能力面：L0 对应 E-00，L1 对应 E-01，L2.E1 对应 E-02，L2.M1/M2 对应 E-05，L3 对应 E-06，L4 对应 E-03，L5 对应 E-04，L6 对应 E-07。
- 问题：文件没有提供显式 `EPIC ID -> execution node(s)` 表。Story generator 如果只读 `execution_graph.md`，需要自行推断映射。
- 风险：这不是 ghost node（幽灵节点）错误，但会造成上下文裁剪和 Story ownership（故事归属）不稳定。

### HIGH-02: `ReportAgent` / `StoryAgent` 仅作为说明文字出现，未进入候选 Story 调度

- 证据：`epics_v2-1.md:162` 到 `epics_v2-1.md:177` 的 E-06 内置 SkillContract（技能契约）包含 `report_generation_v1` 和 `story_card_v1`。
- 证据：`epics.md:70` 到 `epics.md:80` 的 E-03 Agent Execution Layer（智能体执行层）包含 ReportAgent（报告智能体）和 StoryAgent（故事智能体）。
- 证据：`execution_graph.md:66` 只说明 Source EPIC（来源史诗）还包含 `ReportAgent` 和 `StoryAgent`，它们“应排在 L4 基线跑通之后”。
- 问题：Story Execution Order Candidate List（故事执行顺序候选表）没有后续 Story 明确承接 ReportAgent / StoryAgent。
- 风险：故事生成可能只覆盖 Planner / Writer / Evaluator / Conflict / Reviewer，遗漏 report（报告）和 story_card（故事卡片）能力。

### HIGH-03: `L1 full Runtime closed loop` 是调度概念，但不是已定义图节点

- 证据：`execution_graph.md:233` 和 `execution_graph.md:212` 使用 `L1 full Runtime closed loop`。
- 问题：Execution Layers（执行层）中只定义了 `L1.R1` 到 `L1.R4`，没有定义 `L1 full Runtime closed loop` 的输入、输出、组成节点和完成判据。
- 风险：Story 7 的边界会被不同执行者解释为 RuntimeValidationGate、完整 handle loop、commit orchestration（提交编排）或 CLI 前置集成，Story 粒度不稳定。

## DEPENDENCY ANALYSIS（依赖分析）

静态 DAG（有向无环图）层面：PASS。

- L0 无前置，符合 contract-first rule（契约优先规则）。
- `L2.E1 EventStore` 依赖 `L1.R4`，`L2.M1` 依赖 `L2.E1`，满足 EventStore before Memory（事件存储先于记忆）。
- `L4.A1-L4.A4` 依赖 `L2.M2` 和 `L3.S2`，满足 Agent（智能体）只消费 Memory（记忆）和 SkillContract（技能契约）。
- `L6.C3` 依赖 `L1.R2`、`L1.R3`、`L2.E1`、`L4.A5`，符合 CLI（命令行界面）最后集成。

Story schedule（故事调度）层面：FAIL。

- Story 3 需要 `L1.R4`，但当前没有任何先行 Story 明确交付 `L1.R4`。
- Story 4 包含 `L3.S2`，但 `L3.S2` 依赖 `L1.R3`。
- Story 6 包含 `L4.A5`，但 `L4.A5` 依赖 `L1.R3`。
- Story 7 交付 `L1.R3`，却依赖 Story 6 完成。

建议的最小修复是拆分 Story 2 / Story 7 的 Runtime（运行时）边界：

- Story 2a: `L1.R1 StateGuard` + `L1.R2 CommandRouter`
- Story 2b: `L1.R3 RuntimeValidationGate` + `L1.R4 commit_domain_event` 的最小 contract-aware skeleton（契约感知骨架）
- Story 3: `L2.E1 EventStore` append/replay/rebuild
- Story 4: `L3.S1-L3.S3` Skill / Policy（技能/策略）完整执行
- Story 6: L4 Agent fake/stub harness（假实现/桩执行壳）
- Story 7: full Runtime closed loop（完整运行时闭环）集成，不再承担首次交付 `L1.R3`

## CONTRACT CONSISTENCY CHECK（契约一致性）

PASS with HIGH caveat（通过，但有高风险补充）。

- `execution_graph.md:175` 明确所有执行都依赖 `contraction.md`，Story 不得绕过 Contract Layer（契约层）直接实现新的状态字段、事件字段、Agent 输出字段或工具结果字段。
- `contraction.md:11` 到 `contraction.md:16` 定义 Contract Layer invariants（契约层不变量），明确 Runtime 是唯一 CONTROL_PLANE（控制面）、STATE OWNER（状态所有者）和 FLOW OWNER（流程所有者）。
- `contraction.md:516` 到 `contraction.md:523` 给出 `E-00` 到 `E-07` 的 EPIC-to-contract usage（史诗到契约使用关系）。
- `epics_contract_binding.md:9` 到 `epics_contract_binding.md:16` 为每个 EPIC 提供输入/输出契约绑定。

未发现 EPIC 中重新定义 contract（契约）或 contract bypass（绕过契约层）的直接证据。主要问题是 execution_graph 缺少机器显式的 EPIC-to-node 映射表，以及 Story schedule 没有严格消费这些依赖。

## RUNTIME-FIRST VALIDATION（运行时优先验证）

PARTIAL PASS / STORY FAIL

- L0 Contract Bootstrap（契约引导）最先执行：PASS。`execution_graph.md:9` 定义 L0；`execution_graph.md:206` 把 Story 1 固定为 L0 Contract Bootstrap。
- L1 Runtime Bootstrap（运行时引导）在 Agent 之前：PARTIAL。层级定义上 L1 在 L4 之前，但 Story 调度只提前交付 `L1.R1` 和 `L1.R2`，没有提前交付 `L1.R3` 和 `L1.R4`。
- EventStore（事件存储）在 Memory（记忆）之前：PASS。`execution_graph.md:40` 到 `execution_graph.md:42` 和 `execution_graph.md:210` 均满足。
- Reviewer（审查器）在 commit（提交）之前：RULE PASS / SCHEDULE PARTIAL。规则文本满足，但 Story 3 提前要求 `L1.R4`，需要把 commit boundary（提交边界）和 final commit path（最终提交路径）拆清。

## MOCK STRATEGY VALIDATION（模拟策略验证）

PASS

- Agent（智能体）可 fake/stub（假实现/桩）：PASS。`execution_graph.md:194` 定义 L4 Agent fake/stub，返回固定 `AgentDraft` / `ReviewResult`。
- Tool（工具）默认 deny（拒绝）：PASS。`execution_graph.md:195` 定义 Tool 默认 deny，只允许显式 allowlist（允许列表）；`contraction.md:363` 到 `contraction.md:372` 同步约束 allowlist / denylist。
- Memory（记忆）基于 replay（重放）：PASS。`execution_graph.md:192` 定义 fake replay；`contraction.md:293` 到 `contraction.md:295` 定义 `MemorySlice` 只提供 facts、read model、source_refs 和 replay data。
- Runtime（运行时）采用 partial mock + real hybrid（部分模拟 + 真实混合）：PASS。`execution_graph.md:191` 要求 `StateGuard`、`CommandRouter`、`RuntimeValidationGate` 尽早真实，Agent、Memory、Store 可局部 fake。

## STORY READINESS SCORE（0-100）

74 / 100

评分依据：

- EPIC coverage（史诗覆盖）：16 / 20。E-00 到 E-07 均可语义映射，但缺少显式映射表，ReportAgent / StoryAgent 未进入候选 Story。
- Contract consistency（契约一致性）：19 / 20。`contraction.md` 与 `epics_contract_binding.md` 已覆盖主要共享契约，未发现绕过契约层。
- Runtime-first（运行时优先）：12 / 20。层级顺序正确，但 Story 调度没有提前交付完整 L1 bootstrap。
- DAG validity（依赖图有效性）：15 / 20。静态 DAG 可拓扑排序，但候选 Story 顺序存在隐式依赖。
- Mock strategy（模拟策略）：12 / 12。四项强制 mock 策略均满足。
- Control-plane safety（控制面安全）：0 扣分。未发现直接控制权泄漏。

扣分集中在 Story generation safety（故事生成安全）而不是 contract safety（契约安全）。

## FINAL VERDICT

- READY FOR STORY GENERATION: NO

当前 `execution_graph.md` 可以作为 execution graph draft（执行图草案）和调度修补输入，但不能直接作为 Story generation（故事生成）输入。进入下一阶段前，至少需要：

1. 明确 `EPIC ID -> execution node(s)` 映射表。
2. 把 `L1.R3 RuntimeValidationGate` 与 `L1.R4 commit_domain_event` 从 Story 7 前移为早期 Runtime bootstrap skeleton（运行时引导骨架）。
3. 修正 Story 3 / Story 4 / Story 6 的 Ready When（就绪条件），消除隐式依赖。
4. 为 ReportAgent（报告智能体）和 StoryAgent（故事智能体）添加明确的后续 L4 Story 候选，或在图中声明它们不属于本轮 Story generation 范围。
