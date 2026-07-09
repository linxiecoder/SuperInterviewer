# SuperInterviewer v1 Story Index（故事索引）

> 本文件由 `bmad-create-story` 批量生成模式产出，索引 `_bmad-output/implementation-artifacts/stories/` 目录下的全部 Story（故事）文件。
> 本文件只做索引与状态展示，不修改任何 EPIC（史诗）、Contract（契约）或 Story 正文内容。
> 权威架构约束：`final-architecture-v1.md` FA-INV-01~10 是所有 Story 的最高约束；`system-design-v1.md` 已被其取代（superseded），若有冲突以 FA-INV-01~10 为准。
> 2026-07-08 需求取代说明：生产 CLI 真实 LLM、显式 `.env`/`.env.test` 配置、缺配置快速失败、生产代码不含 `Fake*` 的新 NFR-9，取代旧 Story 中的 fake-first 生产目标；旧 Story 保留为历史执行证据，新生产边界由 `3-9` 与 `7-4` 承接。

## 0. 总览

| 项 | 值 |
| --- | --- |
| Story 总数 | 63 |
| EPIC 数 | 13（E-00 ~ E-12） |
| Status = ready-for-dev | 0（无） |
| Status = done | 63（`0-1` 至 `0-8`、`1-1` 至 `1-5`、`1-5-runtime-gap-repair`、`1-5-menu-actions-repair`、`2-1` 至 `2-2`、`3-1` 至 `3-9`、`4-1` 至 `4-2`、`5-1` 至 `5-2`、`6-1` 至 `6-9`、`7-1` 至 `7-4`、`8-1` 至 `8-4`、`9-1` 至 `9-5`、`10-1` 至 `10-5`、`11-1` 至 `11-2`、`12-1` 至 `12-4`） |
| Status = blocked | 0（无） |
| Status = review | 0 |
| 生成日期 | 2026-07-02 |
| Sprint 状态文件 | `_bmad-output/implementation-artifacts/sprint-status.yaml`（本次已同步 `9-1` 至 `12-4` 的 `done` 状态；状态源以 Story 正文 + `sprint-status.yaml` 为准，本文件仅作投影索引） |

**execution_graph.md 粒度提示核对**：`epics_and_stories/execution_graph.md` 第 279-291 行 "STORY GRANULARITY NOTE" 建议拆分为约 25-35 个 Story。当前清单为 63 个，超出建议上限，原因见 `sprint-status.yaml` 文件头注释，概括如下（均为用户硬性指令或后续审计归属要求，不可再压缩）：

1. E-00 Contract Bootstrap 按 schema/fixture 维度拆为 8 个 Story（不可合并，每个 schema 独立可验证）。
2. 7 个内置 Skill（`coverage_plan_v1` 等）内容定义必须各自独立成 Story。
3. E-03 real model 接入必须存在一个独立、明确标记阻塞条件的 Story（`3-8`）。
4. Runtime 层缺口与归属剥离分别作为 `1-5-runtime-gap-repair`、`1-5-menu-actions-repair` follow-up 单独跟踪。
5. EPIC 7 用户可见 CLI 闭环缺口（无可启动入口、无终端多行回答提交模式）作为 `7-3-cli-entrypoint-and-answer-submit-mode` follow-up 单独跟踪（不回滚 7-1/7-2 done，不解决 fake 内容）。
6. 2026-07-08 新 NFR-9 取代旧 fake-first 生产目标，新增 `3-9` 与 `7-4` 跟踪生产 LLM 配置、快速失败和 fake 迁移边界。
7. 2026-07-09 新增 Epic 8 本地 Markdown 资料库 4 个 Story，覆盖资料扫描、片段缓存、ContextPack 引用与 CLI 选择式创建。
8. 2026-07-09 新增 Epic 9-12 会话交互、反馈闭环、报告门禁与故事库 16 个 Story。

## 1. Story 清单（按依赖顺序排列）

