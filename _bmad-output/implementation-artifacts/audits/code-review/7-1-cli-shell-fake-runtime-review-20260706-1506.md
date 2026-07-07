# Story 7-1 Code Review（严格只读审计）

- 目标 Story：`7-1-cli-shell-fake-runtime`
- 审计类型：单 Story 实现 code-review（只读，除本报告外不修改任何文件）
- 审计时间：2026-07-06 15:06
- 工作区：`D:\Code\SuperInterviewer`
- 当前分支：`codex-1-5-real-eventstore-regression`
- 审计对象文件：
  - `superinterviewer/cli/parser.py`
  - `superinterviewer/cli/fake_runtime.py`
  - `superinterviewer/cli/renderer.py`
  - `superinterviewer/cli/session_loop.py`
  - `tests/test_cli_shell_fake_runtime.py`

---

## Verdict：PASS

> 无 P0、无 P1；18 条 AC 全部有代码与测试证据；14 项聚焦测试与 212 项全量回归通过；契约校验 `ok=true`；控制边界 FA-INV-01~10 全部一致；fake/stub/real 策略为合规 full fake；台账归属问题 `PHASE-ISSUE-007`/`019` 有样张与测试证据。所有 P2 已登记并分类。

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

## P2：可后续处理但需记录的问题

- **P2-1**：`story-index.md` 状态快照滞后。`story-index.md:65` 将 `7-1-cli-shell-fake-runtime` 标为 `ready-for-dev`，且总览计数（`story-index.md:13-14`，`ready-for-dev=13`/`done=24`）未反映 7-1 已进入 `review`。Story 正文（`7-1-cli-shell-fake-runtime.md:7` `Status: review`）与 `sprint-status.yaml:85`（`7-1-cli-shell-fake-runtime: review`）已一致，仅为生成索引滞后。
- **P2-2**：实现代码与测试尚未提交。`git status` 显示 `superinterviewer/cli/` 与 `tests/test_cli_shell_fake_runtime.py` 均为未跟踪（`??`），`git log -- superinterviewer/cli/` 无提交记录，Dev Agent Record 未列代码提交 SHA（与同类已 done Story 均附 commit SHA 的惯例不一致）。
- **P2-3**：AC13 禁止字段防御性渲染的**文本标记路径未测试**，且 `renderer.py:221-225` 的 `_forbidden_text_marker` 使用 `not text.startswith("未返回")` 豁免，豁免面过宽（任何以「未返回」开头的字符串即使包含 `完整简历正文` 等禁止正文也放行）。字段名路径（`event_type`/`state_change`/`DomainEvent`/`hidden_chain_of_thought`）已测试且生效；文本标记路径（`完整简历正文`/`完整回答正文`/`完整故事卡片正文`）无测试。该豁免为避免误杀 0-8 fixture `success_full.json:121` 的合法 `privacy_summary`（`"未返回完整简历、完整回答正文或完整故事卡片正文"` 含 `完整回答正文`/`完整故事卡片正文` 子串）而设，但语义过宽。
- **P2-4**：AC12「活跃模拟期间不得打开其他历史模拟」在 `in_progress` 渲染中已实现（`renderer.py:54-57` 不渲染 `view_history`），但 `test_menu_when_in_progress`（`tests/test_cli_shell_fake_runtime.py:120-129`）仅断言 6 个预期动作存在，未显式断言 `查看历史`/`继续进行中的历史模拟` 缺席。
- **P2-5**：Dev Agent Record 的 `PHASE-ISSUE-019` 闭环证据（`7-1-cli-shell-fake-runtime.md:189,205`）声称「测试验证 `allowed_actions[].reason`、`source_refs.summary`、`card_paths`、`message` 可观察渲染路径」，但 `renderer.py` 实际不渲染 `source_refs.summary` 与 `card_paths`（仅渲染 `message`、`allowed_actions.label/reason`、`current_question.question_text`、`feedback_summary.score.weighted_total`、`report_path`、`story_deposit_summary.candidate_count`）。`source_refs.summary`/`card_paths` 仅在 CliViewModel 内被 schema 校验，非渲染可观察。证据表述与实现不符。
- **P2-6**：`parser.py:10-24` 内联定义 `RawIntent`/`RawCommand`、`fake_runtime.py:13-15` 内联定义 `CliViewModel`/`JsonObject`/`JsonValue` 类型别名，未按 Story Dev Notes（`7-1-cli-shell-fake-runtime.md:107-108`）与预检 Required During Dev #3（`7-1-cli-shell-fake-runtime-preflight-20260706-1423.md:189`）要求标注 `# TODO: 0-1/0-8 落地后核对一致性`。内联定义经核对与 `command.schema.json:36-64`、`cli_view_model.schema.json` 完全一致，无字段/枚举漂移，仅缺追溯标注。
- **P2-7**：Dev Notes（`7-1-cli-shell-fake-runtime.md:77-80`）与 Dev Agent Record 仅显式点名 FA-INV-01/02/03，未补引 FA-INV-09（events.jsonl 事实源/state.json 快照）与 FA-INV-10（fact_conflict 正交阻塞）。预检 Required During Dev #6（`7-1-cli-shell-fake-runtime-preflight-20260706-1423.md:192`）建议补引以增强可追溯性，未落地。实现行为层已遵守 FA-INV-09/10。

