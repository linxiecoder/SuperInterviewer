# Story 3-9: 生产 LLM provider 配置与 fake 边界迁移

Status: done

> Supersedes（取代）：`3-8-real-model-harness-integration` 中“无模型密钥自动降级 fake harness”“显式 fake provider”“fake harness 保留在生产包内”的生产目标。旧 Story 保留为历史实现证据，不再作为当前生产边界。

## Story

作为 SuperInterviewer v1 Agent Execution Layer（智能体执行层）的开发者，我想要把模型供应商配置收敛到生产 `.env` 与测试 `.env.test` 两组显式配置，并把仍需要的 fake harness 迁移到 `tests/support/`，以便生产代码只存在真实 LLM 执行路径，测试仍能确定性运行。

## Acceptance Criteria（验收标准）

1. 生产配置只从 `.env` 读取 `SUPERINTERVIEWER_PROVIDER`、`SUPERINTERVIEWER_MODEL`、`SUPERINTERVIEWER_BASE_URL` 和 `SUPERINTERVIEWER_API_KEY`；不得继续使用 `OPENAI_API_KEY`、`SUPERINTERVIEWER_AGENT_PROVIDER=fake` 或隐式默认 provider 作为生产选择依据。
2. 测试配置只从 `.env.test` 读取 `SUPERINTERVIEWER_TEST_PROVIDER`、`SUPERINTERVIEWER_TEST_MODEL`、`SUPERINTERVIEWER_TEST_BASE_URL` 和 `SUPERINTERVIEWER_TEST_API_KEY`；真实 LLM integration test 只有设置 `SUPERINTERVIEWER_RUN_LLM_INTEGRATION=1` 时才执行。
3. provider 枚举至少覆盖 `openai`、`deepseek` 和 `openai_compatible`；DeepSeek 通过 OpenAI-compatible Chat Completions（聊天补全兼容接口）接入，不允许写成唯一特例。
4. 配置缺失、provider 未知、模型名为空、base URL 为空或 API key 为空时，配置加载必须快速失败并返回可读错误；错误不得包含 API key。
5. `superinterviewer/` 生产源码路径不得包含 `Fake*` harness 或生产可导入 fake fallback。仍被测试使用的 `Fake*` 代码迁移到 `tests/support/` 或等价测试支持目录；不再使用的 fake 代码删除。
6. `.env.example` 必须提交空值或注释示例，列出生产、测试和 integration test 开关所需的全部键；真实 `.env` 和 `.env.test` 不得提交。
7. 单元测试覆盖生产配置快速失败、三类 provider 配置解析、API key 脱敏、测试配置隔离、生产源码不含 `Fake*`、测试支持目录可用。

## Out of Scope（范围外）

- 不改 CLI 交互流程；生产入口接线由 `7-4-cli-production-llm-bootstrap` 承接。
- 不新增 Responses API（响应接口）、tool calls（工具调用）或 streaming（流式输出）适配；首版能力下限仍是 Chat Completions + JSON 结构化输出。

## References（来源引用）

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd.md` §7.5
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md` NFR-9
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md` §4.1、§6
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/addendum.md` §6

## Dev Agent Record（开发代理记录）

### Agent Model Used

Codex（GPT-5.5）。

### Debug Log References（调试日志引用）

- `bmad-story-automator` 正式 preflight 尝试已执行；由于默认 epic 路径 `_bmad-output/planning-artifacts/epics.md` 不存在，且候选 `epics.md`/`epics_v2.md`/`epics_v2-1.md` 无法被 story-automator parser 解析出 Story，正式 tmux orchestrator 未启动。本次按 BMAD gate 在当前线程降级推进。
- `_bmad-output/story-automator/init-log-20260708T152700Z.md`

### Completion Notes List（完成说明）

