---
re_review_for: 4-1-tool-router-and-policy-engine
re_review_of: _bmad-output/implementation-artifacts/audits/code-review/4-1-tool-router-and-policy-engine-review-20260707-2143.md
fix_report: _bmad-output/implementation-artifacts/audits/fixes/4-1-tool-router-and-policy-engine-fix-20260707-2203.md
audit_mode: read-only
created: 2026-07-07 22:30
auditor: bmad-code-review
workspace: D:\Code\SuperInterviewer
baseline_commit: 94d6e38bf77018deb7433985250f86fdae528d5a
---

# Story 4-1 Re-Review（ToolRouter + ToolPolicyEngine — P1-1 修复复审）

> 本次复审为只读。除创建本报告文件外，未修改任何代码、schema、fixture、测试、Story 正文、台账、`sprint-status.yaml`、`story-index.md` 或其他审计文件。回归验证脚本写入系统临时目录（项目外），未触碰项目任何文件。
> 所有证据格式为 `file_path:line_number`。

---

## Verdict：PASS

## Done Eligibility：YES

## Allowed Status Transition：review -> done

---

## 0. 结论速览

| 项 | 值 |
| --- | --- |
| Story | `4-1-tool-router-and-policy-engine` |
| 原审计 Verdict | `CHANGES_REQUESTED`（P1-1 未修复）|
| 原审计 P0/P1 | P0=0，P1=1（P1-1）|
| 本复审 Verdict | `PASS` |
| P1-1 修复 | 真实修复（schema 合规 object）|
| 回归测试有效性 | 经实证：还原为字符串 error 时 `error_code` 断言失败 |
| 新增 P0/P1 | 无 |
| sprint-status.yaml | `review`（未提前 `done`）|
| 测试证据 | 聚焦 11/11；全量 247/247；`contracts.validate` ok=True（32 fixtures）；`compileall` clean |
| 是否允许状态进入 done | **是** |

原审计唯一阻塞项 P1-1 已真实修复且经实证验证；未引入新 P0/P1；Story File List / Dev Agent Record / 测试证据完整；`sprint-status.yaml` 仍为 `review`。允许进入 `done` 状态登记。

---

## 1. Resolved Findings（原 P0/P1 逐项核对）

### P1-1：`ToolResult.error` 字段类型违反 0-5 schema 契约（FA-INV-08 绑定）— RESOLVED

**原问题**（`4-1-...-review-20260707-2143.md:56-68`）：`ToolRouter.execute` 合成的 `denied`/`error` `ToolResult.error` 写成字符串（如 `"allowlist_miss"`、`"native_tool_error"`），违反 `tool.schema.json` `error=object|null` 约束。

**修复核对**：

1. **代码修复**：`superinterviewer/tools/router.py:83` 现为 `"error": {"code": error},`（object 形态）。所有 `denied`/`error` 路径均经 `_base_result`（`router.py:73-86`）合成，统一为 object error：
   - allowlist miss：`router.py:45` -> `_denied_result` -> `_base_result`
   - policy denied：`router.py:49` -> `_denied_result`
   - adapter 异常：`router.py:54` -> `_error_result`
   - 禁止字段：`router.py:57` -> `_error_result`
   - `invalid_tool_result`：`router.py:59` -> `_error_result`
   - `source_refs_required` 降级：`router.py:61` -> `_denied_result`
   全文件无残留字符串 `error` 字段。
