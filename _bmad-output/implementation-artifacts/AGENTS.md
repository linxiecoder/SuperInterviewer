# Implementation Artifacts Rules

## 范围

本目录保存 implementation artifacts（实现产物）：Story、sprint 状态、preflight（执行前检查）、code review（代码审计）、fix report（修复报告）、status report（状态报告）和 phase issue ledger（阶段问题台账）。

这些文件是执行证据，不是长期项目文档。长期规则必须沉淀到正式项目文档、架构文档或代码契约，不能只停留在某个 Story 或 audit 里。

## Where To Look

| 任务 | 位置 | 备注 |
| --- | --- | --- |
| 判断 Story 当前状态 | `stories/<story-id>.md` + `sprint-status.yaml` | 必须双向核对 |
| 查执行索引 | `stories/story-index.md` | 只能作为投影索引 |
| 查阶段问题 | `audits/phase/phase-issue-ledger.md` | 状态登记前必读 |
| 查审计结论 | `audits/code-review/` | 取最新相关 review/re-review |
| 查登记证据 | `audits/status/` | 写明 before/after 状态 |
| 查修复证据 | `audits/fixes/` | 区分 code-fix 和 no-fix repair |

## 状态判断

不要只看 `story-index.md` 或 `sprint-status.yaml` 下结论。必须交叉核对 Story 正文、sprint 状态、最新 review/re-review/status report、ledger 和真实产物。

`PASS` + `Done Eligibility: YES` 不自动等于可以登记 done；如果存在当前 Story 命中的未处置 P0/P1，或用户要求的 live 前提不一致，必须阻塞登记。

`CONDITIONAL_GO` 不是硬停；先做 issue 来源、阶段和范围 triage（分诊）。只有 `NO_GO` 或真实越权 blocker（阻断项）才停止执行。

## 授权模式

`status-registration-only` 只允许修改 Story、`sprint-status.yaml`、`story-index.md`、ledger 和 status report 中被本次授权覆盖的部分。

`read-only audit` 不修改文件。若需要产出报告，必须先确认用户允许写报告文件。

登记前必须列清所有 P2 disposition（P2 处置结论）：本次修复、延后、非阻塞、已由前置产物覆盖，或不属于当前 Story。

## 写入规则

写 Story/audit/status 时保留原始状态词：`GO`、`CONDITIONAL_GO`、`NO_GO`、`PASS`、`FAIL`、`Done Eligibility`、`P2 Disposition`。

中文文件读取和写入统一使用 UTF-8。不要用编码异常作为状态判断依据。