## P2 Disposition

| P2 | 分类 | 理由 |
| --- | --- | --- |
| P2-1 `story-index.md` 滞后 | `fix-during-status-registration` | 仅索引快照滞后；Story 正文与 `sprint-status.yaml` 已一致（均 `review`）。按硬性规则必须归此类，不得归 `fix-before-next-story`。 |
| P2-2 代码未提交 | `fix-during-status-registration` | 状态登记阶段提交 `cli/` 与测试并记录 commit SHA 即可；不影响 Done Eligibility=YES 前提（正文/sprint/File List/Dev Agent Record/测试证据/P0/P1 均满足）。 |
| P2-3 AC13 文本标记路径未测 + 豁免过宽 | `fix-before-integration` | 影响 `7-2-session-interaction-loop-integration`（原样复用 `renderer.py` 接入真实 Runtime）的防御性渲染鲁棒性，但不影响本 Story 登记 done。 |
| P2-4 AC12 缺席未显式断言 | `fix-before-integration` | `renderer.py` 由 7-2 原样复用，测试鲁棒性缺口随集成继承；不影响本 Story done，不影响 7-2 开工预检。 |
| P2-5 Dev Agent Record 019 证据表述过宽 | `defer` | 仅文档准确性/清洁度问题，不影响后续 Story 开工或集成，无下游依赖该表述。 |
| P2-6 缺 `# TODO` 内联标注 | `defer` | 追溯性提示；内联定义已核对与 schema 一致，无漂移；不影响后续 Story。 |
| P2-7 FA-INV-09/10 未显式补引 | `defer` | 追溯性建议（预检标注为「建议」、非阻断）；行为层已遵守；不影响后续 Story。 |

