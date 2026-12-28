# PROGRESS.md — 仓库建设与验收进度

## 阶段概览

| 里程碑 | 内容 | 状态 | 证据等级 |
|---|---|---|---|
| **M0 · MVP 标杆闭环 + 双裁判两轮全量审计** | 仓库骨架 + `AGENTS.md` + `verify_handbook.py` + 基础坐标系 + 术语词典 + Q01 + `2606.20683` + 腾讯压缩 + Lab 01 + `HANDOFF_SERVER_LABS.md` | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 1–3 批（Q01–Q04 核心体系收官）** | `Manus` / `OpenAI` / `Anthropic` / `Octop Memory` + `ReAct` 三层验证闭环 + 记忆架构与八大基准全景 + `Q02` / `Q03` / `Q04` + 解锁服务器 Task S2 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1.5 · 第 1 批（存量业务后台 Agent 与长寿控制面）** | `Stripe Minions`（合并 Part 1 + Part 2）+ `Ramp Inspect` + 新高频考题 `Q05` + 4 项新术语（蓝图编排/检查左移与 CI 封顶/沙盒预热写锁/个人令牌防自审） | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1.5 · 第 2 批（模型无关验证控制面与 Anthropic 前传融合）** | 待入库并双裁判验收：`Shopify Dispatch`（安全漏洞挖掘与异构测试 Oracle 控制面，补齐 `Q05` 第 3 条实证链）+ 将 Anthropic 前传（`feature_list.json` / `claude-progress.txt` / `init.sh`）融合进 `anthropic-long-running-harness.md` | `PENDING` | — |
| **M2 · 源码剖析与实验扩展（服务器侧）** | `mini-SWE-agent` / `octop-memory` 真源码剖析 + Lab 02（Planner–Generator–Evaluator 最小闭环） | `PENDING` | — |

## 交接日志

- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.5 第 1 批并通过两轮双独立正交裁判签收**：
    - 新增 [03-industry-cases/stripe-minions-coding-agents.md](03-industry-cases/stripe-minions-coding-agents.md)（合并 Part 1 & Part 2 一手原文，`55.5s` 口播）、[03-industry-cases/ramp-inspect-background-agent.md](03-industry-cases/ramp-inspect-background-agent.md)（`49.7s` 口播）与 [00-interview-questions/Q05-background-agents-and-durable-harness.md](00-interview-questions/Q05-background-agents-and-durable-harness.md)（`57.0s` 口播）；
    - 在 `01-foundations/GLOSSARY.md` 新增 4 项显式概念锚点（`blueprint-orchestration`、`shift-left-verification`、`sandbox-prewarming`、`delegated-auth-pr`），同步更新 `Q01`、`INDEX.md` 与 `README.md`；
    - **第一轮双裁判拦截并全量修补**：补齐零确认沙盒防间接提示词注入篡改 `.github/workflows/**` 与 `CODEOWNERS` 的分支 Rulesets、外置最小权限个人令牌隔离、Multiplayer 逐条仓库 RBAC 鉴权与 `Co-authored-by` 审计、镜像快照前凭据擦除、400 微服务分级预热 FinOps 成本算账、蓝图“外层写死/内层弹性”演进法则、防评审疲劳四项反制指标（7 天回滚/缺陷逃逸/14 天返工/审阅耗时），以及全部口播计数遗漏、中文笔误与工具人话注释；
    - **第二轮双裁判复验签收**：裁判 A（通过，0 P0 / 0 P1）与裁判 B（通过，0 P0 / 0 P1 / 0 回归）双双通过；机械门禁返回 `ALL CHECKS PASSED (0 errors)`（34 显式术语锚点、17 图谱节点、0 孤岛、0 漂移）。
  - **下一步原子动作**：启动 M1.5 第 2 批（`Shopify Dispatch` 安全验证控制面 + 融合 Anthropic 前传进 `anthropic-long-running-harness.md`，顺手补齐 `Q05` 第 3 条实证证据链）。
- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 3 批（记忆架构与八大基准 + Octop Memory + Q03 + Q04，解锁 Task S2）并推送（`10a19f8`）。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 2 批（ReAct 三层验证闭环 + OpenAI + Anthropic）并推送（`a2ac884`）。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 1 批（Manus + Q02 + 3 项术语锚点）并推送（`599a443`）。
- **2026-12-26 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M0 MVP 标杆闭环两轮双独立裁判全量返工与推送（`9fed227`）。
