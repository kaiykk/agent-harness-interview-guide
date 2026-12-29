# 02 · Harness Core（全局控制面：编排、路由、Hook、沙盒与后台运行）

> **本专题收录范围**：Agent 外围控制面（[Harness](../01-foundations/GLOSSARY.md#harness)）全局架构、状态机/蓝图编排、多模型与多智能体路由协作、Hook 拦截机制、云端隔离沙盒、后台无人值守运行与基础安全防线。

## 目录四格

| 子目录 | 职责 | 当前已收录 |
|---|---|---|
| [`papers/`](papers/) | 全局综述与架构方法论论文拆解 | [arXiv:2606.20683 · Agent 系统与 Harness 设计综述](papers/2606.20683-agent-harness-survey.md) · [arXiv:2611.41417 · No Reset 持久智能体评测与 Seq-RL](papers/2611.41417-no-reset-persistent-agents.md) · [arXiv:2608.25512 · Cordis 时空可组合编程范式](papers/2608.25512-cordis-spatiotemporal-composability.md) |
| [`cases/`](cases/) | 大厂一线生产控制面复盘 | [OpenAI 百万行零手写控制面](cases/openai-harness-engineering.md) · [Anthropic 跨三代长程演进与消融](cases/anthropic-long-running-harness.md) · [Stripe Minions 蓝图编排](cases/stripe-minions-coding-agents.md) · [Ramp Inspect 秒级云沙盒与防自审](cases/ramp-inspect-background-agent.md) · [多智能体论战：从“别做多智能体”到“多读单写”](cases/multi-agent-vs-single-agent-debate.md) · [持久目标自治循环：Claude `/goal` vs Codex & Astra Persistent](cases/claude-vs-codex-goal-mode.md) |
| [`repos/`](repos/) | 真实开源控制面源码剖析 | [DeepSeek Harness（`dsh`）真源码剖析与三篇非安全实证体检](repos/deepseek-harness.md)（后续扩展：`mini-SWE-agent`，见 [HANDOFF_SERVER_LABS.md](../HANDOFF_SERVER_LABS.md)） |
| [`labs/`](labs/) | 可运行最小复现实验与结果归档 | 待入库（优先：`Lab 02 · Planner–Generator–Evaluator` 最小闭环） |

## 关联面试枢纽与底座
- [Q01 · 模型与 Harness 耦合瓶颈](../00-interview-questions/Q01-model-vs-harness-bottleneck.md) · [Q05 · 存量业务后台 Agent 与长寿控制面](../00-interview-questions/Q05-background-agents-and-durable-harness.md)
- [底座坐标系 · 四阶段演进与六大耦合职责](../01-foundations/01-four-paradigms-and-six-layers.md) · [ReAct 与三层验证闭环](../01-foundations/02-react-and-feedback-loop.md)