> 全部 P2 已登记、已分类，无未分类 P2。故不触发 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 7 类意图可解析 | `parser.py:54-115`（`parse_raw_command`/`_classify`/`_create_session`，7 类 `_InputKind` 枚举与 `command.schema.json:48-58` 一致） | `tests/test_cli_shell_fake_runtime.py:62-88`（7 类 intent 逐一解析，payload 形状断言） | ✅ |
| AC2 parser 只生成命令不写事件 | `parser.py:21-24`（`RawCommand` 仅 `raw_text`/`intent`/`payload`） | `tests/test_cli_shell_fake_runtime.py:37-47`（`FORBIDDEN_RAW_FIELDS` 与 command 键集不相交） | ✅ |
| AC3 多行回答原文搬运 | `parser.py:64`（`payload.answer_text = raw_text` 原文） | `tests/test_cli_shell_fake_runtime.py:64,85`（含尾随空格的原文 `answer_text` 相等） | ✅ |
| AC4 `/done` 只生成结束意图 | `parser.py:67-68`（`intent=done`，无 payload） | `tests/test_cli_shell_fake_runtime.py:87`（`commands[3]` 无 payload） | ✅ |
| AC5 `/exit` 不携带写意图 | `parser.py:69-70`（`intent=exit`） | `tests/test_cli_shell_fake_runtime.py:88,95-105`（无 payload；解析期间无文件产生） | ✅ |
| AC6 非法输入拒绝 | `parser.py:98-102`（抛 `ParseError`） | `tests/test_cli_shell_fake_runtime.py:90-93`（`"???"` 抛 `ParseError`） | ✅ |
| AC7 无活跃模拟菜单 | `renderer.py:51-53`（`开始新模拟` + `view_history`/`view_story_library`/`exit`） | `tests/test_cli_shell_fake_runtime.py:109-118` | ✅ |
| AC8 `in_progress` 菜单 | `renderer.py:54-57`（`current_question`/`feedback`/6 动作） | `tests/test_cli_shell_fake_runtime.py:120-129` | ✅ |
| AC9 `fact_conflict` 强制收窄 | `renderer.py:45-47`（仅 `handle_conflict`/`view_evidence`/`end_session`，先于 `lifecycle_state` 分支返回） | `tests/test_cli_shell_fake_runtime.py:131-145`（注入 `answer`/`generate_report` 仍被拒绝） | ✅ |
| AC10 `pending_report` 菜单 | `renderer.py:58-59`（`view_history`/`generate_report`/`exit`） | `tests/test_cli_shell_fake_runtime.py:147-156` | ✅ |
| AC11 `completed` 菜单 | `renderer.py:60-63`（`view_report`/`deposit_story`/`view_story_library`/`exit`） | `tests/test_cli_shell_fake_runtime.py:158-167` | ✅ |
| AC12 活跃期不开历史写入路径 | `renderer.py:54-57`（`in_progress` 不渲染 `view_history`，无续写文案） | `tests/test_cli_shell_fake_runtime.py:120-129`（隐式；未显式断言 `查看历史` 缺席，见 P2-4） | ✅（实现）/ ⚠ 测试缺口 P2-4 |
| AC13 禁止字段防御性拒绝 | `renderer.py:202-225`（`_reject_forbidden` 递归检测字段名 + 文本标记） | `tests/test_cli_shell_fake_runtime.py:180-187`（`event_type` 字段名拒绝）；文本标记路径未测，见 P2-3 | ✅（字段名）/ ⚠ 测试缺口 P2-3 |
| AC14 `message` 不二次加工 | `renderer.py:69-74`（`消息: {message}` 原样） | `tests/test_cli_shell_fake_runtime.py:169-178` | ✅ |
| AC15 fake 覆盖 5 状态且校验通过 | `fake_runtime.py:52-65,164-168`（`sample_view_model` + `_validate` 调 `validate_cli_view_model`）；复用 0-8 fixture `success_full.json`/`success_fact_conflict_narrowed.json` | `tests/test_cli_shell_fake_runtime.py:191-195`（5 状态校验空错误） | ✅ |
| AC16 CLI 冒烟测试 | `session_loop.py:14-17`（parser→fake_runtime→renderer）；`fake_runtime.py:30-49`（命令→固定 CliViewModel 映射） | `tests/test_cli_shell_fake_runtime.py:212-228`（创建→回答→阻塞菜单→报告 4 步） | ✅ |
| AC17 CLI 不得直接访问 EventStore | `cli/*.py` 仅 import `superinterviewer.cli.*` 与 `superinterviewer.contracts.cli_view_model_validate`；无 `append_event`/`rebuild_state` | `tests/test_cli_shell_fake_runtime.py:232-241`（源码扫描禁止 import + `append_event`/`rebuild_state` 字符串） | ✅ |
| AC18 启动恢复只读快照 | `renderer.py` 只读 `CliViewModel`；`session_loop.py:14-17` 只调 `fake_runtime`；不读 `state.json`/`events.jsonl` | `tests/test_cli_shell_fake_runtime.py:232-241`（边界）；启动恢复交互循环属 7-2 范围，本 Story 未实现 | ✅ |

