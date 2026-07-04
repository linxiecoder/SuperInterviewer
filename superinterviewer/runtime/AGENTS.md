# Runtime Rules

## 范围

本目录负责 runtime（运行时）编排：command routing（命令路由）、state guard（状态守卫）、validation gate（校验门）、commit boundary（提交边界）和 closed loop（闭环流程）。

## Where To Look

| 任务 | 位置 | 备注 |
| --- | --- | --- |
| 命令转换 | `command_router.py` | 复用 `contracts/command.schema.json` 映射 |
| 状态决策 | `state_guard.py` | 只判断 allowed/blocked/read-only |
| 输出校验 | `validation_gate.py` | agent/tool/review 运行时校验 |
| 提交边界 | `commit.py` | 唯一允许提交 DomainEvent 的运行时边界 |
| 闭环编排 | `runtime.py` | 编排已有组件，不重写组件职责 |

## 约定

runtime Story 只实现当前合同要求。不要顺手扩展未来 agent、memory、tool 或 flow 能力。

`CommandRouter` 必须从 `command.schema.json` 的 `x-raw-intent-to-command-role` 读取映射，不要在本目录另造一份。

`RuntimeValidationGate` 只做运行时 gate（校验门），不替代 contracts validator（契约校验器）的完整职责。

`commit_domain_event` 是 `append_event -> rebuild_state` 的提交边界。其他 runtime 流程不能绕过它直接写状态。

## 禁止

不要在 runtime 中写临时 Story 状态逻辑。Story 状态属于 `_bmad-output/implementation-artifacts/` 的执行证据面。

不要把 storage 的持久化细节扩散到 runtime 编排之外；runtime 通过明确接口调用存储能力。