2. **schema 合规性**：`superinterviewer/contracts/tool.schema.json:167-172` 规定 `error` 为 `{"type": ["object", "null"]}`，无 `required` 内部属性、无 `additionalProperties:false`。`{"code": "allowlist_miss"}` 满足 object 约束。✓
3. **ok 路径未受影响**：`superinterviewer/tools/native_adapter.py:57` 仍为 `"error": None`（null，合规）。✓
4. **测试断言更新**：`tests/test_tool_router_and_policy_engine.py:63-68` 新增 `error_code` helper（结构化模式匹配，要求 `error` 为 `{"code": <str>}`）；用于 `:101`（allowlist_miss）与 `:178`（native_tool_error）两条合成结果路径断言。
5. **原审计 Required Fixes 覆盖**（`4-1-...-review-20260707-2143.md:224-233`）：
   - 第 1 条（`_base_result` 改 object，方案 A）：完成。✓
   - 第 2 条（更新受影响测试断言）：完成。✓
   - 第 3 条（顺带处理 P2-7，可选）：未做（P2-7 保持 `defer`，见第 7 节）。可选项，不阻塞。
   - 第 4 条（建议：至少一个 `denied`/`error` 结果断言 `error` 类型合规）：完成（2 条路径）。✓
   - 第 5 条（回归测试）：完成（见第 2 节）。✓

**判定**：**P1-1 RESOLVED**。

---

## 2. 新增测试是否会在问题复现时失败（实证核对）

要求：若把修复还原（`error` 退回字符串），新增测试必须失败。

**实证方法**：在系统临时目录（项目外，只读约束内）编写脚本，对真实 `ToolRouter` 在内存中将 `_base_result` 还原为字符串 `error` 形态，运行 allowlist_miss 与 adapter error 两条路径，调用与测试一致的 `error_code` 断言。

**结果**：
- 当前（修复后，object error）：A1 allowlist_miss / A2 adapter_error -> `[PASS]`（`error_code` 正确返回 code）。
- 还原（字符串 error，复现原 P1-1）：B1 allowlist_miss / B2 adapter_error -> `[CAUGHT-REGRESSION]`（`error_code` 抛 `AssertionError`：`error must be an object with code, got 'allowlist_miss'` / `'native_tool_error'`）。

**结论**：新增 `error_code` 断言在问题复现时**确实失败**，具备回归防护能力。✓

**机制说明**：`error_code`（`tests/test_tool_router_and_policy_engine.py:63-68`）用 `match result["error"]` + `case {"code": str() as code}`，字符串 `error` 不匹配 mapping 模式，落入 `case invalid:` 调用 `test_case.fail()`。运行期校验器 `validate_tool_result`（`superinterviewer/contracts/tool_validate.py:119-142`）**不检查 `error` 字段类型**（原审计 `4-1-...-review-20260707-2143.md:66` 已指出），故 `error_code` 是该不变量的唯一运行期守护点；实证确认其有效。

**覆盖说明（非阻塞，P2 级）**：`error` 类型断言目前覆盖 2/8 合成结果路径（allowlist_miss、native_tool_error）；其余 6 条路径（scope_invalid、resource_id_mismatch、remote_disabled、caller_not_allowed、source_refs_required、forbidden_field/invalid_result）仅断言 `status`，未断言 `error` 类型。因全部路径共用 `_base_result`（`router.py:73`），任一 `_base_result` 回归均被现有 2 条断言捕获；当前不存在绕过 `_base_result` 的合成路径。此为测试覆盖观察，不阻塞 done。

---

## 3. New Findings（是否引入新 P0/P1）

**新 P0**：无。
**新 P1**：无。

**核对依据**：

1. **下游消费者未受影响**：grep `superinterviewer/**/*.py` 对 `["error"]` / `.error` / `get("error")` / `error == "..."` 的读取——**无命中**。即全代码库无任何消费者把 `ToolResult.error` 当字符串处理。`ToolResult` 的消费者仅：
   - `superinterviewer/runtime/validation_gate.py:126-131`（委托 `validate_tool_result_contract`，不检查 `error` 类型）；
   - `superinterviewer/contracts/validate.py:136-137`（fixture 校验，同样不检查 `error` 类型）。
   string->object 不破坏任何消费者。✓