| Story Key | 标题 | 所属 EPIC | 控制边界 | 依赖前置 | 状态 | 是否可立即执行 | 阻塞原因 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `0-1-common-types-and-command-contracts` | 通用类型与命令契约（SourceRef/PrivacyClass/Confidence/RawCommand/SessionCommand） | E-00 Contract Bootstrap | CONTRACT_LAYER | 无 | done | **是** | — |
| `0-2-domain-event-schema` | DomainEvent 结构定义与事件枚举 | E-00 | CONTRACT_LAYER | 复用 0-1 类型 | done | **是** | — |
| `0-3-session-state-schema` | SessionState / state.json 结构定义 | E-00 | CONTRACT_LAYER | 复用 0-1 类型 | done | **是** | — |
| `0-4-agent-draft-schema` | AgentDraft 结构定义与禁用字段规则 | E-00 | CONTRACT_LAYER | 复用 0-1 类型 | done | **是** | — |
| `0-5-tool-request-result-schema` | ToolRequest / ToolResult 结构定义 | E-00 | CONTRACT_LAYER | 复用 0-1 类型 | done | **是** | — |
| `0-6-skill-contract-schema` | SkillContract 结构定义（结构框架，不含 7 个 Skill 具体内容） | E-00 | CONTRACT_LAYER | 复用 0-1、引用 0-7 决策枚举 | done | 否（已完成） | — |
| `0-7-review-result-schema` | ReviewResult 结构定义与三态决策 | E-00 | CONTRACT_LAYER | 复用 0-1 类型 | done | 否（已完成） | — |
| `0-8-cli-view-model-schema` | CliViewModel 结构定义（权威来源 mvp_execution_design.md §2.7） | E-00 | CONTRACT_LAYER | 复用 0-1、0-3、0-7 | done | 否（已完成） | — |
| `1-1-state-guard` | StateGuard 三态生命周期与 fact_conflict 阻塞判定 | E-01 Runtime Core Loop | CONTROL_PLANE | `0-3` | done | 否（已完成） | 无 |
| `1-2-command-router` | CommandRouter 命令标准化（RawCommand→SessionCommand） | E-01 | CONTROL_PLANE | `0-1` | done | 否（已完成） | — |
| `1-3-runtime-validation-gate` | RuntimeValidationGate（AgentDraft/ToolResult/ReviewResult 初检） | E-01 | CONTROL_PLANE | `0-4`、`0-5`、`0-7` | done | 否（已完成） | — |
| `1-4-commit-domain-event` | commit_domain_event 唯一状态提交入口 | E-01 | CONTROL_PLANE | `0-2`、`0-3`、`1-1` | done | 否（已完成） | — |
| `1-5-runtime-full-closed-loop` | SuperInterviewerRuntime.handle_raw_command 完整闭环集成 | E-01 | CONTROL_PLANE | `1-1`~`1-4`、`2-1`、`2-2`、`5-2`、`6-1`、`6-2`、`3-1`~`3-5` | done | 否（已完成） | — |
| `1-5-runtime-gap-repair` | Runtime 缺口补齐（conflict_detected 编排 + 无活跃模拟只读视图，解除 7-2 阻塞） | E-01 | CONTROL_PLANE | `1-5`、`1-1`~`1-4`、`2-2`、`5-1`、`3-1`~`3-5` | done | 否（已完成） | — |
| `1-5-menu-actions-repair` | Runtime `/menu allowed_actions` 状态级菜单修复（7-2 NF-1 归属剥离 follow-up） | E-01 | CONTROL_PLANE | `1-5`、`1-5-runtime-gap-repair` | done | 否（已完成） | — |
| `2-1-event-store-append` | EventStore append-only 事件追加 | E-02 Event Sourcing System | MEMORY_LAYER | `0-2`、`0-3` | done | 否（已完成） | — |
| `2-2-event-store-replay-rebuild` | EventStore replay 重放与 state.json 重建 | E-02 | MEMORY_LAYER | `2-1` | done | 否（已完成） | — |
| `3-1-planner-agent-fake-harness` | PlannerAgent fake harness（考点覆盖计划草稿） | E-03 Agent Execution Layer | EXECUTION | `5-2`、`6-1` | done | 否（已完成） | — |
| `3-2-writer-agent-fake-harness` | WriterAgent fake harness（问题/追问/参考回答草稿） | E-03 | EXECUTION | `5-2`、`6-1` | done | 否（已完成） | — |
| `3-3-evaluator-agent-fake-harness` | EvaluatorAgent fake harness（评分/点评/改进建议草稿） | E-03 | EXECUTION | `5-2`、`6-1` | done | 否（已完成） | — |
| `3-4-conflict-agent-fake-harness` | ConflictAgent fake harness（冲突项/证据/处理选项候选） | E-03 | EXECUTION | `5-2`、`6-1` | done | 否（已完成） | — |
| `3-5-reviewer-agent-fake-harness` | ReviewerAgent fake harness（三态审查结果，覆盖六种输出类型） | E-03 | EXECUTION | `6-2`、`0-7`、`1-3` | done | 否（已完成） | — |
| `3-6-report-agent-fake-harness` | ReportAgent fake harness（report.md 草稿，不设 completed） | E-03 | EXECUTION | `5-2`、`6-1`，排在 `3-1`~`3-5` 之后 | done | 否（已完成） | — |
| `3-7-story-agent-fake-harness` | StoryAgent fake harness（故事卡片草稿，默认 unreviewed） | E-03 | EXECUTION | `5-2`、`6-1`，排在 `3-1`~`3-5` 之后 | done | 否（已完成） | — |
| `3-8-real-model-harness-integration` | OpenAI Agents SDK 真实模型接入（历史四核心 real harness；生产 fake fallback 已被取代） | E-03 | EXECUTION | `3-1`~`3-7` 全部完成 + 四个核心 Skill 内容 Story（`6-3`/`6-4`/`6-5`/`6-6`）全部完成 | done | 否（已完成） | 已完成：复审 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`，代码提交 `17f7a38`；旧 fake fallback 生产目标由 `3-9`/`7-4` 取代 |
| `3-9-production-llm-provider-config-and-fake-boundary` | 生产 LLM provider 配置与 fake 边界迁移 | E-03 | EXECUTION | `3-8`、`6-3`~`6-9`、`5-2`、`6-1` | done | 否（已完成） | 已完成：re-audit `PASS` / `Done Eligibility: YES`，代码提交 `aeb5365`；显式 `.env`/`.env.test` 配置、缺配置快速失败、`Fake*` 迁移到 `tests/support/` 已交付 |
| `4-1-tool-router-and-policy-engine` | ToolRouter + ToolPolicyEngine（allowlist/scope/privacy 校验） | E-04 Tool & MCP Layer | TOOL_LAYER | `0-5`、`1-1`、`6-1` | done | 否（已完成） | — |
| `4-2-mcp-adapter-stub` | MCPAdapter stub 与远程 MCP 默认禁用校验 | E-04 | TOOL_LAYER | `4-1` | done | 否（已完成） | — |
| `5-1-memory-read-adapter` | MemoryReadAdapter 只读事实、source_refs、重放数据 | E-05 Memory & Context System | MEMORY_LAYER | `2-1`、`2-2` | done | 否（已完成） | — |
| `5-2-context-pack-builder` | ContextPackBuilder 最小上下文构建 | E-05 | MEMORY_LAYER | `5-1` | done | 否（已完成） | — |
| `6-1-skill-loader-and-enforcement` | SkillLoader 加载与版本/schema/allowed_agents 强制校验 | E-06 Skill System | POLICY_LAYER | `0-6` | done | 否（已完成） | — |
| `6-2-reviewer-requirement-fixtures` | ReviewerRequirement 声明与各输出类型阻塞条件 fixture | E-06 | POLICY_LAYER | `0-6`、`0-7` | done | 否（已完成） | — |
| `6-3-skill-content-coverage-plan-v1` | coverage_plan_v1 内容定义（PlannerAgent，四个核心 Skill 之一） | E-06 | POLICY_LAYER（内容定义） | `6-1` | done | 否（已完成） | 已满足 `3-8` 四核心 Skill 前置之一 |
| `6-4-skill-content-question-generation-v1` | question_generation_v1 内容定义（WriterAgent，四个核心 Skill 之一） | E-06 | POLICY_LAYER（内容定义） | `6-1` | done | 否（已完成） | 已满足 `3-8` 四核心 Skill 前置之一 |
| `6-5-skill-content-backend-feedback-v1` | backend_feedback_v1 内容定义（EvaluatorAgent，四个核心 Skill 之一） | E-06 | POLICY_LAYER（内容定义） | `6-1` | done | 否（已完成） | 已满足 `3-8` 四核心 Skill 前置之一 |
| `6-6-skill-content-review-contract-v1` | review_contract_v1 内容定义（ReviewerAgent，四个核心 Skill 之一） | E-06 | POLICY_LAYER（内容定义） | `6-1`、`6-2` | done | 否（已完成） | 已满足 `3-8` 四核心 Skill 前置之一；未直接解锁 `3-8` |
| `6-7-skill-content-fact-conflict-v1` | fact_conflict_v1 内容定义（ConflictAgent，剩余 3 个 Skill 之一） | E-06 | POLICY_LAYER（内容定义） | `6-1` | done | 否（已完成） | 已满足 `fact_conflict_v1` 内容前置；不阻塞 `3-8`，也不代表 `3-4` 真实模型切换已完成 |
| `6-8-skill-content-report-generation-v1` | report_generation_v1 内容定义（ReportAgent，剩余 3 个 Skill 之一） | E-06 | POLICY_LAYER（内容定义） | `6-1` | done | 否（已完成） | 已满足 `report_generation_v1` 内容前置；不阻塞 `3-8`，也不代表 `3-6` 真实模型切换已完成 |
| `6-9-skill-content-story-card-v1` | story_card_v1 内容定义（StoryAgent，剩余 3 个 Skill 之一） | E-06 | POLICY_LAYER（内容定义） | `6-1` | done | 否（已完成） | 已满足 `story_card_v1` 内容前置；不阻塞 `3-8`，也不代表 `3-7` 真实模型切换已完成 |
| `7-1-cli-shell-fake-runtime` | CLI Shell（RawCommand parser + CliViewModel renderer，fake Runtime） | E-07 CLI Interface Layer | ORCHESTRATION（输入边界） | `0-1`、`0-8` | done | 否（已完成） | — |
| `7-2-session-interaction-loop-integration` | Session Interaction Loop 最终集成（真实 Runtime） | E-07 | ORCHESTRATION（输入边界） | `7-1`、`1-5` | done | 否（已完成） | — |
| `7-3-cli-entrypoint-and-answer-submit-mode` | CLI 启动入口与终端回答提交模式（`python -m superinterviewer` 入口 + 多行 `/answer`/`/send`/`/cancel` 提交） | E-07 | ORCHESTRATION（输入边界） | `7-1`、`7-2`、`1-5`（含 follow-up） | done | 否（已完成） | — |
| `7-4-cli-production-llm-bootstrap` | CLI 生产真实 LLM 启动接线与快速失败 | E-07 | ORCHESTRATION（输入边界） | `7-3`、`3-9` | done | 否（已完成） | 已完成：re-audit `PASS` / `Done Eligibility: YES`，代码提交 `aeb5365`；生产 CLI 不再 fake fallback，缺配置启动失败已交付 |
| `8-1-scan-and-validate-local-markdown-library` | 扫描并校验本地 Markdown 资料库 | E-08 | ORCHESTRATION（输入资料边界） | 无 | done | 否（已完成） | 已完成：合并评审 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/8-1-8-4-local-markdown-library-done-registration-20260709-1738.md` |
| `8-2-create-session-source-snippet-cache` | 创建会话时生成资料片段缓存 | E-08 | MEMORY_LAYER（资料片段缓存） | `8-1` | done | 否（已完成） | 已完成：合并评审 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/8-1-8-4-local-markdown-library-done-registration-20260709-1738.md` |
| `8-3-contextpack-source-snippet-references` | ContextPack 引用资料片段 | E-08 | MEMORY_LAYER（ContextPack 资料引用） | `8-2`、`5-2` | done | 否（已完成） | 已完成：合并评审 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/8-1-8-4-local-markdown-library-done-registration-20260709-1738.md` |
| `8-4-cli-guided-session-creation-first-question` | CLI 选择式创建模拟会话并生成第一题 | E-08 | ORCHESTRATION（输入边界） | `7-3`、`8-1`、`8-2`、`8-3` | done | 否（已完成） | 已完成：合并评审 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/8-1-8-4-local-markdown-library-done-registration-20260709-1738.md` |
| `9-1-state-aware-menu-active-session-guard` | 状态感知菜单与活跃会话防串线 | E-09 | ORCHESTRATION（输入边界） | 无 | done | 否（已完成） | 已完成：status-registration-only 依据 9.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `9-2-answer-submit-and-interrupt-recovery` | 当前问题回答提交与中断恢复 | E-09 | CONTROL_PLANE | `9-1` | done | 否（已完成） | 已完成：status-registration-only 依据 9.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `9-3-post-feedback-next-actions` | 点评后的四类下一步动作 | E-09 | ORCHESTRATION（输入边界） | `9-2` | done | 否（已完成） | 已完成：status-registration-only 依据 9.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `9-4-interviewer-persona-selection-session-lock` | 面试官人设选择与会话锁定 | E-09 | ORCHESTRATION（输入边界） | `9-1` | done | 否（已完成） | 已完成：status-registration-only 依据 9.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `9-5-history-session-list-and-resume` | 历史会话列表与进行中会话继续 | E-09 | ORCHESTRATION（输入边界） | `9-1` | done | 否（已完成） | 已完成：status-registration-only 依据 9.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `10-1-session-coverage-analysis-panel` | 会话考点分析面板 | E-10 | CONTROL_PLANE | `9-2` | done | 否（已完成） | 已完成：status-registration-only 依据 10.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `10-2-fixed-dimension-scoring-evidence-feedback` | 固定维度多维评分与证据化点评 | E-10 | EXECUTION | `9-2` | done | 否（已完成） | 已完成：status-registration-only 依据 10.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `10-3-reference-answer-coverage-refresh-next-suggestion` | 参考改进方向、考点刷新与下一步建议 | E-10 | CONTROL_PLANE | `10-2` | done | 否（已完成） | 已完成：status-registration-only 依据 10.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `10-4-fact-conflict-detection-and-blocking-marker` | 事实冲突检测与阻塞标记 | E-10 | CONTROL_PLANE | `10-2` | done | 否（已完成） | 已完成：status-registration-only 依据 10.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `10-5-conflict-resolution-mode-and-confirm-options` | 冲突处理模式与确认选项 | E-10 | ORCHESTRATION（输入边界） | `10-4` | done | 否（已完成） | 已完成：status-registration-only 依据 10.x 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `11-1-end-interview-pending-report` | 结束模拟并进入待生成报告 | E-11 | CONTROL_PLANE | `9-3`、`10-4` | done | 否（已完成） | 已完成：status-registration-only 依据 11-12 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `11-2-one-time-report-generation-gate` | 一次性报告生成门禁 | E-11 | CONTROL_PLANE | `11-1`、`10-4` | done | 否（已完成） | 已完成：status-registration-only 依据 11-12 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `12-1-project-profile-create-and-edit` | 项目档案创建与编辑 | E-12 | MEMORY_LAYER | `8-1` | done | 否（已完成） | 已完成：status-registration-only 依据 11-12 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `12-2-story-material-pool` | 待沉淀素材池 | E-12 | MEMORY_LAYER | `10-2`、`12-1` | done | 否（已完成） | 已完成：status-registration-only 依据 11-12 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `12-3-story-card-generation-and-merge` | 故事卡片生成与合并 | E-12 | EXECUTION | `12-2`、`11-2` | done | 否（已完成） | 已完成：status-registration-only 依据 11-12 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |
| `12-4-story-library-view-edit-changelog` | 故事库查看、编辑与变更日志 | E-12 | ORCHESTRATION（输入边界） | `12-1`、`12-3` | done | 否（已完成） | 已完成：status-registration-only 依据 11-12 子任务完成与全量测试 334 tests OK，skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md` |