---

## Boundary Check（FA-INV-01~10 逐条核对）

| 不变量 | 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | ✅ | `parser.py:54-115` 只产 `RawCommand`；`session_loop.py:14-17` 唯一调 `fake_runtime.handle_raw_command`，不做流程决策 |
| FA-INV-02 Runtime 唯一 STATE OWNER | ✅ | `parser.py:21-24` `RawCommand` 无状态写字段；`renderer.py:202-225` 防御性拒绝禁止字段；`renderer.py:45-47` 防御性收窄 ≠ 状态写入 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | ✅ | `parser.py:67-70` `/done`/`/exit` 仅意图标签，无流程推进；流程判定留给 Runtime `StateGuard` |
| FA-INV-04 Agent 只拥有 EXECUTION | ✅ N/A | CLI 不 import/调用 `agents/`（边界测试 `tests/test_cli_shell_fake_runtime.py:232-241`） |
| FA-INV-05 Tool 只拥有 TOOL ACCESS | ✅ N/A | CLI 不 import/调用 `tools/`（同上） |
| FA-INV-06 Memory 只拥有 MEMORY | ✅ N/A | CLI 不 import `storage/`，不调 `append_event`/`rebuild_state`（同上） |
| FA-INV-07 策略由 Runtime 强制 | ✅ | `renderer.py:45-47` 防御性拒绝仅保护性拒绝危险输出，不推导新状态/动作（`7-1-cli-shell-fake-runtime.md:101` 明确声明） |
| FA-INV-08 框架输出须降级 | ✅ N/A | CLI 不产出框架输出 |
| FA-INV-09 events.jsonl 事实源/state.json 快照 | ✅ | CLI 不读 `events.jsonl`/`state.json`；展示只读 `CliViewModel`（`renderer.py:39-66`） |
| FA-INV-10 fact_conflict 正交阻塞，非第四态 | ✅ | `renderer.py:44-47` 按 `blocking_issue=fact_conflict` 收窄，与 `lifecycle_state` 正交；`fake_runtime.py:117-118` fixture `lifecycle_state=in_progress`+`blocking_issue=fact_conflict` |

### fake/stub/real runtime 策略核对

- 策略要求：L6 CLI full fake（`execution_graph.md:196`；`7-1-cli-shell-fake-runtime.md:110-112`）。
- 实现：`fake_runtime.py:30-49` `handle_raw_command` 为纯查表 `match intent → sample_view_model(...)`，无真实命令路由/状态判定/事件提交；不 import `runtime/`/`storage/`/`agents/`/`tools/`/`skills/`/`context/`（边界测试覆盖）。
- 签名对齐：`fake_runtime.py:30` `handle_raw_command(raw: RawCommand) -> CliViewModel` 与真实 `SuperInterviewerRuntime.handle_raw_command(self, raw: RawCommand) -> CliViewModel`（`superinterviewer/runtime/runtime.py:64`，预检核对）形状一致；`session_loop.py:10-14` 用 `RuntimeHandler` Protocol 默认绑定 fake，便于 7-2 替换。
- 结论：✅ 合规 full fake，未以 fake 冒充 real，未实现任何真实 Runtime 逻辑片段。

### 依赖方向核对

- `cli → runtime → agents` 不可逆（`mvp_execution_design.md:604-611`）。
- `cli/` 仅反向被 `tests/` 引用；`runtime/`/`storage/`/`agents/`/`tools/`/`skills/`/`context/` 均不 import `cli/`（边界测试 + import 核对）。
- 结论：✅ 依赖方向正确。

---