2. **修复范围收敛**：本次修复仅改 `router.py:83` 一行（string->object）+ 测试 `error_code` helper 与 2 处断言；未触及 `policy_engine.py` / `native_adapter.py` / `errors.py` / schema / fixture。`git status` 确认 `superinterviewer/tools/` 与 `tests/test_tool_router_and_policy_engine.py` 为未跟踪新文件，无对 `runtime`/`storage`/`agents` 的越权改动。
3. **全量回归**：`python -B -m unittest discover -s tests -p "test_*.py" -q` -> 247/247 OK；`contracts.validate` -> `ok=True`（32 fixtures）；`compileall` clean。无回归。✓
4. **边界不变量保持**：`tests/test_tool_router_and_policy_engine.py:209-227` 边界扫描测试仍通过；`tools/*.py` 无 Runtime/Storage import、无事件提交、无 `events.jsonl`/`state.json` 命中。

**新 P2（仅登记，不阻塞）**：无新增。原 P2-1~P2-7 全部按原审计分类保留（见第 7 节）。

---

## 4. Story File List / Dev Agent Record / 测试证据完整性核对

### File List（`4-1-tool-router-and-policy-engine.md:226-235`）

| 列出文件 | git 实际 | 一致 |
| --- | --- | --- |
| `stories/4-1-tool-router-and-policy-engine.md` | M（已修改）| ✓ |
| `sprint-status.yaml` | M | ✓ |
| `superinterviewer/tools/errors.py` | ??（未跟踪）| ✓ |
| `superinterviewer/tools/native_adapter.py` | ?? | ✓ |
| `superinterviewer/tools/policy_engine.py` | ?? | ✓ |
| `superinterviewer/tools/router.py` | ?? | ✓ |
| `tests/test_tool_router_and_policy_engine.py` | ?? | ✓ |
| `audits/fixes/4-1-...-fix-20260707-2203.md` | ?? | ✓ |

8 项全部存在且与 `git status` 一致。✓

### Dev Agent Record（`4-1-tool-router-and-policy-engine.md:156-241`）

- Agent Model Used：GPT-5 Codex（`:160`）。✓
- Conditional Preflight Triage：`CONDITIONAL_GO`，P0/P1 无，P2=`PHASE-ISSUE-009`（`:162-172`）。✓
- Issue Handling Summary：`PHASE-ISSUE-009`/`022`/`001` 处理结论齐全（`:174-179`）。✓
- Preflight Closure Task：caller/sensitive/remote 约束并入 Task 2-5（`:182-185`）。✓
- Review Follow-ups：P1-1 已修复，P0 无，P2 分类保留（`:187-191`）—— 与修复报告一致。✓
- Debug Log References：聚焦 11/11、全量 247/247、`contracts.validate` ok、`compileall`、静态边界扫描、LOC、`git diff --check` 齐全（`:194-212`）。✓
- Completion Notes List：完整（`:214-224`）。✓
- Suggested Ledger Status Changes：`PHASE-ISSUE-009` `RESOLVED_PENDING_REVIEW`、`001` `OPEN`、`022` `RESOLVED`（`:237-241`）。✓
- Change Log：22:03 修复 P1-1 记录（`:153`）。✓

