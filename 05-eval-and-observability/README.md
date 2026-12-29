# 05 · Eval and Observability（评测基准、误差归因、验证 Oracle 与可观测追踪）

> **本专题收录范围**：长程 Agent 与记忆评测体系、公开 Benchmark 剖析（SWE-bench / Terminal-Bench / WebArena / LongMemEval / BEAM 等）、Oracle 对照归因、单组件消融实验、异构跨模型验证、防奖励作弊门禁与白盒可观测追踪（Trace / SSE / OpenTelemetry）。

## 目录四格

| 子目录 | 职责 | 当前已收录 |
|---|---|---|
| [`papers/`](papers/) | Benchmark 方法论、裁判校准与统计评测论文 | 规划收录（如 `SWE-bench`、`Terminal-Bench 2.0`、`LLM-as-a-Judge` 偏置校准论文） |
| [`cases/`](cases/) | 大厂验证闭环与安全测试 Oracle 实战 | [Shopify Dispatch · 比模型更长寿的安全验证控制面](cases/shopify-dispatch-security-harness.md) |
| [`repos/`](repos/) | 开源评测框架与 Trace 平台源码剖析 | 规划收录 |
| [`labs/`](labs/) | 裁判校准、消融对照与评测脚本实验归档 | 规划收录 |

## 关联面试枢纽与底座
- [Q04 · 怎么证明你做的记忆、压缩或 Harness 真的有效？](../00-interview-questions/Q04-eval-and-attribution.md)
- [底座坐标系 · ReAct 与三层验证闭环](../01-foundations/02-react-and-feedback-loop.md) · [记忆架构与八大基准全景](../01-foundations/03-memory-architecture-and-eval.md)