## 2. 第一批可立即执行的 Story（无前置依赖或前置为同批次并行 Story）

以下 Story 上下文完整、契约来源明确，**无需等待任何尚未存在的实现**，可作为第一批开发任务并行启动：

| Story Key | 原因 |
| --- | --- |
| `0-1-common-types-and-command-contracts` | E-00 契约层第一批，无前置 |
| `0-2-domain-event-schema` | 同上 |
| `0-3-session-state-schema` | 同上 |
| `0-4-agent-draft-schema` | 同上 |
| `0-5-tool-request-result-schema` | 同上 |
| `0-6-skill-contract-schema` | 已登记 `done`，不再作为待启动 Story |
| `0-7-review-result-schema` | 已登记 `done`，不再作为待启动 Story |
| `0-8-cli-view-model-schema` | 已登记 `done`，不再作为待启动 Story |
| `2-1-event-store-append` | 已完成状态登记，不再作为待启动 Story |

> 说明：`1-1`、`1-2`、`6-1`、`7-1` 等 Story 虽然"依赖前置"列出了 E-00 的 Story，但由于 E-00 全部 8 个 Story 本身互相无阻塞、可在第一波并行完成，这些 Story 在实践中可视为"第二波"立即跟进，不构成实质排期瓶颈。

## 3. 关键路径（Critical Path）

