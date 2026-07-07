# Story 5-1 Re-Review — MemoryReadAdapter 只读事实、source_refs 与重放数据

- Re-Review Date：2026-07-04 16:33 (Asia/Shanghai)
- Story Key：`5-1-memory-read-adapter`
- Reviewer：bmad-code-review (adversarial, read-only re-review)
- Spec / Story File：`_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md`
- Original Audit：`_bmad-output/implementation-artifacts/audits/code-review/5-1-memory-read-adapter-review-20260704-1602.md`
- Fix Report：`_bmad-output/implementation-artifacts/audits/fixes/5-1-memory-read-adapter-fix-20260704-1615.md`
- Baseline Commit：`ff2c55043a22ccad9d5dafa7212243cb8c28e65c`（story frontmatter）
- Fix Diff Source：本次修复实际改动落在 `superinterviewer/context/memory_read_adapter.py` 与 `tests/test_memory_read_adapter.py`（均为未跟踪新文件，全文对照原审计基线）。
- 权威契约来源：`superinterviewer/contracts/common_types.schema.json`、`superinterviewer/contracts/events.schema.json`、`contraction.md` §2.5、`final-architecture-v1.md` FA-INV-01~10。

---

## Verdict：PASS

原唯一 P1（P1-A `BLOCKED_SOURCE_TYPE_ENUM_DIVERGES_FROM_CONTRACT`）已真实修复，新增测试在问题复现时会失败，未引入新的 P0/P1，Story File List / Dev Agent Record / 测试证据完整，`sprint-status.yaml` 当前仍为 `review`（未提前 `done`）。满足 `Verdict：PASS` 的硬性条件（无 P0/P1 且测试证据完整）。

## Done Eligibility：YES

无 P0/P1；P2 全部按原审计分类保留为非阻塞（`fix-before-integration` / `fix-during-status-registration` / `fix-before-next-story` / `defer`），不阻断状态登记。允许进入状态登记（`review -> done`），状态登记阶段仍需同步处理 P2-2（`story-index.md:54`）。

---

## Resolved Findings

### P1-A：`ALLOWED_SOURCE_TYPES` 与 0-1 契约 `SourceRef.source_type` 枚举发散 — 已修复 ✓

**修复核对（逐项）**

1. **枚举对齐 9 值契约**：`superinterviewer/context/memory_read_adapter.py:14-16` 现为
   ```python
   ALLOWED_SOURCE_TYPES: Final = frozenset(
       ("resume", "job", "session", "question", "answer", "feedback", "report", "story_card", "tool_result")
   )
   ```
   共 9 值，与 0-1 契约 `superinterviewer/contracts/common_types.schema.json:44-54` 的 `SourceRef.source_type` enum 9 值集合精确相等（程序化比对 `MATCH: True | count: 9`）。原审计指出的 6 值收窄（缺 `resume`/`job`/`tool_result`）已消除。

2. **合法输入不再崩溃**：`_source_ref_from_json`（`superinterviewer/context/memory_read_adapter.py:194-211`）对 `source_type in ALLOWED_SOURCE_TYPES` 的判断现已放行 `resume`/`job`/`tool_result`；`read_for_context` → `_fact_from_event`（171-181）→ `_source_refs_from_event`（184-191）→ `_source_ref_from_json` 路径不再对合法 `DomainEvent` 抛 `MemorySliceContractError("source_type", "is not allowed")`。

3. **契约红线不变**：`SourceRef` 仍为严格 5 字段集合（`memory_read_adapter.py:13,197-198`），与 0-1 契约 `additionalProperties: false` + 5 required 字段一致；`source_type` 枚举只是从收窄恢复为契约全集，未引入第二套不一致结构，符合 Story Dev Notes §“可修改/新增的文件位置”第 75 行“必须复用、不得自行定义第二套不一致的 SourceRef 结构”的硬性约束。

**新增测试核对（是否在问题复现时失败）**

- 新增覆盖位于 `tests/test_memory_read_adapter.py:133-143`：in-scope `question_created` 事件 `evt_005` 携带 `resume`/`job`/`tool_result` 三类合法 `SourceRef`（`source_ref("resume_001","resume")`、`source_ref("job_001","job")`、`source_ref("tool_result_001","tool_result")`）。
- 断言位于 `tests/test_memory_read_adapter.py:227`：`self.assertEqual({"resume","job","tool_result"}, {sr.source_type for sr in memory_slice.source_refs})`。
- **红灯复跑验证**：本次复审只读复跑，将 `ALLOWED_SOURCE_TYPES` 临时回退为原 6 值集合后重跑 `tests.test_memory_read_adapter`，`test_read_for_context_filters_scope_and_keeps_refs_privacy_and_replay` 失败于
  ```
  superinterviewer.context.memory_read_adapter.MemorySliceContractError: source_type: is not allowed
    File "memory_read_adapter.py:201", in _source_ref_from_json
  ```
  即合法 `resume`/`job`/`tool_result` 输入在旧实现上确实让 `read_for_context` 崩溃，测试真实捕捉到 P1-A 回归。绿灯（当前 9 值实现）下 `Ran 6 tests ... OK`。
