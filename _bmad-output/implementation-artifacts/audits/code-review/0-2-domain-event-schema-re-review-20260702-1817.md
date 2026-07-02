# Story 0-2 DomainEvent 复审报告

生成时间：2026-07-02 18:17（Asia/Shanghai）

复审对象：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md`

原审计报告：`_bmad-output/implementation-artifacts/audits/code-review/0-2-domain-event-schema-review-20260702-1752.md`

修复报告：`_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md`

## Verdict：PASS

原审计的 P0/P1 已逐项复核。原审计无 P0；唯一 P1 `runtime_error_recorded` 被错误纳入强制非空 `source_refs` 策略的问题已修复。未发现新增 P0/P1。

## Resolved Findings

1. P0：原审计无 P0，本次无需修复项。
   - Evidence：`_bmad-output/implementation-artifacts/audits/code-review/0-2-domain-event-schema-review-20260702-1752.md:13`
   - Evidence：`_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md:11`

2. P1-1：`runtime_error_recorded` 不再被强制要求非空 `source_refs`。
   - 原问题：`runtime_error_recorded` 被错误放入 `required_non_empty_for`。
   - Evidence：`_bmad-output/implementation-artifacts/audits/code-review/0-2-domain-event-schema-review-20260702-1752.md:19`
   - Evidence：`_bmad-output/implementation-artifacts/audits/code-review/0-2-domain-event-schema-review-20260702-1752.md:25`
   - 修复声明：已从强制非空列表移除，并加入 `recommended_for`。
   - Evidence：`_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md:18`
   - Evidence：`_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md:19`
   - 当前 schema：`required_non_empty_for` 覆盖必需非空事件，`runtime_error_recorded` 位于 `recommended_for`。
   - Evidence：`superinterviewer/contracts/events.schema.json:20`
   - Evidence：`superinterviewer/contracts/events.schema.json:33`
   - Evidence：`superinterviewer/contracts/events.schema.json:35`
   - Evidence：`superinterviewer/contracts/events.schema.json:36`

3. 新增测试会在原问题复现时失败。
   - 测试显式断言 `optional_for`、`required_non_empty_for`、`recommended_for` 三分组；如果 `runtime_error_recorded` 再次进入强制非空列表，该等值断言会失败。
   - Evidence：`tests/test_domain_event_contract.py:230`
   - Evidence：`tests/test_domain_event_contract.py:233`
   - Evidence：`tests/test_domain_event_contract.py:234`
   - Evidence：`tests/test_domain_event_contract.py:236`
   - valid fixture（有效样例）包含 `runtime_error_recorded` 且 `source_refs: []`；如果校验逻辑再次强制非空，该 fixture 验证会失败。
   - Evidence：`superinterviewer/contracts/fixtures/domain_event_valid.json:68`
   - Evidence：`superinterviewer/contracts/fixtures/domain_event_valid.json:81`
   - Evidence：`superinterviewer/contracts/fixtures/domain_event_valid.json:86`
   - Evidence：`tests/test_domain_event_contract.py:247`
   - Evidence：`tests/test_domain_event_contract.py:252`

## New Findings

无新增 P0。

无新增 P1。

原审计后保留的 P2 仍为 P2，不阻塞 `done` 状态登记：`story-index.md` 状态索引漂移仍未修复，`event_id` 空字符串或非字符串负向 fixture（失败样例）不足仍未修复。

- Evidence：`_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md:50`
- Evidence：`_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md:52`
- Evidence：`_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md:53`

## Done Eligibility：YES

允许进入状态登记。前提是仅在登记步骤中把 Story 和 sprint-status 从 `review` 推进到 `done`。本次复审只产出本报告，未修改 Story 文件或 sprint-status。

- Story 当前仍为 `review`。
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:7`
- sprint-status 当前仍为 `review`，未提前 `done`。
  - Evidence：`_bmad-output/implementation-artifacts/sprint-status.yaml:29`

## Evidence

### Story File List（文件清单）与 Dev Agent Record（开发代理记录）

- Story File List 覆盖 Story、sprint-status、schema、valid fixture（有效样例）、invalid fixture（无效样例）、测试文件和修复报告。
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:183`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:186`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:187`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:188`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:189`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:190`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:191`
- Dev Agent Record 记录模型、红绿阶段、回归、JSON 检查、Python 编译检查、LSP diagnostics（语言服务器诊断）和禁用模式检查。
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:149`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:151`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:153`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:165`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:166`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:167`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:168`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:169`
  - Evidence：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:170`

### Schema（结构定义）与边界

- `runtime_error_recorded` 的 payload（载荷）必需字段仍完整。
  - Evidence：`superinterviewer/contracts/events.schema.json:131`
- SourceRef 与 PrivacyClass 仍通过 `$ref` 引用 Story 0-1 的 common types（通用类型），没有在本 schema 内重新定义。
  - Evidence：`superinterviewer/contracts/events.schema.json:243`
  - Evidence：`superinterviewer/contracts/events.schema.json:247`
- scope boundary（范围边界）仍停留在 contract validation（契约校验），未引入 EventStore append（事件追加）、Runtime flow decision（运行时流程决策）、Agent output（智能体输出）、Tool execution（工具执行）或 Memory read action（记忆读取动作）。
  - Evidence：`superinterviewer/contracts/events.schema.json:10`

### 本次复审命令

- `python -B -m unittest tests.test_domain_event_contract`：PASS，Ran 4 tests，OK。
- `python -B -m unittest discover`：PASS，Ran 14 tests，OK。
- `python -m json.tool superinterviewer\contracts\events.schema.json`：PASS。
- `python -m json.tool superinterviewer\contracts\fixtures\domain_event_valid.json`：PASS。
- `python -m json.tool superinterviewer\contracts\fixtures\domain_event_invalid.json`：PASS。
- `python -B -c "import ast, pathlib; ast.parse(pathlib.Path('tests/test_domain_event_contract.py').read_text(encoding='utf-8'))"`：PASS。
- `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" tests\test_domain_event_contract.py`：PASS，无命中。
- `rg -n "append_event|events\.jsonl|state\.json|commit_domain_event|AgentHarness|ToolRouter|MemoryReadAdapter|open\(|write_text|Path\(" tests\test_domain_event_contract.py superinterviewer\contracts\events.schema.json`：PASS，仅命中测试读取 fixture 的 `Path` / `open`。

## Status Registration

本报告结论满足状态登记前置条件：`Verdict：PASS` 且 `Done Eligibility：YES`。

本次没有执行状态登记，没有修改 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md` 或 `_bmad-output/implementation-artifacts/sprint-status.yaml`。
