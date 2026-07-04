# Storage Rules

## 范围

本目录负责 storage（存储）：JSONL event store（事件存储）、append-only（只追加）写入、replay/rebuild（重放/重建）和派生 `state.json`。

## Where To Look

| 任务 | 位置 | 备注 |
| --- | --- | --- |
| 工作区存储入口 | `workspace_store.py` | runtime 调用的外层接口 |
| session 文件布局 | `session_store.py` | `events.jsonl` 和 `state.json` 路径 |
| 事件校验 | `event_validation.py` | 存储入口的事件格式盾 |
| 状态重建 | `state_rebuilder.py` | 从事件纯 fold（折叠计算）出状态 |

## 约定

`events.jsonl` 是 append-only（只追加）事实记录；`state.json` 是派生快照，可由 replay/rebuild 重建。

坏事件错误必须带可定位证据，例如 `events.jsonl:<line>`。不要吞掉行号或只返回泛化错误。

重建状态时以事件序列和事件时间为准；不要用当前系统时间伪造历史状态。

## 依赖边界

storage 不应 import runtime 模块。需要 runtime 传入的对象时，用 Protocol（结构化接口约束）或本地结构类型表达最小字段。

新增存储行为时补最小端到端测试，并覆盖坏 JSON、坏 schema、缺 session 或 sequence（序号）异常路径。