沿用 `execution_graph.md` 第 237-241 行的关键路径结论，映射到细粒度 Story：

```
0-1/0-2/0-3/0-4/0-7 (契约)
  -> 1-1 (StateGuard) + 1-2 (CommandRouter)
  -> 2-1 -> 2-2 (EventStore)
  -> 5-1 -> 5-2 (Memory/ContextPack)
  -> 6-1 -> 6-2 (Skill 框架)
  -> 3-1/3-2/3-3/3-4/3-5 (Agent fake harness 并行)
  -> 1-3 (RuntimeValidationGate) + 1-4 (commit_domain_event)
  -> 1-5 (Runtime 完整闭环)
  -> 7-1 (CLI fake) -> 7-2 (最终集成)
```

`3-6`、`3-7`（ReportAgent/StoryAgent）、`4-1`/`4-2`（Tool/MCP）不在关键路径上，可与 `1-3`/`1-4`/`1-5` 并行推进。

旧关键路径只描述 fake harness 时代的历史 MVP 闭环。2026-07-08 新 NFR-9 生效后，生产可用闭环必须追加真实 LLM 生产路径：

```
3-8 (历史四核心 real harness)
  -> 3-9 (生产 provider 配置 + fake 边界迁移)
  -> 7-4 (CLI 生产真实 LLM 启动接线 + 快速失败)
```