### 测试证据（本复审独立复跑）

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_tool_router_and_policy_engine -v` | 11/11 OK（`ToolRouterPolicyTests` 10 + `ToolLayerBoundaryTests` 1）|
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 247/247 OK |
| `python -B -m superinterviewer.contracts.validate` | `ok=True`，`results=32` fixtures |
| `python -B -m compileall superinterviewer tests -q` | clean |
| 临时回归验证脚本（object vs string error）| A1/A2 PASS；B1/B2 CAUGHT-REGRESSION |

与 Dev Agent Record 声称的 11/11、247/247、`ok=true`、`compileall` clean 一致。✓

---

## 5. sprint-status 核对（不得提前 done）

- `sprint-status.yaml:67`：`4-1-tool-router-and-policy-engine: review`。✓ 仍为 `review`，未提前 `done`。
- Story 正文 `4-1-tool-router-and-policy-engine.md:7`：`Status: review`。✓
- 修复报告 `4-1-...-fix-20260707-2203.md:83`：声明「未把 Story 或 `sprint-status.yaml` 推进到 `done`」。✓ 与实际一致。
- `story-index.md:57`：仍标 `ready-for-dev`（原审计 P2-1，`fix-during-status-registration`，索引投影滞后，不影响真实门禁；Story 正文与 `sprint-status` 已一致为 `review`）。非新问题，不阻塞。

---

## 6. 台账 Issue 复核

- **PHASE-ISSUE-009**（归属 4-1）：P1-1 修复不改变其处理结论；代码证据维度充分（caller/sensitive/remote/allowlist 校验 + 测试，见原审计 `4-1-...-review-20260707-2143.md:192-196`）。建议 `OPEN -> RESOLVED_PENDING_REVIEW`，本复审 PASS 后可在 done 登记阶段回写。产品场景 sensitive 白名单确认仍作为 `defer` P2 跟踪，不阻塞。
- **PHASE-ISSUE-022**（RESOLVED）：本修复未触及 `source_refs_required` 输入边界（`superinterviewer/tools/policy_engine.py:66-67` 仍从 request/spec 读），保持 `RESOLVED`。✓
- **PHASE-ISSUE-001**（PROCESS-GATE-ALL，OPEN）：本复审为 4-1 的 review 证据，结论 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review->done`，满足该门禁对 4-1 的证据标准。建议保持 `OPEN` 供后续逐次引用。

---

## 7. P2 Disposition（沿用原审计，无变化）

| P2 | 分类 | 状态 |
| --- | --- | --- |
| P2-1（story-index 快照滞后）| `fix-during-status-registration` | 保留（仅 status-registration 阶段处理）|
| P2-2（AC5 写入工具覆盖/护栏缺）| `defer` | 保留 |
| P2-3（AC10 不可信上下文无显式测试）| `defer` | 保留 |
| P2-4（默认读工具未端到端测试 + 虚构 path）| `defer` | 保留 |
| P2-5（`resource_ids` 仅校验 `current_session`）| `defer` | 保留 |
| P2-6（`tools/` 缺 `__init__.py`）| `defer` | 保留 |
| P2-7（畸形请求下 `request_id`/`created_at` 可空）| `defer` | 保留（P1-1 修复未顺带处理，可选项）|

> P2-7 备注：`router.py:77,85` 合成结果对缺失 `request_id`/`created_at` 仍回退空串，违反 schema `minLength:1`（`tool.schema.json:136-139,177-180`），但仅在畸形请求下触发（Runtime 预期发送合法 `ToolRequest`），属条件性、与 P1-1 同根因的次要表现，原审计已分类 `defer`，本次保持。非新问题，不阻塞 done。

---

## Status Registration Handoff

- **Story Key**：`4-1-tool-router-and-policy-engine`
- **Re-Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **Allowed Status Transition**：`review -> done`
- **P0 Count**：0
- **P1 Count**：0（P1-1 RESOLVED）
- **New P0/P1**：无
- **Blocking Codes**：无

> 依据硬性规则：P1-1 已修复且无新 P0/P1，`Verdict=PASS`、`Done Eligibility=YES`、`Allowed Status Transition=review->done`。4-1 现已具备进入 `done` 状态登记的条件。状态登记代理可将 `sprint-status.yaml` 与 `story-index.md` 推进至 `done`，并在该阶段顺带处理 P2-1（story-index 快照）与回写 `PHASE-ISSUE-009` 台账状态。

---

## 本次复审未修改声明

本次复审为只读。除创建本报告文件外，未修改任何代码、schema、fixture、测试、Story 正文、台账、`sprint-status.yaml`、`story-index.md` 或其他审计文件。回归验证脚本写入系统临时目录（项目外），未触碰项目任何文件。台账 `PHASE-ISSUE-009` 仍为 `OPEN`（建议 `RESOLVED_PENDING_REVIEW`，待状态登记代理按流程回写）。
