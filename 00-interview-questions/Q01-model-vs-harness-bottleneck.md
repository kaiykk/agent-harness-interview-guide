---
id: Q01
type: question
harness_layers: [I_obs, C, L, I_act, S, V]
concepts: [harness, trajectory, context-rot, kv-cache, oracle, oracle-control, ablation]
answers_questions: []
status: verified
---

# Q01｜既然大模型越来越强，Agent 性能瓶颈到底在底座模型、外部 Harness，还是两者的耦合？

> **适用面试场景**：AI Agent 算法 / 系统架构师一面与终面高频灵魂拷问。面试官本质在测你：**有没有真实长程 Agent 落地体感？能不能用一手证据讲清“模型能力”与“工程控制面”的边界，而不是喊空洞口号？**

---

## 1. 先给直接结论（不和稀泥）

**答案不在“只靠模型”或“只靠工程”任何一端，而在两者的耦合匹配度。**

- **底座模型决定能力上限**：如果模型根本看不懂代码堆栈或不懂调用工具，再复杂的外部框架也救不回来；
- **执行控制面（[Harness](../01-foundations/GLOSSARY.md#harness)）决定能力能不能稳定兑现**：长程任务是[轨迹级属性](../01-foundations/GLOSSARY.md#trajectory)（连续跑几十步观测、决策、改错与状态保持）。同样一个模型快照，配不同的观测粒度、上下文压缩策略、验证回路与资源预算，实测成功率常差出 **13 到 35 个百分点**，超时率与费用也能差出数倍；
- **耦合决定脚手架该做加法还是减法**：在前沿强推理模型上，堆砌复杂工具编排的边际收益显著递减（百行极简脚手架已能逼近重型开源沙盒），但与模型训练分布对齐、叠加测试时候选筛选的官方控制面仍能继续拉高上限——核心不是盲目堆复杂，也不是一味极简，而是控制面是否与当前底座模型及任务反馈匹配。

---

## 2. 为什么纯靠“等更强的大模型”解决不了问题？（三层因果拆解）

### 原因一：推理成本、超时与注意力的工程边界不会自动消失
- 多轮工具调用中，每一步都会把外部观察结果追加进上下文，导致平均输入远大于输出。在 128K–200K 主流窗口的工程实践中，填充超过约 **70%** 往往就会出现明显的注意力稀释与指令漂移（[Context Rot](../01-foundations/GLOSSARY.md#context-rot)，实际退化随绝对 Token 长度与噪音密度恶化）；
- 如果外部控制面没有处理好[前缀缓存](../01-foundations/GLOSSARY.md#kv-cache)稳定性，哪怕模型再聪明，也会在工程上烧穿预算。例如在腾讯 MUR AI 真实的 177 步生产任务中，按步推进的滑窗截断（每走一步把最老的工具输出原文替换成短占位符）每步修改历史前缀，直接把 **83%**（\$64.8 / \$77.3）的总费用烧在单价是缓存命中读（`cache_read`）**12.5 倍** 的缓存重写（`cache_write`）上（真实账单见 [腾讯 MUR AI 复盘](../03-industry-cases/tencent-mur-context-compaction.md)，同水位成本机理复现见 [Lab 01 模拟器](../05-labs/lab01-kv-cache-sliding-vs-monotonic/README.md)）。

### 原因二：同模型跨 Harness 的实证分差与帕累托权衡极大
根据 2026 年 Agent Harness 综述（`arXiv:2606.20683`）汇总的公开基准数据（剔除跨模型快照混杂后的干净同底座对照）：
- **软件工程（SWE-bench Verified）**：同一个 `GPT-4o`，从 `SWE-agent`（**23.2%**）换到 `Agentless`（**38.8%**）拉开 **+15.6 个百分点**；
- **终端命令行任务（Terminal-Bench 2.0，445 次试验/行）**：同一个 `Claude Opus 4.6`，从 `Terminus 2`（**62.9%**，超时率 18.2%）换到 `Meta-Harness`（**76.4%**，超时率 7.9%）提分 **+13.5 个百分点**，但代价是中位输入 Token 涨了 **9.5 倍**（79.4K → 755.0K）；同一个 `GPT-5.3 Codex` 从 `Terminus 2`（**64.7%**）拉升到 `SageAgent`（**78.4%**，**+13.7 个百分点**），而 `Mux` 用 4.1× 输入换来了更短耗时（5.5 分钟 vs 8.9 分钟）和 2.5 倍更低的超时率；
- **浏览器操作（WebArena）**：同一个 `GPT-4o`，无脚手架基础提示仅 **13.1%**，已知 Harness 之间也从 `LM-TS`（**19.2%**）一路拉到带动作感知树搜索的 `WebOperator`（**54.6%**，跨度 **+35.4 个百分点**）。

### 原因三：脚手架不是越重越好，也不是盲目极简，而是匹配模型与任务反馈
同一份 `SWE-bench Verified` 证据同时揭示了两个互补规律（注意严禁把不同模型版本的榜单条目混比）：
1. **看任务反馈强弱（[Oracle](../01-foundations/GLOSSARY.md#oracle) 匹配）**：在目标窄、有确定性单元测试的任务里，非开放循环的固定流水线 `Agentless`（定位 → 修复 → 验证）在 `Claude 3.5 Sonnet (2024-10-22)` 上拿到 **50.8%**，优于复杂工具大循环 `SWE-agent + tools`（**49.0%**）；
2. **看底座模型代际（边际收益递减与官方对齐）**：同为 `Claude Opus 4` 时，极简 bash 循环 `mini-SWE-agent`（**67.6%**）仍落后于重型 `SWE-agent+tools`（**73.2%**）；但升级到 `Claude Opus 4.5`（扩展思考）后，仅约 100 行 Python 的 `mini-SWE-agent`（**76.8%**）已几乎追平重型沙盒 `OpenHands + CodeAct 2.1`（**77.6%**），而官方控制面 `Vendor scaffold` 凭借训练分布对齐与测试时候选筛选进一步拉到 **80.9%**（详见 [2606.20683 拆装](../02-papers/surveys/2606.20683-agent-harness-survey.md)）。

---

## 3. 架构师作答框架：用“六层耦合职责”把话题拉到系统高度

答完核心因果后，可以用 [六大耦合运行时职责](../01-foundations/01-four-paradigms-and-six-layers.md) 收束你如何做工程判断：

1. **观测接口**决定模型能不能看清状态（报错堆栈、页面 DOM、关键日志要精炼暴露并防单步爆窗）；
2. **上下文管理**决定注意力能不能保住、KV 缓存会不会因滑窗修改而失效；
3. **控制循环**决定任务何时拆步、何时停止熔断；
4. **动作接口**决定工具空间是否清晰、是否符合模型训练分布；
5. **状态与产物存储**决定大日志外置与跨会话经验沉淀；
6. **验证与治理**决定能不能靠外部测试或独立裁判打破模型“自卖自夸”。

**落地判准**：遇到性能瓶颈时，先按任务类型做 [Oracle 对照](../01-foundations/GLOSSARY.md#oracle-control)（单轮 RAG/Memory 用检索 Oracle 分离检索与推理误差；长程多步任务用阶段级轨迹 Oracle 如金标文件定位分离定位与修复误差，并对比 `pass@k` 与 `pass^k` 区分能力上限与执行方差），再决定补 Harness 还是换模型；每当底座模型升级，对现有 Harness 做一次逐组件[消融实验](../01-foundations/GLOSSARY.md#ablation)，把不再承重的逻辑果断删掉。

---

## 4. 面试官连环追问与接招要点

| 追问方向 | 怎么一句话接住 |
|---|---|
| **“既然模型会通过强化学习（RL）把脚手架内化，那现在做 Harness 还有长期价值吗？”** | 有价值，但脚手架形态会迁移：旧一层的格式解析、基础重试会被模型吸收，而**业务权限边界、多租户隔离、KV 缓存账本、外部业务验收测试**永远无法写死进通用模型权重里。 |
| **“你刚才引用的榜单分差，会不会只是因为某个框架多花了几倍 Token 预算？”** | 非常敏锐，公开榜单确实混杂了预算、提示词、模型快照与推理档位差异（比如 Terminal-Bench 里 `Meta-Harness` 就多花了 9.5 倍输入 Token）；因此在自己业务里做选型，必须看“准确率 × Token × 耗时 × 超时率”帕累托前沿，固定同模型快照和预算跑对照消融。 |

---

## 5. 50 秒面试标准口述（可直接背诵）

<!-- spoken-script:start -->
> 瓶颈不在单一的模型或工程，而在两者的耦合。模型决定智力上限，Harness 决定能力能否在长任务里稳定兑现。
>
> 原因有两点。一是工程约束不会消失，常规窗口过 70% 注意力易稀释。如果滑窗改写历史前缀，会击穿 KV 缓存，实测把 83% 费用烧在重写上。
>
> 二是同模型换控制面差距巨大。SWE-bench 上 GPT-4o 差 15.6%，Terminal-Bench 上 Opus 4.6 差 13.5% 且超时减半。
>
> 强模型上，百行极简框架已逼近重型开源方案，而官方控制面凭对齐和筛选仍领先。说明关键在接口质量与匹配度。
>
> 落地我会沿观测、上下文、验证等六层做归因，并随模型升级定期消融减负。
<!-- spoken-script:end -->

---

## 延伸证据链

- [底层坐标系：Agent 工程四阶段演进与六大耦合职责](../01-foundations/01-four-paradigms-and-six-layers.md)
- [闭环原理：ReAct 演进与长程 Agent 三层验证闭环](../01-foundations/02-react-and-feedback-loop.md)
- [论文反向拆装：arXiv:2606.20683 Agent System & Harness Design 综述](../02-papers/surveys/2606.20683-agent-harness-survey.md)
- [业界复盘：Manus 上下文工程六大实战原则](../03-industry-cases/manus-context-engineering.md)
- [业界复盘：OpenAI Harness Engineering 百万行代码实战](../03-industry-cases/openai-harness-engineering.md)
- [业界复盘：Anthropic 长程应用三智能体对抗与消融实战](../03-industry-cases/anthropic-long-running-harness.md)
- [业界复盘：Stripe Minions 数亿行支付存量库每周 1,300+ 零手写 PR 实战](../03-industry-cases/stripe-minions-coding-agents.md)
- [业界复盘：Ramp Inspect 秒级沙盒预热、多人协同与防自审架构](../03-industry-cases/ramp-inspect-background-agent.md)
- [业界复盘：Shopify Dispatch 安全验证控制面与异构测试 Oracle](../03-industry-cases/shopify-dispatch-security-harness.md)
- [业界复盘：腾讯 MUR AI 上下文压缩与四级水位线实战](../03-industry-cases/tencent-mur-context-compaction.md)
- [可运行实验：Lab 01 KV Cache 滑窗击穿 vs 双阈值滞回模拟器](../05-labs/lab01-kv-cache-sliding-vs-monotonic/README.md)