`3-8` 中关于“无密钥自动降级 fake harness”的生产目标已被取代；只有测试支持目录中的 fake/test double 可继续用于单元测试和离线回归。

`7-3-cli-entrypoint-and-answer-submit-mode` 是 EPIC 7 的 follow-up，承接 7-1/7-2 之后的“用户可见 CLI 启动入口/终端多行回答提交”缺口；它不改变上方关键路径，也不阻塞于 `3-8`/`6-3`~`6-6`（fake 内容轨道）。

## 4. 阻塞条件汇总

| Story Key | 阻塞类型 | 阻塞条件 | 解除方式 |
| --- | --- | --- | --- |
| `3-8-real-model-harness-integration` | 已完成（Status: done） | `6-3`、`6-4`、`6-5`、`6-6` 四个核心 Skill 内容 Story 已全部标记为 `done`，且 `PHASE-ISSUE-010`~`013` 均 `RESOLVED` | 已完成 `review -> done` 登记；R1/R2/R3 已由复审确认关闭，Task 9 与 Runtime 接线未授权未执行 |
| `3-9-production-llm-provider-config-and-fake-boundary` | 已完成（Status: done） | 新 NFR-9 取代旧 fake fallback 生产目标 | 已完成 `review -> done` 登记；re-audit `PASS`，代码提交 `aeb5365` |
| `7-4-cli-production-llm-bootstrap` | 已完成（Status: done） | 依赖 `3-9` 提供生产 provider 配置与 fake 边界迁移 | 已完成 `review -> done` 登记；re-audit `PASS`，代码提交 `aeb5365` |
| `6-7`/`6-8`/`6-9` | 软阻塞（不阻塞 `3-8`） | 分别只阻塞 `3-4`/`3-6`/`3-7` 各自的"切换真实模型"子任务 | 各自 Skill Story 完成即可解除对应 Agent 的真实模型切换阻塞 |