## Test Evidence

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_cli_shell_fake_runtime -v` | **14 tests OK**（`Ran 14 tests in 1.427s OK`） |
| `python -B -m unittest discover -s tests -p "test_*.py"` | **212 tests OK**（`Ran 212 tests in 3.772s OK`） |
| `python -B -m superinterviewer.contracts.validate` | **`ok: true`，exit 0** |
| 渲染核验（`render_menu(sample_view_model(name))` 5 状态） | 5 状态均渲染；`fact_conflict` 输出与 Dev Agent Record `PHASE-ISSUE-007` 样张（`7-1-cli-shell-fake-runtime.md:197-203`）逐行一致 |
| no-excuse 扫描（`Any`/`cast`/`type:ignore`/`TODO`/`FIXME`） | 仅 `# noqa: MATCH_OK`（动态 JSON match 边界，Dev Agent Record `7-1-cli-shell-fake-runtime.md:229` 已声明），无其他违例 |

> Dev Agent Record 声称的 `check-no-excuse-rules.py no violations` 与 `mcp__lsp.diagnostics No diagnostics` 为开发代理自检声明；本次审计以源码扫描 + 测试通过独立确认 no-excuse 维度，LSP 维度未独立复跑。

---

## Status Consistency

| 项 | 状态 | 一致性 |
| --- | --- | --- |
| Story 正文 Status | `review`（`7-1-cli-shell-fake-runtime.md:7`） | 基准 |
| `sprint-status.yaml` | `7-1-cli-shell-fake-runtime: review`（`sprint-status.yaml:85`） | ✅ 一致 |
| Dev Agent Record | 完整填写（Agent Model / Conditional Preflight Triage / Preflight Closure Task Evidence / Debug Log / Completion Notes / File List，`7-1-cli-shell-fake-runtime.md:176-239`） | ✅ 一致 |
| File List | 5 个实现/测试文件 + Story + sprint-status 全部存在（`7-1-cli-shell-fake-runtime.md:233-239`） | ✅ 一致 |
| `story-index.md` | `7-1` 仍标 `ready-for-dev`（`story-index.md:65`），总览计数未更新 | ⚠ 滞后 → P2-1 `fix-during-status-registration` |

> 判定：`story-index.md` 仅表现为当前 Story 状态快照滞后，Story 正文与 `sprint-status.yaml` 已一致（均 `review`），按硬性规则归 `fix-during-status-registration`，不影响 `Done Eligibility：YES`。

### 前置依赖核对

| 前置 Story | 正文 Status | sprint-status | 产物 | 结论 |
| --- | --- | --- | --- | --- |
| `0-1-common-types-and-command-contracts` | done（`0-1-...md:7`） | done（`sprint-status.yaml:28`） | `command.schema.json`（RawCommand 7 类 intent `:48-58`）、`common_types.schema.json`、fixtures 齐备 | ✅ done + 产物齐备 |
| `0-8-cli-view-model-schema` | done（`0-8-...md:7`） | done（`sprint-status.yaml:35`） | `cli_view_model.schema.json`（13 动作 `:182-196`、禁止字段 `:8-16,142-168`）、`cli_view_model_validate.py`、`success_full.json`/`success_fact_conflict_narrowed.json` 等 8 fixtures 齐备 | ✅ done + 产物齐备 |

接口匹配：parser 内联 `RawCommand`/`RawIntent` 与 `command.schema.json:36-64` 字段/枚举一致；fake_runtime 复用 0-8 fixtures 并经 `validate_cli_view_model` 校验。✅

### 回归风险核对

- 7-1 仅新增 `cli/` 4 文件 + 1 测试，未修改 `contracts/`/`runtime/`/`storage/`/`agents/`/`tools/`/`skills/`/`context/` 任何文件（`git status` 仅 `cli/` 与测试为未跟踪新增）。
- 全量回归 212/212 通过，未破坏任何上游已 done Story 契约。✅

---

## Ledger Issue Review

> 台账来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。筛选 `归属 Story = 7-1` 或 `PROCESS-GATE-ALL`。

### `PHASE-ISSUE-007`（归属 7-1，fact_conflict CLI 文案表达）

