# Story 0-2 DomainEvent 审计修复报告

生成时间：2026-07-02 18:08（Asia/Shanghai）

## Result

READY_FOR_RE_REVIEW

## Scope Check（范围核对）

- P0：审计报告声明无 P0。
- P1：`runtime_error_recorded` 的 `source_refs` 策略偏严，属于 Story 0-2 的 DomainEvent schema（领域事件结构）与契约测试范围。
- 未修改非本 Story 拥有的 `common_types.schema.json`、`state.schema.json`、`agent_draft.schema.json`。
- P2 仅记录，未主动修复。

## Fixed P0/P1 List

- P1-1：`runtime_error_recorded` 不再位于 `x-source-refs-policy.required_non_empty_for`。
- P1-1：新增 `x-source-refs-policy.recommended_for = ["runtime_error_recorded"]`，保留“尽量包含命令或任务来源”的语义。
- P1-1：`tests/test_domain_event_contract.py` 不再用“除 resume/job 外全部强制”的反向推导，改为显式维护 required（必需）、optional（可选）和 recommended（推荐）列表。
- P1-1：`domain_event_valid.json` 增加 `runtime_error_recorded` 且 `source_refs: []` 的成功样例，同时 payload（载荷）包含 `error_code`、`summary`、`retryable`、`correlation_id` 四个必需字段。

## Red / Green Evidence（红绿证据）

- Red：先更新测试期望后运行 `python -B -m unittest tests.test_domain_event_contract`，结果失败 1 项，失败点为 `x-source-refs-policy` 仍把 `runtime_error_recorded` 放在强制非空列表。
- Green：修复 schema policy 并补充 valid fixture 后，`python -B -m unittest tests.test_domain_event_contract` 通过，4 个测试 OK。

## Tests Run

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_domain_event_contract` | PASS：Ran 4 tests，OK |
| `python -B -m unittest discover` | PASS：Ran 14 tests，OK |
| `python -m json.tool superinterviewer/contracts/events.schema.json` | PASS：exit 0 |
| `python -m json.tool superinterviewer/contracts/fixtures/domain_event_valid.json` | PASS：exit 0 |
| `python -m json.tool superinterviewer/contracts/fixtures/domain_event_invalid.json` | PASS：exit 0 |
| `python -m py_compile tests/test_domain_event_contract.py` | PASS：exit 0 |
| LSP diagnostics on `tests/test_domain_event_contract.py` | PASS：No diagnostics found |
| 禁用模式检查 `Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(` | PASS：大小写敏感检查无命中 |
| 边界检查 `append_event|events\.jsonl|state\.json|commit_domain_event|AgentHarness|ToolRouter|MemoryReadAdapter|open\(|write_text|Path\(` | PASS：仅命中测试读取 fixture 的 `Path` / `open` |

## Files Changed

- `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md`
- `_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md`
- `superinterviewer/contracts/events.schema.json`
- `superinterviewer/contracts/fixtures/domain_event_valid.json`
- `tests/test_domain_event_contract.py`

## Remaining P2

- P2-1：`story-index.md` 状态索引漂移，仍未修复。
- P2-2：`event_id` 空字符串或非字符串负向 fixture 不足，仍未修复。

## Notes（说明）

- 本次未修改审计报告原文。
- 本工作区当前 Git 状态显示项目文件整体为 untracked（未跟踪），因此完成性依据使用直接文件回读、测试、JSON 解析与 LSP 诊断，不使用 git diff 作为主要证据。
