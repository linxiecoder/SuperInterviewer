# Sprint Change Proposal — 1-5-runtime-gap-repair 审计修复

- **日期**：2026-07-06
- **触发**：对 `_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md` 的预开发审计发现 5 处问题（2×P1 + 3×P2）。
- **范围分类**：**Minor**（仅 Story 文档 + 状态索引文档修正，无代码/测试/schema 改动）。
- **执行人**：Developer（已直接落地）。
- **涉及文件**：
  - `_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md`（修改）
  - `_bmad-output/implementation-artifacts/stories/story-index.md`（修改）

---

## 1. Issue Summary（问题摘要）

审计 Story `1-5-runtime-gap-repair`（`ready-for-dev`，未启动开发）发现 5 处会在开发阶段引发回归或掩盖缺陷的问题：

| # | 级别 | 问题 | 后果 |
| --- | --- | --- | --- |
| P1-1 | P1 | AC1/Task 1.3 要求 `create_session → submit_answer` 后必然出现 `conflict_detected`，且依赖 `FakeAgentHarness` 无条件 `conflict_items` 作 detect 信号 | 必然破坏 `test_session_interaction_loop_integration.py:79-82`（期望 `answer→feedback→session_ended→report_generated`）与 `test_runtime_real_eventstore.py:175-178`（期望 `[session_created, answer_submitted, feedback_generated]`），违反硬边界 #2「5 个集成用例不动」 |
| P1-2 | P1 | AC2/Task 2.1 捕获 `SessionNotFoundError` 与 `StateReplayError` 后统一返回「无活跃模拟」 | `StateReplayError` 还代表多 session 混入、字段错误、不支持事件类型等 storage corruption，全吞成「无会话」会掩盖数据损坏 |
| P2-3 | P2 | AC1 表述像 `conflict_detected.payload` 要含 `source_refs` | `source_refs` 是 DomainEvent 顶层字段（`commit.py:173` 从 `payload["source_refs"]` 投影），误导实现者把 `source_refs` 写进 payload |
| P2-4 | P2 | 契约不变量把 `6-7-skill-content-fact-conflict-v1`（`ready-for-dev`，未 done）称作「最强设计背书」 | 用未稳定 Story 作强制约束基准，一旦 6-7 设计变更会连带给本 Story 引入风险 |
| P2-5 | P2 | `sprint-status.yaml:87` 记 `7-2: in-progress`，但 `story-index.md:67` 仍写 `ready-for-dev`，且 `:13` 计数 `13` 与 `:117` 的 `12` 自相矛盾 | 后续 preflight/status registration 误读 7-2 状态 |

## 2. Impact Analysis（影响分析）

- **Epic 影响**：E-01（Runtime Core Loop）、E-07（CLI Interface Layer）。本修复不改变 EPIC 范围，仅修正 follow-up Story 的 AC/Task 表述与状态投影一致性。
- **Story 影响**：
  - `1-5-runtime-gap-repair`：AC1 重述（reachability + source_refs 顶层）、新增 AC7（默认无冲突路径）、AC2/Task 2.1 收窄异常捕获、Task 1.1/1.3/3.1 调整 detect 信号与显式冲突夹具、契约不变量重新锚定、fake/stub 策略更正。
  - `7-2-session-interaction-loop-integration`：状态投影对齐为 `in-progress`（解除阻塞仍依赖 `1-5-runtime-gap-repair` 落地）。
  - 无其他 Story 受影响。
- **PRD/架构冲突**：无。修复反而强化对 `contraction.md`/`mvp_execution_design.md`/`events.schema.json`/`control_matrix.md`/`final-architecture-v1.md` 的正确锚定。
- **技术影响**：无代码/测试/schema 改动。`python -B -m superinterviewer.contracts.validate` 不受影响（无 schema 变更）。

## 3. Recommended Approach（推荐路径）

- **Direct Adjustment（直接调整）**：在现有 Story 内修正 AC/Task/Dev Notes，不新增 Story、不回滚 1-5 done、不改 7-2 正文与既有测试。
- **工作量**：仅文档（22 处编辑）。
- **风险**：低。AC1/Task 1.3 对「detect 信号」留有实现选择空间（推荐 `content.conflicts` 非空或显式冲突夹具），dev 阶段最终确定；约束（默认路径不触 `conflict_detected`）已写死。
- **时间线影响**：无。

## 4. Detailed Change Proposals（详细变更）

### 4.1 P1-1 — 默认无冲突路径保持可用（AC1 重述 + 新增 AC7 + Task 1.1/1.3/3.1/依赖前置/fake-stub）

- **AC1**：由「`create_session → submit_answer` 后必须含 `conflict_detected`」改为「**以显式冲突信号驱动**时该 4 事件序列可达；不得依赖默认 `FakeAgentHarness` 的无条件 `conflict_items`（见 AC7）」。
- **新增 AC7**：默认无冲突信号配置下 `create_session → submit_answer → /done → report_request_candidate` 仍产 `answer_submitted → feedback_generated → session_ended → report_generated`，**不出现 `conflict_detected`**；`conflict_detected` 只能由显式冲突夹具/冲突上下文触发。引用 `test_runtime_real_eventstore.py:175-178`、`test_session_interaction_loop_integration.py:79-82` 作为既有无冲突断言不可破坏的基准。
- **Task 1.3 / 推荐实现 step 3**：detect 提交条件由「`content.conflict_items` 非空」改为「**显式检出冲突信号**」（推荐 6-7 output schema 的 `content.conflicts` 非空或显式冲突夹具标记）；默认 `FakeAgentHarness` 不得触发。
- **Task 1.1**：`_conflict_detected_payload` 派生源须与 detect 信号/夹具 content 形状对齐（`conflicts[]` 或 `conflict_items[]`，最终字段集对齐 `events.schema.json:84-91`）。
- **Task 3.1 / 3.1b**：冲突路径用**显式冲突夹具**；新增 3.1b 默认无冲突路径用例，断言 `[session_created, answer_submitted, feedback_generated]` 无 `conflict_detected`。
- **依赖前置注 / fake-stub 策略**：更正「`FakeAgentHarness` 无条件 `conflict_items` 足以驱动 detect 步」的错误说法；默认路径用 `FakeAgentHarness`（不触），冲突路径用显式冲突夹具；不得改 `fake_harness.py`。
- **Task AC 引用**：Task 1→(1,4,5,7)、Task 3→(3,7)、Task 4→(4,5,6,7)。

