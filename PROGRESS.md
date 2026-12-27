# PROGRESS.md — 仓库建设与验收进度

## 阶段概览

| 里程碑 | 内容 | 状态 | 证据等级 |
|---|---|---|---|
| **M0 · MVP 标杆闭环 + 双裁判两轮全量审计** | 仓库骨架 + `AGENTS.md` + `verify_handbook.py` + 基础坐标系 + 术语词典 + Q01 + `2606.20683` + 腾讯压缩 + Lab 01 + `HANDOFF_SERVER_LABS.md` | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 1 批（单会话上下文压缩闭环）** | `Manus` 上下文工程六大原则 + `Q02` 单会话上下文压缩防成本爆炸与模型失忆 + 3 项新术语 + 全图双向反链 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 2 批（长程控制面与验证闭环）** | `ReAct` 演进与三层验证闭环（去控制论黑话，纯 Agent/Harness 算法工程视角）+ `OpenAI Harness Engineering` + `Anthropic` 长程三智能体对抗与消融 + 5 项新术语 + `Q02` 上下文重置选型融合 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 3 批（长期记忆防脏与评测归因闭环）** | 记忆架构与八大基准全景（`F03`）+ 腾讯 `Octop Memory` 实战 + `Q03`（长期记忆防脏与范围丢失）+ `Q04`（评测闭环与误差归因）+ 6 项新术语 + 解锁服务器侧 Task S2 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M2 · 源码剖析与实验扩展（服务器侧）** | `mini-SWE-agent` / `octop-memory` 真源码剖析 + Lab 02（Planner–Generator–Evaluator 最小闭环），交接卡 `HANDOFF_SERVER_LABS.md` 已全部解锁就绪 | `PENDING` | — |

## 交接日志

- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1 第 3 批并通过两轮双独立正交裁判签收（M1 阶段全部三批正式收官）**：
    - 新增 [01-foundations/03-memory-architecture-and-eval.md](01-foundations/03-memory-architecture-and-eval.md)、[03-industry-cases/tencent-octop-memory.md](03-industry-cases/tencent-octop-memory.md)（`58.4s` 口播）、[00-interview-questions/Q03-long-term-memory-hygiene.md](00-interview-questions/Q03-long-term-memory-hygiene.md)（`57.6s` 口播）与 [00-interview-questions/Q04-eval-and-attribution.md](00-interview-questions/Q04-eval-and-attribution.md)（`56.4s` 口播）；
    - 在 `01-foundations/GLOSSARY.md` 新增 6 项显式概念锚点（`scope-erosion`、`truth-hierarchy`、`soft-invalidation`、`retrieval-orchestrator`、`abstention-accuracy`、`capacity-cliff`），同步更新 `INDEX.md`、`README.md` 与 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)（Task S2 正式解锁，可直接挂载 `Q03`）；
    - **第一轮双裁判拦截并全量修补**：补齐“语义冲突软失效 vs 隐私合规六层级联硬清除与加密销毁（Crypto-Shredding）”分治、双时间轴建模（`valid_time` vs `ingestion_time`）、会话内工作记忆与跨会话长期记忆复用门控、行级 CAS 之上的写后语义近邻矛盾检测、淘汰原始一致率陷阱（引入 `Cohen's Kappa` + 缺陷类召回率）、裁判三大偏置防线与小样本熔断绊线/同题配对检验，以及全部冷读术语人话注释；
    - **第二轮双裁判复验签收**：裁判 A（通过，0 P0 / 0 P1）与裁判 B（通过，0 P0 / 0 P1 / 0 回归）双双通过；机械门禁返回 `ALL CHECKS PASSED (0 errors)`（30 显式术语锚点、14 图谱节点、0 孤岛、0 漂移）。
  - **下一步原子动作**：① 启动第 4 环真人模拟面试压测（围绕 Q01–Q04 做高职级连环追问与口播记忆验收）；② 服务器侧可按 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md) 开分支启动 M2（Task S1 `mini-SWE-agent`、Task S2 `octop-memory`、Task S3 `Lab 02`）。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 2 批（ReAct 三层验证闭环 + OpenAI + Anthropic）双裁判两轮签收与推送（`a2ac884`）。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 1 批（Manus + Q02 + 3 项术语锚点）双裁判两轮签收与推送（`599a443`）。
- **2026-12-26 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M0 MVP 标杆闭环两轮双独立裁判全量返工与推送（`9fed227`）。
- **2026-12-26 [agy] LOCALLY_VERIFIED（已由双裁判审计修复）**：升级仓库 Harness 治理底座（v0.2）与服务器交接卡 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)。
- **2026-12-26 [agy + cold-reader subagent] LOCALLY_VERIFIED（已按双裁判标准降级更正）**：初始化公开仓库 `kaiykk/agent-harness-interview-guide` MVP 骨架。
