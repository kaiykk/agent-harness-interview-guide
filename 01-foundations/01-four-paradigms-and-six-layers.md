---
id: F01
type: foundation
harness_layers: [I_obs, C, L, I_act, S, V]
concepts: [harness, context-rot, ablation, monotonic-boundary, kv-cache, react, logit-masking]
answers_questions: [Q01]
status: verified
---

# Agent 工程四阶段演进与执行 Harness 六大耦合职责

> - **阅读定位**：本手册的全局总坐标系（配套 [统一术语词典](GLOSSARY.md)）。无论读论文、拆大厂案例还是答开放系统设计题，所有零散技术点都可以直接放进下面两张总地图里精准定位。
> - **关联真题与综述**：[Q01 · 模型与 Harness 耦合瓶颈](../00-interview-questions/Q01-model-vs-harness-bottleneck.md) · [arXiv:2606.20683 综述拆解](../02-harness-core/papers/2606.20683-agent-harness-survey.md)

---

## 1. 先看一个具体任务现场：为什么必须把“大模型”和“外围控制面”拆开看？

想象你把一个真实线上故障交给了 AI：

> **“去代码库查清为什么支付回调接口偶发超时，写好修复补丁、跑通全部自动化测试，再提交 PR。”**

一动手你就会撞上一条硬边界：
- **大模型本体（纯计算大脑）**只干一件事：**读一段文字输入，算一段文字输出，算完就忘**。它自己既看不到服务器报错日志，也翻不了本地目录，更没法敲命令跑测试或记住昨天刚踩过的坑；
- 真正替它接通眼睛、手脚、记忆、执行节奏与安全护栏的那整套外围工程系统，就是本手册贯穿始终的 **[Harness（控制面 / 运行时脚手架）](GLOSSARY.md#harness)**。

平时学 Agent，提示词、检索、压缩、记忆、工具协议和评测常被拆成一堆碎片；只要把系统切成“**底座大模型 + 外部控制面**”，下面两张总地图就能把整条技术栈串成一张网。

---

## 2. 坐标系一｜行业一路怎么演进过来的？（四阶段演进）

沿着核心瓶颈不断迁移的轨迹（单轮怎么问 → 怎么排信息流与步骤 → 怎么稳住整条运行闭环 → 模型与控制面联合进化），Agent 工程走过四个**当前并行共存**的阶段（简单问答留阶段 1，固定流水线用阶段 2，复杂排障上阶段 3）：

![Agent 工程四阶段演进坐标系与“外围沉淀 → 权重内化 → 边界外移”规律](assets/four-paradigms-evolution-map.png)

1. **阶段 1 · 提示词工程（Prompt Engineering）**：
   - *干什么*：只盯“单次问答怎么问得准”——靠思维链（让模型把推理步步写出来）、少样本示范、角色设定和固定输出格式提分。
   - *放到支付超时案例里*：只能把报错截图贴给模型猜原因；一问一答即结束，既拉不了服务器日志也跑不了测试，遇上几十步的真实排障立刻失灵。
2. **阶段 2 · 工作流与上下文工程（Workflows & Context Engineering）**：
   - *干什么*：转向“有限窗口里怎么排信息流与固定分支”——先检索外部资料拼进提示词（`RAG`），用代码写死有向无环图（`DAG`）固定步骤，再加基础摘要压缩。
   - *放到支付超时案例里*：能把“查日志 → 改代码”写成固定脚本，但遇到计划外异常就卡死；几万行日志塞满窗口还会触发模型注意力分散、忘掉早期约束（[上下文腐化 Context Rot](GLOSSARY.md#context-rot)）。
3. **阶段 3 · 控制面工程（Harness Engineering，应用团队主战场）**：
   - *干什么*：给模型搭带真实反馈闭环的运行环境——按真实词元（Token）账单做分级压缩保缓存、配隔离沙盒与权限锁、另起独立裁判验收，甚至用程序自动调优控制面配置。
   - *放到支付超时案例里*：模型能在隔离沙盒里反复查日志、改补丁、跑真单测直到全绿；但为老模型写死的保姆规则越叠越厚，换强模型后反成拖累，必须靠[消融实验](GLOSSARY.md#ablation)（每次只拆一个组件看指标掉不掉）及时减负。
4. **阶段 4 · Agent 原生训练与联合进化（Agent-Native Training & Co-Evolution）**：
   - *干什么*：用交互式强化学习（RL）把规划、调工具、自检与纠错直接训进模型权重，并基于真实轨迹协同更新模型与控制面。
   - *放到支付超时案例里*：排障直觉与跑测习惯直接长进模型权重里；但训练算力门槛极高，目前集中在头部模型厂，绝大多数应用团队当期主战场仍在阶段 2 与阶段 3。

> **一句话记住演进规律**：人类有效经验先沉淀为外部控制面（阶段 3），验证管用后再被模型厂用 RL 内化进权重（阶段 4）；旧保姆规则需消融删减，外部控制面则继续向更长周期、更高危的新边界外移。

---

## 3. 坐标系二｜生产级控制面到底管哪 6 件事？（六大耦合职责）

参考 2026 年综述（`arXiv:2606.20683`），任何生产级控制面都可拆成 **6 个强耦合的运行时职责**（形式化六元组见文末折叠库）。先看下面这张闭环图，把开篇“**修支付回调接口偶发超时**”的任务放进去跑一圈：

![生产级 Harness 六大耦合职责闭环与 3 条“牵一发动全身”连锁故障链](assets/harness-six-layers-coupling.png)

逐层看清每个部门具体替模型干了哪一步脏活：

1. **观测层（`I_obs`｜替模型戴“干净眼镜”）**
   - 排查超时时服务器一次吐出 5 万行原始日志，观测层先只截出关键报错堆栈、结构化日志和耗时指标，防噪音淹没线索；前端排查则把网页提炼成精简元素清单（DOM 快照）配截屏。→ 实战：[OpenAI 运行态可见性](../02-harness-core/cases/openai-harness-engineering.md)
2. **上下文层（`C`｜管有限窗口的留、压、保缓存）**
   - *保前缀缓存*：多轮请求只要前文一字不动，推理服务即可复用已算好的中间状态省算力省钱（[前缀缓存 KV Cache](GLOSSARY.md#kv-cache)）。
   - *真 Token 分级压 + 滞回冻结*：必须按接口返回的真实 Token 计数触发分级压缩（先缩旧工具长输出，不够再摘要），再靠[单调边界与双阈值滞回](GLOSSARY.md#monotonic-boundary)（如涨到 80% 一口气回压至 50%，中间几十步彻底冻结旧历史不改，绝不每步滑窗修改）保住缓存。→ 实战：[腾讯四级压缩](../03-memory-and-context/cases/tencent-mur-context-compaction.md) · [Manus 上下文工程](../03-memory-and-context/cases/manus-context-engineering.md)
3. **控制循环层（`L`｜管任务节奏的推进、拆步与叫停）**
   - 盯着“查日志 → 改代码 → 跑测试”步步推进，跑满上限步数立刻硬熔断防死循环。常见形态包括“推理 → 行动 → 看反馈”的 [ReAct](GLOSSARY.md#react) 闭环、确定性步骤夹模型节点的混合蓝图、跨会话交接，以及把翻 200 个文件这类脏重活派给空白窗口子智能体只带回精炼结论。→ 实战：[Anthropic 长程演进](../02-harness-core/cases/anthropic-long-running-harness.md) · [Stripe 混合蓝图](../02-harness-core/cases/stripe-minions-coding-agents.md)
4. **动作接口层（`I_act`｜给模型配安全趁手的手脚）**
   - *三种主流手脚*：隔离沙盒命令行（`CLI`）、统一工具插口协议 `MCP`（让本地与远程工具按同一标准即插即用），以及让模型写一小段带循环的代码一口气串联多步操作（`CodeAct`），配合执行前钩子锁死高危写操作。
   - *临时禁工具不破坏缓存*：切忌中途增删开头的工具说明书（一改开头就打穿 KV Cache）——商业接口走原生限定参数，自托管推理则在采样打分时把禁用工具的概率清零（[动作遮蔽](GLOSSARY.md#logit-masking)）或用响应预填充（先替模型填好回复开头，强迫它顺着指定工具名输出）锁死范围。→ 实战：[Ramp 沙盒与写锁](../02-harness-core/cases/ramp-inspect-background-agent.md) · [Manus 动作遮蔽](../03-memory-and-context/cases/manus-context-engineering.md)
5. **状态与产物存储层（`S`｜管跨步、跨天的外置硬盘与档案馆）**
   - 5 万行原始日志先落盘沙盒或低成本对象存储，窗口里只留路径按需回读；“上次修过同类连接池超时”这类跨会话长期记忆则按类别分仓隔离，冲突旧事实只标软失效留版本历史、绝不物理覆盖。→ 实战：[腾讯 Octop 记忆实践](../03-memory-and-context/cases/tencent-octop-memory.md) · [`octop-memory` 源码剖析](../03-memory-and-context/repos/octop-memory.md)
6. **验证与治理层（`V`｜拆成事前防闯祸 6a + 事后验真假 6b）**
   - *事前拦截（6a）*：进隔离沙盒、锁最小权限与总预算上限，同时严格隔离多租户的沙盒、记忆与凭据，防跨租户串扰与凭据泄漏；
   - *事后验真（6b）*：落盘后必过编译器、静态检查脚本（Linter）与自动化测试；无单测场景则另起干净上下文的独立裁判专门挑刺验收，并全程白盒记录每步 Token、缓存与拦截轨迹。→ 实战：[Shopify 跨模型安全验证](../05-eval-and-observability/cases/shopify-dispatch-security-harness.md)

---

## 4. 为什么强调“耦合”？看清 3 条牵一发动全身的连锁故障链

这 6 层绝不是各自独立的乐高积木，任何一层偷懒都会顺着闭环引爆别的层（对照图 2 下半场）：

1. **观测层偷懒 → 上下文层立刻崩盘**：一次把 5 万行原始报错直接砸进窗口，瞬间顶爆高水位被迫大压缩——前缀缓存作废，早期约束也在匆忙摘要里洗丢；
2. **动作层或上下文层乱改前缀 → 账单瞬间骤增**：中途增删工具定义或每步滑窗修改旧消息，前缀缓存全盘失效，每步都要重算整段旧历史（未命中或写入重算单价可达缓存命中读取价的数倍至十余倍，整单账单随之暴涨数倍）；
3. **验证层缺位 → 控制循环在错路上疯狂空转**：缺自动化测试或独立裁判拉刹车，循环就会把“吞掉超时报错假装修好”当正常进展狂奔，烧光预算交出废补丁。

---

## 5. 面试白板 30 秒总导航用法（先立骨架，再钻深水）

开放系统设计题（如“从零设计一个生产级编码 Agent 控制面”）开场 **30 秒**直接套用这两张地图：
1. **先切清边界**：声明“模型只管算，感知/记忆/节奏/风控全归外围 Harness”，点明当前应用团队主战场在**阶段 3**且需随模型升级做消融减负；
2. **顺图 2 报六层闭环**：一口气点出 **观测去噪 → 上下文保缓存 → 循环控节奏 → 动作配手脚 → 存储管跨天 → 事前拦截 + 事后验真**，再主动甩出上面 1 条耦合连锁反应证明实战经验；
3. **按面试官兴趣精准下钻**：追问压缩切 [Q02](../00-interview-questions/Q02-kv-cache-and-compaction.md)，追问长期记忆切 [Q03](../00-interview-questions/Q03-long-term-memory-hygiene.md)，追问评测切 [Q04](../00-interview-questions/Q04-eval-and-attribution.md)，追问长程/异步后台 Agent 切 [Q05](../00-interview-questions/Q05-background-agents-and-durable-harness.md)。

**两句高频直球追问口径**：
- **追问：“大模型半年一升级，我们搭的 Harness 会不会全白干？”** —— 为老模型写的保姆规则确实要定期靠[消融实验](GLOSSARY.md#ablation)删掉，但外围跑通的经验会沉淀进新模型权重，Harness 不会消失，而是向更长周期、更严安全隔离的新边界外移。
- **追问：“6 个模块拆成独立插件各干各的不行吗？”** —— 不行，它们共用同一条上下文窗口与反馈闭环：观测不截断会直接打爆缓存，动作中途改工具表也会让前文缓存全废，必须联合设计与验收。

---

## 6. 折叠证据库（按需展开：论文形式化六元组、四阶段速查表与延伸导航）

<details>
<summary>展开查看：综述形式化六元组、手册简写对照表、四阶段速查表及延伸阅读入口</summary>

### ① 综述形式化六元组与手册简写对照（摘自 `arXiv:2606.20683`）

形式化表达：$\mathcal{H} = \langle \mathcal{I}_{\mathrm{obs}},\ \mathcal{C},\ \mathcal{L},\ \mathcal{I}_{\mathrm{act}},\ \mathcal{S},\ \mathcal{V} \rangle$

| 论文符号 | 手册简写 | 中文职责名 | 英文原名 |
|---|---|---|---|
| $\mathcal{I}_{\mathrm{obs}}$ | `I_obs` | 观测层 | Observation Interface |
| $\mathcal{C}$ | `C` | 上下文层 | Context Manager |
| $\mathcal{L}$ | `L` | 控制循环层 | Control Loop |
| $\mathcal{I}_{\mathrm{act}}$ | `I_act` | 动作接口层 | Action Interface |
| $\mathcal{S}$ | `S` | 状态与产物存储层 | State & Artifact Store |
| $\mathcal{V}$ | `V` | 验证与治理层 | Verification & Governance |

### ② 四阶段演进速查表

| 阶段 | 核心关注点 | 典型手段 | 核心瓶颈 |
|---|---|---|---|
| **Phase 1 · Prompt Engineering** | 单次问答怎么问准 | CoT、Few-Shot、角色设定、结构化输出 | 开环单轮，遇长任务多工具立刻失效 |
| **Phase 2 · Workflows & Context Engineering** | 有限窗口信息流与带分支固定步骤 | RAG、查询改写、DAG 工作流、摘要压缩 | 前馈写死缺纠偏闭环；长链路易腐化与控本难 |
| **Phase 3 · Harness Engineering** | 运行环境、缓存、隔离与负反馈闭环 | 真 Token 分级压缩、KV 缓存保活、沙盒权限、独立裁判、多模型协同、`Meta-Harness`（程序自动调优外围配置的元框架） | 脚手架过厚反拖慢强模型，需持续消融减负 |
| **Phase 4 · Agent-Native Training & Co-Evolution** | 模型权重与运行时联合进化 | 交互式 RL 内化规划、调工具、验证与报错恢复；基于执行轨迹协同更新模型与控制面 | 训练成本极高，集中于头部模型厂 |

### ③ 配套延伸阅读
- **核心面试真题**：[Q01 · 模型与 Harness 耦合瓶颈](../00-interview-questions/Q01-model-vs-harness-bottleneck.md) · [Q02 · 上下文压缩防爆防失忆](../00-interview-questions/Q02-kv-cache-and-compaction.md) · [Q03 · 长期记忆治理](../00-interview-questions/Q03-long-term-memory-hygiene.md) · [Q04 · 评测与归因](../00-interview-questions/Q04-eval-and-attribution.md) · [Q05 · 长程后台 Agent](../00-interview-questions/Q05-background-agents-and-durable-harness.md)
- **底层综述拆解**：[arXiv:2606.20683 综述反向拆装](../02-harness-core/papers/2606.20683-agent-harness-survey.md)

</details>