- 台账状态：`OPEN`（`phase-issue-ledger.md:32`）；阻断规则：「7-1 review 前未提供冲突态展示样张或产品接受记录，则不得 done」。
- Story 声称处理：Dev Agent Record `Preflight Closure Task Evidence` 提供冲突态一屏样张（`7-1-cli-shell-fake-runtime.md:195-203`）。
- 证据核验：
  - 样张文本与 `render_menu(sample_view_model("fact_conflict"))` 实际输出逐行一致（`renderer.py:45-47` + `success_fact_conflict_narrowed.json:7-23,43`）。
  - 测试 `test_menu_when_fact_conflict_forces_narrow_actions`（`tests/test_cli_shell_fake_runtime.py:131-145`）覆盖动作收窄（注入 `answer`/`generate_report` 仍被拒绝）。
- 判定：样张（「样张 OR 产品接受记录」的样张路径）已提供且经代码验证 → 证据充分。
- 是否允许进入 done：**允许**（样张路径满足阻断规则的 OR 门）。
- 台账建议：`OPEN -> RESOLVED_PENDING_REVIEW`（与 Dev Agent Record 建议 `7-1-cli-shell-fake-runtime.md:207` 一致）。
- 备注：无产品签字记录；闭环走「样张」路径而非「产品接受记录」路径，符合台账 OR 门。

### `PHASE-ISSUE-019`（归属 7-1，allowed_actions.reason / source_refs.summary / card_paths / message 可观察性与语气）

- 台账状态：`OPEN`（`phase-issue-ledger.md:44`）；阻断规则：「7-1 review 前无展示样张或产品接受记录，不得 done」。
- Story 声称处理：Dev Agent Record 提供 5 状态样张证据（`7-1-cli-shell-fake-runtime.md:189,205`）。
- 证据核验：
  - `sample_view_model("no_active"|"in_progress"|"fact_conflict"|"pending_report"|"completed")` 全部通过 `validate_cli_view_model`（`fake_runtime.py:52-65,164-168`；`tests/test_cli_shell_fake_runtime.py:191-195`）。
  - `render_menu` 5 状态渲染测试覆盖允许动作与禁止动作断言（`tests/test_cli_shell_fake_runtime.py:109-167`）。
  - `message` 渲染不二次加工（`tests/test_cli_shell_fake_runtime.py:169-178`）。
  - `allowed_actions[].reason` 经渲染输出可观察（`renderer.py:109-114`，`- {label}: {reason}`）。
- 证据不足项（P2-5）：Dev Agent Record 称 `source_refs.summary`、`card_paths` 为「可观察渲染路径」，但 `renderer.py` 实际不渲染二者（仅 schema 校验）。该表述与实现不符，但无 AC 要求渲染二者，不构成 AC 违例。
- 判定：5 状态样张 + 渲染测试证据充分（样张路径满足 OR 门）；`source_refs.summary`/`card_paths` 表述过宽记为 P2-5。
- 是否允许进入 done：**允许**（样张路径满足阻断规则的 OR 门）。
- 台账建议：`OPEN -> RESOLVED_PENDING_REVIEW`（与 Dev Agent Record 建议 `7-1-cli-shell-fake-runtime.md:208` 一致）。
- 备注：无产品签字；闭环走「样张」路径；`source_refs.summary`/`card_paths` 非渲染可观察，仅 schema 校验。

### `PHASE-ISSUE-001`（PROCESS-GATE-ALL，done-registration 证据标准门禁）

- 台账状态：`OPEN`（`phase-issue-ledger.md:26`，PROCESS-GATE-ALL 跨 Story 门禁，保持 OPEN）。
- 处理：本次审计报告本身即确立 7-1 done-registration 采用的证据标准——`Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done`，与本台账既有登记惯例一致。
- 是否允许进入 done：**允许**（证据标准已由本审计写明）。
- 台账建议：保持 `OPEN`（PROCESS-GATE-ALL 属性），done-registration 报告引用本审计作为证据标准。

### 台账建议更新汇总