- 测试以行为为主（断言返回的 `source_type` 集合），不依赖实现细节，符合 AC5 行为证据要求。

**结论**：P1-A 真实修复，修复方向采用原审计“修复方向 1（对齐 9 值枚举，推荐）”，并补齐 `resume`/`job`/`tool_result` 测试覆盖，符合 Required Fixes 第 1 条。

---

## New Findings

无新增 P0/P1。

**新引入代码影响面复核**

- 本次修复仅改 `memory_read_adapter.py:14-16`（枚举从 6 值扩为 9 值）与 `tests/test_memory_read_adapter.py:133-143,227`（fixture 与断言）。生产代码改动是“放宽校验”，未新增写路径、未新增异常分支、未触碰 `FORBIDDEN_FIELDS`（`memory_read_adapter.py:12`）与 `_ensure_no_forbidden_fields`（249-263）的禁字段扫描逻辑。
- 依赖方向未变：`memory_read_adapter.py:7-9` 仍仅 import `superinterviewer.storage.event_validation`/`session_store`/`state_rebuilder`，未越界引用 `agents/`/`tools/`/`runtime/`。
- `read_state`（122-125）/`read_events`（127-131）仍不解析 `source_refs`，P1-A 崩溃面仅原 `read_for_context`，修复后该面已闭合，无新的崩溃路径。
- FA-INV-06（Memory Layer 只 MEMORY 不 FLOW）、FA-INV-09（`events.jsonl` 事实源 / `state.json` 可重建快照）状态不变：`read_state` 仍委托 `rebuild_session_state(read_events_for_session(...))`，不写 `state.json`（AC1 测试 `tests/test_memory_read_adapter.py:186-187` 断言两文件不变，复跑通过）。

**残留 P2（沿用原审计分类，均非 P0/P1，不阻断 done）**

| P2 编号 | 摘要 | 原分类 | 本次处理 | 复核结论 |
| --- | --- | --- | --- | --- |
| P2-1 | `next_actions`（复数）流语义字段读输出，AC6“等价语义”待架构签字 | `fix-before-integration` | 不修，仅登记 | 沿用，未变 P1。`memory_read_adapter.py:12` `FORBIDDEN_FIELDS` 仍为单数 3 字段；`next_actions` 来源于 0-3/0-2（done），非 5-1 引入 |
| P2-2 | `story-index.md:54` 5-1 状态滞后为 `ready-for-dev` | `fix-during-status-registration` | 不修，交给状态登记阶段 | `story-index.md:54` 现仍为 `ready-for-dev`，`sprint-status.yaml:68` 与 Story 正文均为 `review`，仅索引滞后；状态登记阶段同步，不阻断 Done Eligibility |
| P2-3 | AC2 `after_sequence=None`、AC11 `source_ref_policy`/`task_type` 失败路径、AC9 不扩展 scope 缺测试 | `fix-before-next-story` | 不修，仅登记 | 沿用。本次只补 P1-A 的 `resume`/`job`/`tool_result` 覆盖，未扩到 P2-3 子项；不影响 5-1 done，影响 5-2 开工预检 |
| P2-4 | `SourceSpan.start/end` 未校验 `minimum: 0` | `defer` | 不修，仅登记 | 沿用。`_int`（`memory_read_adapter.py:300-304`）仍只校验整数非 bool |
| P2-5 | `_validate_plan` 对 `source_ref_policy` 收紧于 AC11 字面 | `fix-before-next-story` | 不修，仅登记 | 沿用。`memory_read_adapter.py:152-153` 仍要求 `source_ref_policy == "required"` |

无未分类 P2，无升级为 P1 的子项。

---

## Story File List / Dev Agent Record / 测试证据完整性核对

