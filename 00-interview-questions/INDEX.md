# 高频面试灵魂拷问总控表（Questions-First Hub）

> 本目录以**高职级（50–80K）AI Agent 面试真题**为入口，每道题均锚定一手论文实证、大厂生产案例与可运行实验，支持直接冷打开复习与口述自测。

| 题号 | 高频灵魂拷问 | 覆盖的 Harness 层级 | 绑定证据链 | 状态 |
|---|---|---|---|---|
| **Q01** | [既然大模型越来越强，Agent 性能瓶颈到底在底座模型、外部 Harness，还是两者的耦合？](Q01-model-vs-harness-bottleneck.md) | 全局六层 + 四阶段演进 + 三层验证闭环 | [2606.20683 综述](../02-papers/surveys/2606.20683-agent-harness-survey.md) · [Manus](../03-industry-cases/manus-context-engineering.md) · [OpenAI Harness](../03-industry-cases/openai-harness-engineering.md) · [Anthropic Harness](../03-industry-cases/anthropic-long-running-harness.md) · [腾讯 MUR 压缩](../03-industry-cases/tencent-mur-context-compaction.md) · [Lab 01](../05-labs/lab01-kv-cache-sliding-vs-monotonic/README.md) | `VERIFIED` |
| **Q02** | [单会话上下文压缩怎么防止成本爆炸与模型失忆？](Q02-kv-cache-and-compaction.md) | 观测 $\mathcal{I}_{\mathrm{obs}}$ + 上下文 $\mathcal{C}$ + 动作 $\mathcal{I}_{\mathrm{act}}$ + 存储 $\mathcal{S}$ + 验证 $\mathcal{V}$ | [Manus 上下文工程](../03-industry-cases/manus-context-engineering.md) · [腾讯 MUR 压缩](../03-industry-cases/tencent-mur-context-compaction.md) · [Anthropic 重置与压缩](../03-industry-cases/anthropic-long-running-harness.md) · [Lab 01](../05-labs/lab01-kv-cache-sliding-vs-monotonic/README.md) | `VERIFIED` |
| **Q03** | 长期记忆越用越脏、旧事实冲突与适用范围丢失怎么治理？ | 状态存储 $\mathcal{S}$ + 验证治理 $\mathcal{V}$ | 规划迁入（Octop Memory + 飞书架构手册） | `PLANNED (M1)` |
| **Q04** | 怎么证明你做的记忆、压缩或 Harness 真的有效，而不是自嗨？ | 验证治理 $\mathcal{V}$ + 评测闭环 | 规划迁入（三层评测 + LongMemEval / BEAM / Oracle） | `PLANNED (M1)` |
