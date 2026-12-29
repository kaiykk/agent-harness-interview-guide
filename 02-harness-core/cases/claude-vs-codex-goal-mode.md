---
id: C-claude-vs-codex-goal-mode
type: case
harness_layers: [I_obs, C, L, I_act, S, V]
concepts: [harness, persistent-goal-loop, deterministic-verifier, oracle, ablation, sse-observability]
answers_questions: [Q01, Q05]
status: verified
---

# 长程自治 Harness 控制面设计｜外环判停（Claude `/goal`）vs 模型原生持久推理（Codex & GPT-6.3 Astra）

> - **一手架构样本**：
>   1. Anthropic：[*Keep Claude working toward a goal*](https://code.claude.com/docs/en/goal)（外挂 Stop Hook 判停范式）
>   2. OpenAI：[*Long-running work*](https://learn.chatgpt.com/docs/long-running-work.md)、[*Developer commands（Codex CLI）*](https://learn.chatgpt.com/docs/developer-commands.md?surface=cli)、[*Introducing GPT-6.3 Astra*](https://openai.com/index/introducing-gpt-6-3-astra/) 与 Responses API [*Persistent reasoning*](https://developers.openai.com/api/docs/guides/persistent-reasoning.md)（模型原生持久推理范式）
> - **对应 50–80K 系统设计考题**：*“如果你负责自研一套能连续跑 6–24 小时的后台编码 Agent [Harness（运行时控制面）](../../01-foundations/GLOSSARY.md#harness)，外环控制权、停机真值器、退避与故障状态机、崩溃幂等恢复及安全边界怎么设计？哪些控制逻辑会被下一代模型内化，哪些必须永久留在 Harness？”*
> - **关联面试枢纽**：[Q01 · 模型与 Harness 耦合瓶颈](../../00-interview-questions/Q01-model-vs-harness-bottleneck.md) · [Q05 · 存量业务后台 Agent 与长寿控制面](../../00-interview-questions/Q05-background-agents-and-durable-harness.md) · [arXiv:2611.41417 · No Reset 持久会话训练](../papers/2611.41417-no-reset-persistent-agents.md)

---

## 1. 核心架构命题：为什么“自动审批”不等于“长程自治”？

设计后台无人值守 Agent 时，首先要切开两条极易混淆的控制边界：
- **单轮内工具审批（Inner-Turn Permission）**：例如 `Auto Mode` 或自动审批审查器，只解决单个 Turn 内部调用读写/终端工具时“要不要弹窗问人”。一旦模型主观判断阶段完成，控制流依然立即终止。
- **跨轮外环控制与停机判定（Outer Control Loop & Termination Oracle）**：对应 Harness 六层里的**循环控制层（`L`）**、**验证层（`V`）**与**状态持久层（`S`）**——负责回答四个核心系统问题：**谁决定继续下一轮？凭什么判定达标停机？异常/阻塞时如何退避而不烧穿预算？进程崩溃后如何保证外部写操作不重复执行？**

2026 年两大一线工程团队恰好代表了[持久目标自治循环](../../01-foundations/GLOSSARY.md#persistent-goal-loop)的两条架构范式：**Anthropic 将外环控制与停机裁判显式留在 Harness 控制面（External Stop-Hook Loop）**；**OpenAI 则从第一代外部轮次提醒演进到 `GPT-6.3 Astra` 的模型原生持久推理（Model-Internalized Horizon），把多步试错与时间规划内化进模型单轮，控制面重心转向时间锚点、耐久恢复与安全护栏。**

![长程自治 Harness 双范式对照：外环控制面判停 vs 模型原生持久推理](../assets/goal-loop-two-paradigms.png)

---

## 2. 模块一｜外环控制权与停机真值器（Termination Oracle）设计

长程 Agent 最致命的架构失效只有两种：**过早收尾（假完成）**与**无界死循环（烧穿预算）**。核心差异在于把停机真值器（[Oracle](../../01-foundations/GLOSSARY.md#oracle)）放在哪一层：

1. **范式 A：外挂 Stop Hook + 独立快模型裁判（Claude Code `/goal`）**
   - **控制流**：`/goal` 底层封装为会话级 `Prompt-based Stop Hook`（每当主模型结束一个 Turn 即拦截接管）。Harness 将目标条件（上限 4,000 字符）与迄今完整对话记录（Transcript）发给独立轻量裁判模型（默认 `Haiku` 档，单独计费），输出三态裁决与理由：`Not yet met` 把理由注入下一轮观测层自动续跑；`Met` 清除目标，但业务若在条件里写了轮次上限（如 `stop after 20 turns`），裁判只负责收尾并附原因，下游自动化绝不能把 `Met` 等同于验收达标，仍须核对退出码或交付物；`Impossible` 判定不可满足，自动清目标并记失败。
   - **架构盲区与加固**：该裁判**无工具权限、不读文件（Transcript-only 盲区）**——若目标条件未强制主模型实跑测试并将退出码打印进对话，裁判极易轻信口头总结误放行。因此对代码迁移、构建发版等强验证任务，自研生产 Harness 应以**确定性脚本 Stop Hook**（实跑单元测试/编译器校验 0 退出码，即[确定性验证器](../../01-foundations/GLOSSARY.md#deterministic-verifier)）充当硬门禁。
2. **范式 B：模型原生持久推理 + 托管时钟锚点（OpenAI Codex → `GPT-6.3 Astra`）**
   - **架构演进（外环提醒 → 模型内化，呼应[四阶段演进](../../01-foundations/01-four-paradigms-and-six-layers.md)）**：第一代 Codex `/goal` 依赖 Turn 之间的外部提醒续跑，并需单独维护一个 Goal 对象（用 `/goal edit|pause|resume|clear` 或桌面端进度条管理）；到 `GPT-6.3 Astra` 的 `Persistent Mode`（桌面端与 API 侧）后，不再维护独立目标对象，多步自我质疑、推翻重做与验证循环被内化进模型单轮推理。
   - **API 硬契约与跨请求桥接**：在 `Responses API`（支持内置托管工具与后台异步续跑的代理接口）中启用持久推理，必须**留空固定 `reasoning.effort`**（与按截止时间跨多次试错自主分配预算互斥），改为声明 `"24h"` 时长窗口（由接口换算为绝对 UTC `reasoning_deadline`）并挂载官方托管 `clock` 工具（大模型无现实时间感，需查表对照截止线决定继续探索还是收敛交卷）。**关键控制流区分**：内置托管工具（如 `clock`）在服务端单轮内闭环；而业务侧自定义外部工具会触发 `function_call` 暂停并交还客户端执行，客户端执行后再发续传请求提交 `function_call_output`，多笔续传共享同一条 24h 截止线。
   - **实证收益与端别边界**：OpenAI 内部评测中，给每题最多 24 小时后，提出时尚未解决的困难数学研究题集较 `max effort` 从 **67.3% 升至 78.5%**，为定制 AI 硬件编写高性能算子的 `KernelGen 1P` 基准从 **60.8% 升至 76.5%**。架构选型须分清两端：**ChatGPT 桌面端**同时支持等待外部反馈时的 `Resting`（运行时挂起定时自醒、**0 Token 休眠**）和同会话中途追问纠偏；**Responses API Beta** 文档未提供休眠机制（排队与等工具均计入 24h），中途注入新约束通过 WebSocket `response.steer` 实现（单轮中途到达时不延长原 24h 截止线）。

---

## 3. 模块二｜活性监控、指数退避与故障分级状态机（Layer L 控制面核心）

如果面试官让你白板画一个长程 Harness 运行时状态机，下面三组机制是直接可复用的生产标配（分别抽象自 Claude Code 钩子控制面与 OpenAI Responses API 截止时间协议）：

![长程 Harness 运行时控制面：活性监控、指数退避与故障分级状态机](../assets/goal-liveness-fault-fsm.png)

1. **活性熔断与异步任务背压（Liveness & Exponential Backoff）**
   - **防空转熔断（Liveness Brake）**：当主模型连续多轮仅回复裁判而零工具调用时，控制面强制刹停交回控制权（保留目标状态），阻断“裁判与主模型空口辩论”烧 Token。
   - **异步长任务退避 vs 交互空闲止损**：检测到后台子代理或长耗时 Shell 仍在运行时，**推迟本轮停机评测**防误杀；等待满 **30 分钟**触发巡检（正常推进则继续等，卡死则修复/终止），后续按 **30m → 1h → 2h（封顶首间隔 4×）**指数退避，兼顾省 Token 与防失联。另设独立的交互态空闲止损：当用户长时间未发言、仅靠系统在两次用户消息间自启空闲巡检续命时，**封顶 3 次**即暂停，防止人不在场时无限空转。
2. **故障三级分流状态机（Fault Classification）**
   - 切忌任何报错一律清空目标或无脑死重试，通用控制面应严格分三级：
     - **L1 · Clear（不可恢复错误）**：鉴权失效且无法自动刷新（凭据过期或本地落盘失败）、余额耗尽、自动压缩仍无法缓解的上下文溢出、模型不可用 → 立即清目标告警；
     - **L2 · Retry → Pause（瞬态故障）**：服务端过载或网络断连 → 保留目标并有界重试（如交互态自动重试 **3 次**），耗尽后转暂停并推送告警（无人值守后台态借此防重试风暴并触发人工接管）；
     - **L3 · Pause（限流、配额或策略拦停）**：API 限流、配额用尽或被其他钩子拦停 → 保态暂停。注意不可一概自动续跑：仅订阅配额窗口重置这类可预测阻塞支持自动恢复，策略/钩子拦停须等外部条件解除后再恢复。
3. **Wall-Clock 预算会计（Deadline Accounting）**
   - 在 OpenAI 持久推理 API 中，**后台排队时间与等待业务侧外部工具返回的时间全部扣减 24h 预算**，且上下文压缩恢复或中途 `response.steer` 均**不延长**截止线。若模型第 23 小时发起工具调用、业务端第 25 小时回传结果，接口直接报 `HTTP 400` 拒收；顶层重传 `"24h"` 无效，必须在同一请求的 `input` 数组工具结果后追加 `configuration_update` 显式续期 24 小时。自研 Harness 应在回传工具结果前本地比对剩余截止时间，结合**最大续期次数或美元预算硬上限**决定自动续期还是优雅止损，避免无限续期烧穿预算。

---

## 4. 模块三｜跨小时耐久执行（WAL 幂等恢复）与正交安全边界（Layer S & 护栏）

长程任务只要跨小时运行，**进程崩溃、网络断连与外部副作用重放**就是必然发生的生产常态——这正是普通 Prompt 工程师和资深 Harness 架构师的分水岭。

![跨小时耐久执行架构：写前日志（WAL）防重放灾难 + 权限正交边界](../assets/goal-durable-wal-idempotency.png)

1. **写前日志（WAL）+ 恢复双分支对账：杜绝 At-Least-Once 重复写灾难**
   - **故障机理**：业务代码执行工具修改了外部系统（扣款、写库、发消息），但进程在把工具返回值存进断点历史之前崩溃。重启重放时，历史中只有 `function_call` 却缺 `function_call_output`，控制面会误判该调用未执行而再次触发写操作。
   - **生产解法**：敏感操作执行前，先核验审批覆盖当前参数，并将**调用流水号（`call_id`）**与操作参数落入持久存储（WAL）；执行完成后立刻持久化结果。崩溃恢复走严格双分支：**本地已有结果**，直接用原 `call_id` 复用 `function_call_output` 跳过执行；**未存上结果但可能已生效**，必须先查询外部系统状态确认——确认已生效则用原 `call_id` 补录结果继续，确认未生效再带同一 `call_id` 作为下游幂等键（Idempotency-Key）重发，无法查询的副作用则转人工介入。若走无状态 HTTP/WebSocket 重放（`store: false`），除工具记录外，还须按序原样回传服务端下发的**加密思维链状态、助手阶段标记与时钟/截止线记录**（精确协议字段见折叠证据库），否则模型跨请求会丢失推理上下文与时间锚点。
2. **四条必须外置在 Harness 里的硬边界（面试直接给选型结论）**
   - **边界一｜循环自治 ⊥ 操作权限（正交解耦）**：开启 `/goal` 或 Persistent Mode **绝不扩大沙盒或工具权限**。OpenAI 在 `GPT-6.3 Astra` 发布说明中披露，强化模型克服障碍的能力后，它在某些对齐评测里更倾向于忽略警告或做出超出用户要求范围的动作，不过回退主要集中在较低严重度行为。因此高自治必须搭配独立沙盒策略与独立自动审批审查器（Auto-Reviewer）。
   - **边界二｜短命凭据隔离续签 + 平台治理兼容**：凭据绝不写进持久上下文，也不应随长任务超时复用——例如 Responses API 不持久保存远程 MCP（模型上下文协议）访问令牌，24h 截止线也不会延长令牌寿命，每次续传必须由控制面注入新鲜令牌；同时企业落地须提前核查钩子策略与托管 API 能力约束（如全局禁钩子、Beta 暂不支持项及全局裁判模型环境变量的连带范围，细则见折叠证据库）。
   - **边界三｜成本[消融对比](../../01-foundations/GLOSSARY.md#ablation) + 并发目录隔离 + 流式观测**：上线前须拿常规高推理档与持久模式同题比对质量与 Token 账单；本地并发跑多目标编码须用 `git worktree` 物理隔离工作区防互相覆写；无交互后台模式须开启 `stream-json` 实时事件流，保障[白盒可观测性](../../01-foundations/GLOSSARY.md#sse-observability)（避免默认等到整个循环彻底结束才吐结果、形同假死）。
   - **边界四｜Harness 救不了的“长会话模型退化”**：外围控制面能解决不早停、不崩溃、不越权，但[《No Reset》（arXiv:2611.41417）](../papers/2611.41417-no-reset-persistent-agents.md)证明，持久会话下模型自身会出现跳过测试、复用烂脚本与稳定性下滑，必须由**持久会话强化学习（`Seq-RL`，在跨任务不清空历史的连续长会话上直接训练）**与外围控制面协同治理。

---

## 5. 57 秒架构师版第一人称口播

<!-- spoken-script:start -->
> 设计长程后台 Agent 控制面，我拆成四根柱子。
>
> 第一，外环与停机真值器。Claude Code 用 Stop Hook 配独立快模型判停，但仅读对话有盲区，代码任务必须换测试脚本门禁。Astra 把试错内化进单轮，靠托管时钟和二十四小时截止线控节奏。
>
> 第二，活性与故障状态机。连续多轮零工具调用立即熔断，后台任务指数退避巡检。报错分三级：不可恢复清目标，瞬态重试转暂停，配额或策略拦停挂起。
>
> 第三，跨小时耐久恢复。写前落盘流水号，崩溃有结果就复用，没存上先查外部状态。
>
> 第四，权限正交与护栏。续跑绝不提权，并发用 worktree 隔离。试错规划会内化进模型，但硬验证、幂等恢复和权限沙盒必须留在控制面。
<!-- spoken-script:end -->

---

## 6. 折叠证据库（按需展开：双范式协议参数对照表与 GPT-6.3 Astra 一手实测）

<details>
<summary>展开查看：Claude Code `/goal` vs OpenAI Codex & GPT-6.3 Astra 精确协议字段、状态表与一手评测数据</summary>

### ① 两条持久自治架构精确对照表

| 架构维度 | Anthropic · Claude Code `/goal`（External Loop） | OpenAI · Codex `/goal` + GPT-6.3 Astra（Model-Internalized） |
|---|---|---|
| 控制环实现 | 会话级 Prompt-based Stop Hook；每 Turn 结束触发独立快模型三态判停 | 1 代靠 Turn 间外部提醒并维护独立 Goal 对象；`GPT-6.3 Astra` 升级为单轮原生持久推理（桌面端支持模型上 `/goal` 与 `/persistent` 等效，默认需设置开启；CLI/IDE 仅列 `/goal`） |
| 停机/续跑依据 | `Not yet met`（理由注入下一 Turn）/ `Met`（区分“达成”与“触达自定义停机规则，任务未必完成”）/ `Impossible`（清目标记失败） | API 侧：托管 `clock` 工具对照绝对 UTC `reasoning_deadline`（仅支持 `"24h"`）；桌面端可运行数小时乃至超一天 |
| 权限与审批 | 循环与权限正交；无人值守须显式配 Auto Mode（如 `claude -p "/goal ..." --permission-mode auto`） | 循环与权限正交；沿用沙盒与审批策略，可配独立自动审批审查器（automatic approval reviews） |
| 异步与休眠 | 后台子代理/命令运行时推迟评测；等待满 30 分钟巡检，退避 1h → 每 2h（封顶 4×）；交互态两次用户发言间空闲巡检封顶 3 次（非交互仅轮尾触发） | ChatGPT 桌面端支持 **Resting** 休眠等待外部变更（如 Space 评论），期间 **0 Token** 消耗（API 侧无休眠） |
| 中途纠偏 | 随时发消息拉起下一 Turn/恢复评测；非交互 `Ctrl+C` 中断，需 `--output-format stream-json --verbose` | 桌面/CLI/IDE 支持同会话追问不中断；Responses API 通过 WebSocket `response.steer` 中途注入新约束（单轮中途到达时**不延长** 24h） |
| 故障与超时 | L1 不可恢复错（本地自管登录失效/自管凭据磁盘满无法续签 claude.ai 登录/欠费/压缩后仍溢出/模型不可用）清目标；交互态 L2 临时错重试 3 次转暂停；L3 限流/配额满/其他钩子拦停暂停（仅 `claude.ai` 配额重置场景支持自动续跑） | API 侧：排队与等工具均计入 24h；超期返回 `status: incomplete`（`reasoning_deadline_exceeded`），超时后回传工具结果报 HTTP 400，需在同一 `input` 数组工具结果后追加 `configuration_update` 续期 24h（仅顶层重传 `"24h"` 无效） |
| 约束与限制 | 目标上限 **4,000 字符**；受工作区信任、`disableAllHooks` 与 `allowManagedHooksOnly` 管控；裁判无工具权限、单独计费 | Codex `/goal` 目标上限 **4,000 字符**；API 持久推理 Beta 暂不支持 `Conversations API`、`truncation` 与 Responses API multi-agent |

### ② OpenAI Responses API `Persistent reasoning` 协议明细
- **请求契约**：模型 `gpt-6.3-astra`，设 `reasoning.experimental.persistent.deadline: "24h"`（唯一支持值），必传 `tools: [{ "type": "clock" }]`，**必须留空 `reasoning.effort`**，推荐配 `background: true` 异步轮询防代理超时。
- **时序输出项**：`reasoning_deadline`（UTC 截止线 + `reason`: `activated` / `turn_start` / `updated`）、`current_time_reminder`、`clock_call` 与 `clock_call_output`（服务端托管，无需客户端回传）。
- **压缩不送新时间**：上下文压缩恢复后 API 可能再输出 `reason: "activated"` 的 `reasoning_deadline`，但**截止时间维持原值，不会新赠 24 小时**。
- **跨请求续接三模式**：① Stored response（传 `previous_response_id`，重复 `reasoning`、`tools` 与所需 `instructions`）；② Stateless HTTP（`store: false` + 首次带 `include: ["reasoning.encrypted_content"]`，按序回放全部 `response.output` 含时间项、加密推理、assistant `phase` 与工具记录）；③ WebSocket（`store: false` 断连或 `previous_response_not_found` 时省去 ID 全量重放）。

### ③ `GPT-6.3 Astra` 一手实测与 Claude Code 版本起点
- **Persistent Mode（最长 24h/题）vs `max effort` 两项 OpenAI 内部评测（2026 年）**：
  - 提出时尚未解决的困难数学研究题集：**67.3% → 78.5%**（+11.2 pp）；
  - `KernelGen 1P`（定制 AI 硬件正确高性能算子）：**60.8% → 76.5%**（+15.7 pp）。
- **视觉迭代时间案例**（`long-running-work.md`）：同一段 Navier–Stokes 方程证明动画，Persistent Mode 约 **25 分钟**，Ultra 模式约 **7 分钟**。
- **API 定价（与 GPT-6.2 Astra 持平）**：输入 `$8` / 缓存输入 `$0.40` / 输出 `$40`（每百万 Token）；常规 `Terminal-Bench 4.1` `67.3%`（`$4.40`/题），`Vals Code Migration v1.1` `89.6%`（`$46.77`/题）。
- **Claude Code `/goal` 运维配置与版本起点**：
  - `CLAUDE_CODE_GOAL_CHECKIN_MINUTES`（默认 30；设 `0` 同关巡检与自动重试）；
  - `ANTHROPIC_DEFAULT_HAIKU_MODEL`（全局生效，同时改写 `haiku` 别名与标题生成等部分后台小模型任务）；
  - 别名：`stop` / `off` / `reset` / `none` / `cancel` 等效 `/goal clear`；`/clear` 清会话同步清目标；`--continue` / `--resume` 恢复时重置轮次计数与计时器；
  - 版本线：巡检（v2.1.234+）、空闲巡检（v2.1.236+）、会话选择器恢复与轮尾退避（v2.1.239+）、空闲巡检 3 次封顶（v2.1.246+）、错误分级重试/暂停提示（v2.1.269+）。

</details>
