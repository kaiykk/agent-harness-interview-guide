# Agent Harness 面试指导手册

> 以 **高频面试灵魂拷问** 为总控枢纽，按 **主题域（Domain-First）+ 域内统一四格（`papers / cases / repos / labs`）** 组织 **一手论文拆解 × 大厂生产踩坑复盘 × 开源源码剖析 × 可运行最小实验**，打造冷打开 3–5 分钟彻底看懂的 50–80K Agent 工程知识库。

## 为什么建这个仓库？

聊天记录里的总结会随上下文失忆，按体裁硬拆的“论文搬运清单”则会在资料增多后沦为难以检索的死链坟场。本仓库直接用 **Harness Engineering** 理念运营自己：
- **冷打开独立可读（真人校准 v2 标准）**：任意点开一篇 Markdown，不依赖历史聊天背景——先看真实故障画面与核心工程机关，再读硬边界与 60 秒第一人称顺口口播，全量数据表与细碎参数收进 `<details>` 折叠证据库。
- **按主题域聚拢，扩展百篇不乱**：每个专题目录内部固定 `papers/`（论文）、`cases/`（大厂实操）、`repos/`（源码剖析）、`labs/`（代码实验与结果输出）四格，新增文献、代码和实跑结果自然聚在一起。
- **外置机械门禁 + 升级版双独立裁判盲审**：每次提交均经过 [verify_handbook.py](scripts/verify_handbook.py) 自动化质检（死链、冷打开、套话过滤、Frontmatter 图谱双向挂载与防陈旧校验、口播估时 ≤ 60 秒、Lab 实跑验真），并由**严苛费曼读者裁判 + 一手溯源防膨胀裁判**双盲把关。

---

## 快速导航（双入口）

### 入口 A：按高频面试灵魂拷问直达（推荐考前冲刺）
见总控表：[00-interview-questions/INDEX.md](00-interview-questions/INDEX.md)
- **Q01**：[既然大模型越来越强，Agent 性能瓶颈到底在底座模型、外部 Harness，还是两者的耦合？](00-interview-questions/Q01-model-vs-harness-bottleneck.md)
- **Q02**：[单会话上下文压缩怎么防止成本爆炸与模型失忆？](00-interview-questions/Q02-kv-cache-and-compaction.md)
- **Q03**：[长期记忆越用越脏、旧事实冲突与适用范围丢失怎么治理？](00-interview-questions/Q03-long-term-memory-hygiene.md)
- **Q04**：[怎么证明你做的记忆、压缩或 Harness 真的有效，而不是自嗨？](00-interview-questions/Q04-eval-and-attribution.md)
- **Q05**：[非模型厂的真实存量业务，如何落地后台无人值守 Agent 与“比模型更长寿”的控制面？](00-interview-questions/Q05-background-agents-and-durable-harness.md)

### 入口 B：按主题域地图浏览（适合长期沉淀与体系化精读）

| 顶层目录 | 主题域定位 | 当前已收录核心内容 |
|---|---|---|
| [`01-foundations/`](01-foundations/01-four-paradigms-and-six-layers.md) | **全局底座与唯一词典** | [四阶段演进与六大耦合职责](01-foundations/01-four-paradigms-and-six-layers.md) · [ReAct 与三层验证闭环](01-foundations/02-react-and-feedback-loop.md) · [长期记忆架构与八大基准全景](01-foundations/03-memory-architecture-and-eval.md) · [统一专业术语词典 GLOSSARY](01-foundations/GLOSSARY.md) |
| [`02-harness-core/`](02-harness-core/README.md) | **Harness 全局控制面**（编排、路由、Hook、沙盒与后台运行） | `[Paper]` [arXiv:2606.20683 综述](02-harness-core/papers/2606.20683-agent-harness-survey.md) · `[Cases]` [OpenAI](02-harness-core/cases/openai-harness-engineering.md) / [Anthropic](02-harness-core/cases/anthropic-long-running-harness.md) / [Stripe Minions](02-harness-core/cases/stripe-minions-coding-agents.md) / [Ramp Inspect](02-harness-core/cases/ramp-inspect-background-agent.md) |
| [`03-memory-and-context/`](03-memory-and-context/README.md) | **上下文工程、KV 缓存压缩与长期记忆** | `[Cases]` [Manus](03-memory-and-context/cases/manus-context-engineering.md) / [腾讯 MUR 压缩](03-memory-and-context/cases/tencent-mur-context-compaction.md) / [腾讯 Octop Memory](03-memory-and-context/cases/tencent-octop-memory.md) · `[Lab 01]` [KV Cache 模拟器](03-memory-and-context/labs/lab01-kv-cache-sliding-vs-monotonic/README.md) |
| [`04-tools-mcp-skills/`](04-tools-mcp-skills/README.md) | **工具调用、MCP、Skills 与外部接口** | 专题骨架已建（`papers / cases / repos / labs` 四格待入库） |
| [`05-eval-and-observability/`](05-eval-and-observability/README.md) | **评测基准、误差归因、Oracle 与可观测** | `[Case]` [Shopify Dispatch 安全验证控制面](05-eval-and-observability/cases/shopify-dispatch-security-harness.md) |
| [`06-agentic-rl/`](06-agentic-rl/README.md) | **Agent 原生强化学习与轨迹内化** | 专题骨架已建（`papers / cases / repos / labs` 四格待入库） |
| [`07-harness-rsi/`](07-harness-rsi/README.md) | **前沿专区：控制面递归自我改进（RSI）** | 专题骨架已建（`papers / cases / repos / labs` 四格待入库） |

---

## 本地运行门禁与实验

```bash
# 运行全库机械质检（含死链、冷打开、Frontmatter 知识图谱双向与防陈旧校验、口播估时与 Lab 实跑）
python scripts/verify_handbook.py --write-graph --check-graph --garden

# 单独运行 Lab 01 成本模拟器（可选叠加 --simulate-ttl 模拟跨轮 5 分钟缓存失效）
python 03-memory-and-context/labs/lab01-kv-cache-sliding-vs-monotonic/run_lab.py
```

仓库协作与双裁判规范见 [AGENTS.md](AGENTS.md)，服务器端真源码解剖与重型 Lab 交接见 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)，机器可读知识图谱见 [docs-graph.json](docs-graph.json)，当前进度见 [PROGRESS.md](PROGRESS.md)。
