# Story 2-1 EventStore append-only 事件追加 done 状态登记

## Result

Result：DONE_REGISTERED

## Story Status Before/After

- Before：`review`
- After：`done`

## Sprint Status Before/After

- Before：`2-1-event-store-append: review`
- After：`2-1-event-store-append: done`
- `last_updated`：`2026-07-04 02:41`

## Story Index Status Before/After

- Before：`ready-for-dev`
- After：`done`

## Review Evidence：复审 PASS 与 Done Eligibility YES 证据路径

- 复审报告：`_bmad-output/implementation-artifacts/audits/code-review/2-1-event-store-append-re-review-20260704-0234.md`
- `Verdict`：`PASS`
- `Done Eligibility`：`YES`
- `Allowed Status Transition`：`review -> done`
- P0/P1：无新增 P0/P1；原 P1-1 已真实修复并通过复审。

## P2 Reviewed：列出全部 P2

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

未分类 P2：无。

## P2 Fixed During Registration：列出本次已修复 P2

- P2-9：已将 `story-index.md` 中 `2-1-event-store-append` 状态从 `ready-for-dev` 同步为 `done`，并同步总览计数。
- P2-10：已将 `phase-issue-ledger.md` 中 `PHASE-ISSUE-004` 从 `OPEN` 更新为 `CLOSED`，完成证据指向本复审报告、实现/测试证据和本状态登记报告。

## Remaining P2：列出 defer / fix-before-wave-closeout / fix-before-integration

- P2-1：`fix-before-integration`，integration 前补顶层额外字段拒绝。
- P2-2：`fix-before-integration`，5-1 MemoryReadAdapter 落地前补 `source_refs` 非空策略校验。
- P2-3：`fix-before-integration`，EPIC 3 / integration 前把领域字段富化逻辑上移。
- P2-4：`defer`，后续可补 AC7 其余缺字段样例。
- P2-5：`defer`，后续新增规则时拆分校验文件。
- P2-6：`defer`，MVP 接受每次 append 全量读。
- P2-7：`defer`，后续可扩大 payload 类型检查覆盖面。
- P2-8：`defer`，MVP 接受非事务写入。

## Ledger Before/After

- `PHASE-ISSUE-004`：Before `OPEN`；After `CLOSED`。依据：复审已验证空 `event_id` 与重复 `event_id` 拒绝证据充分。
- `PHASE-ISSUE-001`：Before `OPEN`；After `OPEN`。这是 `PROCESS-GATE-ALL` 门禁，本次已在报告中明确采用复审报告 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为完成证据标准，不触发阻断；后续 Story 仍需逐次检查。

## Issue Final Status

- `PHASE-ISSUE-004`：`CLOSED`
- `PHASE-ISSUE-001`：`OPEN`（PROCESS-GATE-ALL，当前 Story 证据标准已登记，非阻断）

## Files Modified：只列允许范围内实际修改的文件

- `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/audits/status/2-1-event-store-append-done-registration-20260704-0241.md`

## Verification：回读 Story、sprint-status.yaml、story-index.md 的状态一致性

- 已回读 `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`：`Status: done`。
- 已回读 `_bmad-output/implementation-artifacts/sprint-status.yaml`：`2-1-event-store-append: done`，`last_updated: "2026-07-04 02:41"`。
- 已回读 `_bmad-output/implementation-artifacts/stories/story-index.md`：`2-1-event-store-append` 状态为 `done`。
- 已回读 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`：`PHASE-ISSUE-004` 为 `CLOSED`，`PHASE-ISSUE-001` 仍为 `OPEN` 且本 Story 证据标准已登记。
- 本次未修改产品代码。
- 本次未修改测试。
- 本次未启动、预检或推进下一个 Story。