## 5. sprint-status.yaml 一致性核对

本次状态登记已核对并同步 `_bmad-output/implementation-artifacts/sprint-status.yaml` 与本索引中全部 63 个 Story 的状态：
- 0 个 Story 为 `ready-for-dev`，63 个（`0-1` 至 `0-8`、`1-1` 至 `1-5`、`1-5-runtime-gap-repair`、`1-5-menu-actions-repair`、`2-1` 至 `2-2`、`3-1` 至 `3-9`、`4-1` 至 `4-2`、`5-1` 至 `5-2`、`6-1` 至 `6-9`、`7-1` 至 `7-4`、`8-1` 至 `8-4`、`9-1` 至 `9-5`、`10-1` 至 `10-5`、`11-1` 至 `11-2`、`12-1` 至 `12-4`）为 `done`，0 个为 `blocked`，0 个为 `review`。
- 全部 13 个 `epic-*` 汇总状态为 `in-progress`（因为每个 EPIC 下至少已有一个 Story 达到 `done`）。
- `0-6-skill-contract-schema`、`0-7-review-result-schema`、`0-8-cli-view-model-schema`、`1-1-state-guard`、`1-2-command-router`、`1-3-runtime-validation-gate`、`1-4-commit-domain-event`、`1-5-runtime-full-closed-loop`、`2-1-event-store-append`、`2-2-event-store-replay-rebuild`、`3-1-planner-agent-fake-harness`、`3-2-writer-agent-fake-harness`、`3-3-evaluator-agent-fake-harness`、`3-4-conflict-agent-fake-harness`、`3-5-reviewer-agent-fake-harness`、`3-6-report-agent-fake-harness`、`3-7-story-agent-fake-harness`、`5-1-memory-read-adapter`、`5-2-context-pack-builder`、`6-1-skill-loader-and-enforcement`、`6-2-reviewer-requirement-fixtures`、`7-1-cli-shell-fake-runtime`、`1-5-menu-actions-repair`、`7-2-session-interaction-loop-integration`、`7-3-cli-entrypoint-and-answer-submit-mode` 已完成 `review -> done` 状态登记；本次 `3-7` 完成依据为复审报告 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done` 与代码提交 `94d6e38bf77018deb7433985250f86fdae528d5a`，未推进 `3-8`，也未把 `6-9` 真实 Skill 内容标为完成。
- `6-3-skill-content-coverage-plan-v1` 已完成 `review -> done` 状态登记；本次完成依据为复审报告 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 与代码提交 `f766a1eb84bf5d16d12f42d073dde965d316faf3`，未推进 `3-8`，也未把 `6-4`/`6-5`/`6-6` 标为完成。
- `6-4-skill-content-question-generation-v1` 已完成 `review -> done` 状态登记；本次完成依据为复审报告 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 与代码提交 `8945a021cc7534dc5bbd0dd4135e4687e71f2129`，仅满足 `3-8` 四核心 Skill 前置之一，未推进 `3-8`，也未把 `6-5`/`6-6` 标为完成。
- `6-5-skill-content-backend-feedback-v1` 已完成 `review -> done` 状态登记；本次完成依据为复审报告 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 与代码提交 `7b6932d`，仅满足 `3-8` 四核心 Skill 前置之一，未推进 `3-8`，也未把 `6-6` 标为完成。
- `6-6-skill-content-review-contract-v1` 已完成 `review -> done` 状态登记；本次完成依据为复审报告 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 与代码提交 `7f6a0af6eba7a6cc583fa932007e8bd350b0071a`，关闭 `PHASE-ISSUE-013`，仅满足 `3-8` 四核心 Skill 前置之一，未推进或解锁 `3-8`。
- `6-7-skill-content-fact-conflict-v1` 已完成 `review -> done` 状态登记；本次完成依据为复审报告 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done` 与代码提交 `a7caccc5b69e5fe4338af9a630982a62ffc88a78`，关闭 `PHASE-ISSUE-014`，同步 6-7 索引状态并关闭复审 `P2-3` 的索引滞后，未推进或解锁 `3-8`，也未把 `3-4` 真实模型切换标为完成。
- `6-8-skill-content-report-generation-v1` 已完成 `review -> done` 状态登记；本次完成依据为复审报告 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done` 与代码提交 `318f594`，关闭 `PHASE-ISSUE-015`，同步 6-8 索引状态并关闭复审 `P2-1` 的索引滞后，未推进或解锁 `3-8`，也未把 `3-6` 真实模型切换标为完成。
- `6-9-skill-content-story-card-v1` 已完成 `review -> done` 状态登记；本次完成依据为复审报告 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done` 与代码提交 `ab11470`，关闭 `PHASE-ISSUE-016`，同步 6-9 索引状态并关闭复审 `P2-1` 的索引滞后，未推进或解锁 `3-8`，也未把 `3-7` 真实模型切换标为完成。
- 历史 unblock 记录：`3-8-real-model-harness-integration` 曾完成 `blocked -> ready-for-dev` 状态迁移；依据为 `6-3`/`6-4`/`6-5`/`6-6` 均 `done`，`PHASE-ISSUE-010`~`013` 均 `RESOLVED`，四核心 Skill 内容产物齐全且非 `PLACEHOLDER_ONLY`，`3-1`~`3-7` fake harness 均 `done`；该迁移当时未写任何产品代码，后续 `review -> done` 记录见下一条。
- `3-8-real-model-harness-integration` 已完成 `review -> done` 状态登记；依据为复审报告 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done` 与代码提交 `17f7a38`，本次同步 Story Index 并关闭复审 `P2-1` 的索引滞后；Task 9 未授权未执行，未把 `ConflictAgent`、`ReportAgent`、`StoryAgent` 真实模型切换标为完成。
- `3-9-production-llm-provider-config-and-fake-boundary` 与 `7-4-cli-production-llm-bootstrap` 已完成 `review -> done` 状态登记；依据为 re-audit `PASS` / `Done Eligibility: YES`、代码提交 `aeb5365`、完成登记报告 `_bmad-output/implementation-artifacts/audits/status/3-9-7-4-production-llm-done-registration-20260709-0106.md`；N1-N4 已处理，N5 忽略缓存作为非阻塞观察项接受。
- `8-1-scan-and-validate-local-markdown-library`、`8-2-create-session-source-snippet-cache`、`8-3-contextpack-source-snippet-references` 与 `8-4-cli-guided-session-creation-first-question` 已完成 `review -> done` 状态登记；依据为合并评审 `_bmad-output/implementation-artifacts/audits/code-review/8-1-8-4-local-markdown-library-review-20260709.md` 的 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`，完成登记报告 `_bmad-output/implementation-artifacts/audits/status/8-1-8-4-local-markdown-library-done-registration-20260709-1738.md`；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
- `9-1-state-aware-menu-active-session-guard` 至 `12-4-story-library-view-edit-changelog` 已完成 `draft -> done` metadata catch-up（元数据追平）状态登记；依据为用户提供的 9.x、10.x、11-12 子任务完成结论与主线程全量测试 `python -m unittest discover -s tests -p "test_*.py"` 334 tests OK、skipped=1；完成登记报告 `_bmad-output/implementation-artifacts/audits/status/9-1-12-4-done-registration-20260709-1800.md`；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
- 2026-07-06 03:13 real EventStore regression closeout：`1-5-runtime-full-closed-loop` 已在 HEAD `35cfb45` 通过最新执行后审计 `APPROVE_STATUS_REGISTRATION`；Story / sprint / index 状态为 `done -> done`，完成依据同步到 `_bmad-output/implementation-artifacts/audits/status/1-5-real-eventstore-regression-done-registration-20260706-0313.md`。

