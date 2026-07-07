# Story 5-1 修复报告：MemoryReadAdapter 只读事实、source_refs 与重放数据

## Result

Result：READY_FOR_RE_REVIEW

## Story Key

`5-1-memory-read-adapter`

## Audit Report Used

`_bmad-output/implementation-artifacts/audits/code-review/5-1-memory-read-adapter-review-20260704-1602.md`

## Fixed P0/P1 List

- P0：无。
- P1-A：`BLOCKED_SOURCE_TYPE_ENUM_DIVERGES_FROM_CONTRACT`
  - 修复：`superinterviewer/context/memory_read_adapter.py` 的 `ALLOWED_SOURCE_TYPES` 已从 6 值对齐为 0-1 `common_types.schema.json` 的 9 值 `SourceRef.source_type` 契约。
  - 覆盖：`tests/test_memory_read_adapter.py` 的 in-scope `question_created` fixture 现在携带 `resume`、`job`、`tool_result` 三类合法 `SourceRef`，并断言 `read_for_context` 成功返回这些来源类型。

## Ledger Issues Handled

- `PHASE-ISSUE-003`：当前 Story 归属 Issue。审计指出 5-1 存在 `source_type` 枚举收窄缺口；本次已对齐 0-1 9 值契约，等待 re-review 确认。
- `PHASE-ISSUE-025`：当前 Story 相关 Issue。5-1 范围内 `source_refs` 非空策略此前已实现；本次 P1-A 修复未修改 `event_validation.py` 顶层未知字段拒绝，也未处理 runtime 富化上移子项。
- `PHASE-ISSUE-001`：`PROCESS-GATE-ALL`。本次不是 done registration，仅记录后续完成登记仍需采用 review/re-review 证据标准。

## Ledger Status Change Suggestions

- `PHASE-ISSUE-003`：建议在 re-review 确认 P1-A 修复后，将 5-1 `source_type` 枚举收窄子项标记为 `RESOLVED_PENDING_REVIEW`；长期 `timestamp` / `actor` 是否扩展仍保持 `OPEN` 或 `DEFERRED`，除非产品/架构另行签字。
- `PHASE-ISSUE-025` 子项 (b)：建议保持 `RESOLVED_PENDING_REVIEW`，等待 5-1 re-review 确认。
- `PHASE-ISSUE-025` 子项 (a) 与 (c)：建议保持 `DEFERRED`，目标后续集成 / EPIC 3。
- `PHASE-ISSUE-001`：建议保持 `OPEN`，目标阶段为 5-1 done registration。

## P2 Reviewed

| P2 编号 | 摘要 | 分类 | 本次处理 |
| --- | --- | --- | --- |
| P2-1 | `next_actions`（复数）流语义字段读输出未闭环 | `fix-before-integration` | 不修，仅登记 |
| P2-2 | `story-index.md:54` 5-1 状态滞后 | `fix-during-status-registration` | 不修，交给 status-registration-only |
| P2-3 | AC2 / AC9 / AC11 失败与边界路径测试缺失 | `fix-before-next-story` | 不修，仅登记 |
| P2-4 | `SourceSpan.start/end` 未校验 `minimum: 0` | `defer` | 不修，仅登记 |
| P2-5 | `_validate_plan` 对 `source_ref_policy` 收紧于 AC11 | `fix-before-next-story` | 不修，仅登记 |

## P2 Fixed With Reason

无。本次修复阶段只处理 P1-A；没有 P2 阻塞 P1-A 修复、当前 Story re-review 或本轮修复报告生成。

## Remaining P2

- P2-1：`fix-before-integration`，需架构签字判定 `next_actions` 是否属于 AC6 “等价语义字段”。
- P2-2：`fix-during-status-registration`，status-registration-only 阶段同步 `story-index.md:54`。
- P2-3：`fix-before-next-story`，后续进入 `5-2-context-pack-builder` 前补 AC2 `after_sequence=None`、AC11 `source_ref_policy` / `task_type` 失败路径、AC9 不扩展 scope 测试。
- P2-4：`defer`，后续在 `SourceSpan` 契约清洁度修复时补非负校验。
- P2-5：`fix-before-next-story`，后续进入 `5-2-context-pack-builder` 前确认或调整 `source_ref_policy` 收紧策略。

## Files Changed

- `superinterviewer/context/memory_read_adapter.py`
- `tests/test_memory_read_adapter.py`
- `_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md`
- `_bmad-output/implementation-artifacts/audits/fixes/5-1-memory-read-adapter-fix-20260704-1615.md`

## Tests Run

- `python -B -m unittest tests.test_memory_read_adapter -q`
  - 修复前：失败于 `MemorySliceContractError: source_type is not allowed`。
  - 修复后：`Ran 6 tests ... OK`。
- `python -B -m unittest tests.test_memory_read_adapter tests.test_event_store_append tests.test_event_store_replay_rebuild -q`
  - `Ran 25 tests ... OK`。
- `python -B -m unittest discover -q`
  - `Ran 125 tests ... OK`。
- `python -B -m compileall -q superinterviewer\context tests\test_memory_read_adapter.py`
  - 通过。
- `python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\context\memory_read_adapter.py tests\test_memory_read_adapter.py`
  - `no violations in 2 file(s)`。
- LSP diagnostics
  - `superinterviewer/context/memory_read_adapter.py`：No diagnostics found。
  - `tests/test_memory_read_adapter.py`：No diagnostics found。
- `git diff --check`
  - 退出码 0；仅既有工作区 LF/CRLF warning，无 whitespace error。

## Validation Evidence

- P1-A 红灯证据：新增合法 `resume` / `job` / `tool_result` SourceRef 后，旧实现的 `read_for_context` 在 `_source_ref_from_json` 抛出 `MemorySliceContractError("source_type", "is not allowed")`。
- P1-A 绿灯证据：`ALLOWED_SOURCE_TYPES` 对齐 9 值后，`read_for_context` 成功返回同一 in-scope fact 的三类合法 `SourceRef`。
- 行数证据：`superinterviewer/context/memory_read_adapter.py` 纯代码行数 242；`tests/test_memory_read_adapter.py` 纯代码行数 244，均低于 250 上限。
- 缓存清理：本次 `compileall` 生成的 `superinterviewer/context/__pycache__` 与 `tests/__pycache__` 已在确认路径位于当前工作区后删除。

## Scope Boundaries Checked

- 当前审计报告 Story Key 为 `5-1-memory-read-adapter`，适用于当前 Story。
- P1-A 修改落在当前 Story 允许路径：`superinterviewer/context/memory_read_adapter.py` 与 `tests/test_memory_read_adapter.py`。
- 未修改其他 Story 文件。
- 未修改台账文件；仅给出建议台账状态变更。
- 未修改审计报告原文。
- 未修改 `story-index.md`。
- 未将 Story 或 `sprint-status.yaml` 推进为 `done`。
- 未新增依赖。
- 不需要产品决策、架构决策或跨 Story 修改。

## Remaining Risks

- P2-1 的 `next_actions` 等价语义仍待集成前架构签字。
- P2-3 / P2-5 仍可能影响 `5-2-context-pack-builder` 开工预检，需要在下一 Story 前处理或明确接受。
- `PHASE-ISSUE-001` 仍是每个 Story done registration 的跨 Story 门禁。

## Next Step

Next Step：run bmad-code-review re-review
