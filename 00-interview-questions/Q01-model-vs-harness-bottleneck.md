---
id: Q01
type: question
harness_layers: [I_obs, C, L, I_act, S, V]
concepts: [harness, trajectory, context-rot, kv-cache, oracle, oracle-control, ablation]
answers_questions: []
status: verified
---

# Q01｜既然大模型越来越强，Agent 性能瓶颈到底在底座模型、外部 Harness，还是两者的耦合？

> **适用面试场景**：AI Agent 算法 / 系统架构师高频终面压轴题（50–80K 高薪岗必考）。面试官本质在测你：**有没有真实长程 Agent 落地体感？能不能用具体画面和一线账单讲清“模型能力”与“外围控制面”的边界，而不是只喊“工程很重要”？**

---

## 1. 先给直接结论（不和稀泥）

**答案不在“只靠模型”或“只靠工程”任何一端，而在两者的耦合匹配度。**

打个工程直觉的比方：大模型像**发动机**，包在它外面管文件读取、命令执行、上下文裁剪、状态保存和结果校验的那套运行时程序——也就是 **[Harness（控制面 / 运行时脚手架）](../01-foundations/GLOSSARY.md#harness)**——则是**变速箱、油路和仪表盘**：
- **底座模型决定智力上限**：如果模型本身看不懂报错堆栈、不会写补丁，再花哨的外围流程也救不回来；
- **外部 Harness 决定能力能不能稳定兑现、账单会不会炸**：真实任务要连走几十步（论文称作长[轨迹](../01-foundations/GLOSSARY.md#trajectory)），同样一个模型换套外围控制面，成功率常差十几个百分点，耗时与费用也能差出几倍；
- **两者的匹配决定脚手架该做加法还是减法**：模型弱时，需要外围流程收窄范围、托住下限；模型变强后，为老模型硬写的复杂工具链边际收益骤降，精简顺手的接口加上确定性外部校验与候选筛选性价比更高。

---

## 2. 为什么不能指望“等下一代大模型”自动解决一切？（3 个具体画面）

先看下面这张同模型一手实证图，10 秒看懂“外围控制面怎么直接拉开超 15 个百分点，又怎么隐藏 9.5 倍词元（`Token`）账单”：

![同模型跨 Harness 一手实证：SWE-bench Verified 代际拐点与 Terminal-Bench 2.0 提分背后的 9.5 倍输入账单](assets/q01-same-model-harness-gap.png)

### 画面一：窗口变脏和缓存爆单是工程硬约束，模型再聪明也绕不过去
- **窗口变脏（[上下文腐化 Context Rot](../01-foundations/GLOSSARY.md#context-rot)）**：多轮调工具不断把日志和文件追加进窗口；在 128K–200K 主流窗口里，脏日志堆积填满超约 **70%**（经验警戒线）就容易注意力稀释、忘掉最初指令；
- **缓存爆单（[前缀缓存 KV Cache](../01-foundations/GLOSSARY.md#kv-cache) 击穿）**：大模型服务端靠前缀逐字匹配复用历史计算状态省钱；若压缩写错成每步把滑出保留区的旧输出改成短占位符，就会步步打穿前缀缓存、逼着服务端把后面几万词元反复高价重写；
- **真实生产账单**：腾讯 MUR AI 团队在一个 **177 步**、耗时 59 分钟的长任务里，就因按步滑窗替换烧掉 **\$77.3**，其中 **83%（\$64.8）** 全花在缓存重写上——它的单价是 5 分钟缓存有效期（TTL）命中读取的 **12.5 倍**；这笔冤枉钱，换再强的模型也省不下来（见 [腾讯 MUR 复盘](../03-memory-and-context/cases/tencent-mur-context-compaction.md) · [Lab 01 模拟器](../03-memory-and-context/labs/lab01-kv-cache-sliding-vs-monotonic/README.md)）。

### 画面二：同一个模型，换套外围控制面直接拉开十几个百分点与近十倍开销
对照图 1 左卡顶部与右卡的两组同模型实证（来源：[2026 年 Agent Harness 综述](../02-harness-core/papers/2606.20683-agent-harness-survey.md)）：
- **修代码（`SWE-bench Verified`，500 道带隐藏单元测试的真实 GitHub Issue）**：同样用 `GPT-4o`，放任模型自由探索的 `SWE-agent` 只修好 **23.2%**（长轨迹极易塞满无关代码跑偏）；换成固定三步流水线 `Agentless`（先定位 → 生成修复 → 验证筛选），解决率直接涨到 **38.8%（+15.6 个百分点）**。
- **敲命令行（`Terminal-Bench 2.0`，445 次隔离终端沙盒试验）**：同样用 `Claude Opus 4.6`，轻输入参考脚手架 `Terminus 2`（中位输入仅 `79.4K` 词元）拿 **62.9%**、超时率 **18.2%**；换成自动搜索重上下文脚手架 `Meta-Harness` 后，成功率跃升至 **76.4%（+13.5 个百分点）**、超时率砍半至 **7.9%**，代价是中位输入暴涨至 **`755.0K` 词元（9.5 倍）**——外围提分不是免费午餐，本质是用更重的上下文成本换可靠性。

### 画面三：脚手架不是越重越好，而是跟着“任务裁判”与“模型代际”动态变阵
- **看任务有没有靠谱的外部真值裁判（[Oracle](../01-foundations/GLOSSARY.md#oracle)）**：修代码有隐藏单测能自动判对错，控制面可以大胆走“改完跑测、报错重修”的硬校验闭环；开放调研、写竞品报告没有自动测试，就不能放任模型瞎循环凑答案，控制面必须强制每条结论绑定原始出处（**证据溯源**），查不到可靠一手依据就主动停下来报“证据不足”（**保守停止**）。
- **看底座模型走到了哪一代（同样在 `SWE-bench Verified`）**：
  - 早期 `Claude Opus 4` 上，约 100 行 Python 的极简循环 `mini-SWE-agent` 只拿 **67.6%**，落后于配齐专用工具链的 `SWE-agent + tools`（**73.2%**，差 `5.6` 个百分点）——底座不够稳时，重工具链确实在托底；
  - 升级到强模型 `Claude Opus 4.5`（开扩展思考，即先在内部打草稿推理再出动作）后，`mini-SWE-agent` 拿到 **76.8%**，几乎追平全功能重型沙盒 `OpenHands`（**77.6%**，仅差 `0.8` 个百分点）——堆砌工具的边际收益断崖下降；
  - 此时继续拉开差距的是更高杠杆的优化：同代 `Opus 4.5` 上，厂商官方闭源控制面靠**贴合提示词、多候选补丁筛选与测试时算力扩展（推理答题阶段多花算力，让模型多步思考或并行生成多份候选再挑优）**，把解决率推高到 **80.9%**（上界参考）。

---

## 3. 架构师落地怎么答：用“耦合决策 + 两步实操”收尾

讲完三个画面，把视角拉回一线带队做法——先看下面这张耦合决策与排错地图，记住“遇到效果不好绝不盲换模型，也绝不盲加框架”：

![模型与控制面耦合决策地图与架构师两步落地法：四大耦合决策场景、六层真值对照排错与换代消融减法](assets/q01-coupling-matrix-and-diagnosis.png)

1. **沿着[六层控制面职责](../01-foundations/01-four-paradigms-and-six-layers.md)做 [真值对照（Oracle 对照）](../01-foundations/GLOSSARY.md#oracle-control)排错，先分清锅在谁**：
   - 把链路按六个检查点拆开查：**观测**（报错堆栈有无截断失真）、**上下文**（窗口是否塞满噪音）、**控制循环**（是否死循环或重试失控）、**动作接口**（命令行/编辑工具顺手吗）、**状态存储**（进度和文件快照有无丢）、**验证治理**（有无测试、权限与成本护栏）；
   - **人为喂标准答案隔离排错**：问答类先直接塞正确参考材料（立刻答对说明锅在检索或上下文）；修代码先直接给正确问题文件路径（分清“找错文件”还是“不会写补丁”）；
   - **成一次 vs 次次全成拆解**：对照“连跑多次只要成一次（模型智力上限）”和“连跑多次次次全成（执行稳定性）”——前者不够换强模型，后者不稳按上方六层排噪音、工具稳健性与外部校验。
2. **每换一代新底座，必须做一次[消融实验](../01-foundations/GLOSSARY.md#ablation)给脚手架做减法**：
   - 每次只关闭 1 个当年为老模型写死的保姆规则或中间步骤（如拆碎的多步模板、接管编辑流程的复杂外挂）；若关掉后成功率持平甚至反升，果断删代码，防旧脚手架拖慢新模型。

---

## 4. 面试官高频连环追问（怎么一句话接住）

| 追问方向 | 一句话接招要点 |
|---|---|
| **“既然模型会靠强化学习把脚手架能力训进权重，现在做 Harness 还有长期价值吗？”** | 有价值，但重心会外移：基础工具调用、简单重试迟早会被模型吸收，而**公司业务权限隔离、多租户配额与前缀缓存成本管控、业务专属验收测试**永远写不进通用大模型权重里。 |
| **“你刚才举的榜单分差，会不会只是因为高分框架多烧了好几倍词元？”** | 这个问题非常关键，公开榜单确实没统一预算、模型快照与推理思考档位（如终端任务的高分框架就多花了 9.5 倍输入词元）；自己业务选型绝不能只看排行榜总分，必须固定同一模型版本，把**成功率、词元消耗、耗时和超时率**放同一张表里算投入产出比。 |

---

## 5. 55 秒第一人称顺口版口播

<!-- spoken-script:start -->
> 我的判断是，瓶颈不在单一的模型或工程，而在两者配合。模型决定上限，控制面决定能力能不能稳稳落地。
>
> 首先，工程约束等强模型也绕不开。窗口填满七成容易走神，每步改写旧历史还会打穿前缀缓存。腾讯实战里，八成多费用就烧在了缓存重写上。
>
> 其次，同模型换流程差一大截。用 GPT-4o 修代码，自由探索只修好 23.2%，换三步流水线就到 38.8%。再比如终端命令任务里，高分方案多拿 13.5 个百分点，输入 Token 却涨了 9.5 倍。
>
> 不过等底座变强以后，百行极简壳子几乎就能追平重型平台，关键是接口顺手、校验靠谱。
>
> 落地时，我会先喂标准答案排查归因，换新模型再逐个关掉老规则做减法。
<!-- spoken-script:end -->

---

## 6. 折叠证据库（按需展开：完整框架名与跨榜单数据核验）

<details>
<summary>展开查看：其他同模型跨 Harness 基准补充数据（源自 arXiv:2606.20683 Table VII–IX）</summary>

- **`SWE-bench Verified`（`Claude 3.5 Sonnet 2024-10-22` 同快照）**：固定三步流水线 `Agentless`（`50.8%`，单题 \$1.19）略高于基础工具循环 `SWE-agent + tools`（`49.0%`）；写代码执行动作的 `OpenHands + CodeAct 2.1` 拿到 `53.0%`（单题 \$0.78）。（注意：旧版 `20240620` 快照上的 `33.6%` 不可与 `2024-10-22` 快照直接相减。）
- **`SWE-bench Verified`（`Claude Opus 4.5` 上界说明）**：正文中“厂商官方闭源控制面”对应原表 `Vendor scaffold`（`80.9%`，作上界参考，非受控开源消融）。
- **`Terminal-Bench 2.0`（`Claude Opus 4.6` 与 `GPT-5.3 Codex`，445 次试验/行）**：
  - `Claude Opus 4.6`：官方参考脚手架 `Terminus 2` 为 `62.9%`（中位输入 `79.4K`、耗时 `5.3 min`、超时 `18.2%`）→ 自动搜索优化脚手架 `Meta-Harness` 为 `76.4%`（`+13.5 个百分点`、输入 `755.0K` 即 `9.5×`、耗时 `6.3 min`、超时 `7.9%`）。
  - `GPT-5.3 Codex`：`Terminus 2` 为 `64.7%`（中位输入 `58.4K`、耗时 `8.9 min`、超时 `20.7%`）；轻量终端脚手架 `Mux` 达到 `74.6%`（输入涨 `4.1×` 至 `238.7K`，但中位耗时反降至 `5.5 min`、超时压低至 `8.1%`）；自动生成脚手架 `SageAgent` 达到 `78.4%`（跨脚手架差 `+13.7 个百分点`）。
- **`WebArena`（自托管真实网站，程序化状态验收）**：同样用 `GPT-4o`，无脚手架基线 `13.1%`，已知 Harness 区间从 `LM-TS`（`19.2%`）到引入动作感知树搜索的 `WebOperator`（`54.6%`，Harness 间差 `+35.4` 个百分点，较无脚手架基线 `+41.5` 个百分点）。注意表 IX 中 8B 小模型配 `AgentSymbiotic` 的高分实为大小模型协同，切忌当成单 8B 纯工程收益引用。

</details>

---

## 延伸证据链

- [底层坐标系：Agent 工程四阶段演进与六大耦合职责](../01-foundations/01-four-paradigms-and-six-layers.md)
- [闭环原理：ReAct 演进与长程 Agent 三层验证闭环](../01-foundations/02-react-and-feedback-loop.md)
- [论文拆解：arXiv:2606.20683 Agent System & Harness Design 综述](../02-harness-core/papers/2606.20683-agent-harness-survey.md)
- [论文拆解：arXiv:2611.41417 No Reset 持久会话评测与 Seq-RL 协同训练](../02-harness-core/papers/2611.41417-no-reset-persistent-agents.md)
- [论文拆解：arXiv:2608.25512 Cordis 时空可组合编程范式（DeepSeek Harness 微内核理论）](../02-harness-core/papers/2608.25512-cordis-spatiotemporal-composability.md)
- [源码剖析：DeepSeek Harness（`dsh`）真源码架构与三篇非安全实证体检](../02-harness-core/repos/deepseek-harness.md)
- [业界复盘：Manus 上下文工程六大实战原则](../03-memory-and-context/cases/manus-context-engineering.md)
- [业界复盘：OpenAI Harness Engineering 百万行代码实战](../02-harness-core/cases/openai-harness-engineering.md)
- [业界复盘：Anthropic 长程应用三智能体对抗与消融实战](../02-harness-core/cases/anthropic-long-running-harness.md)
- [业界复盘：多智能体架构论战与 2026“多读单写”生产共识](../02-harness-core/cases/multi-agent-vs-single-agent-debate.md)
- [业界复盘：持久目标自治循环（Claude `/goal` vs Codex & GPT-6.3 Astra Persistent）](../02-harness-core/cases/claude-vs-codex-goal-mode.md)
- [业界复盘：Stripe Minions 数亿行支付存量库每周 1,300+ 零手写 PR 实战](../02-harness-core/cases/stripe-minions-coding-agents.md)
- [业界复盘：Ramp Inspect 秒级沙盒预热、多人协同与防自审架构](../02-harness-core/cases/ramp-inspect-background-agent.md)
- [业界复盘：Shopify Dispatch 安全验证控制面与异构测试 Oracle](../05-eval-and-observability/cases/shopify-dispatch-security-harness.md)
- [业界复盘：腾讯 MUR AI 上下文压缩与四级水位线实战](../03-memory-and-context/cases/tencent-mur-context-compaction.md)
- [可运行实验：Lab 01 KV Cache 滑窗击穿 vs 双阈值滞回模拟器](../03-memory-and-context/labs/lab01-kv-cache-sliding-vs-monotonic/README.md)
