---
id: R-deepseek-harness
type: repo
harness_layers: [I_obs, C, L, I_act, S, V]
concepts: [harness, spatiotemporal-composability, deterministic-verifier, ablation, sse-observability, kv-cache]
answers_questions: [Q01, Q05]
status: verified
---

# DeepSeek Harness（`dsh`）真源码剖析：从 Cordis 微内核到生产级 Agent 控制面的完整拼图

> - **剖析对象与锁定版本**：[`deepseek-ai/deepseek-harness`](https://github.com/deepseek-ai/deepseek-harness)（MIT 开源，本文核验锁定 `master` 分支 commit `c66d0951286d8351e85186dc50d660ae2703ba4c`，2026 年 12 月 29 日）
> - **前置衔接与阅读定位**：[arXiv:2608.25512 · Cordis 原论文拆解](../papers/2608.25512-cordis-spatiotemporal-composability.md) 讲透了底层 **70%（通用插件微内核：热装卸、自动依赖启停、防死锁退场、事务型热替换）**；本篇直接钻进 `dsh` 真源码，补齐真正把它变成生产级 Agent [Harness（运行时控制面）](../../01-foundations/GLOSSARY.md#harness)的上面 **30%（叠层装配、三层能力接缝、回合与工具拦截流水线、以及“凡模型可见必先落盘”的会话日志）**，并在末尾结合 3 篇独立非安全实证论文给它做一次冷酷体检。
> - **关联面试枢纽**：[Q01 · 模型与 Harness 耦合瓶颈](../../00-interview-questions/Q01-model-vs-harness-bottleneck.md) · [Q05 · 存量业务后台 Agent 与长寿控制面](../../00-interview-questions/Q05-background-agents-and-durable-harness.md)

---

## 1. 先建一个贯穿全篇的实战画面：让 `dsh` 帮你修一个真实 Bug

先忘掉“微内核”“事件溯源”这些大词，想象你坐在工位上用 `dsh` 跑一个最日常的编码任务：

> 你给 Agent 发了一句话：**“修掉 `pay.ts` 的空指针 Bug，跑单元测试确认通过；一会儿如果第一版改法太脏，我还想回到刚定位完 Bug 的那一步，开条分叉试试第二种修法。”**

要把这件看似普通的事在生产环境跑稳，光靠底层 Cordis 插件框架远远不够，你马上会撞上 **4 道业务与数据面的硬关卡**：
1. **怎么把几十个插件拼成一套能跑的产品？**（同一套代码既要出 Web 界面、又要出命令行 CLI、还要在 macOS / Linux 用 Bash、在 Windows 用 PowerShell，不能靠写死一堆 `if/else` 主程序）；
2. **今天在本机跑命令，明天企业要求切进远程容器沙盒，难道要把所有工具代码重写一遍？**
3. **模型突然想执行一条危险命令，或者跑到一半上下文快满了、或者流式输出断网重试，安全审批和压缩插件到底插在主循环的哪一行？**
4. **流式报错重试了一半的废话不能污染下一轮上下文，但运维排错又要留档；人类要看完整聊天记录，模型要看压缩后的精简上下文；还要支持从半路分叉开新会话——数据到底怎么存？**

下面我们跟着这一个修 `pay.ts` 的任务，翻开 `dsh` 真实源码，把这 4 块拼图一块块装齐。

---

## 2. 拼图一｜无特权内核的配置叠层装配（Profiles × Bundles × 补丁）

传统 Agent 框架通常会写死一个庞大的 `core.ts`：里面硬编码了主循环、默认模型、工具列表和操作系统判断。你想把命令行版改成极简 SDK、或者换掉默认主循环和文件系统，只能去改框架源码。

`dsh` 反过来做到**彻底没有写死的特权内核**——连模型接入、会话存储、工具表、甚至 **Agent 主循环本身（`agent-loop`）**，全都是平级的 Cordis 插件（这样不用分叉框架源码，就能按场景直接替换主循环实现），靠**三层配置像贴膜一样一层层叠出来**：
1. **底座包（`dsh-base` Bundle）**：把各端公用的模型连接、工具集、持久化日志、权限和沙盒默认项一次性装好（唯一例外是极简模板 `sdk-minimal`，自带独立精简树不叠 `dsh-base`）；
2. **场景包与配置档案（Profile）**：在 `dsh-base` 之上叠一层场景包，瞬间变成 `web`（网页端）、`headless`（无头命令行）、`sdk`（编程接口）或 `acp`（编辑器/IDE 接入协议模式）；
3. **用户补丁（`cordis.patch.yml`）**：最后盖上用户自己的补丁，按插件行 `id` 点名改配置或禁用。

直接看真源码里 `packages/bundle/base/cordis.patch.yml`（L15–L580 节选）的真实片段，10 秒看懂它怎么干活：

```yaml
# 节选自 packages/bundle/base/cordis.patch.yml（锁定 commit c66d0951）
# 注释原则 1（L12-L13）：行顺序不代表启动顺序（全靠 Cordis 服务依赖自动唤醒）
# 注释原则 2（L6-L10）：上层补丁按 id 覆盖时“整块替换 config”，不做字段合并
- insert:
    - id: llm
      name: '@deepseek-ai/dsh-llm'
    - id: session
      name: '@deepseek-ai/dsh-session-store'
    # ...
    - id: sandbox-policy
      name: '@deepseek-ai/dsh-sandbox-policy'
      config:
        mode: !!js process.env.DSH_PERMISSION_MODE ?? 'workspace-write'
    - id: bash-sandbox                              # macOS / Linux 启用，Windows 自动禁用
      name: '@deepseek-ai/dsh-bash-sandbox'
      disabled: !!js process.platform === 'win32'
    - id: pwsh-sandbox                              # Windows 启用，其余系统自动禁用
      name: '@deepseek-ai/dsh-pwsh-sandbox'
      disabled: !!js process.platform !== 'win32'
    # ...
    - id: agent-loop                                # L573-L574：连默认主循环本身也是普通插件行
      name: '@deepseek-ai/dsh-agent-loop'
```

这段不到 25 行的真实配置里，藏着 3 条极实用、面试能直接讲的工程设计：
- **配置即白盒装配图**：敲一句 `dsh --profile web --dump-config`，能把当前机器拼出来的整棵插件树原样打出来，任意一行都能被上层补丁无侵入替换。
- **跨平台不用写死在业务代码里**：通过 `!!js` 表达式在加载决策时动态算 `disabled`，macOS/Linux 自动挂载 `bash-sandbox + tool-bash`，Windows 自动切成 `pwsh-sandbox + tool-pwsh`，两边复用完全一致的文件安全边界（Windows 下靠系统降权令牌与目录权限表锁死进程越权读写）。
- **两条防踩坑硬约束（源码明确写死）**：① 补丁改某个插件时是**整块替换整个 `config`**（不做深层字段合并）——如果做字段合并，很容易隐式残留底层配置里的宽松权限或删不掉的旧键；整块替换虽然要求把保留字段写全，但最终生效配置完全显式、一眼可审计；② 同一服务键严禁双注册——底座已经挂了沙盒文件系统 `fs-sandbox`，如果你在上层补丁里顺手多加一个无沙盒的本地文件插件 `dsh-fs-local`，启动会直接报错拒绝加载，防止安全防线被静默绕过。

---

## 3. 拼图二｜三角色“能力接缝”（Capability Seams）：换底层，上层工具一行不改

现在回到修 `pay.ts` 的场景：今天你在自己电脑上跑单元测试，明天公司要求所有命令和代码分析必须关进远程云沙盒里跑。看看为什么传统框架一到这步就得大面积重写代码，而 `dsh` 一行工具代码都不用改：

```ts
// 教学伪代码对比：工具层与底层执行器是否解耦
// ❌ 传统写法：工具直接调本机 child_process.exec，想切远程沙盒只能把每个工具重写一遍
toolBash.execute = (cmd) => child_process.exec(cmd)

// ✅ dsh 能力接缝：工具只认统一接口 ctx.subprocess，底层是本机还是远程容器由配置切换
toolBash.execute = (cmd) => ctx.subprocess.spawn(cmd)
```

`dsh` 在 `docs/architecture.md` 和 `docs/capability-seams.md` 里定了一条硬规矩：任何可替换的系统能力，都必须拆成**三个解耦角色**，合称一道**能力接缝（Capability Seam）**：

1. **接口定义（Service Definition）**：只声明统一的方法签名（比如 `ctx.fs` 负责读写文件、`ctx.subprocess` 负责拉起子进程），不管底层跑在哪；
2. **底层实现（Service Provider）**：真正干活的后端——可以是本机磁盘和进程，也可以是远程容器沙盒；
3. **上层消费者（Consumer）**：暴露给大模型的工具包装层（如 `tool-bash`、持久终端 `tool-terminal`、`tool-fs`），只管调统一接口。

![DeepSeek Harness 叠层装配与三角色能力接缝](../assets/dsh-layer-and-seams.png)

**为什么切掉 `ctx.fs` 和 `ctx.subprocess` 这两个底层实现，就能把 Bash、持久交互终端（PTY）和代码诊断语言服务（LSP，如 `tsserver`）一起无感迁进远程沙盒？** 因为这三者底层本质都是“在目标环境拉起子进程 + 读写当地代码文件”——在 `dsh` 里，`ctx.fs` 与 `ctx.subprocess` 共享同一个执行世界，只要在配置里把这两个后端一起指向远程容器，上层所有工具天然一起落在远程容器里读写远程的 `pay.ts`，一行工具代码都不用分叉！子代理（Subagent）接缝同理：上层统一调 `subagent` 工具，底层既可以拉起一个全新的本机子 Agent，也可以把这轮任务委托给另一个外部产品去跑。

---

## 4. 拼图三｜一次 Turn / Step 的拦截流水线：审批、压缩和防绕过护栏插在哪？

现在你把“修 `pay.ts` 并跑测试”发给了 Agent。让我们跟着真源码 `packages/core/agent-loop/src/agent.ts`（L291–L614）和 `packages/core/tools/src/pipeline.ts`（L170–L641），走一遍请求从进门到执行工具的真实轨迹。

先分清 `dsh` 里的**三类事件**，每类各司其职不串台：
- **Session 持久事件（`turn/*`、`step/*`、`user/message`、`assistant/message`、`tool/*`）**：记录事实，**必须写盘**，进程重启也能原样重放；
- **Agent 实时控制事件（`agent/*`）**：只在内存里运行，用来拦截或改写正在进行的推理步（比如上下文压缩、错误重试、回合收尾续跑）；
- **能力域事件（`tools/*`、`fs/*`）**：挂在工具或文件操作前后，用来插权限审批、超时重试、写前先读检查，**完全不需要改动 Agent 主循环一行代码**。

![DeepSeek Harness Turn/Step 控制流水线与工具执行四道安检门](../assets/dsh-turn-tool-pipeline.png)

看清上面两条主干道，就能回答面试官关于“Hook 与安全护栏怎么设计”的全部深水追问：

### ① 上半场：一次 Turn 里的每一步怎么控节奏？（`agent.ts` L291–L614）
在 `dsh` 里，**1 个 Step（步）= 1 次调模型 + 执行它叫出的工具**；**1 个 Turn（回合）= 0 到多个 Step**，直到不再有工具待执行、也没有新输入才结束。每步穿过三个关键钩子：
1. **步前冻结与预检（`agent/pre-step`）**：发请求前，主循环先把本步可用工具列表拍成不可变快照（防中途插件热插拔导致工具表漂移），再走 `agent/pre-step`——它采用**洋葱圈拦截**（类似 Web 中间件一层包一层，既能改写输入消息，也能中途直接返回 `reject` 截停这一步、省下一次模型调用）。基础压缩插件 `dsh-compaction-basic` 就挂在这里，在拼请求前提前检查上下文压力。
2. **请求收尾与本步内重试（`agent/request-finish`）**：模型流式吐完后触发。如果撞上上下文溢出报错，压缩插件在这里直接对旧工具结果做剪枝或摘要，然后返回 `retry`——主循环就在**当前未关闭的 Step 内原地重发**，复用已冻结的工具快照与系统提示词，既不重复跑 `pre-step` 也不重复写入用户消息；而且如果刚做过压缩，重发时会自动清空旧的增量系统段、重建干净的系统提示头，避免残留脏增量碎片，同时为后续轮次建立稳定的[前缀缓存（KV Cache）](../../01-foundations/GLOSSARY.md#kv-cache)。
3. **回合收束检查点（`agent/turn-stopping`，`agent.ts` L384）**：当模型不再叫工具、准备自然收尾，且待处理的新用户消息队列（收件箱）也为空时，主循环按顺序串行通知 `agent/turn-stopping`。如果有长期目标模块想继续推进任务，就可以经由 `agent/*` 注入下一步待办唤醒续跑——这和 Claude Code 的 Stop Hook 思想同源，但彻底做成了可热插拔的事件钩子。

### ② 下半场：模型调用工具时，必须过的 4 道安检门（`pipeline.ts` L170–L641）
假设修 `pay.ts` 时模型发起了工具调用——正常情况是跑 `pytest`，危险情况是试图执行 `rm -rf` 或改 `.env`。进入安检门前，并发调度先执行一条 **Fail-Closed（拿不准或抛异常时一律取最保守的安全态）**规则：同一轮模型同时吐出多个工具调用时，只有工具显式返回 `isConcurrencySafe === true` 才允许并发，否则一律独占串行（`pipeline.ts` L170–L180），防多个写文件工具同时撞车。接着每笔调用严格穿过与上图一一对应的 **4 道安检门**：

1. **门 1｜策略预检（`tools/pre-execute`）**：插件按洋葱圈顺序检查 Hook、权限与沙盒策略，输出三态结果：`allow`（放行，如只读查询或工作区内 `pytest`）、`deny`（直接拒掉）或 `ask`（高危动作需弹窗问人）。
2. **门 2｜单次人工审批（`ctx.approval`）**：只有门 1 返回 `ask` 才触发弹窗审批；如果当前是无人值守后台（缺少审批界面）或用户点取消，同样按 Fail-Closed 一律拒掉。
3. **门 3｜不可绕过的单调安全护栏（`checkGuards`，`pipeline.ts` L328）**：**为什么有了门 1 拦截链还不够？** 因为普通洋葱圈链允许后来注册的插件插队、甚至把前面插件的拒绝改判成放行；单调护栏硬焊在门 2 之后，**只准投“拒绝”或“弃权”、绝不能把拒绝翻成放行，也不允许普通插件调整顺序**——哪怕前面全放行甚至人误点“允许”，撞上宿主底线（例如越出沙盒写敏感路径）依然一票否决。
4. **门 4｜环绕执行、后处理与冻结落盘（`tools/execute` → `tools/post-execute` → `tools/result`）**：外层包住超时、重试和指标打点（若修改文件，底层还会触发 `fs/*` 钩子检查“改前必须先读过”）；拿到结果后经 `tools/post-execute` 做脱敏、截断或追加提示，完成内容归一化后广播不可篡改的 `tools/result` 并写入持久日志。万一步骤中途崩溃，主循环会自动把“已发出但没等到结果的工具调用”补齐报错结果写盘（`agent.ts` L355–L373），绝不留悬空孤儿调用破坏下次模型协议。

---

## 5. 拼图四｜“凡模型可见，必先落盘”的会话日志与分叉投影

前面 3 块解决的都是**代码怎么装配、怎么拦截**；最后这块解决最容易出事故的**状态数据面**。

试想修 `pay.ts` 时遇到三件麻烦事：① 模型流式吐到一半断网重连了，刚才那半截乱码该留还是该删？② 上下文太长触发了压缩，模型需要看压缩摘要，但你回头复盘想看原始完整对话怎么办？③ 你想从第 2 轮定位完 Bug 的节点“分叉”出一条平行会话，试试第二种改法怎么办？

`dsh` 在 `packages/core/session/src/` 里定了一条硬原则：**Model-visible means logged（凡是模型看得到的东西，必须先写进不可变追加日志）**。模型输入的 `messages[]` 从来不是内存里随手改的数组，而是每次按需从同一份追加式纯文本日志 `session.vN.jsonl[.zstd]`（`JSONL` 即每行一条独立 JSON、只追加不改旧行，`.zstd` 为可选 Zstandard 压缩）**投影推导**出来的。

![DeepSeek Harness 事件溯源 Session 日志：一份追加日志如何同时服务模型、人类、分叉与遥测](../assets/dsh-session-projection-bench.png)

翻开真源码里的 3 个关键文件，四条精妙机制一目了然：

1. **同一份追加日志，靠事件类型隔离“成功回复”与“失败尝试”（`surface.ts` L120–L152，`agent.ts` L491–L587）**
   - 正常完成的模型回复写为 **`assistant/message`**；
   - **流式报错、被压缩触发重试、或还没吐出内容就被取消的半截流，写为 `assistant/attempt`**（如果用户主动中止且模型已经吐出部分内容块，源码 `agent.ts` L529 会带 `interrupted: true` 记为 `assistant/message` 保留现场）。
   - 推算下一轮模型历史时，`deriveEventMessage()` 只收属于“表面视图”（即专门算给模型看的当前有效对话视图）的消息事件（跳过空内容消息防协议报错），遇到 **`assistant/attempt` 直接返回 `null`**——既把失败现场完整留档给遥测与复盘，又**绝不污染下一轮模型上下文**！
2. **一份日志服务多种只读视图：压缩不删原件 + 纯函数汇总（`surface.ts` L77–L106）**
   - 触发上下文压缩时，`dsh` 绝不删改旧日志，而是往末尾追加一条带 `surfaceOp: { op: 'replace', startSeq, endSeq }` 的替换节点。推导模型历史时，表面视图把 `[startSeq .. endSeq]` 区间遮蔽掉、只喂压缩摘要；而给人类看聊天记录时，界面只读原始追加（`append`）事件——人类看过的历史永不凭空消失。
   - 同理，Web 会话列表、待办收件箱、子代理目录等衍生界面状态，全部注册在 `ctx.sessionProjections` 上做**纯函数折叠**（按顺序扫描日志事件、像 `reduce` 汇总账本一样算出视图，绝不改动原日志），彻底与主循环解耦。
3. **30 行代码搞定精准会话分叉（`packages/core/session/src/fork.ts` L21–L30）**
   - 要从第 2 轮分叉试第二种修法，先让持久化后端排空父会话未刷盘的写入，再跑极简的 `buildForkSeed(events, boundary)`：
     ```ts
     // 真实源码：packages/core/session/src/fork.ts L21-L30（commit c66d0951）
     export function buildForkSeed(events: readonly SessionEvent[], boundary: SessionSeqType): SessionEvent[] {
       const prefix = events.slice(0, boundary + 1)
       prefix.push({
         type: 'session/end-seed', seq: SessionSeq(boundary + 1),
         time: events[boundary]!.time,
         data: { inherited: true },
       })
       return prefix.concat(openTurnClosers(prefix, { kind: 'forked' }))
     }
     ```
   - 逻辑一目了然：切出 `[0 .. boundary]` 事件前缀 → 插一条 `session/end-seed` 继承边界标记 → 用 `openTurnClosers()` 自动补齐尾标 → 交给 `ctx.agents.createFromData()` 直接拉起独立子会话。**为什么要补 `openTurnClosers`？** 因为切片可能正好截在某一轮还没自然收尾的半途，如果不补齐 `forked` 结束标记，新会话重放日志时状态机会卡在“上一轮仍在运行”的脏状态！
4. **防静默损坏的磁盘版本迁移与未知事件门禁（`known-event-types.ts` L22–L89 & `docs/architecture.md`）**
   - 磁盘文件按版本号命名（`session.jsonl` → `session.v1.jsonl[.zstd]`），**已发布的旧版本文件永不原地改名或覆盖**；写模式打开旧日志时，串联相邻的单步迁移包（`vN → vN+1`）校验通过后，再独占发布新版文件。
   - 如果旧版本程序读到了未来新版写出的陌生事件类型，`KNOWN_SESSION_EVENT_TYPES` 检查到它既不在已知清单里、又没带 `ignorable` 可忽略标记，就会**直接报错拒读**，绝不静默跳过导致重建出残缺历史。

---

## 6. 跳出源码做冷酷体检：3 篇非安全实证论文点破 `dsh` 的真实边界

看完源码很容易觉得 `dsh` 的“全插件 + 能力接缝 + 事件溯源日志”优雅到无敌。但在 50–80K 架构面试里，**只夸不挑刺等于外行**。2026 年下半年三篇独立研究论文（已排除安全攻防方向）正好对 `dsh` 做了三次硬核外部体检，每一条都是面试杀手锏：

1. **体检一｜架构殊途同归，但全行业都缺“外部防篡改可验证性”（`arXiv:2608.23953`，Dai Jiahong，2026 年 8 月）**
   - 论文锁定源码 commit 横向解剖了三条理念截然相反的开源编码 Harness：**LangChain `deepagents`**（开箱即用、内置规划与记忆组件的大而全路线）、**Earendil `pi`**（只保留最薄核心循环的极致精简路线）、以及全插件化的 **DeepSeek `dsh`**。
   - 结果发现：大而全的在不断做减法，极简的在不断补耐久基建，最终三家**收敛到了完全相同的 5 个核心构件**——① 商品化的主循环、② 追加式可重放会话日志、③ 把模型怪癖存成配置数据而非写死代码、④ 上下文渐进披露、⑤ 显式扩展接缝。
   - **唯一三家都没做出的缺口**：**外部可验证性（External Verifiability）**——`dsh` 的日志虽然可重放，但依然默认“你必须信任运行它的宿主进程没篡改日志”；一旦进入金融、合规、医疗等强溯源场景，仍缺少让外部审计方无需信任运行时本身就能校验的防篡改记录。
2. **体检二｜优雅插件架构 ≠ 对所有模型都更准更省（`arXiv:2610.00917`，Yixuan Li 等，2026 年 10 月）**
   - 论文在覆盖工具调用、命令行交互与真实终端排错的 3 个基准（`TUA-Bench`、`ALE-CLI`、`Terminal-Bench 4`）上，把 4 套可配置 Harness——重型全功能沙盒 **`OpenHands`**、全插件 **`DeepSeek Harness`**、极致精简 **`PI`**、主打工具调用容错的 **`openJiuwen`**——和 5 款模型交叉跑了 **66 组配置、6,204 条轨迹**（并对照官方原生 Codex-GPT / Claude Code-Claude）。
   - **极扎心的[消融对比](../../01-foundations/GLOSSARY.md#ablation)结论**：
     - **模型排名会随 Harness 反转**：在 Terminal-Bench 4 上，Claude 搭 OpenHands 领先 GPT **7.94 分**，换到极简 PI 却反输 GPT **30.16 分**；
     - **花钱多未必分高**：在 Terminal-Bench 4 上，**GPT 搭极简 `PI` 不仅分数高于搭 `DSH`，而且单题成本不到 `DSH` 的 1/4**！
   - 根因很朴素：轨迹对照表明绝大多数纠错都是模型自己发起的，不同模型对上下文提示负担和错误回传格式的适配度截然不同——GPT 在 `PI` 这种精简壳子里表现最好，而容易发出畸形工具调用的 Kimi 配容错更强的 `openJiuwen` 跨三榜均最高（领先 **5.61–11.11 分**）。
3. **体检三｜每步工具返回都回调大模型推理，会烧掉大量冤枉 Token（`arXiv:2610.32813`，《HarnessMinusMinus》，Microsoft 团队，2026 年 10–11 月）**
   - 回到修 `pay.ts` 的画面：改完代码后通常要“先跑静态检查 → 通过再跑单元测试 → 只有报错才需要大模型重新思考”。哪怕 `dsh` 的流水线设计得再干净，只要默认“工具每返回一次结果就叫大模型再推理一轮”，中间这些早已被前序确定的串联动作就会烧掉海量冗余 Token。
   - 论文提出把已确定的原生动作和执行守卫条件抽成**可执行决策图（Executable Decision Graph）**，由运行时直接按条件触发后续工具并跳过冗余推理回调——在 HumanEval 评测里，直接把 **DeepSeek Harness 的成功率从 71.43% 提到 85.71%**，同时每题 Token 消耗从 **96.28k 骤降到 11.62k（狂省 87.93%）**（作为参照，同基准上 Codex 保持 90.82% 成功率同时省了 29.54% Token）。

### 面试官问“自研 Harness 要不要照抄 DeepSeek Harness？”的 3 条落地判断
1. **什么时候值得学 `dsh`？** 当你要做**多端复用（Web / CLI / Desktop / SDK）+ 企业多环境切换（本机 vs 云沙盒）+ 插件生态热扩展**时，直接抄它的四件套：**叠层配置、三角色能力接缝、单调安全护栏 + 三域事件、以及“凡模型可见必先落盘”的追加日志**（天然提供[白盒可观测性](../../01-foundations/GLOSSARY.md#sse-observability)与[确定性验证](../../01-foundations/GLOSSARY.md#deterministic-verifier)挂载点）。
2. **什么时候千万别盲抄？** 业务场景单一、只服务一两款强模型做垂直编码/脚本任务时，背上几十个插件包和全套叠层配置会拉高维护与成本（`PI` 对比 `DSH` 省超 3/4 成本就是铁证）——先用 `PI` 这类精简循环跑出基线，再拿真实模型和任务做配对评测。
3. **下一代演进优化点**：在 `dsh` 的插件与会话底座上，针对确定性高的连续工具链，引入 **PTC（程序化批量工具调用：让模型写一段小脚本在沙盒里一次串联多个工具，不必每步回传大模型）** 或类似 `HarnessMinusMinus` 的决策图剪枝，砍掉“每步工具返回都回炉调大模型”的隐性 Token 税。

---

## 7. 折叠证据库（按需展开：锁定源码行号地图、扩展点速查与三篇论文核验台账）

<details>
<summary>展开查看：commit c66d0951 源码文件路径与行号索引、dsh 核心扩展点映射表与 3 篇配套论文精确台账</summary>

### ① 锁定源码地图（`deepseek-ai/deepseek-harness`，`master` @ `c66d0951286d8351e85186dc50d660ae2703ba4c`，2026-12-29）

| 架构模块 | 精确源码路径 | 核验行号与关键符号 |
|---|---|---|
| 公共底座叠层配置 | `packages/bundle/base/cordis.patch.yml` | L1–L13（整块替换 `config` 与行序无关注释）；L15–L95（`- insert:`、`hmr` / `llm` / `session` / `agent` 注册表）；L275–L327（`sandbox`、`sandbox-policy`、`bash-sandbox` vs `pwsh-sandbox` `!!js` 跨平台开关与权限预设）；L573–L580（`agent-loop` 主循环与 `fs-sandbox`） |
| 回合/步控制循环与重试隔离 | `packages/core/agent-loop/src/agent.ts` | L291–L317（`preStep` 捕获 `ToolStep` + `agent/pre-step` `waterfall`）；L320–L426（`turn` 主循环、L355–L373 `ToolCallRecovery` 补录缺失工具结果、L384 `agent/turn-stopping` `serial`）；L428–L614（`step`、L447 `assembly.systemUpdates(!firstAttempt)`、L491–L587 `assistant/attempt` vs `assistant/message` 含 L529 `interrupted: true` 与 `agent/request-finish` `retry`、L595–L600 调 `tools.execute()`） |
| 工具四道安检流水线 | `packages/core/tools/src/pipeline.ts` | L170–L180（`executionMode` Fail-Closed 并发分类）；L305–L348（`prepare`：`tools/pre-execute` → `serviceAsk` → L328 `checkGuards` 单调护栏）；L416–L446（`dispatch`：`tools/execute` `waterfall` + 取消态归一化）；L466–L549（`finalizeContent` 与 `tools/result`）；L556–L597（`serviceAsk`）；L604–L641（`tools/post-execute`） |
| 事件溯源表面视图与投影 | `packages/core/session/src/surface.ts` | L50–L56（5 类 `SURFACE_EVENT_TYPES`：`system/developer/user/assistant/tool/result`）；L77–L106（`isAppendSurfaceEvent` 人类记录 vs `isReplacementSurfaceEvent` 模型压缩遮蔽）；L120–L152（`deriveEventMessage` 忽略 `assistant/attempt` 与空消息）；L272–L280 & L363–L365（校验 `surfaceOp` 的 `startSeq / endSeq`） |
| Turn 边界精准分叉 | `packages/core/session/src/fork.ts` | L21–L30（`buildForkSeed`：前缀切片 + `session/end-seed` + `openTurnClosers(..., { kind: 'forked' })`） |
| 未知事件防静默损坏门禁 | `packages/core/session/src/known-event-types.ts` | L22–L89（`KNOWN_SESSION_EVENT_TYPES` 与 `SessionEvent.ignorable` 兼容契约，JSDoc L8–L21）；L91–L94（`MESSAGE_PROJECTION_EVENT_TYPES`：`image/offload`） |

### ② `dsh` 官方扩展点速查（摘自 `docs/architecture.md` *Where new behavior goes*）

| 业务需求 | 官方扩展挂点（不改主循环） |
|---|---|
| 接入新模型提供方 | 注册适配器到 `ctx.llm` |
| 新增给模型用的工具 | 注册到 `ctx.tools`（Schema 自动加入提示词拼装） |
| 单会话差异化能力集 | 组合 Agent Preset，并为该服务行指定 `isolate` 隔离域 |
| 替换 Shell / 持久化终端 | 注册 `ctx.shell`（本地经 `ctx.subprocess`）或 `ctx.terminals` + `dsh-tool-terminal` |
| 文件系统访问与权限边界 | 注册 `ctx.fs` Provider 或监听 `fs/*` 事件（如写前先读检查） |
| 限制子进程运行边界 | 注册 `ctx.sandbox` 后端（调用方拉进程前自动包装 `argv`） |
| 拦截请求、工具或回合收尾 | 监听 `agent/*` 或 `tools/*` 事件（如 `agent/turn-stopping`、`tools/pre-execute`） |
| 管理同会话长期目标 | 使用 `ctx.goals`，经由 `agent/*` 驱动续跑 |
| 持久化新会话状态 / 换存储后端 | 扩展 `SessionEventMap`；或实现 `SessionPersistence`（`create/open/stat/list/export`） |
| 将注册作用域限定在单个 Agent 内 | 直接注册到该实例的 `agent.ctx`（加载/卸载随单实例回收） |

### ③ 三篇非安全配套论文一手元数据与核心数字台账

| 论文编号与标题 | 作者与提交日期 | 核心研究范围 | 已核验关键数据与结论 |
|---|---|---|---|
| [`arXiv:2608.23953`](https://arxiv.org/abs/2608.23953) *The Empire, Long Divided, Must Unite: Architectural Convergence in Three LLM Agent Harnesses* | Dai Jiahong（2026-08-25） | 锁定 commit 源码级对比 `deepagents`（LangChain）、`pi`（Earendil）、`dsh`（DeepSeek） | 收敛至 5 大构件（商品化主循环、追加式可重放日志、模型怪癖数据化、上下文渐进披露、显式扩展接缝）；分解趋同来源为**平行发现（parallel discovery）**、扩散与直接复用；全员缺失**外部防篡改可验证性** |
| [`arXiv:2610.00917`](https://arxiv.org/abs/2610.00917) *Finding the Right Fit: Model-Harness Interactions across Agent Tasks* | Yixuan Li, Bo An 等（2026-10-01） | 4 Harness（OpenHands / DSH / PI / openJiuwen）× 5 模型 + 原生 Codex/Claude Code = **66 配置、6,204 条轨迹**，覆盖 TUA-Bench / ALE-CLI / Terminal-Bench 4 | Terminal-Bench 4 上 Claude 在 OpenHands 领先 GPT **+7.94**、在 PI 反输 **-30.16**；Kimi 在 openJiuwen 三榜均最高（**+5.61 至 +11.11**）；GPT 在 Terminal-Bench 4 上配 `PI` 胜过配 `DSH` 且单题成本 **< 1/4** |
| [`arXiv:2610.32813`](https://arxiv.org/abs/2610.32813) *HarnessMinusMinus: A Technical Report on Efficient Agent Harnesses* | Yuhua Jiang, Li Zhao 等（Microsoft，v1 2026-10-23 / v3 2026-11-28） | 可执行决策图（EDG）+ 守卫决策复用（GDR）+ 认证回调替换（CCS）+ RSI 规则优化，固定 Actor 权重 | HumanEval：**DSH** 成功率 **71.43% → 85.71%**，单题 Token **96.28k → 11.62k（-87.93%）**；Codex 保持 **90.82%** 且 Token **66.72k → 47.02k（-29.54%）**；MBPP 消融比单次图**成本**低 **26.91%**、比保留回调**成本**低 **19.52%** |

</details>
