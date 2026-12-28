---
id: C-ramp-inspect
type: case
harness_layers: [I_obs, C, L, I_act, S, V]
concepts: [harness, sandbox-prewarming, delegated-auth-pr, sse-observability, steelman]
answers_questions: [Q01, Q05]
status: verified
---

# Ramp Inspect｜30% 合并 PR 背后的秒级沙盒预热、多人协同与防自审架构

> - **一手来源**：Zach Bruggeman、Jason Quense、Rahul Sengottuvelu，《Why We Built Our Own Background Agent》（Ramp Builders Blog，2026 年 1 月 12 日）
> - **系统定位**：覆盖执行 [Harness](../01-foundations/GLOSSARY.md#harness) 的 **运行态观测（$\mathcal{I}_{\mathrm{obs}}$）+ 极速沙盒执行（$\mathcal{S}$）+ 多人协同状态同步 + 安全鉴权（$\mathcal{V}$）**，展示了中型高增长科技公司如何无需自建重型 EC2 池，借助现成云基础设施（Modal + OpenCode + Cloudflare Durable Objects）搭建出全公司 **~30% 合并 PR** 占比的后台编码 Agent `Inspect`。
> - **对应面试真题**：[Q05 · 存量业务如何落地后台无人值守 Agent 与长寿控制面](../00-interview-questions/Q05-background-agents-and-durable-harness.md) · [Q01 · 模型与 Harness 耦合瓶颈](../00-interview-questions/Q01-model-vs-harness-bottleneck.md)

---

## 1. 先看核心定位与北极星指标：为什么“快到只受首字延迟限制”的后台 Agent 完胜本地工具？

很多团队纠结做本地 IDE 插件还是云端后台 Agent。Ramp 的核心判断是：**只要把云端沙盒冷启动压缩到用户感知不到（只剩模型首字延迟 TTFT），后台 Agent 就在能力、并发与跨端体验上全面胜过本地工具**——不占本机资源、无限并发（同一需求可同时开多个模型/方案赛马）、睡前手机发任务、早起直接审 PR。

- **真实落地成绩**：上线仅数月，**全公司前后端合并 PR 中约 30% 由 `Inspect` 编写**，零行政强制，完全靠 Slack 公共频道里的可见效果自发传播；
- **唯一核心北极星指标**：团队在内部统计页最盯紧的是**“会话最终转化为合并 PR 的数量”**（辅以近 5 分钟活跃发指令人数），因为只有真正被合进主干的 PR 才代表有效产出，而不是虚高的对话次数。

---

## 2. 本篇核心术语速查（冷打开零门槛）

| 术语 | 大白话解释 | 详见词典 |
|---|---|---|
| **沙盒秒级预热与写锁同步** | 定时打镜像快照 + 打字即预热 + 未同步完允许先只读、钩子锁死写操作直到同步完成。 | [GLOSSARY](../01-foundations/GLOSSARY.md#sandbox-prewarming) |
| **用户身份代开 PR 防自审** | 克隆代码用机器 App 令牌，提 PR 由外置 API 用触发人的个人令牌代开，防员工自审自合。 | [GLOSSARY](../01-foundations/GLOSSARY.md#delegated-auth-pr) |
| **Cloudflare Durable Objects** | 边缘分布式有状态对象服务，Ramp 为每个会话分配独占实例与独立 SQLite 库，百并发流式写入零锁竞争。 | — |
| **OpenCode（Server-First）** | 开源编码 Agent，内核以服务端优先设计，终端/桌面端只是上层客户端，方便挂载 Slack/Web/插件多端入口。 | — |

---

## 3. Ramp Inspect 的三层轻量化云端架构（可直接复刻的工程蓝图）

### 第一层：Modal 云沙盒 + 极限冷启动优化 + `OpenCode` 内核
每个会话运行在独立 Modal 虚拟机沙盒里，配齐与本地工程师完全一致的全套工具栈（`Vite` 前端构建工具、`Postgres`、`Temporal` 分布式工作流引擎，外接 Sentry 报错、Datadog 监控、LaunchDarkly 特性开关、Braintrust 评测、GitHub、Slack、Buildkite CI），支持后端跑测查遥测、前端实时截图与可点击预览。团队在沙盒与内核层做了四项关键设计：
1. **每 30 分钟增量快照底座**：镜像仓库为每个代码仓每 30 分钟重建一次完整镜像并存快照（拉代码、装依赖、预构建、甚至**预先跑一遍应用与测试套件把编译/测试缓存写热**），会话启动时最多只需拉取最近 30 分钟的增量提交；任务结束再存快照，用户后续追问直接热恢复；
2. **[打字即预热 + 读写分离写锁同步](../01-foundations/GLOSSARY.md#sandbox-prewarming)**：用户刚在输入框敲字就开始后台拉起沙盒（按回车前已就绪）；更巧妙的是，即使最新 30 分钟的 `git` 增量同步尚未结束，系统也允许 Agent **立刻开始只读探索代码**，同时通过 `OpenCode` 插件监听 `tool.execute.before` 钩子**卡死所有文件写/改操作，直到同步完毕才放行**；
3. **选用开源 `OpenCode` 的深层考量**：除了服务端优先架构、强类型 SDK 与插件体系便于对接多端外，Ramp 点出一条常被低估的 AI 研发原则——**开源源码本身就是最准确的真源文档**，遇到文档不清时可直接让 AI 读 `OpenCode` 源码确认行为，避免模型靠幻觉瞎猜运行时逻辑；
4. **队列式追问 + 自主派生子会话**：执行期间用户发来的补充想法按队列排队顺序执行（同时保留中途停止能力）；给主 Agent 提供 `spawn session`（拉起子会话）和 `read status`（查子会话状态）工具，使其能自主并发调研跨仓库代码或把大需求拆成多个小 PR。

### 第二层：Cloudflare Durable Objects 多端同步 + 多人协同 + 防自审安全鉴权
1. **每会话独占 SQLite 消除并发锁**：基于 Cloudflare Durable Objects 与 Agents SDK，**每个会话拥有独立的 SQLite 数据库**，数百会话并发实时流式吐 Token 互不干扰；借助 WebSockets Hibernation API，空闲长连接几乎零算力成本保活；
2. **多人协同（Multiplayer）**：把会话与单一作者解耦（每条提示词独立记录发起者归属），PM、设计师和多位工程师可以像协作同一个 Git 分支一样同时进入同一会话做实时 QA、直接让 AI 现场修改评审意见；
3. **[用户个人 Token 代开 PR（关键安全细节）](../01-foundations/GLOSSARY.md#delegated-auth-pr)**：定时构建快照时因不知谁会使用，用 GitHub App 安装令牌克隆；沙盒推完分支后仅向 API 发分支与会话事件，**用户个人 GitHub OAuth 授权令牌严格留在外置 API 控制面（绝不进入沙盒虚拟机）**，由 API 用该令牌调 GitHub 接口代开 PR，并通过 `Webhook`（事件回调通知）追踪合并与关闭——**绝不用 GitHub App 机器人身份开 PR，否则触发者本人就能在 GitHub 上直接点 Approve 自审自合，制造严重的代码安全后门**。

### 第三层：多入口客户端（降门槛 + 省 Token 巧思）
- **Slack 入口（靠快模型路由降低心智负担）**：不强迫员工背机器人命令语法，直接自然语言聊天；后台用无推理快模型（原文用 `GPT 5.2 with no reasoning`）结合消息内容、线程上下文、频道名与仓库描述自动路由目标仓库，且**必留 `unknown` 兜底选项**（拿不准时直接反问用户），并用 `Slack Block Kit`（交互卡片界面）清晰展示工作状态；
- **Web 入口**：桌面与移动端自适应，内嵌**运行在沙盒里的托管 VS Code**（无需本地克隆即可手动微调代码）与**实时桌面流**（可看 Agent 操作浏览器并自动把修改前后截图附进 PR 描述）；
- **Chrome 扩展（前端省 Token 绝招）**：面向非研发人员圈选页面提修改需求，**不发送昂贵的整张高清截图，而是通过 DOM 与 React 调试内部节点直接提取选中区域的完整组件树**（类似 React Grab），既精准定位源码组件又大幅省 Token；分发走企业设备管理策略（MDM `ExtensionInstallForcelist`）配合内部更新服务，绕开应用商店审核直推全员浏览器。

---

## 4. [双向钢人](../01-foundations/GLOSSARY.md#steelman)：正方含金量 × 80K 面试官五重挑刺

### 🟢 正方钢人：这篇实战相比重型自建平台，最具穿透力的设计是什么？
1. **把“冷启动延迟”与“安全权限”打磨到工程极致**：`30 分钟热缓存快照 + 打字即预热 + 只读先行/钩子锁写` 这套组合拳，以及“外置 API 用个人 Token 代开 PR 防自审”的安全隔离设计，都是普通教程里绝不会写的一线真功夫；
2. **极低基建门槛的可复制架构**：用 Modal（沙盒快照）+ OpenCode（开源服务端内核）+ Cloudflare Durable Objects（会话级独立 SQLite 状态同步）三块现成积木拼出 ~30% 合并 PR 占比，非常适合中大型团队快速落地。

### 🔴 反方钢人（5 个深水安全、FinOps 与治理边界，面试务必主动点透）

1. **风险一：间接提示词注入、多人协同越权与镜像快照密钥残留（三大安全漏洞）**
   - *漏洞*：① **间接提示词注入**：Slack 消息、Sentry 报错日志与 Chrome DOM 均为不可信输入，若诱导沙盒篡改 `.github/workflows/**` 或外泄敏感数据，单靠“用个人 Token 开 PR”拦不住恶意代码借高级工程师身份入审；② **Multiplayer 代理人越权（Confused-Deputy）**：若无 `payments-api` 写权限的 PM/外包加入高级工程师会话发指令改代码，用发起人 Token 代开 PR 会绕过仓库 RBAC 权限并破坏 SOC2/SOX 审计；③ **快照密钥残留**：每 30 分钟克隆并预跑单测打快照前，若未彻底清除 `.git/config` 中的安装令牌与测试 `.env` 密钥，凭据会直接泄漏进后续全部沙盒！
   - *工程对策*：① API 层强制用最小粒度 Fine-Grained Token（仅开 `pull_requests: write`，严禁 `workflows: write`），并用 GitHub Rulesets 禁止无人值守推送修改 `.github/workflows/**` 与 `CODEOWNERS`；② Multiplayer 执行前做**逐条提示词目标仓 RBAC 鉴权**并记 `Co-authored-by` 审计日志；③ 镜像构建脚本末尾强制执行**凭据擦除校验**再打快照。
2. **风险二：每 30 分钟全仓构建快照在多微服务架构下会触发 FinOps 爆仓**
   - *漏洞*：按 `48 次/天 × 单次构建分钟 × 仓库数` 算，3–5 个大仓很便宜，但若 400 个微服务仓盲抄 Ramp，每天就是 **19,200 次镜像与测试构建**，直接打爆构建集群。
   - *工程对策*：采用**分级预热**——Top 10–20 核心热仓跑 30 分钟快照，其余长尾仓改**惰性刷新**（仅当有新提交且 24 小时内有活跃会话时才重建）。
3. **风险三：未同步完先只读探索存在“陈旧上下文污染（Stale-Read Risk）”**
   - *漏洞*：高频提交的核心公共文件（路由表、公共类型）若在同步前被读到旧版，同步完成后若不强制重读已变更文件，仍会写出基于过时假设的错误补丁。
   - *工程对策*：git 同步完成后对比 `sync_diff_files ∩ agent_already_read_files`，交集非空则强制提示重读后再放行编辑。
4. **风险四：放开 `spawn session`（自主派生子会话）缺乏显式递归深度与成本熔断护栏**
   - *漏洞*：绝不能把防扇出风暴寄托在“模型够聪明能管住自己”上——遇到模糊大需求或接口抖动时极易账单爆炸。必须在控制面写死**最大嵌套深度（`depth ≤ 2`）、单任务最大并发子会话数（`≤ 5`）与总 Token/时长硬预算熔断**。
5. **风险五：外接全套运维工具权限与单一“合并 PR 占比”指标的古德哈特陷阱**
   - *漏洞*：沙盒外接的 Sentry / Datadog / LaunchDarkly 等[可观测](../01-foundations/GLOSSARY.md#sse-observability)与开关工具必须锁死**只读最小权限**防提示词注入误改线上开关；同时单盯“~30% 合并 PR 占比”易诱发评审疲劳与橡皮图章式盲批，必须叠加**7 天回滚率、AI vs 人工线上缺陷逃逸密度、14 天代码返工率与人工审阅耗时**四项反制指标。

---

## 5. 50 秒独立面试口播

<!-- spoken-script:start -->
> Ramp 用现成云积木搭出后台 Agent Inspect，数月拿下全公司约三成合并 PR，北极星指标盯死合并转化。
>
> 沙盒层靠三招压扁冷启动。Modal 每半小时预建热缓存快照，打字即预热。未同步完允许先只读探索，但用 OpenCode 钩子锁死写操作。
>
> 状态层用 Durable Objects 为每会话配独立 SQLite，消除百并发锁竞争并支持多人协同。
>
> 安全上令牌严留外置 API，用触发人个人令牌代开 PR 堵死自审漏洞。入口上 Slack 快模型路由仓库，插件直抽 React 组件树省 Token。
>
> 挑刺补三道锁：快照清凭据并按仓分级预热，多人协同做逐条鉴权防越权，子会话设硬熔断。
<!-- spoken-script:end -->
