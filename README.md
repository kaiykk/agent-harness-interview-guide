# Agent Harness 面试指导手册

> 以 **高频面试灵魂拷问** 为总控枢纽，将 **论文反向拆装（双向钢人）× 大厂生产踩坑复盘 × 开源源码剖析 × 可运行最小实验** 编织为冷打开即读懂的工程知识库。

## 为什么建这个仓库？

聊天记录里的总结会随上下文失忆，传统“论文搬运清单”则容易沦为死链坟场。本仓库直接用 **Harness Engineering** 理念运营自己：
- **冷打开独立可读**：任意点开一篇 Markdown，不依赖历史聊天背景，用通用工程语言 5–10 分钟吃透核心因果。
- **问题驱动的双向证据网**：每道高职级（50–80K）面试拷问，均锚定一手论文实证、大厂线上账单与可运行实验代码。
- **外置机械门禁 + 双独立裁判盲审**：每次提交均经过 [verify_handbook.py](scripts/verify_handbook.py) 自动化质检（死链、聊天残余词、套话过滤、Frontmatter 图谱与防陈旧校验、口播时长 ≤ 60 秒、Lab 实跑验真），并由**冷读者裁判 + 一手溯源/80K 面试官裁判**双盲把关。

---

## 快速导航（双入口）

### 入口 A：按高频面试题直达（推荐考前冲刺）
见总控表：[00-interview-questions/INDEX.md](00-interview-questions/INDEX.md)
- **Q01**：[既然大模型越来越强，Agent 性能瓶颈到底在底座模型、外部 Harness，还是两者的耦合？](00-interview-questions/Q01-model-vs-harness-bottleneck.md)
- **Q02**：[单会话上下文压缩怎么防止成本爆炸与模型失忆？](00-interview-questions/Q02-kv-cache-and-compaction.md)
- **Q03**：[长期记忆越用越脏、旧事实冲突与适用范围丢失怎么治理？](00-interview-questions/Q03-long-term-memory-hygiene.md)
- **Q04**：[怎么证明你做的记忆、压缩或 Harness 真的有效，而不是自嗨？](00-interview-questions/Q04-eval-and-attribution.md)
- **Q05**：[非模型厂的真实存量业务，如何落地后台无人值守 Agent 与“比模型更长寿”的控制面？](00-interview-questions/Q05-background-agents-and-durable-harness.md)

### 入口 B：按系统层级由浅入深
1. **底层坐标系与统一词典（先看这 4 篇建立全局视图）**
   - [Agent 工程四阶段演进与执行 Harness 六大耦合职责](01-foundations/01-four-paradigms-and-six-layers.md)
   - [ReAct 演进与长程 Agent 三层验证闭环](01-foundations/02-react-and-feedback-loop.md)
   - [Agent 长期记忆架构与评测全景（三类记忆 × 八大基准）](01-foundations/03-memory-architecture-and-eval.md)
   - [统一专业术语人话词典（GLOSSARY）](01-foundations/GLOSSARY.md)
2. **论文反向拆装（双向钢人）**
   - `[Survey]` [arXiv:2606.20683 · 从问答到任务完成：Agent 系统与 Harness 设计综述](02-papers/surveys/2606.20683-agent-harness-survey.md)
3. **业界生产实践复盘**
   - `[上下文工程]` [Manus · 上下文工程六大实战原则：KV 缓存经济学与注意力操控](03-industry-cases/manus-context-engineering.md)
   - `[上下文压缩]` [腾讯 MUR AI · 六大 Agent 上下文压缩横评与四级水位线实战](03-industry-cases/tencent-mur-context-compaction.md)
   - `[长程控制面]` [OpenAI · 0 行手写代码交付百万行产品的五条运行机制](03-industry-cases/openai-harness-engineering.md)
   - `[长程控制面]` [Anthropic · 从双阶段交接到三智能体对抗与消融减负（两篇合拆）](03-industry-cases/anthropic-long-running-harness.md)
   - `[长期记忆]` [腾讯 Octop Memory · 三层晋升闸门、范围防丢与可编排内核](03-industry-cases/tencent-octop-memory.md)
   - `[存量后台 Agent]` [Stripe Minions · 数亿行支付库每周 1,300+ 零手写 PR 实战](03-industry-cases/stripe-minions-coding-agents.md)
   - `[存量后台 Agent]` [Ramp Inspect · 30% 合并 PR 背后的秒级沙盒预热与防自审架构](03-industry-cases/ramp-inspect-background-agent.md)
   - `[模型无关验证]` [Shopify Dispatch · 比模型更长寿的安全验证控制面（分区 × 异构 Oracle）](03-industry-cases/shopify-dispatch-security-harness.md)
4. **可运行最小复现实验（轻量 Python 脚本验真）**
   - `[Lab 01]` [KV Cache 滑窗击穿 vs 双阈值单调滞回成本模拟器](05-labs/lab01-kv-cache-sliding-vs-monotonic/README.md)

---

## 本地运行门禁与实验

```bash
# 运行全库机械质检（含死链、冷打开、Frontmatter 知识图谱双向与防陈旧校验、口播估时与 Lab 实跑）
python scripts/verify_handbook.py --write-graph --check-graph --garden

# 单独运行 Lab 01 成本模拟器（可选叠加 --simulate-ttl 模拟跨轮 5 分钟缓存失效）
python 05-labs/lab01-kv-cache-sliding-vs-monotonic/run_lab.py
```

仓库协作与双裁判规范见 [AGENTS.md](AGENTS.md)，服务器端真源码解剖与重型 Lab 交接见 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)，机器可读知识图谱见 [docs-graph.json](docs-graph.json)，当前进度见 [PROGRESS.md](PROGRESS.md)。
