# Code Re-Review — Story 6-1: SkillLoader 加载与 SkillContract 版本/输入输出 schema/allowed_agents 强制校验

> 类型：修复后复审（只读）。除本报告外未修改任何文件。
> 工作区：`D:\Code\SuperInterviewer`
> Story：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
> 原审计报告：`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md`
> 修复报告：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md`
> 复审时间：2026-07-04 19:53
> 证据格式：`file_path:line_number`

## Verdict：PASS

## Done Eligibility：YES

只有在本复审报告保持 `PASS` 且 `Done Eligibility：YES` 时，才允许进入后续 `status-registration-only` 状态登记。本轮复审没有修改 Story、`sprint-status.yaml`、`story-index.md` 或 ledger。

---

## Resolved Findings

### 原 P0/P1

- 原审计报告未登记 P0：`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md:20`、`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md:22`
- 原审计报告未登记 P1：`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md:26`、`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md:28`
- 修复报告同样声明 P0/P1 均为无：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:15`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:17`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:18`

结论：无原 P0/P1 需要修复；本轮复审未发现隐藏的 P0/P1 遗留。

### P2-3：重复 `skill_id` 静默取首个

状态：RESOLVED。

- 原审计将该项列为 `fix-before-next-story`：`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md:43`、`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md:61`
- 修复报告声明 `SkillLoader.load` 会收集同一 `skill_id` 的全部匹配契约，匹配数超过 1 时抛 `SkillContractIncompleteError`：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:30`
- 当前实现先收集全部匹配项：`superinterviewer/skills/loader.py:30`
- 当前实现对重复匹配抛配置错误：`superinterviewer/skills/loader.py:33`、`superinterviewer/skills/loader.py:34`
- 当前实现只有通过重复检查后才继续缺字段与版本校验：`superinterviewer/skills/loader.py:36`、`superinterviewer/skills/loader.py:37`、`superinterviewer/skills/loader.py:41`

结论：原先“按排序静默取首个”的风险已在共享入口处修复。

### P2-3 新增测试有效性

状态：PASS。

- 新增测试方法覆盖重复 `skill_id` 场景：`tests/test_skill_loader.py:97`
- 测试用两个不同 registry 文件复制同一契约内容：`tests/test_skill_loader.py:102`、`tests/test_skill_loader.py:103`
- 测试断言重复 `skill_id` 必须抛 `SkillContractIncompleteError`：`tests/test_skill_loader.py:107`、`tests/test_skill_loader.py:108`
- 修复报告记录该测试修复前失败于 `SkillContractIncompleteError not raised`，修复后通过：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:47`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:48`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:49`

结论：如果旧行为复现为“重复 `skill_id` 仍返回首个匹配”，该测试会失败。

### P2-4：默认注册目录语义留白

状态：RESOLVED_FOR_6_1。