- 新增生产/测试 LLM provider 配置解析：生产固定读取 `.env` 的 `SUPERINTERVIEWER_PROVIDER`、`SUPERINTERVIEWER_MODEL`、`SUPERINTERVIEWER_BASE_URL`、`SUPERINTERVIEWER_API_KEY`；测试固定读取 `.env.test` 的 `SUPERINTERVIEWER_TEST_*` 键；真实 integration test 由 `SUPERINTERVIEWER_RUN_LLM_INTEGRATION=1` 显式启用。
- provider 枚举覆盖 `openai`、`deepseek`、`openai_compatible`；DeepSeek 通过 OpenAI-compatible 配置协议接入，没有写成唯一特例。
- 生产 `model_provider` 不再读取 `OPENAI_API_KEY` 或 `SUPERINTERVIEWER_AGENT_PROVIDER`，也不再包含 fake fallback；六个执行 Agent 与 ReviewerAgent 均路由到真实 harness。
- 生产包中的 `Fake*` harness 已删除/迁出；仍被单元测试使用的确定性替身迁移到 `tests/support/agents/`。
- `.env.example` 已创建为空值示例并纳入 code/evidence commit `aeb5365`，覆盖生产、测试和 integration test 开关所需键。
- Review 修复：`.gitignore` 已新增 `.env` 与 `.env.test`，保留 `.env.example` 可提交，关闭真实密钥误提交的机械防护缺口。
- Review P2 修复：CLI fake runtime 已迁移到 `tests/support/cli/`，生产 `superinterviewer/cli/` 仅保留 `view_model.py` 类型别名；生产 fake 边界测试已扩展到扫描整个 `superinterviewer/` 树。
- Review P2 修复：测试支持层 reviewer fake 不再导入生产 `reviewer_json` 私有 `_` helper，相关 JSON helper 已迁移到 `tests/support/agents/reviewer_json.py`。
- Re-audit N2/N3 修复：生产 fake 边界测试补充 `fake_runtime`、`reviewer_json`、`tests.support` 泄漏 token；`SdkRunRequest` 删除未生效的 `session_enabled`、`tool_calls_enabled`、`handoff_enabled` 死字段。
- Re-audit N5 处置：忽略的 `__pycache__` 缓存不作为源码/测试产物提交，保持非阻塞观察项。
- 状态转换：`review -> done`。Done Eligibility（完成资格）：`YES`；依据为 re-audit `PASS`、code/evidence commit `aeb5365`、完成登记报告 `_bmad-output/implementation-artifacts/audits/status/3-9-7-4-production-llm-done-registration-20260709-0106.md`。

### File List（文件清单）

- `.env.example`
- `.gitignore`
- `superinterviewer/agents/provider_config.py`
- `superinterviewer/agents/model_provider.py`
- `superinterviewer/agents/harness.py`
- `superinterviewer/agents/harness_payload.py`
- `superinterviewer/agents/sdk_runner.py`
- `superinterviewer/agents/skill_contracts.py`
- `superinterviewer/cli/view_model.py`
- `superinterviewer/agents/__init__.py`
- `superinterviewer/agents/reviewer.py`
- `superinterviewer/agents/reviewer_json.py`（删除）
- `superinterviewer/cli/fake_runtime.py`（删除）
- `superinterviewer/agents/fake_harness.py`（删除）
- `superinterviewer/agents/planner_agent.py`（删除）
- `superinterviewer/agents/writer_agent.py`（删除）
- `superinterviewer/agents/evaluator_agent.py`（删除）
- `superinterviewer/agents/conflict_agent.py`（删除）
- `superinterviewer/agents/report_agent.py`（删除）
- `superinterviewer/agents/story_agent.py`（删除）
- `tests/support/agents/`
- `tests/support/agents/reviewer_json.py`
- `tests/support/cli/`
- `tests/test_production_llm_provider_config.py`
- `tests/test_real_model_harness_integration.py`
- `tests/test_agents_package_exports.py`
- 迁移 fake import 的相关 Runtime / CLI / Agent 单元测试。

### Change Log（变更记录）

- 2026-07-08：实现生产 LLM provider 显式配置、测试配置隔离、生产 fake fallback 移除、fake harness 测试支持目录迁移，并推进至 `review`。
- 2026-07-09：按 code-review P1-1 补齐 `.env` / `.env.test` 忽略规则，状态保持 `review`，等待 re-review。
- 2026-07-09：按 code-review P2-1/P2-3/P2-4 迁移 CLI fake runtime、扩大生产 fake 边界测试、解除测试 fake 对生产私有 helper 的依赖，状态保持 `review`，等待 re-review。
- 2026-07-09：按 re-audit N1/N2/N3/N5 完成最终修复与处置，代码提交 `aeb5365`，完成 `review -> done` 状态登记。
