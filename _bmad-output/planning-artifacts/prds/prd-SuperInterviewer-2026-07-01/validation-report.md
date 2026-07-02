# Validation Report — SuperInterviewer 模拟面试工作台 PRD

- **PRD:** `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd.md`
- **Rubric:** `C:\Users\Administrator\.agents\skills\bmad-prd\assets\prd-validation-checklist.md`
- **Run at:** 2026-07-01T19:50:23.9793282+08:00
- **Grade:** Fair

## Overall verdict（总体结论）

这份 PRD 有清晰产品赌点、完整用户旅程、连续 FR（功能需求）编号和较强的可验证结果，已经能作为 UX（用户体验）、Architecture（架构设计）和 Story（开发故事）拆分的输入。主要风险不是“缺章节”，而是三个会直接影响实现边界的未锁定点：v1 到底服务哪些岗位类型、冲突处理如何落入会话状态机、以及简历/回答进入模型与本地持久化时的隐私边界。

建议先修 high findings，再进入架构拆分；medium findings 可在 UX/架构阶段同步补齐。

## Dimension verdicts（维度结论）

- Decision-readiness（决策就绪度）— adequate
- Substance over theater（实质性）— adequate
- Strategic coherence（战略一致性）— adequate
- Done-ness clarity（完成标准清晰度）— adequate
- Scope honesty（范围诚实度）— thin
- Downstream usability（下游可用性）— adequate
- Shape fit（形态匹配度）— adequate

## Findings by severity（按严重程度归类）

### Critical (0)

无。

### High (3)

**[Decision-readiness / Strategic coherence] — 岗位类型与评分体系的适用范围没有锁死（§2.3, §4.4 FR-16, §6.1）**

PRD 说支持“多简历、多岗位”，但 FR-16 固定使用“技术深度、架构设计、复杂问题解决、工程化交付、业务判断与影响力”以及 P6/P7/P8 锚点。这明显偏软件工程岗位。若 v1 真支持任意岗位，评分维度不成立；若 v1 只支持技术/后端岗位，§6.1 需要明说。

Fix: 在目标用户或 MVP 范围里明确 v1 岗位族，例如“软件工程/后端优先”；或把评分维度改成按岗位族选择，并把非技术岗位模板列为 out of scope（范围外）。

**[Done-ness clarity / Downstream usability] — 冲突处理模式与三态生命周期模型没有明确关系（§3, §4.2 FR-11, §4.4 FR-21/FR-22, §4.5 FR-26）**

术语表和 FR-26 都规定会话状态只有“进行中、待生成报告、已完成”，但 FR-11 和 FR-22 又引入“冲突处理模式”，并规定它会阻塞继续模拟和报告生成。现在无法判断冲突处理是第四个状态、进行中的子状态，还是独立 flag（标记）。

Fix: 增加一个小型状态模型：生命周期状态仍是三态，冲突处理作为 `blocking_issue=fact_conflict` 的正交标记；列出允许动作和解除条件。

**[Substance over theater] — 隐私与模型边界不足以驱动架构（§4.5 FR-23, §7.1 NFR-1/NFR-2）**

PRD 规定“不保存 hidden chain-of-thought（隐藏思维链）”和“不得在未确认的情况下写入公开位置或外部服务”，但没有定义模型是否本地、哪些字段会发给外部 LLM（大语言模型）、确认动作是什么、原始回答是否进日志、失败转储是否脱敏。

Fix: 增加“隐私与模型调用契约”：本地存储根目录、可发往模型的最小字段、禁止保存的内容、调试日志脱敏规则、用户确认外发的触发点。

### Medium (3)

**[Decision-readiness / Downstream usability] — 成功指标缺少测量口径和阈值（§8）**

SM-1 到 SM-5 都是方向正确的指标，但“完成率、可执行率、有效率、成功率、可见性”没有分母、采样方式、MVP 达标阈值或失败定义。决策者无法用这些指标判断是否可以发布。

Fix: 为每个 SM 增加“如何测量 + MVP 目标值 + 失败样例”，例如“5 个本地样例会话中至少 4 个能从创建到报告生成无阻塞完成”。

**[Done-ness clarity] — CLI 输入契约带有平台假设（§4.2 FR-7）**

PRD 要求 `Enter` 换行、`Ctrl+Enter` 提交，并保留 `/done`，但本地 CLI 在不同终端、readline/prompt_toolkit（命令行输入库）和 Windows 控制台下行为不同。

Fix: 把“多行输入模式”的最小契约写清楚：默认 `/done` 一定可提交；`Ctrl+Enter` 是增强体验，若终端不支持则不作为 MVP 阻塞。

**[Substance over theater] — 故事库自动写入的事实污染缓解还不够硬（§4.6 FR-27, §4.6 FR-29, §8 SM-C2, §9 R-3）**

FR-27 允许简历自动抽取项目档案后直接进入故事库，FR-29 允许故事卡片直接保存且无需二次确认。虽然有冲突检测和来源追溯，但“先写入、后纠正”仍可能污染故事库默认视图。

Fix: 不必增加复杂审批流；最小修补是给自动生成内容加 `unreviewed`（未核对）状态或默认标记，并规定只有用户编辑确认后才进入“可信故事卡片”视图。

### Low (2)

**[Scope honesty] — 假设索引不可回溯（frontmatter, §11, `.memlog.md`）**

文档标记为 fast-path-with-assumptions（带假设的快速路径），memlog 也记录了多项决策，但 §11 只是把假设“消化为正文约束”，没有列出假设来源、确认状态或对应正文位置。

Fix: 要么删除 fast-path-with-assumptions 语义；要么把 §11 改成表格：假设、来源、确认状态、落入的 FR/章节。

**[Scope honesty] — “无阻塞开放问题”表述过绝对（§10）**

PRD 的确没有阻塞 PRD 阅读的问题，但对架构和故事拆分来说，CLI 输入、状态恢复异常、故事库展示仍会影响实现拆分。

Fix: 改成“无阻塞产品方向的问题；以下为 UX/架构必须承接的非阻塞细化项”。

## Mechanical notes（机械性检查）

- FR-1 到 FR-30 编号连续，未发现重复。
- UJ-1 到 UJ-5 都有命名主角“林同学”，符合用户旅程要求。
- SM-1 到 SM-5 引用的 FR 编号存在；但 SM 没有测量口径。
- 术语表基本覆盖正文核心名词；“冲突处理模式”建议加入术语表，避免和“三态会话状态”混淆。
- `addendum.md` 明确当前仓库代码不是既有产品事实，这避免了 brownfield（棕地项目）误读。

## Reviewer files（审计文件）

- `review-rubric.md`
