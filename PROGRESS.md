# PROGRESS.md — 仓库建设与验收进度

## 阶段概览

| 里程碑 | 内容 | 状态 | 证据等级 |
|---|---|---|---|
| **M0 · MVP 标杆闭环 + 双裁判两轮全量审计** | 仓库骨架 + `AGENTS.md` + `verify_handbook.py` + 基础坐标系 + 术语词典 + Q01 + `2606.20683` + 腾讯压缩 + Lab 01 + `HANDOFF_SERVER_LABS.md` | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 1 批（单会话上下文压缩闭环）** | `Manus` 上下文工程六大原则 + `Q02` 单会话上下文压缩防成本爆炸与模型失忆 + 3 项新术语 + 全图双向反链 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 2 批（长程控制面与验证闭环）** | `ReAct` 演进与三层验证闭环（去控制论黑话，纯 Agent/Harness 算法工程视角）+ `OpenAI Harness Engineering` + `Anthropic` 长程三智能体对抗与消融 + 5 项新术语 + `Q02` 上下文重置选型融合 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 3 批（长期记忆与评测体系）** | 待迁入并双裁判验收：腾讯 `Octop Memory` + 记忆架构与评测体系（LoCoMo / LongMemEval / MemoryAgentBench / BEAM）+ 落地 `Q03`（长期记忆防脏）与 `Q04`（评测归因） | `PENDING` | — |
| **M2 · 源码剖析与实验扩展（服务器侧）** | `mini-SWE-agent` / `octop-memory` / `learn-claude-code` 真源码剖析 + Lab 02（Planner–Generator–Evaluator 最小闭环） | `PENDING` | — |

## 交接日志

- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1 第 2 批并通过两轮双独立正交裁判签收**：
    - 新增 [01-foundations/02-react-and-feedback-loop.md](01-foundations/02-react-and-feedback-loop.md)（全程去控制论黑话，改用策略模型 + 确定性验证器 + 运行态观测 + 独立裁判的 Agent/Harness 算法工程语言）、[03-industry-cases/openai-harness-engineering.md](03-industry-cases/openai-harness-engineering.md)（`55.3s` 口播）、[03-industry-cases/anthropic-long-running-harness.md](03-industry-cases/anthropic-long-running-harness.md)（`54.9s` 口播）；
    - 在 `01-foundations/GLOSSARY.md` 新增 5 项显式概念锚点（`progressive-disclosure`、`context-anxiety`、`context-reset`、`self-evaluation-bias`、`deterministic-verifier`），并在 `Q02` 正文与术语表补齐“上下文重置 vs 原地压缩”的缓存账本与选型决策矩阵；
    - **第一轮双裁判拦截并全量修补**：补齐验证器防奖励作弊（Reward Hacking / 古德哈特效应、`CODEOWNERS` 隔离、Diff 守卫、Holdout）、`$0.95^{50}$` 独立同分布限定与抖动验证器震荡风险、OpenAI 合并队列防主干抖动污染与文档园丁规范审批边界、Anthropic 实验编号误引与 Opus 4.6 正交能力/同源模型盲区，以及全部冷读术语人话注释与 ASCII 框对齐；
    - **第二轮双裁判复验签收**：裁判 A（通过，0 P0 / 0 P1）与裁判 B（通过，0 P0 / 0 P1 / 0 回归）双双通过；机械门禁返回 `ALL CHECKS PASSED (0 errors)`（24 显式术语锚点、10 图谱节点、0 孤岛、0 漂移）。
  - **下一步原子动作**：启动 M1 第 3 批（腾讯 `Octop Memory` + 记忆架构与评测体系 + `Q03` / `Q04`，同步解锁服务器侧 Task S2），或启动第 4 环对 Q01/Q02 做真人复述压测。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 1 批（Manus + Q02 + 3 项术语锚点）双裁判两轮签收与推送（`599a443`）。
- **2026-12-26 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M0 MVP 标杆闭环两轮双独立裁判全量返工与推送（`9fed227`）。
- **2026-12-26 [agy] LOCALLY_VERIFIED（已由双裁判审计修复）**：升级仓库 Harness 治理底座（v0.2）与服务器交接卡 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)。
- **2026-12-26 [agy + cold-reader subagent] LOCALLY_VERIFIED（已按双裁判标准降级更正）**：初始化公开仓库 `kaiykk/agent-harness-interview-guide` MVP 骨架。
