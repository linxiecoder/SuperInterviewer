# Story 7-4: CLI 生产真实 LLM 启动接线与快速失败

Status: done

> Supersedes（取代）：`7-3-cli-entrypoint-and-answer-submit-mode` 中“生产 CLI 入口仍使用 fake harness 内容直到后续轨道完成”的生产目标。旧 Story 保留为 CLI 入口历史证据，不再作为当前生产启动边界。

## Story

作为 SuperInterviewer v1 CLI（命令行界面）使用者，我想要 `python -m superinterviewer` 在生产启动时装配真实 LLM Agent 与 ReviewerAgent，并在配置缺失时立即失败，以便 CLI 不再生成 fake 训练内容伪装成功。

## Acceptance Criteria（验收标准）

1. CLI 生产入口启动时必须通过 `3-9` 的 provider 配置加载生产 `.env`，并在任何 Runtime 会话创建或内容生成前完成配置校验。
2. 配置有效时，启动摘要只展示 workspace 路径、provider 与 base URL，不输出 API key、完整简历、完整回答或完整故事正文。
3. 缺少 `.env`、provider、模型名、base URL 或 API key 时，CLI 必须非零退出并展示明确失败原因；不得创建会话、不得写入 fake 问题/点评/报告、不得静默降级。
4. 生产 Runtime 装配不得从 `superinterviewer/` 导入或实例化 `Fake*` harness；ReviewerAgent 生产路径也必须走真实 LLM。
5. CLI 相关测试中的 fake/test double 只能来自 `tests/support/` 或等价测试支持目录；默认单元测试不得调用真实 LLM。
6. 可选 integration test 使用 `.env.test` 和 `SUPERINTERVIEWER_RUN_LLM_INTEGRATION=1` 显式启用，验证生产启动配置协议、真实 LLM 最小结构化输出和快速失败路径。

## Dependencies（依赖）

- 必须先完成 `3-9-production-llm-provider-config-and-fake-boundary`。

## Out of Scope（范围外）

- 不改变已有会话状态机、事件存储或故事库规则。
- 不实现新的 CLI 命令；本 Story 只负责生产启动接线、配置失败行为和测试边界。

## References（来源引用）

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd.md` §7.5
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md` NFR-9、SM-8
- `_bmad-output/implementation-artifacts/stories/3-9-production-llm-provider-config-and-fake-boundary.md`

## Dev Agent Record（开发代理记录）

### Agent Model Used

Codex（GPT-5.5）。

### Debug Log References（调试日志引用）

- `bmad-story-automator` 正式 preflight 尝试已执行；由于 epic/story parser 未能从当前规划产物解析出 Story，正式 tmux orchestrator 未启动。本次按 BMAD gate 在当前线程降级推进。
- `_bmad-output/story-automator/init-log-20260708T152700Z.md`

### Completion Notes List（完成说明）

- CLI 生产入口在创建 Runtime 或会话前先加载生产 `.env` provider 配置；缺少 `.env`、provider、模型名、base URL 或 API key 时返回非零退出码并快速失败。
- 配置有效时启动摘要展示 workspace、provider 和 base URL，不输出 API key。
- `build_runtime` 接收显式 `LlmProviderConfig`，通过真实 Agent harness 与 ReviewerAgent harness 装配 Runtime；测试只通过注入 `SdkRunner` test double 保持确定性，不调用真实 LLM。
- 缺配置路径的 CLI 测试确认不会创建默认 workspace，也不会写入 fake 会话内容。
- Review 修复：新增 `SUPERINTERVIEWER_RUN_LLM_INTEGRATION=1` flag-gated 真实 LLM smoke test，使用 `.env.test` 协议验证 SDK 路径返回最小结构化输出；默认单元测试保持 skip，不调用真实 LLM。
- Review P2 修复：`SdkRunRequest.provider` 死字段已删除，SDK request 仅保留实际生效的 `model`、`base_url`、`api_key` 配置。
- Review P2 修复：CLI 测试 double 已迁移到 `tests/support/cli/`，生产 renderer 只从 `superinterviewer/cli/view_model.py` 导入类型别名。
- Re-audit N3 修复：`SdkRunRequest` 删除未生效的 `session_enabled`、`tool_calls_enabled`、`handoff_enabled` 死字段，测试同步移除对应断言。
- Re-audit N4 修复：AC2 明确启动摘要展示 `workspace` 路径、provider 与 base URL，不输出 API key 或完整业务正文。
- 状态转换：`review -> done`。Done Eligibility（完成资格）：`YES`；依据为 re-audit `PASS`、code/evidence commit `aeb5365`、完成登记报告 `_bmad-output/implementation-artifacts/audits/status/3-9-7-4-production-llm-done-registration-20260709-0106.md`。

### File List（文件清单）

- `superinterviewer/__main__.py`
- `superinterviewer/agents/provider_config.py`
- `superinterviewer/agents/model_provider.py`
- `superinterviewer/agents/harness.py`
- `superinterviewer/agents/harness_payload.py`
- `superinterviewer/agents/sdk_runner.py`
- `superinterviewer/cli/view_model.py`
- `superinterviewer/cli/fake_runtime.py`（删除）
- `tests/support/cli/`
- `tests/test_cli_production_llm_bootstrap.py`
- `tests/test_cli_entrypoint_and_answer_submit_mode.py`
- `tests/test_production_llm_provider_config.py`
- `tests/test_real_llm_integration.py`

### Change Log（变更记录）

- 2026-07-08：实现 CLI 生产真实 LLM 启动接线、配置快速失败和 key 脱敏摘要，并推进至 `review`。
- 2026-07-09：按 code-review P1-2 补齐真实 LLM 最小结构化输出 integration smoke test，状态保持 `review`，等待 re-review。
- 2026-07-09：按 code-review P2-1/P2-2 迁移 CLI fake runtime 并删除 `SdkRunRequest.provider` 死字段，状态保持 `review`，等待 re-review。
- 2026-07-09：按 re-audit N3/N4 完成最终修复与处置，代码提交 `aeb5365`，完成 `review -> done` 状态登记。