| 项 | 证据 | 结论 |
| --- | --- | --- |
| File List（Story 正文 `5-1-memory-read-adapter.md:214-221`） | 6 项：`context/__init__.py`、`context/memory_read_adapter.py`、`tests/test_memory_read_adapter.py`、Story 文件、`sprint-status.yaml`、修复报告 | 全部存在于工作区 ✓ |
| Fix Report Files Changed（`fix-20260704-1615.md:59-62`） | 4 项：`memory_read_adapter.py`、`tests/test_memory_read_adapter.py`、Story 文件、修复报告 | 与本次实际改动范围一致（`__init__.py`、`sprint-status.yaml` 未在本轮修改）✓ |
| Dev Agent Record | Agent Model=GPT-5 Codex；Preflight=`CONDITIONAL_GO`；Issue Handling Summary、Suggested Ledger Status Changes、Fix Session 2026-07-04 16:15、Debug Log（含 16:15 红灯/绿灯/回归/`py_compile`/no-excuse/LSP/行数条目）、Completion Notes List、Change Log（15:27 实现 + 16:15 修复）齐全 | 完整 ✓ |
| 测试证据（只读复跑） | `python -B -m unittest tests.test_memory_read_adapter -q` → `Ran 6 tests ... OK`；`python -B -m unittest discover -q` → `Ran 125 tests ... OK` | 与 Fix Report 声称一致 ✓ |
| 红灯证据（只读复跑） | 回退 6 值枚举 → `MemorySliceContractError: source_type: is not allowed` 于 `memory_read_adapter.py:201` | 与 Fix Report `Validation Evidence` 一致 ✓ |
| 行数证据 | `memory_read_adapter.py`=242、`tests/test_memory_read_adapter.py`=244（非空非注释行） | 与 Fix Report 声称一致，均 < 250 ✓ |
| 枚举对齐证据 | 程序化比对 `set(contract enum) == set(impl ALLOWED_SOURCE_TYPES)` → `MATCH: True | count: 9` | 契约发散已消除 ✓ |

---

## sprint-status 状态核对（不得提前 done）

- `sprint-status.yaml:68`：`5-1-memory-read-adapter: review` ✓
- Story 正文 `5-1-memory-read-adapter.md:7`：`Status: review` ✓
- `story-index.md:54`：`ready-for-dev`（索引滞后，P2-2，状态登记阶段同步）— 不视作提前 done
- Fix Report `fix-20260704-1615.md:98` 明确“未将 Story 或 `sprint-status.yaml` 推进为 `done`” ✓

本轮未发生提前 `done` 登记。状态登记仅在本 re-review `Verdict=PASS` 且 `Done Eligibility=YES` 成立后才允许进入。

---

## Ledger Issue 复核

| Issue ID | 原审计判定 | 修复后复核 | 建议台账状态 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-003`（5-1 `source_type` 枚举收窄子项） | 不得标 `RESOLVED`，保持 `OPEN`，绑定 P1-A 修复后再判 | P1-A 已对齐 9 值契约，枚举收窄子项已闭合 | `RESOLVED_PENDING_REVIEW`（本 re-review 确认）。长期 `timestamp`/`actor` 是否扩展仍 `OPEN/DEFERRED` |
| `PHASE-ISSUE-025` 子项 (b)（source_refs 非空策略） | `RESOLVED_PENDING_REVIEW` | `memory_read_adapter.py:171-174` 仍强制每 fact ≥1 `SourceRef`；`tests/test_memory_read_adapter.py:276-290` 覆盖 | `RESOLVED`（5-1 范围内） |
| `PHASE-ISSUE-025` 子项 (a)（顶层未知字段拒绝） | `DEFERRED` | 5-1 未改 `event_validation.py`；`SourceRef` 输出侧仍执行严格 5 字段集合（`memory_read_adapter.py:197-198`） | 维持 `DEFERRED`（目标后续集成/EPIC 3） |
| `PHASE-ISSUE-001`（done 登记证据门禁） | `OPEN` | 本轮为 re-review，非 done registration | 维持 `OPEN`，目标 5-1 后续 done registration |

---

## Status Registration Handoff

- Story Key：`5-1-memory-read-adapter`
- Re-Review Verdict：`PASS`
- Done Eligibility：`YES`
- Resolved P1：P1-A `BLOCKED_SOURCE_TYPE_ENUM_DIVERGES_FROM_CONTRACT`
- New P0/P1：0 / 0
- Remaining P2：5（均非阻塞，分类沿用原审计）
- Allowed Status Transition：`review -> done`（状态登记阶段需同步处理 P2-2：`story-index.md:54` → `done`）
- 台账建议：`PHASE-ISSUE-003` 5-1 枚举收窄子项 → `RESOLVED_PENDING_REVIEW`/`RESOLVED`；`PHASE-ISSUE-025` 子项 (b) → `RESOLVED`；其余维持。

（`Verdict = PASS` 且 `Done Eligibility = YES`，满足进入状态登记的硬性条件。）

---

## 审计声明

- 本次 re-review 只读，未修改任何文件（仅最终写出本报告）。
- 红灯复跑通过临时 monkeypatch `ALLOWED_SOURCE_TYPES` 模拟旧 6 值实现，未修改源文件；进程结束即失效。
- 所有证据均使用 `file_path:line_number`。
- 未因“看起来合理”放行：P1-A 的枚举对齐、红灯复跑、9 值契约精确匹配均经程序化/重跑验证；P2 全部沿用原分类，未降级或漏登。
