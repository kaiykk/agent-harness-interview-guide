# PROGRESS.md — 仓库建设与验收进度

## 阶段概览

| 里程碑 | 内容 | 状态 | 证据等级 |
|---|---|---|---|
| **M0 · MVP 标杆闭环 + 双裁判两轮全量审计** | 仓库骨架 + `AGENTS.md` + `verify_handbook.py` + 基础坐标系 + 术语词典 + Q01 + `2606.20683` + 腾讯压缩 + Lab 01 + `HANDOFF_SERVER_LABS.md` | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 1–3 批（Q01–Q04 核心体系收官）** | `Manus` / `OpenAI` / `Anthropic` / `Octop Memory` + `ReAct` 三层验证闭环 + 记忆架构与八大基准全景 + `Q02` / `Q03` / `Q04` + 解锁服务器 Task S2 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1.5 · 第 1 批（存量业务后台 Agent 与长寿控制面）** | `Stripe Minions`（合并 Part 1 + Part 2）+ `Ramp Inspect` + 新高频考题 `Q05` + 4 项新术语 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1.5 · 第 2 批（模型无关验证控制面与 Anthropic 前传合拆）** | `Shopify Dispatch`（安全漏洞挖掘、20%–30% 分区与异构测试 Oracle，补齐 `Q05` 第 3 条实证链）+ 将 Anthropic 前传（2025.11 `feature_list.json` / `claude-progress.txt` / `init.sh`）融合升级进 `anthropic-long-running-harness.md` + 2 项新术语 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M2 · 源码剖析与实验扩展（服务器侧）** | `mini-SWE-agent` / `octop-memory` 真源码剖析 + Lab 02（Planner–Generator–Evaluator 最小闭环） | `PENDING` | — |

## 交接日志

- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.5 第 2 批并通过两轮双独立正交裁判签收（M1.5 全部收官）**：
    - 新增 [03-industry-cases/shopify-dispatch-security-harness.md](03-industry-cases/shopify-dispatch-security-harness.md)（`57.6s` 口播），双向挂载至 `Q01`、`Q04`、`Q05`（`Q05` 现已达成 ≥3 条实证证据链）；
    - 将 Anthropic 2025 年 11 月前传（`Effective harnesses for long-running agents`）有机融合升级进 [03-industry-cases/anthropic-long-running-harness.md](03-industry-cases/anthropic-long-running-harness.md)（`56.3s` 口播），按 `One Home Per Fact` 形成 4 阶段跨三代模型完整演进弧；
    - 在 `01-foundations/GLOSSARY.md` 新增 2 项显式概念锚点（`context-partitioning`、`cross-model-verification`），同步更新 `Q04`、`Q05`、`INDEX.md` 与 `README.md`；
    - **第一轮双裁判拦截并全量修补**：精准拆清 Anthropic 前传（`Opus 4.5` 裸跑压缩烂尾）与续篇回顾（`Sonnet 4.5` 上下文焦虑需 Context Reset）的跨篇模型归属；补齐 Shopify 验证器 AST 防打桩作弊静态门禁、三桶分流（`已证实 / 已证伪 / 无法定论转人工`）防静默假阴性、增量扫描持久化文档/分区定期全量重建、`300+ 有效安全发现` 精准口径、`feature_list.json` 需求演进修订流，以及 `Model 层单测 / 测试打桩` 术语消歧；
    - **第二轮双裁判复验签收**：裁判 A（通过，0 P0 / 0 P1）与裁判 B（通过，0 P0 / 0 P1 / 0 回归）双双通过；机械门禁返回 `ALL CHECKS PASSED (0 errors)`（36 显式术语锚点、18 图谱节点、14 段口播、0 孤岛、0 漂移）。
  - **下一步原子动作**：① 启动第 4 环真人模拟面试压测（围绕 Q01–Q05 做高职级连环追问与口播验收）；② 服务器侧按 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md) 开分支启动 M2（Task S1 `mini-SWE-agent`、Task S2 `octop-memory`、Task S3 `Lab 02`）；③ 若用户粘贴 Coinbase `Pain2PR` 原文，可随时按同等双裁判流程增量入库。
- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1.5 第 1 批（Stripe Minions + Ramp Inspect + Q05 + 4 项术语）并推送（`52fee0d`）。
- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 3 批（记忆架构与八大基准 + Octop Memory + Q03 + Q04，解锁 Task S2）并推送（`10a19f8`）。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 2 批（ReAct 三层验证闭环 + OpenAI + Anthropic）并推送（`a2ac884`）。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 1 批（Manus + Q02 + 3 项术语锚点）并推送（`599a443`）。
- **2026-12-26 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M0 MVP 标杆闭环两轮双独立裁判全量返工与推送（`9fed227`）。
