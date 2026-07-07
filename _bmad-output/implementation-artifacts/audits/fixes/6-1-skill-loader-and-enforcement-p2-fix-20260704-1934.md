# Story 6-1 P2 阻塞项修复报告：SkillLoader 注册唯一性与默认注册目录语义

## Result

Result：READY_FOR_RE_REVIEW

## Story Key

`6-1-skill-loader-and-enforcement`

## Review Report Used

`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-review-20260704-1911.md`

## Fixed P0/P1 List

- P0：无。
- P1：无。

## P2 Reviewed

- P2-1：`valid_contract.json` 死 fixture，分类 `defer`，本轮不处理。
- P2-2：`story-index.md` 状态快照滞后，分类 `fix-during-status-registration`，本轮不处理。
- P2-3：`SkillLoader.load` 未检测重复 `skill_id`，分类 `fix-before-next-story`。
- P2-4：`DEFAULT_REGISTRY_DIR` 与真实 Skill 注册路径关系留白，分类 `fix-before-next-story`。
- P2-5：测试 `TestCase()` 裸实例化写法气味，分类 `defer`，本轮不处理。

## P2 Fixed With Reason

- P2-3：已修复。`SkillLoader.load` 现在会收集同一 `skill_id` 的全部匹配契约；如果匹配数超过 1，抛出 `SkillContractIncompleteError(skill_id, ("duplicate skill_id",))`，不再按文件名排序静默取首个。
- P2-4：已修复到当前 Story 允许的最小边界。`DEFAULT_REGISTRY_DIR` 旁已明确注释：6-1 默认目录只代表本地 fake registry；6-3~6-9 真实 Skill 内容 Story 在生产注册目录落地前必须显式传入 `registry_dir`。

## Remaining P2

- P2-1：`defer`，可在 wave closeout 或清洁轮处理。
- P2-2：`fix-during-status-registration`，后续状态登记阶段同步 `story-index.md` 到 `done`。
- P2-5：`defer`，测试写法清洁度问题，可后续处理。

## Files Changed

- `superinterviewer/skills/loader.py`
- `tests/test_skill_loader.py`
- `_bmad-output/implementation-artifacts/audits/fixes/6-1-skill-loader-and-enforcement-p2-fix-20260704-1934.md`

## Tests Run

- `python -B -m unittest tests.test_skill_loader.SkillLoaderTests.test_load_skill_contract_when_skill_id_is_duplicated_raises_config_error -v`
  - 修复前：失败于 `AssertionError: SkillContractIncompleteError not raised`。
  - 修复后：通过，`Ran 1 test ... OK`。
- `python -B -m unittest tests.test_skill_loader -v`：通过，`Ran 9 tests ... OK`。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：通过，`Ran 142 tests ... OK`。
- `python -B -m superinterviewer.contracts.validate`：通过，`ok: true`。
- `python -B -m compileall superinterviewer/skills tests/test_skill_loader.py -q`：通过。
- `python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\skills\loader.py tests\test_skill_loader.py`：通过，`no violations in 2 file(s)`。
- `git diff --check -- superinterviewer/skills/loader.py tests/test_skill_loader.py`：通过；仅 Git 报告 LF/CRLF warning，无 whitespace error。

## Validation Evidence

- 新增测试构造两个 registry JSON 文件 `a.json` / `b.json`，二者均声明 `fixture_skill_v1`，覆盖重复 `skill_id` 场景。
- `SkillLoader.load("fixture_skill_v1")` 对重复注册表不再返回首个契约，而是抛出配置错误。
- 默认注册目录语义已在代码常量处就地说明，不新增配置层，不改变 6-1 fake harness 默认行为。
- 纯代码行数：`superinterviewer/skills/loader.py=58`，`tests/test_skill_loader.py=134`，均低于 250 上限。

## Scope Boundaries Checked

- 本轮只修复 6-1 review 中 P2-3 / P2-4 的 `fix-before-next-story` 阻塞项。
- 未修改 Story 状态。
- 未修改 `sprint-status.yaml`。
- 未修改 `story-index.md`。
- 未修改 `phase-issue-ledger.md`。
- 未改写原 review 报告。
- 未 push。

## Next Step

Next Step：run bmad-code-review re-review 或重新执行 6-1 status-registration-only-with-code-commit。