- 原审计将该项列为 `fix-before-next-story`：`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md:47`、`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md:62`
- 修复报告声明当前 Story 允许的最小边界为：6-1 默认目录只代表本地 fake registry，6-3~6-9 在生产注册目录落地前必须显式传入 `registry_dir`：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:31`
- 当前代码在默认目录常量旁记录同一语义：`superinterviewer/skills/loader.py:15`
- 当前默认目录仍保持本地 fake registry：`superinterviewer/skills/loader.py:16`
- `SkillLoader.__init__` 仍支持调用方显式注入 `registry_dir`：`superinterviewer/skills/loader.py:21`、`superinterviewer/skills/loader.py:23`

结论：6-1 范围内的 registry 语义已明确；没有引入新的 P0/P1。下游真实 Skill 内容 Story 仍需按该约定显式传入或正式落地生产注册目录。

---

## New Findings

无新的 P0/P1。

无需要本轮修复的新问题。

非阻断残留项保持原处置：

- P2-1 `valid_contract.json` 死 fixture：继续 `defer`，证据 `_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:35`
- P2-2 `story-index.md` 状态快照滞后：继续 `fix-during-status-registration`，证据 `_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:36`
- P2-5 测试写法清洁度：继续 `defer`，证据 `_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:37`

---

## Story / Status / Ledger Check

- Story 当前仍为 `review`：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:7`
- `sprint-status.yaml` 当前仍为 `review`，未提前 done：`_bmad-output/implementation-artifacts/sprint-status.yaml:73`
- `story-index.md` 仍为滞后投影，6-1 仍显示 `ready-for-dev`：`_bmad-output/implementation-artifacts/stories/story-index.md:56`
- `story-index.md` 计数仍未包含 6-1 的 review/done 状态：`_bmad-output/implementation-artifacts/stories/story-index.md:13`、`_bmad-output/implementation-artifacts/stories/story-index.md:14`、`_bmad-output/implementation-artifacts/stories/story-index.md:116`
- ledger 要求后续每个 Story 的 review / done registration 先读台账：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:9`
- `PROCESS-GATE-ALL` 每次 done registration 都必须检查：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:12`
- 如果触发时机已到且缺证据，不得无条件登记 done：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:19`、`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:20`
- Story Dev Agent Record 存在：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:110`
- Story Context Reference 覆盖 Story / Sprint / Preflight：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:112`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:114`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:115`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:116`
- Story Debug Log 覆盖预检、红绿阶段、全量测试、LSP、diff check 与 LOC：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:124`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:127`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:128`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:134`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:135`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:136`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:138`
- Story Completion Notes 记录 loader/enforcer 边界、不触碰 runtime/storage/tools/agents、Story Issue IDs 与 ledger 建议：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:140`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:142`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:146`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:147`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:149`
- Story File List 存在并列出 12 个路径：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:151`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:153`、`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:164`
- 本轮实测 File List 12 个声明路径全部存在。
- 修复报告声明未修改 Story 状态、`sprint-status.yaml`、`story-index.md`、`phase-issue-ledger.md`：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:64`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:67`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:68`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:69`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:70`

---

## Test Evidence

本轮复审实跑：

- `python -B -m unittest tests.test_skill_loader.SkillLoaderTests.test_load_skill_contract_when_skill_id_is_duplicated_raises_config_error -v`：`Ran 1 test` / `OK`
- `python -B -m unittest tests.test_skill_loader -v`：`Ran 9 tests` / `OK`
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：`Ran 142 tests` / `OK`
- `python -B -m superinterviewer.contracts.validate`：`"ok": true`
- `git diff --check -- superinterviewer/skills/loader.py tests/test_skill_loader.py`：退出码 0，仅 LF/CRLF warning，无 whitespace error

与修复报告测试证据一致：

- focused duplicate test 修复前失败、修复后通过：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:47`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:48`、`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:49`
- `tests.test_skill_loader` 9/9：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:50`
- 全量 unittest 142/142：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:51`
- contract validate `ok: true`：`_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md:52`

---

## Review Layers

- Blind Hunter：无 P0/P1；确认 duplicate 修复和测试能覆盖旧行为回归。
- Edge Case Hunter：无 P0/P1；确认 P2-3 代码路径、P2-4 边界说明和新增测试有效。
- Acceptance Auditor：无 P0/P1；建议 `Done Eligibility：YES`；确认 Story 和 `sprint-status.yaml` 仍为 `review`。

---

## Status Registration Handoff

- Story Key：`6-1-skill-loader-and-enforcement`
- Verdict：`PASS`
- Done Eligibility：`YES`
- P0 Count：0
- P1 Count：0
- New P0/P1 Count：0
- Resolved Items：P2-3、P2-4
- Remaining Non-blocking P2：P2-1 `defer`、P2-2 `fix-during-status-registration`、P2-5 `defer`
- Allowed Status Transition：review -> done
- Allowed Next Step：进入单独的 `status-registration-only`
- Required During Status Registration：引用 `PHASE-ISSUE-001` 证据标准，并同步 `story-index.md` 的 6-1 状态；不得在本复审步骤提前改为 done。

结论：本 Story 可进入状态登记；只有状态登记步骤完成后，才应把 Story / sprint / index 推进到 done。
