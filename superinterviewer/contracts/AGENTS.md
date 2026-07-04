# Contracts Rules

## 范围

本目录保存 schema（数据结构规范）、validator（校验器）和 fixture（样例数据）。这里定义跨 runtime（运行时）、storage（存储）和 agent harness（代理假实现）的稳定数据合同。

## Where To Look

| 任务 | 位置 | 备注 |
| --- | --- | --- |
| 命令合同 | `command.schema.json` | `RawCommand -> command_role` 映射以此为准 |
| 事件合同 | `events.schema.json` | DomainEvent（领域事件）结构 |
| 会话状态 | `state.schema.json` | lifecycle/state 字段边界 |
| CLI 输出 | `cli_view_model.schema.json` | 用户可见 view model（视图模型） |
| 技能合同 | `skill_contract.schema.json` | skill content（技能内容）结构 |
| 契约校验入口 | `validate.py` 和专用 `*_validate.py` | 与 tests 同步 |
| 样例数据 | `fixtures/` | accepted/rejected 都要覆盖 |

## 约定

改 schema 时必须同步 validator、fixture 和对应 `tests/test_*contract*.py`。新增字段必须有 accepted fixture（接受样例）和 rejected fixture（拒绝样例），除非该字段只收紧已有非法路径。

不要在 runtime 或 storage 里复制 schema enum（枚举）或映射。已有 schema extension（扩展字段）能表达的规则，以 schema 为 source of truth（事实源）。

fixture 文件名要说明失败原因，例如 `invalid_missing_training_disclaimer.json`，不要只写 `bad.json`。

## 禁止

不要把某个 Story 的临时审计结论写进 schema。只有长期稳定的数据合同才能进入本目录。

不要为了通过测试放宽 validator。若 schema 与 validator 冲突，先查正式合同和对应 Story 证据，再做最小一致性修复。
