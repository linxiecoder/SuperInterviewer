# Story 2-1 EventStore append-only 审计修复报告

## Result

`READY_FOR_RE_REVIEW`

## Story Key

`2-1-event-store-append`

## Audit Report Used

`_bmad-output/implementation-artifacts/audits/code-review/2-1-event-store-append-review-20260704-0220.md`

## Fixed P0/P1 List

- P0：无。
- P1-1：已修复 `storage/` 运行期依赖 `runtime.commit` 并传递加载 `runtime.state_guard` 的层间依赖问题。
  - 修复方式：删除 `superinterviewer/storage/workspace_store.py` 对 `superinterviewer.runtime.commit.DomainEvent` / `SessionState` 的顶层导入，改为 storage 本地 `DomainEventInput` / `SessionStateSnapshot` `Protocol` 描述结构契约。
  - 测试方式：新增 `tests/test_event_store_append.py::EventStoreAppendTests.test_importing_workspace_store_does_not_load_runtime_modules`，用独立 Python 进程确认导入 `superinterviewer.storage.workspace_store` 后 `sys.modules` 中没有 `superinterviewer.runtime.commit` 和 `superinterviewer.runtime.state_guard`。

## Ledger Issues Handled

- `PHASE-ISSUE-004`：当前 Story 命中；本次复核为已由既有实现/测试实质处理，建议等待复审确认后在状态登记阶段写回台账。
- `PHASE-ISSUE-001`：`PROCESS-GATE-ALL`；本阶段不执行 done registration，保持 `OPEN`，等待修复后复审通过再由 status-registration-only 写明采用的复审证据标准。

## Ledger Status Change Suggestions

- `PHASE-ISSUE-004`：建议状态 `RESOLVED_PENDING_REVIEW`；证据为 `tests/test_event_store_append.py` 的空 `event_id` / 重复 `event_id` 拒绝测试、`superinterviewer/storage/event_validation.py` 的字段完整性与重复 ID 校验、以及本次修复后的复审报告。
- `PHASE-ISSUE-001`：建议保持 `OPEN`；它是跨 Story done-registration 门禁，不在本次修复阶段关闭。

## P2 Reviewed

- P2-1：`fix-before-integration`，`additionalProperties: false` 未执行。
- P2-2：`fix-before-integration`，`x-source-refs-policy` 非空策略未执行。
- P2-3：`fix-before-integration`，`_runtime_event_record` 富化 occurred_at/actor 等领域字段应上移。
- P2-4：`defer`，AC7 必需字段缺失测试非穷尽。
- P2-5：`defer`，`event_validation.py` 处 245 纯代码行警戒区。
- P2-6：`defer`，每次 append 全量读取事件流。
- P2-7：`defer`，payload 类型检查只覆盖 4 种事件类型。
- P2-8：`defer`，写入非事务。
- P2-9：`fix-during-status-registration`，`story-index.md` 状态快照滞后。
- P2-10：`fix-during-status-registration`，`PHASE-ISSUE-004` 台账回写未完成。

## P2 Fixed With Reason

- 无。本次只修 P1-1；所有 P2 均不阻塞 P1 修复、不阻塞当前 Story 复审入口，且分别归属 integration、status-registration 或后续清洁度范围。

## Remaining P2

- P2-1：保留到 integration 前。
- P2-2：保留到 integration 前。
- P2-3：保留到 integration 前。
- P2-4：继续 defer。
- P2-5：继续 defer。
- P2-6：继续 defer。
- P2-7：继续 defer。
- P2-8：继续 defer。
- P2-9：交给 status-registration-only。
- P2-10：交给 status-registration-only。

## Files Changed

- `superinterviewer/storage/workspace_store.py`
- `tests/test_event_store_append.py`
- `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
- `_bmad-output/implementation-artifacts/audits/fixes/2-1-event-store-append-fix-20260704-0230.md`

## Tests Run

- Red：`python -B -m unittest tests.test_event_store_append.EventStoreAppendTests.test_importing_workspace_store_does_not_load_runtime_modules -q`
  - 结果：失败，`runtime modules loaded: superinterviewer.runtime.commit,superinterviewer.runtime.state_guard`。
- Focused：`python -B -m unittest tests.test_event_store_append -q`
  - 结果：`Ran 11 tests ... OK`。
- Regression：`python -B -m unittest discover -q`
  - 结果：`Ran 111 tests ... OK`。
- Import boundary：`python -B -c "import sys; import superinterviewer.storage.workspace_store; print('runtime.commit' not in sys.modules); print('runtime.state_guard' not in sys.modules)"`
  - 结果：两行均为 `True`。
- Compile：`python -B -m py_compile superinterviewer\storage\workspace_store.py tests\test_event_store_append.py`
  - 结果：通过，无输出。
- OMO Python rules：`python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\storage\workspace_store.py tests\test_event_store_append.py`
  - 结果：`no violations in 2 file(s)`。
- LSP diagnostics：
  - `superinterviewer/storage/workspace_store.py`：No diagnostics found。
  - `tests/test_event_store_append.py`：No diagnostics found。
- Pure LOC：
  - `superinterviewer/storage/workspace_store.py=60`
  - `tests/test_event_store_append.py=233`

## Validation Evidence

- P1-1 红灯已复现，失败内容与审计指出的 runtime 模块加载链一致。
- 修复后独立 import 断言证明 storage 导入不再加载 Runtime 层模块。
- 原 Story append-only 行为测试全部保持通过，测试数从 10 增至 11。
- 全量回归 111 tests 通过。
- LSP、py_compile、OMO Python no-excuse 规则均通过。

## Scope Boundaries Checked

- 当前修复项属于审计报告 P1-1，且落在当前 Story 允许修改文件 `superinterviewer/storage/workspace_store.py` 与 `tests/test_event_store_append.py` 内。
- 未修改其他 Story 文件。
- 未修改审计报告原文。
- 未修改 `phase-issue-ledger.md`。
- 未修改 `story-index.md`。
- 未将 Story 或 `sprint-status.yaml` 登记为 `done`。
- 未新增依赖。
- 不需要产品决策。
- 不需要架构决策；本次按审计报告给出的本地 Protocol 方案执行。
- 不需要跨 Story 修改；Runtime 侧 `commit_domain_event` 接口未改。

## Remaining Risks

- P2-1、P2-2、P2-3 仍需在 integration 前关闭或重新审定。
- P2-9、P2-10 仍需在 status-registration-only 阶段处理。
- `event_validation.py` 仍处 245 纯代码行警戒区；本次未改该文件。

## Next Step

`run bmad-code-review re-review`