## 6. 范围声明

- `7-3-cli-entrypoint-and-answer-submit-mode` 已完成 `review -> done` 状态登记；不回滚 `7-1`/`7-2` 的 `done`，不改变 `3-8` 的 `blocked` 状态。
- `3-6-report-agent-fake-harness` 已完成 `review -> done` 状态登记；不把 `6-8` 真实 Skill 内容或 `3-8` 真实模型接入标为完成。
- `3-7-story-agent-fake-harness` 已完成 `review -> done` 状态登记；不把 `6-9` 真实 Skill 内容、StoryAgent 真实模型切换或 `3-8` 真实模型接入标为完成。
- `4-1-tool-router-and-policy-engine` 已完成 `review -> done` 状态登记；该次只同步 4-1 索引状态，未推进 `4-2-mcp-adapter-stub`。
- `4-2-mcp-adapter-stub` 已完成 `review -> done` 状态登记；本次同步当前 Story 索引状态，关闭 `P2-5` 的索引滞后，不推进后续 Story。
- `6-5-skill-content-backend-feedback-v1` 已完成 `review -> done` 状态登记；本次同步当前 Story 索引状态，关闭 6-5 复审 `P2-2` 的索引滞后，不推进 `6-6` 或 `3-8`。
- `6-6-skill-content-review-contract-v1` 已完成 `review -> done` 状态登记；本次同步当前 Story 索引状态，关闭 6-6 复审 `P2-1` 的索引滞后，不推进或解锁 `3-8`。
- `6-7-skill-content-fact-conflict-v1` 已完成 `review -> done` 状态登记；本次同步当前 Story 索引状态，关闭 6-7 复审 `P2-3` 的索引滞后，不推进或解锁 `3-8`，也不把 `3-4` 真实模型切换标为完成。
- `6-8-skill-content-report-generation-v1` 已完成 `review -> done` 状态登记；本次同步当前 Story 索引状态，关闭 6-8 复审 `P2-1` 的索引滞后，不推进或解锁 `3-8`，也不把 `3-6` 真实模型切换标为完成。
- `6-9-skill-content-story-card-v1` 已完成 `review -> done` 状态登记；本次同步当前 Story 索引状态，关闭 6-9 复审 `P2-1` 的索引滞后，不推进或解锁 `3-8`，也不把 `3-7` 真实模型切换标为完成。
- `3-8-real-model-harness-integration` 已完成 `review -> done` 状态登记；本次只登记 3-8 四核心 Agent real harness 范围，不推进 Runtime 接线，不把 Task 9 三个 Agent 的真实模型切换标为完成。
- `7-3` 只解决“用户可见 CLI 启动入口/交互提交”缺口，不解决 fake 内容（仍由 `6-3`~`6-6` + `3-8` 轨道闭环）。
- `3-9` 与 `7-4` 是 2026-07-08 新 NFR-9 的当前生产边界 follow-up；不回滚 `3-1`~`3-8`、`7-1`~`7-3` 的历史 `done` 状态，但取代其中 fake fallback 作为生产目标的旧表述。
- `3-9` 与 `7-4` 当前状态为 `done`；本次登记不回滚 `3-1`~`3-8`、`7-1`~`7-3` 的历史状态。
- `8-1` 至 `8-4` 当前状态为 `done`；本次登记只覆盖 Epic 8 本地 Markdown 资料库四个已评审 Story，不登记后续未评审 Story。
- `9-1` 至 `12-4` 当前状态为 `done`；本次登记只覆盖用户授权的 Epic 9-12 十六个已实现且全量测试通过 Story，不修改源码、测试或规划文档。
- 未对 `epics_v2-1.md`、`contraction.md`、`final-architecture-v1.md`、`mvp_execution_design.md` 等权威文档做任何修改。
- `3-8` 的原阻塞条件基于 `epics_v2-1.md` "SKILL CONTENT READINESS" 一节；其 unblock/readiness 记录保留为历史记录。当前生产 LLM/fake 边界以 `3-9` 与 `7-4` 为准。