### 4.2 P1-2 — `StateReplayError` 不泛化为「无活跃模拟」（AC2/Task 2.1/Dev Notes/Project Structure）

- **AC2**：捕获对象由「`SessionNotFoundError` 或 `StateReplayError`」收窄为「**只 `SessionNotFoundError`**」；补注 `StateReplayError` 不得泛化。
- **Task 2.1**：`except` 只捕 `SessionNotFoundError`；如需防御空事件流，**只允许精确匹配** `StateReplayError(field="events", reason="event stream must contain at least one DomainEvent")`（`state_rebuilder.py:52`），其余 `StateReplayError`（多 session 混入 `:59`、字段错误 `:222,233`、不支持事件类型 `:173`）穿透保持失败可见。
- **Dev Notes GAP 2**：`evaluate_state` 描述、推荐实现 `except` 子句、关键校验点 import、`state_rebuilder.py` Project Structure 注记同步收窄；禁用模式扫描注记更新为「`except StateReplayError` 须精确匹配 `field`/`reason` 后才短路，其余 `raise`」。

### 4.3 P2-3 — `source_refs` 层级表述（AC1 + Dev Notes 关键校验点）

- **AC1**：由「payload 必须含 ... 且 `source_refs` 非空」改为「**payload 只含** `conflict_id`/`evidence`/`options`/`impact_summary`/`draft_id`/`review_id`；最终 **`DomainEvent.source_refs` 顶层非空**（runtime 以 `payload["source_refs"]` 作内部过渡，`commit.py:173` 投影到顶层）」。
- **Dev Notes 关键校验点**：补注 `source_refs` 是顶层字段、`commit.py:173` 投影路径；conflict draft 须为显式冲突夹具。

### 4.4 P2-4 — 强约束重新锚定稳定文档（契约不变量）

- **契约不变量**：由「**6-7 强制约束**（最强设计背书）」改为「**强制约束**（权威来源：已稳定的 `contraction.md` / `mvp_execution_design.md` / `events.schema.json` / `state_rebuilder.py` / `control_matrix.md` / `final-architecture-v1.md`）」，逐一列示 `contraction.md:567`、`control_matrix.md` C-20、`mvp_execution_design.md` 566-599、`events.schema.json` 84-91/26/153/240-245、`state_rebuilder.py:144-145`、`final-architecture-v1.md` 247-260；`6-7` 降为 **supporting reference（辅助来源）**，明示「不因 6-7 未 done 而阻塞」。
- **AC1 末尾 Source**：由 `[Source: 6-7-...:18-19,86]` 改为 `[Source: contraction.md#567][Source: control_matrix.md#C-20][Source: final-architecture-v1.md#5]`，6-7 作辅助参考注记。

### 4.5 P2-5 — story-index 7-2 状态投影对齐

- `story-index.md:13` `ready-for-dev` 计数 `13 → 12`；新增 `Status = in-progress | 1（7-2）` 行。
- `story-index.md:67` 7-2 行状态 `ready-for-dev → in-progress`，阻塞原因更新为「Dev 已启动，命中 `BLOCKED_UPSTREAM_RUNTIME_GAP`，待 `1-5-runtime-gap-repair` 补齐后恢复」。
- `story-index.md:117` 一致性核对补「1 个（`7-2`）为 `in-progress`」。
- `sprint-status.yaml` 无改动（已是 `in-progress`，为对齐基准）。

## 5. Implementation Handoff（实现交接）

- **范围**：Minor — Developer 直接实现（已完成）。
- **交付物**：
  - 本 Proposal 文档。
  - `1-5-runtime-gap-repair.md` 22 处编辑（AC1/AC2/AC7/Task 1.1/1.3/2.1/3.1/3.1b/AC 引用/契约不变量/推荐实现/关键校验点/依赖前置/fake-stub/禁用扫描/Project Structure）。
  - `story-index.md` 4 处编辑（计数/状态行/7-2 状态/一致性核对）。
- **成功标准**：
  1. Story AC1/AC7 自洽：冲突路径可达 + 默认无冲突路径不破坏既有测试（硬边界 #2 保持）。
  2. AC2/Task 2.1 只捕 `SessionNotFoundError`，`StateReplayError` 非空事件流变体外的 corruption 不被掩盖。
  3. `source_refs` 顶层语义清晰，payload 字段集与 `events.schema.json:84-91` 一致。
  4. 强约束锚定已稳定文档，6-7 仅为辅助参考。
  5. `story-index.md` 与 `sprint-status.yaml` 对 7-2 状态一致（`in-progress`）。
- **后续**：Story 保持 `ready-for-dev`，可进入 dev-story 流程；dev 阶段确定 detect 信号具体机制（`content.conflicts` 非空或显式冲突夹具标记）并在 Dev Agent Record 记录所选方案。
