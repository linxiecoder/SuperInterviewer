# Repository Guidelines

## 项目结构与模块组织

`superinterviewer/` 是主源码包。`contracts/` 保存 JSON Schema（数据结构规范）、校验器和 `fixtures/`；`runtime/` 处理命令路由、状态守卫、校验门与闭环运行；`storage/` 负责 JSONL 事件追加和状态重建；`context/` 与 `agents/` 放上下文读取和 fake harness（本地假实现）。`tests/` 放 `unittest` 测试，命名为 `test_*.py`。`_bmad-output/` 是规划、Story、审计和状态登记产物；修改前必须确认当前任务是否允许触碰这些文件。

## 构建、测试与本地开发命令

- `python -m pip install -r requirements.txt`：安装运行依赖。
- `python -m unittest discover -s tests -p "test_*.py"`：运行完整测试套件。
- `python -m unittest tests.test_runtime_full_closed_loop`：运行单个测试模块，适合聚焦 runtime 改动。
- `python -m superinterviewer.contracts.validate`：执行契约 fixture 校验并输出 JSON 报告。

本仓库当前没有独立构建脚本或前端 dev server；不要新增包装命令，除非现有命令无法覆盖重复工作。

## 编码风格与命名约定

使用现代 Python 写法：`from __future__ import annotations`、显式类型别名、`dataclass(frozen=True, slots=True)`、结构化 `match`。缩进 4 个空格。模块、函数和变量使用 `snake_case`；类使用 `PascalCase`；常量使用 `UPPER_SNAKE_CASE`。JSON Schema 文件使用稳定的 `*.schema.json` 命名，fixture 用 `valid.json`、`invalid_*.json` 或能说明失败原因的文件名。

## 测试指南

测试基于标准库 `unittest`。新增契约时同时添加 accepted/rejected fixture，并覆盖校验器。新增 runtime 或 storage 行为时，优先写最小端到端测试；涉及文件系统时使用临时目录，避免依赖本机路径。测试名保持行为句式，例如 `test_blocked_commands_short_circuit_when_state_blocks`。

## 项目治理与事实源

`_bmad-output/` 下的 Story、audit（审计）、status report（状态报告）是执行证据和阶段状态记录，不是长期项目文档。临时执行产物形成长期约束后，必须沉淀到正式项目文档、架构文档或代码契约，再由 `AGENTS.md` 指向稳定位置；不要把具体 Story 编号、临时 P2 或单次审计结论写成根规则。

判断当前状态时，优先交叉核对 Story 正文、`sprint-status.yaml`、最新 preflight/re-review/status report、`phase-issue-ledger.md` 和真实代码产物。`story-index.md` 是投影索引，不能单独作为 source of truth（事实源）。

## 授权边界

用户明确限定 `docs-only`、`planning-only`、`evidence-only`、`read-only audit`、`closeout-only` 或 `status-registration-only` 时，必须停在对应授权面；不要顺手修改产品代码、测试或未被允许的 `_bmad-output/` 文件。

`status-registration-only` 只允许做状态登记和允许范围内的同步。登记前必须读取 ledger（问题台账）和最新 review/re-review，列清 P2 disposition（P2 处置结论），并写明 before/after（变更前后）状态。

## Commit 与 Pull Request 指南

现有提交使用简短前缀，例如 `story(5-1-memory-read-adapter): implement reviewed changes`、`phase(2): commit reviewed story changes`。提交应聚焦单个 Story、阶段或修复点。PR 描述需列出影响范围、关键测试命令、相关 Story 或 audit 文件；若触碰 `_bmad-output/`，说明状态字段和登记依据。

## Agent 专用注意事项

仓库根目录存在 `.codegraph/` 时，理解或定位代码先用 CodeGraph，再读文件或搜索。不要只依赖 `story-index.md` 判断状态；交叉核对 Story 正文、`sprint-status.yaml`、最新 audit/status report 和真实产物。

读取中文 Story、audit、ledger 或项目文档时，PowerShell 必须显式使用 UTF-8，避免默认编码导致误判。
