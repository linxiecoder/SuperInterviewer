深入分析:7-2 失败根因

结论先行

dev 给出的 BLOCKED_UPSTREAM_RUNTIME_GAP 分类成立——这确实是两个真实的 Runtime(1-5)行为缺口,不是预检问题,也不是 CLI 接线问题。但 dev 的诊断在**"无活跃模拟"这一点上描述不够精确**(把测试夹具的伪装行为当成了 Runtime 真实行为),而且遗漏了能更强证明"1-5 漏实现"的契约层证据。下面逐条拆解。

---
缺口一:blocking_issue=fact_conflict 不可达(主因,证据最强)

这是一个契约已定义、状态机已实现、设计文档已规定、但 Runtime 编排漏掉一整步的缺口。完整证据链:

① 契约层(0-2,已 done)合法
events.schema.json:26,84,175 把 conflict_detected 列为合法事件类型,且 test_domain_event_contract.py:24,38,56 锁定了它的 payload(conflict_id/evidence/options/impact_summary/draft_id/review_id)。

② 状态机(2-2,已 done)已实现其状态效应
state_rebuilder.py:144-147:
case "conflict_detected":
    state["blocking_issue"] = "fact_conflict"
case "conflict_resolved":
    state["blocking_issue"] = None
test_event_store_replay_rebuild.py:223 已覆盖"重放 conflict_detected → blocking_issue=fact_conflict"。所以只要事件流里出现 conflict_detected,状态就能到 fact_conflict——状态机这一侧没有缺口。

③ 设计文档明确规定由 Runtime 提交
- mvp_execution_design.md:573:"若存在事实冲突,Runtime 提交 conflict_detected 并设置 blocking_issue=fact_conflict。"
- system-design-v1.md:121、contraction.md:567,600、控制矩阵 C-20(control_matrix.md:45/p1_p2_fix_plan.md:103)都写明:"ConflictAgent 返回 AgentDraft(conflict),经 Reviewer 审查后由 Runtime 提交 conflict_detected 并设置 blocking_issue。"
- 6-7 Skill Story(6-7-skill-content-fact-conflict-v1.md:18-19,86)更明确:"冲突检测与点评并行产出……Runtime 负责在 feedback_generated 之后再提交 conflict_detected","blocking_issue=fact_conflict 由 Runtime 在收到经审查通过的 conflict_detected 后设置","Skill 绝不能自己设置 blocking_issue"。

④ 但 Runtime 实现里完全没有这一步
- runtime_support.py:43-56 的 _event_type 映射:output_type="conflict" → "conflict_resolved",根本没有 conflict_detected 的映射。
- runtime.py:145-150 _handle_submit_answer:submit_answer 闭环只跑 EvaluatorAgent(output_type="feedback" → feedback_generated),从不调用 ConflictAgent。
- runtime.py:199-200 _task:ConflictAgent 只在 conflict_resolution_candidate(用户主动 /resolve_conflict)时被调用,且产出 conflict_resolved——这是清除冲突,不是设置冲突。

结论:Runtime 的 10 步编排里漏掉了"feedback_generated 后编排 ConflictAgent 检测冲突并提交 conflict_detected"这一步。没有任何命令序列能产出 conflict_detected 事件,因此 blocking_issue=fact_conflict 永远不可达,state_guard.py:52-59 里针对 fact_conflict 的 BLOCKED 分支成了死代码。dev 这一点的判断完全正确。

---
缺口二:"无活跃模拟"(lifecycle_state=None)不可达(次因,dev 描述有偏差)

- fake_runtime.py:86-106 _no_active():lifecycle_state=None、session_id=None、state_decision=ReadOnly、message="当前没有活跃模拟。"(7-1 已 done 且通过 schema 校验)。
- renderer.py:50-53:对 lifecycle_state 的 case None 分支渲染"开始新模拟"+view_history/view_story_library/exit,这是 FR-8 五状态之一。

② 真实 Runtime 永远产不出 lifecycle_state=None
runtime.py:229-239 _view 的 "lifecycle_state": state.lifecycle_state——永远从 state 取。而 state 来源(runtime.py:77-82 evaluate_state):
- create_session_candidate → _InitialSessionState,其 lifecycle_state="in_progress"(runtime.py:49);
- 其他命令 → memory.read_state(session_id)。

state_rebuilder.py:94-113 _initial_state 也是 "in_progress"。Runtime 的所有 state 路径都落在三态之一,没有 None。

③ dev 描述的偏差在这里
dev 报告说:"创建会话前 /menu 返回 lifecycle_state=in_progress、blocking_issue=None"。但这其实不是 Runtime 的真实行为,而是测试夹具的伪装:

dev 的探针用的是 runtime_for(test_runtime_real_eventstore.py:95-106),它注入的 memory 是测试夹具 RealStoreMemoryAdapter(test_runtime_real_eventstore.py:37-54):
def read_state(self, session_id: str) -> SessionStateSnapshot:
    try:
而真实 MemoryReadAdapter.read_state(memory_read_adapter.py:122-125)→ rebuild_session_state(read_events_for_session(...)),会话不存在时:read_events_for_session 抛 SessionNotFoundError,或事件流为空时 state_rebuilder.py:50-52 抛 StateReplayError("events", "event stream must contain at least one DomainEvent")。Runtime 的 evaluate_state(runtime.py:77-82)没有 try/except 处理,会直接崩溃。

所以真实情况比 dev 描述的更糟:用真实 adapter,Runtime 在无会话时不是返回 in_progress,而是抛错崩溃;用测试夹具,才被伪装成 in_progress。无论哪种,Runtime 都产不出 lifecycle_state=None 的"无活跃模拟"视图——结论不变,但 dev 的证据描述把夹具行为误当成了 Runtime 行为,诊断不够干净。

▎ 注:dev 用 runtime_for 是合理的——7-2 不该自建真实 adapter(会触 storage/context 边界)。问题只是诊断文字应区分"夹具伪装"与"Runtime 真实行为"。

---
为什么这一定是 Runtime 缺口,而非 CLI 接线或预检问题

维度: CLI 接线是否失败?
结论: 否阶段用真实命令序列驱动时发现推断不成立,这正是 dev 该做的事——按规则分类为 BLOCKED_UPSTREAM_RUNTIME_GAP 并停止,完全合规。

---
dev 处理方式的合规性评估

对照提示词规则,dev 的收尾基本合规:

- ✅ 完成 Task 1 骨架 + 可达路径验证后停止(规则允许)
- ✅ 未将 Story/sprint 推到 review,保持 in-progress(Story:7, sprint:86)
- ✅ 用只读探针记录缺口,未新增永久失败测试冒充待办
- ✅ 记录了已完成任务、已运行测试、建议 follow-up
- ✅ PHASE-ISSUE-001 分类为 DEFERRED_NON_BLOCKING 正确(它只阻塞 done-registration)

两处可改进:
1. "无活跃模拟"诊断把夹具伪装当成 Runtime 行为,应修正为"真实 adapter 会抛 SessionNotFoundError/StateReplayError,Runtime 无 try/except;夹具伪装成 in_progress;两者都产不出 None 视图"。
2. 缺口一的诊断没引契约层证据(events.schema.json + state_rebuilder.py:144 + mvp_execution_design.md:573 + C-20),否则更能锁定"1-5 漏实现"而非"7-2 误判"。

---
Unblock 的真正路径(需新 Story,不能在 7-2 内修)

这两个缺口都需在 Runtime 层修,且当前没有任何 Story 对其负责——这是 Story 分解的遗漏:

1. conflict_detected 编排缺口:1-5 的 10 步闭环只覆盖"创建→回答→点评→结束→报告"主线,conflict_detected 不在 1-5 测试事件序列里(1-5 测试只断言 session_created/answer_submitted/feedback_generated/session_ended/report_generated)。6-7(ConflictAgent Skill)即使 done 也只产 Skill 内容,不负责 Runtime 编排。需要一个 Runtime follow-up Story:在 _handle_submit_answer/_handle_reviewed_agent 里增加 ConflictAgent 冲突检测步,经 Reviewer 审查后提交 conflict_detected(并扩展 _event_type 映射 + _conflict_detected_payload)。
2. "无活跃模拟"视图缺口:需要 Runtime/Memory 定义"会话不存在"的只读视图语义——Runtime 捕获 SessionNotFoundError 并渲染 lifecycle_state=None 的 CliViewModel,或 _view 支持 None 状态。这也应是一个独立 follow-up。

两个 follow-up 完成后,7-2 的 Task 2-6 才能恢复,AC3 五状态才能全部真实闭合。

---
一句话总结

失败根因是 1-5 Runtime 漏了两段编排——conflict_detected 事件提交步(契约/状态机/设计文档三重规定但未实现)和"无活跃模拟"只读视图语义——导致 AC3 的五状态里有两态(fact_conflict、无活跃模拟)在真实命令序列下不可达;7-2 禁止改 runtime.py、禁止 CLI workaround,故 BLOCKED_UPSTREAM_RUNTIME_GAP 分类正确,dev 的停止时机与收尾合规,仅需修正"无活跃模拟"诊断中把测试夹具伪装当 Runtime 行为的描述偏差。