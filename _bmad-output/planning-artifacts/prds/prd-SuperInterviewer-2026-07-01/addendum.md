# Addendum：SuperInterviewer PRD 补充材料

## 1. 本次运行说明

- 本仓库没有 `_bmad` 目录，无法使用 `bmad-prd` 默认的 `resolve_customization.py` 与 `memlog.py` 脚本。
- 因此本次按 `bmad-prd` 默认配置创建规划产物，路径为 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/`。
- PRD 状态保持为 `draft`，因为仍需最终审阅与后续 UX/架构细化；产品形态、MVP 边界和输入格式已在正文确认。
- 当前仓库代码是一个航空客服 Agent 示例，不是模拟面试产品实现；本 PRD 不把该示例代码视为既有产品事实。

## 2. 外部观察

- Yoodli 类产品说明了“模拟面试 + 转写 + 反馈 + 趋势分析”是用户能理解的训练体验，但 SuperInterviewer v1 不应先追视频和表达体态分析，而应先做好简历岗位组合、考点进展和故事库。参考：[Tech & Learning 对 Yoodli 的介绍](https://www.techlearning.com/how-to/what-is-yoodli-how-to-use-it-to-teach-public-speaking)。
- Conversate 论文强调 Dialogic Feedback（对话式反馈），也就是用户可以围绕反馈继续互动，而不是只收到一次性报告。这支持 PRD 中“继续追问”和“重复回答”的下一步动作。参考：[Conversate: Supporting Reflective Learning in Interview Practice Through Interactive Simulation and Dialogic Feedback](https://arxiv.org/abs/2410.05570)。
- Zara 论文说明 LLM（大语言模型）可以用于个性化练习面试、结构化反馈和候选人支持，但本产品不应把练习反馈扩大成招聘决策。参考：[Zara: An LLM-based Candidate Interview Feedback System](https://arxiv.org/abs/2507.02869)。
- EZInterviewer 论文强调模拟面试生成需要理解简历和岗位描述，这支持“简历岗位组合”作为会话入口。参考：[EZInterviewer: To Improve Job Interview Performance with Mock Interview Generator](https://arxiv.org/abs/2301.00972)。

## 3. Agent 产品边界

用户判断“应该是一个 Agent”是合理的，但 v1 不需要把产品设计成多个可见 Agent。最小可用边界是一个面试教练 Agent，内部承担以下职责：

- 维护当前会话状态。
- 根据简历岗位组合生成考点分布。
- 出题与追问。
- 对回答做结构化点评。
- 刷新考点进展。
- 推荐下一步动作。
- 从会话中沉淀故事库。

这些职责可以后续在架构阶段拆分，但 PRD 阶段不要求提前拆成多个服务、多个模型或复杂编排。

## 4. 可延后讨论的设计问题

- 是否需要专门的“故事库编辑器”。
- 是否需要把考点进展做成图形化看板。
- 是否需要岗位类型模板，例如技术岗、产品岗、运营岗。
- 是否需要会话报告导出为独立 Markdown/PDF 文件。

## 5. 已确认的取舍

- CLI 菜单采用状态感知菜单，而不是固定全量菜单或纯命令模式。
- 无有效内容时 `/exit` 后仍保留最小会话，并进入“待生成报告”，报告生成时标记“样本不足”。
- 持久化协议采用事件日志 + 状态快照 + Markdown 产物。
- 考点生成采用“五维能力框架 + 简历岗位动态考点”：五维是上层评分框架，具体考点从简历和岗位生成。
- 报告采用“摘要 + 每题详情 + 附录式追溯”，兼顾快速复习和完整证据。
- 冲突处理采用严格阻塞事实冲突：冲突可先点评，但未解决前不能继续模拟或生成报告。
- 故事库采用项目档案 + 主题故事卡片 + 追溯/变更日志。
- 人设只影响风格，不影响评分标准，保证不同会话分数可比。
