---
id: F01
type: foundation
harness_layers: [I_obs, C, L, I_act, S, V]
concepts: [harness, context-rot, ablation, monotonic-boundary, kv-cache, react, logit-masking]
answers_questions: [Q01]
status: verified
---

# Agent 工程四阶段演进与执行 Harness 六大耦合职责

> **定位**：本手册的全局坐标系（[术语总表](GLOSSARY.md)）。无论读论文、拆大厂实战还是答系统设计题，所有零散技术点都可以直接放进下面两套坐标里定位。

## 为什么需要一套统一坐标系？

在 AI Agent 领域，提示词技巧、RAG 检索、上下文压缩、记忆库、MCP 工具、多 Agent 编排和评测基准常常被当成互不相干的零散话题来学。一旦面试官抛出系统级开放题——“如果让你从零设计一个生产级长程 Agent 运行时，你怎么分层？”——缺乏顶层坐标系就会讲成零散清单。

把 **Agent 拆成“底座认知模型（Foundation Model）+ 外部执行控制面（[Harness](GLOSSARY.md#harness)）”** 后，整条技术栈立刻变得清晰。

---

## 坐标系一：Agent 工程四阶段演进

沿着“人类控制粒度”和“能力内化程度”的迁移，Agent 工程经历了四个清晰阶段：

| 阶段 | 核心关注点 | 典型做法 | 核心天花板 |
|---|---|---|---|
| **Phase 1 · Prompt Engineering** | 单次问答怎么问得准 | CoT、Few-Shot、角色设定、结构化输出模板 | 开环静态生成，遇长任务和多工具立刻失效 |
| **Phase 2 · Workflow & Context Engineering** | 怎么在有限窗口里编排信息流 | RAG、查询改写、显式状态图（DAG 有向无环图工作流）、摘要压缩 | 人工写死流程僵硬；复杂开放环境容易出现[上下文腐化](GLOSSARY.md#context-rot)与成本失控 |
| **Phase 3 · Harness Engineering** | 怎么为模型构建可靠的运行环境、多模型协同与负反馈闭环 | 基于 API 真实 token 计数的分级压缩、KV 缓存保活、权限/沙盒控制、独立验证裁判、多模型协同控制面、可学习/自动进化控制面（如 Meta-Harness） | 脚手架越搭越厚可能拖慢强模型，需随模型升级做[消融实验](GLOSSARY.md#ablation)及时减负 |
| **Phase 4 · Agent-Native Training & Co-Evolution** | 让模型与运行时联合进化 | 用强化学习（Agentic RL）将规划、工具使用、报错恢复甚至部分记忆管理内化进模型权重 | 训练成本极高，目前集中在头部模型厂商，普通应用团队主战场仍在 Phase 2–3 |

**一句话记住演进规律**：手写的静态规则先沉淀成外部 Harness 脚手架（Phase 3），等脚手架验证有效后，头部模型通过强化学习将其逐步吸收进模型权重（Phase 4），外部 Harness 再向更难的任务边界外移。

---

## 坐标系二：执行 Harness 的六大耦合运行时职责

参考 2026 年 Agent Harness 综述（`arXiv:2606.20683`）的系统分解，任何生产级执行控制面都可以抽象为六个相互耦合的运行时职责：

$$\mathcal{H} = \langle \mathcal{I}_{\mathrm{obs}},\ \mathcal{C},\ \mathcal{L},\ \mathcal{I}_{\mathrm{act}},\ \mathcal{S},\ \mathcal{V} \rangle$$

```text
                   ┌────────── [3. 控制循环 L：调度轮次 / 拆步 / 熔断退出] ──────────┐
                   │             ▲                                    │              │
                   │ (事后单测/裁判信号回流)                           ▼              ▼
[外部环境] ──▶ [1. 观测接口 I_obs] ──▶ [2. 上下文管理 C] ──▶ [底座 LLM] ──▶ [4. 动作接口 I_act]
   ▲                 ▲                     ▲  │                                   │
   │                 │                     │  ▼                                   ▼
   │                 │           [5. 状态与产物存储 S]                   [6. 验证与治理 V]
   │                 │           (外置日志 / 长期记忆)                   (事前门控 + 事后裁判)
   │                 └───────────────── (校验/报错回流 I_obs & L) ────────────────┤
   └───────────────────────── (门控通过的动作写回外部环境) ◀──────────────────────┘
```

| 运行时职责 | 回答的核心工程问题 | 典型落地机制 |
|---|---|---|
| **1. 观测接口（Observation Interface, $\mathcal{I}_{\mathrm{obs}}$）** | 外部世界哪些信号暴露给模型、渲染成什么粒度？ | 终端输出截断、网页 DOM（文档对象模型）快照与截图、结构化日志/指标查询（避免原始噪音淹没决策信号） |
| **2. 上下文管理（Context Manager, $\mathcal{C}$）** | 有限窗口里留什么、压什么、怎么保住缓存？ | 基于 API 真实 token 计数的分级压缩、[单调边界与双阈值滞回](GLOSSARY.md#monotonic-boundary)保 [KV Cache](GLOSSARY.md#kv-cache)、保护最近几轮对话与用户原文 |
| **3. 控制循环（Control Loop, $\mathcal{L}$）** | 任务怎么推进、何时拆步、何时停止或重试？ | [ReAct](GLOSSARY.md#react) 原子循环、显式 TODO 规划、步数/预算熔断、Subagent 隔离（子任务独立上下文） |
| **4. 动作接口（Action Interface, $\mathcal{I}_{\mathrm{act}}$）** | 模型能调用哪些工具、参数怎么约束？ | 原生 Tool Calling、MCP（模型上下文协议）、CodeAct（写脚本合并多步操作）、[工具遮蔽](GLOSSARY.md#logit-masking)而非动态删定义（避免修改工具 schema 破坏前缀缓存） |
| **5. 状态与产物存储（State & Artifact Store, $\mathcal{S}$）** | 单会话外置大产物和跨会话长期经验存哪里？ | 沙箱文件系统外置（留回取路径）、长期记忆分层隔离与软更新（版本化标记失效而非物理覆盖）、跨实例状态持久化 |
| **6. 验证与治理（Verification & Governance, $\mathcal{V}$）** | 怎么防止模型自卖自夸、跑偏和越权？ | 动作前权限/沙盒门控、自动化测试/Linter 校验、独立裁判（Evaluator）、多租户隔离与白盒可观测性 |

**为什么强调“耦合”？** 这六个模块绝不是独立乐高：如果观测接口（$\mathcal{I}_{\mathrm{obs}}$）一次吐出 5 万 token 原始日志，上下文管理（$\mathcal{C}$）立刻承压；如果上下文管理采用滑窗逐轮改写旧输出，就会因为历史前缀字节变动导致前缀缓存失效；如果验证与治理（$\mathcal{V}$）缺失，控制循环（$\mathcal{L}$）就会在错误方向上反复空转或越权操作。

---

## 延伸阅读

- [Q01 · 大模型越强，Agent 瓶颈到底在模型、Harness 还是耦合？](../00-interview-questions/Q01-model-vs-harness-bottleneck.md)
- [Q02 · 单会话上下文压缩怎么防止成本爆炸与模型失忆？](../00-interview-questions/Q02-kv-cache-and-compaction.md)
- [arXiv:2606.20683 综述反向拆装](../02-papers/surveys/2606.20683-agent-harness-survey.md)
- [Manus 上下文工程六大实战原则](../03-industry-cases/manus-context-engineering.md)
- [腾讯 MUR AI 上下文压缩实战](../03-industry-cases/tencent-mur-context-compaction.md)