| Issue ID | 当前状态 | 建议状态 | 证据 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-007` | `OPEN` | `RESOLVED_PENDING_REVIEW` | `7-1-cli-shell-fake-runtime.md:195-203` 样张 + `renderer.py:45-47` + `success_fact_conflict_narrowed.json:7-23,43` + `tests/test_cli_shell_fake_runtime.py:131-145` |
| `PHASE-ISSUE-019` | `OPEN` | `RESOLVED_PENDING_REVIEW` | `fake_runtime.py:52-65,164-168` + `tests/test_cli_shell_fake_runtime.py:109-195` + 本审计 P2-5 备注 |
| `PHASE-ISSUE-001` | `OPEN` | `OPEN`（保持） | 本审计 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 作为 7-1 证据标准 |

> Out of Scope：台账其余问题（`PHASE-ISSUE-002`~`006`、`008`~`018`、`020`~`028`）归属其他 Story 或已 RESOLVED，与 7-1 无归属关系，本 Story 不处理。

---

## Required Fixes

> 无阻塞 done 的修复。以下为最小修复清单，按 P2 Disposition 分类执行：

1. **（fix-during-status-registration，P2-1）** 状态登记阶段同步 `story-index.md`：将 `7-1-cli-shell-fake-runtime` 状态由 `ready-for-dev` 改为 `done`（登记后），并更新总览计数。
2. **（fix-during-status-registration，P2-2）** 状态登记阶段提交 `superinterviewer/cli/{parser,fake_runtime,renderer,session_loop}.py` 与 `tests/test_cli_shell_fake_runtime.py`，并在 done-registration 报告记录 commit SHA（对齐同类已 done Story 惯例）。
3. **（fix-before-integration，P2-3）** 7-2 集成前补 AC13 文本标记路径测试（构造 `CliViewModel` 含非「未返回」前缀的 `完整简历正文` 等禁止正文 → 断言 `RenderError`）；考虑收窄 `_forbidden_text_marker` 的 `startswith("未返回")` 豁免（`renderer.py:223`）为更精确的合法 `privacy_summary` 模式匹配。
4. **（fix-before-integration，P2-4）** 7-2 集成前在 `test_menu_when_in_progress` 补显式断言：`查看历史`/`继续进行中的历史模拟` 不在 `in_progress` 渲染输出中。
5. **（defer，P2-5）** 后续刷新 Dev Agent Record `PHASE-ISSUE-019` 证据表述：将 `source_refs.summary`/`card_paths` 从「可观察渲染路径」更正为「schema 校验存在、非渲染可观察」。
6. **（defer，P2-6）** 后续在 `parser.py`/`fake_runtime.py` 内联类型处补 `# TODO: 0-1/0-8 落地后核对一致性` 标注。
7. **（defer，P2-7）** 后续在 Dev Agent Record 或实现注释补引 FA-INV-09/10 可追溯声明。

---

## Status Registration Handoff

- **Story Key：** `7-1-cli-shell-fake-runtime`
- **Review Verdict：** `PASS`
- **Done Eligibility：** `YES`
- **P0 Count：** 0
- **P1 Count：** 0
- **P2 Count：** 7
- **P2 Disposition Summary：**
  - P2-1 `story-index.md` 滞后 → `fix-during-status-registration`
  - P2-2 代码未提交 → `fix-during-status-registration`
  - P2-3 AC13 文本标记路径未测 + 豁免过宽 → `fix-before-integration`
  - P2-4 AC12 缺席未显式断言 → `fix-before-integration`
  - P2-5 Dev Agent Record 019 证据表述过宽 → `defer`
  - P2-6 缺 `# TODO` 内联标注 → `defer`
  - P2-7 FA-INV-09/10 未显式补引 → `defer`
- **Blocking Codes：** 无
- **Allowed Status Transition：** `review -> done`

> 登记前置动作（status-registration 阶段执行，不改变本结论）：提交 `cli/` 与测试代码并记录 commit SHA（P2-2）；同步 `story-index.md`（P2-1）。台账 `PHASE-ISSUE-007`/`019` 建议 `OPEN -> RESOLVED_PENDING_REVIEW`，`PHASE-ISSUE-001` 保持 `OPEN`。
