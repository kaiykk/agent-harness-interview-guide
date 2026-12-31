# PROGRESS.md — 仓库建设与验收进度

## 阶段概览

| 里程碑 | 内容 | 状态 | 证据等级 |
|---|---|---|---|
| **M0 · MVP 标杆闭环 + 双裁判两轮全量审计** | 仓库骨架 + `AGENTS.md` + `verify_handbook.py` + 基础坐标系 + 术语词典 + Q01 + `2606.20683` + 腾讯压缩 + Lab 01 + `HANDOFF_SERVER_LABS.md` | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 第 1–3 批（Q01–Q04 核心体系收官）** | `Manus` / `OpenAI` / `Anthropic` / `Octop Memory` + `ReAct` 三层验证闭环 + 记忆架构与八大基准全景 + `Q02` / `Q03` / `Q04` + 解锁服务器 Task S2 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1.5 · 第 1–2 批（后台 Agent 与长寿控制面）** | `Stripe Minions` + `Ramp Inspect` + `Shopify Dispatch` + Anthropic 前传融合 + `Q05` + 6 项新术语 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1.6 · 真人校准 v2 样板间与治理升级** | 根因复盘 LLM 裁判膨胀病灶；重写 `2606.20683` 为「场景→机制→骨架+折叠证据库」无双向钢人样板间并通过真人验货（`c69e12c`）；升级 `AGENTS.md` 固化双裁判新红线与逐篇翻新纪律 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1.7 · 核心文档按 v2 标准逐篇翻新（16 篇）** | 按优先级逐个翻新 `Q01–Q05`（5 篇）→ 大厂实战案例（8 篇）→ 底层坐标系（3 篇），每篇独立双裁判过关再提交 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1.8 · 顶层主题域架构重构（Domain-First）** | 升级为 `00–07` 八大顶层目录（6 大业务主题域 × `papers/cases/repos/labs` 统一四格），全量无损迁移 183 处链接并升级 `verify_handbook.py` 支持 `topic` 图谱 | `DONE` | `LOCALLY_VERIFIED` |
| **M1.9 · Wave 1 五篇专题扩充（多智能体 / 持久循环 / DeepSeek Harness）** | 1. 多智能体论战正反合（`DONE`）→ 2. Claude/Codex `/goal` 与 GPT-6.3 Astra Persistent 工程对比（`DONE`）→ 3. `arXiv:2611.41417` No Reset 论文（`DONE`）→ 4. `arXiv:2608.25512` Cordis 原论文（`DONE`）→ 5. `deepseek-harness` 真源码剖析（`DONE`） | `DONE (5/5)` | `INDEPENDENTLY_VERIFIED` |
| **M1.10 · 全仓 23 篇 Ring-4 深度体检与存量 0→1 补图返修** | 3 路独立审计全量扫完 23 篇（3 篇标杆 / 11 篇高风险 / 9 篇中风险）；已固化 6 类病灶（含 Step 0 源码探针）与 7 步纠偏 SOP 至仓库 `AGENTS.md` 与全局 Skill 记忆；高风险必返修 **11/11** 全部收官；中风险轻修已完成 **1/9**（`Q01`，**全仓 5 道核心真题 Q01–Q05 已 100% 升级 0→1 + 高清配图版！**），剩余 8 篇中风险持续推进中 | `IN_PROGRESS (12/20 FIXED)` | `INDEPENDENTLY_VERIFIED` |
| **M2 · 源码剖析与实验扩展** | `octop-memory` 真源码剖析与五大流派横评（`DONE`，清零 `Q03` 薄证据提示）；服务器侧 `mini-SWE-agent` + Lab 02（`PENDING`） | `IN_PROGRESS` | `INDEPENDENTLY_VERIFIED` |

## M1.7 逐篇翻新优先级队列（严格单篇闭环，禁止批产）

- **Tier 1｜核心面试真题（5 篇）**：
  1. `[DONE]` `00-interview-questions/Q01-model-vs-harness-bottleneck.md`（升级版双裁判两轮签收）
  2. `[DONE]` `00-interview-questions/Q02-kv-cache-and-compaction.md`（升级版双裁判两轮签收）
  3. `[DONE]` `00-interview-questions/Q03-long-term-memory-hygiene.md`（升级版双裁判两轮签收）
  4. `[DONE]` `00-interview-questions/Q04-eval-and-attribution.md`（升级版双裁判两轮签收）
  5. `[DONE]` `00-interview-questions/Q05-background-agents-and-durable-harness.md`（升级版双裁判签收，**Tier 1 全部收官！**）
- **Tier 2｜大厂一线实战案例（8 篇，去“双向钢人” + 改「场景→机制→边界+折叠库」）**：
  6. `[DONE]` `03-industry-cases/tencent-mur-context-compaction.md`（升级版双裁判两轮签收）
  7. `[DONE]` `03-industry-cases/manus-context-engineering.md`（升级版双裁判两轮签收）
  8. `[DONE]` `03-industry-cases/anthropic-long-running-harness.md`（升级版双裁判两轮签收）
  9. `[DONE]` `03-industry-cases/openai-harness-engineering.md`（升级版双裁判两轮签收）
  10. `[DONE]` `03-industry-cases/stripe-minions-coding-agents.md`（升级版双裁判两轮签收）
  11. `[DONE]` `03-industry-cases/ramp-inspect-background-agent.md`（升级版双裁判两轮签收）
  12. `[DONE]` `03-industry-cases/shopify-dispatch-security-harness.md`（升级版双裁判签收）
  13. `[DONE]` `03-industry-cases/tencent-octop-memory.md`（升级版双裁判两轮签收，**Tier 2 全部收官！**）
- **Tier 3｜底层坐标系（3 篇，去希腊字母与大表压缩）**：
  14. `[DONE]` `01-foundations/01-four-paradigms-and-six-layers.md`（升级版双裁判两轮签收）
  15. `[DONE]` `01-foundations/02-react-and-feedback-loop.md`（升级版双裁判两轮签收）
  16. `[DONE]` `01-foundations/03-memory-architecture-and-eval.md`（升级版双裁判两轮签收，**Tier 3 与 M1.7 全部 16/16 完美收官！**）

## M1.9 Wave 1 五篇专题推进队列（严格单篇闭环）

1. `[DONE]` `02-harness-core/cases/multi-agent-vs-single-agent-debate.md`（升级版双裁判两轮 0 P0 / 0 P1 签收）
2. `[DONE]` `02-harness-core/cases/claude-vs-codex-goal-mode.md`（升级版双裁判两轮 0 P0 / 0 P1 签收）
3. `[DONE]` `02-harness-core/papers/2611.41417-no-reset-persistent-agents.md`（升级版双裁判两轮 0 P0 签收）
4. `[DONE]` `02-harness-core/papers/2608.25512-cordis-spatiotemporal-composability.md`（Cordis 时空可组合编程范式原论文 + 3 张 2× Retina 高清架构图，升级版双裁判 0 P0 / 0 P1 签收）
5. `[DONE]` `02-harness-core/repos/deepseek-harness.md`（`deepseek-ai/deepseek-harness` 锁定 commit `c66d0951` 真源码剖析 + 3 张少字具象架构图 + 融合 `2608.23953` / `2610.00917` / `2610.32813` 非安全实证，升级版双裁判 0 P0 / 0 P1 签收，**Wave 1 全部 5/5 收官！**）

## 后续 Wave 2–4 主题域候选排期池（按需勾选，严格单篇 0→1 闭环）

- **Wave 2 · 工具接口与协议栈（补齐 `04-tools-mcp-skills/` 空域）**：
  - `MCP` vs `Skills` vs `CodeAct / PTC`（程序化批量工具调用）接口范式对比与工程选型
  - Progressive Tool Disclosure（渐进式工具披露、Schema 瘦身与大规模工具路由）
- **Wave 3 · Agent 原生强化学习（补齐 `06-agentic-rl/` 空域）**：
  - Agentic RL 轨迹合成、可验证奖励（RLVR）与长程 Credit Assignment（串联 `No Reset` 的 `Seq-RL` 与一线开源编码 RL 体系）
- **Wave 4 · 前沿控制面递归自进化 & 记忆补强（补齐 `07-harness-rsi/` 空域 + 清零 `Q03` 薄证据提示）**：
  - `Meta-Harness` 与 `HarnessMinusMinus`（可执行决策图 + RSI 自动搜索进化控制面）专题拆解
  - `[DONE]` 长期记忆一手源码与五大经典流派对比入库 [03-memory-and-context/repos/octop-memory.md](03-memory-and-context/repos/octop-memory.md)（`Q03` 证据链已补足至 3 篇，全仓 `Questions with <3 evidence` 清零）

## M1.10 全仓 23 篇深度体检与分级返修队列（2026-12-30 三路独立审计归档）

> **全局统计**：已达标最新 0→1 + 高清配图标杆 **3 篇**（`claude-vs-codex-goal-mode.md`、`2608.25512`、`deepseek-harness.md`）；前配图时代存量 **20 篇**（PNG 配图均为 0，其中 10 篇旧 `case`/`paper` 仍挂有冗余电报口播），按病灶严重度分为高风险 11 篇、中风险 9 篇。

- **高风险必返修（11 篇，建议按底座 → 最重案例 → 高频真题单篇逐个推进）**：
  - 案例/论文（5 篇）：
    1. `[DONE]` `03-memory-and-context/cases/tencent-octop-memory.md`（按 0→1 SOP 彻底重做：去冗余口播、砍 400 字百科段与 9 配置旋钮墙、补 L0/L1/L2 字段演进剧本 + 2 张少字具象 PNG，双裁判 0 P0 / 0 P1 签收）
    2. `[DONE]` `02-harness-core/cases/ramp-inspect-background-agent.md`（先跑 Step 0 源码探针核验闭源/开源 `OpenCode`/社区复刻边界；以“Slack 修结账页折扣按钮与精度 Bug”单一场景重写 0→1 阶梯、去 56s 冗余口播与客户端清单化、补 `tool.execute.before` 伪代码与推分支/开 PR 双令牌隔离拼图 + 2 张 2× Retina 高清图 + 3 张追问应答卡，双裁判 0 P0 / 0 P1 签收）
    3. `[DONE]` `02-harness-core/cases/stripe-minions-coding-agents.md`（Step 0 探针核实内部闭源 + 2024 年底 fork 自开源 `Goose`；以 `billing/refund_tax.rb` 单任务演练重建 0→1 阶梯与 15 行 `Blueprints` 混合编排教学伪代码、去 57s 冗余口播与工具名堆砌 + 2 张 2× Retina 高清图含真拓扑“围墙 × 漏斗 × 双闸门” + 3 张追问应答卡，双裁判 0 P0 / 0 P1 签收）
    4. `[DONE]` `02-harness-core/papers/2611.41417-no-reset-persistent-agents.md`（Step 0 源码探针从官方项目页核实开源 `swebench-pro-sequential` + `meta-agents-research-environments` 两套评测仓、27K 训练集与权重闭源；拆碎 380 字 `Seq-RL` 巨段并补教学伪代码、去 55s 电报口播与外榜堆砌 + 2 张 2× Retina 真数据图表与 `Seq-RL` 拓扑图 + 3 张追问卡，双裁判 0 P0 / 0 P1 签收）
    5. `[DONE]` `02-harness-core/cases/openai-harness-engineering.md`（Step 0 探针核实百万行产品仓与自定义 Linter 闭源、底层 `openai/codex` CLI 开源；以构造看板排障案例重写三套机关、将六层单向依赖提入正文并补 `[ARCH-01]` 自愈报错样例、去 57s 电报口播 + 2 张 2× Retina 高清拓扑图含统一向左 `import` 语义箭头 + 3 张追问卡，双裁判 0 P0 / 0 P1 签收，**高风险案例/论文 5/5 全部收官！**）
  - 底座与核心真题（6 篇）：
    6. `[DONE]` `01-foundations/01-four-paradigms-and-six-layers.md`（撤掉简陋 ASCII 框图并拆碎 250–360 字巨段；以“修支付回调接口偶发超时并提 PR”单一故障贯通四阶段演进与六层闭环，补齐 30 秒白板总导航与两句直球追问口径、去第 6 节内部 YAML 术语 + 新增 2 张 2× Retina 高清拓扑图，双裁判两轮 0 P0 / 0 P1 签收）
    7. `[DONE]` `01-foundations/03-memory-architecture-and-eval.md`（拆碎 250–340 字八大基准与生命周期密集文献墙，以“半年编码兼生活助理”5 类信息贯通全文，补齐 30 秒白板总导航 + 两句直球追问口径并挂接 `octop-memory` 源码剖析；新增 2 张 2× Retina 高清总图含完整绿色闭环与 9 根误差 `<1px` 的 0–100 标尺柱图，双裁判两轮 0 P0 / 0 P1 签收）
    8. `[DONE]` `00-interview-questions/Q02-kv-cache-and-compaction.md`（拆碎 240–290 字多机制巨段、补齐“双阈值批量滞回/单调边界”首次大白话与 `动作遮蔽`“选中概率清零”严谨表述、润色 58.8s 自然第一人称口播稿；新增 2 张 2× Retina 高清图含第 10→11 步滑窗击穿 vs 锯齿波形与亚像素精确 Lab 01/腾讯账单柱图及四道防线蓝图，双裁判两轮 0 P0 / 0 P1 签收）
    9. `[DONE]` `00-interview-questions/Q03-long-term-memory-hygiene.md`（拆碎 260–340 字六层硬删与多 Agent 并发巨段、补齐“行级乐观锁为何拦不住跨行语义冲突”因果桥接与全部首次术语大白话、将口播压实润色至 `55.3s`；新增 2 张与 F03 清晰分工的 2× Retina 高清图含五道防线病灶映射流水线与并发三关拓扑，双裁判两轮 0 P0 / 0 P1 签收）
    10. `[DONE]` `00-interview-questions/Q04-eval-and-attribution.md`（拆碎 3×3 复习提纲与 250–300 字巨段、精准拆清 Shopify 30+ 候选团队严查与不同模型实跑集成测试归因、润色 `55.6s` 自然第一人称口播；新增 2 张 2× Retina 高清图含 4 大水分与 3×3 分层矩阵、两类 Oracle 归因树及精确 `90.00% : 10.00%` 类别不平衡横条，双裁判两轮 0 P0 / 0 P1 签收）
    11. `[DONE]` `00-interview-questions/Q05-background-agents-and-durable-harness.md`（拆碎 260–340 字拼贴段与嵌套文字防自审时序、同步修复 Shopify 30+ 候选归因与 Stripe Lint 口径、补齐防自审/防注入因果最后一厘米并打磨 `57.1s` 自然口播；新增 2 张 2× Retina 高清图含五层解耦堆叠与可插拔模型接缝、入口鉴权→沙盒→红墙→平台规则与外置个人令牌三区时序及两周 MVP/评审税五招，双裁判两轮 0 P0 / 0 P1 签收，**高风险必返修 11/11 全部收官！**）
- **中风险补图/去口播轻修（9 篇，文字底子扎实，核心补 1–2 张 PNG 具象图并清理非真题冗余口播）**：
  12. `[DONE]` `00-interview-questions/Q01-model-vs-harness-bottleneck.md`（保留并打磨 `56.6s` 自然口播、补齐首次术语大白话与 16/16 双向证据链；新增 2 张 2× Retina 高清图含 13 根误差 `≤0.04 px` 的同模型实证柱图与四大耦合决策场景+两步落地地图，双裁判两轮 0 P0 / 0 P1 签收，**全仓 5/5 核心真题 Q01–Q05 100% 视觉收官！**）
  13. `[TODO]` `01-foundations/02-react-and-feedback-loop.md`
  14. `[TODO]` `02-harness-core/papers/2606.20683-agent-harness-survey.md`
  15. `[TODO]` `02-harness-core/cases/anthropic-long-running-harness.md`
  16. `[TODO]` `02-harness-core/cases/multi-agent-vs-single-agent-debate.md`
  17. `[TODO]` `05-eval-and-observability/cases/shopify-dispatch-security-harness.md`
  18. `[TODO]` `03-memory-and-context/cases/tencent-mur-context-compaction.md`
  19. `[TODO]` `03-memory-and-context/cases/manus-context-engineering.md`
  20. `[TODO]` `03-memory-and-context/labs/lab01-kv-cache-sliding-vs-monotonic/README.md`

## 交接日志

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 中风险 #12 单篇轻修（12/20，全仓 5/5 核心面试真题 `Q01–Q05` 100% 视觉升级收官！）：[00-interview-questions/Q01-model-vs-harness-bottleneck.md](00-interview-questions/Q01-model-vs-harness-bottleneck.md)**（0 P0 / 0 P1，`56.6s` 自然第一人称口播）。① 在保留扎实主干与 7 对 7 `GLOSSARY.md` 严密双射、16/16 双向证据链的基础上，补齐 `测试时算力扩展` / `词元（Token）` 首次大白话、顺手拆顺长句并打磨 `56.6s` 口播自然过渡；② 在 `00-interview-questions/assets/` 新增 2 张 2× Retina 高清图：`q01-same-model-harness-gap.png`（13 根经裁判 B 源码实测误差 `≤0.04 px` 的 `SWE-bench Verified` 代际拐点 + `Terminal-Bench 2.0` 成功率/超时率/9.5× 输入词元与 `5.3 → 6.3 分钟` 耗时三组柱图 + Context Rot `70%` 经验警戒线与腾讯 MUR `$77.3` 账单底栏）、`q01-coupling-matrix-and-diagnosis.png`（四大关键耦合决策场景 + 六层真值对照排错与换代消融减法两步落地地图）。首轮裁判 B 直接以 0 P0 PASS 签收（3 项轻量精度与对称性 P1），裁判 A 抓出 3 项 P0（`测试时算力扩展` 漏白话释义、图 2“四象限”与场景 D 维度错位与因果跳步、图 2 场景 B `多候选` 排版精修）及 11 项 P1；合并采纳双裁判全部意见重绘两图并二次像素自查消零孤字折行后，裁判 A 二轮以 0 P0 / 0 P1 放行，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `Q01-model-vs-harness-bottleneck.md` 与 **全部 5/5 核心真题 `Q01–Q05` 视觉收官** 成果链接，确认后推进中风险下一篇 **#13 `01-foundations/02-react-and-feedback-loop.md`**（完成后全仓 `01-foundations/` 全部 3/3 底层坐标系也将 100% 升级为高清视觉版）。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #11 收官返修（11/20，全部 11 篇高风险必返修队列 11/11 完美收官！）：[00-interview-questions/Q05-background-agents-and-durable-harness.md](00-interview-questions/Q05-background-agents-and-durable-harness.md)**（0 P0 / 0 P1，`57.1s` 自然第一人称口播）。① 拆碎旧版 260–340 字拼贴段与嵌套文字防自审说明，顺手彻底修复裁判 B 此前标出的 Shopify 30+ 候选归因嫁接（与 `shopify-dispatch-security-harness.md`、`Q04` 100% 统一）与折叠库 Stripe Lint 口径，保持 10 个概念与 `GLOSSARY.md` 10 对 10 严格双射；② 在 `00-interview-questions/assets/` 新增 2 张 2× Retina 高清架构图：`q05-five-layer-durable-harness.png`（五层解耦控制面堆叠 + 右侧可插拔大模型接缝 + 底部“迟早拆掉的内层拐杖 vs 越老越值钱的外层护栏”对照）、`q05-security-boundary-and-mvp.png`（入口可信鉴权网关 → 墙左不可信沙盒 → 红虚线信任隔离墙 → 墙右平台分支保护与外置个人令牌代开 PR 三区时序 + 百人团队两周 4 步最小化落地 + 五招压低评审税）。首轮裁判 A 抓出 3 项 P0（图 2 卡片 2 写 `4 步` 只列 3 步、图 1 `修复杂报错` 歧义断句与 `7 / 天回滚` 拆行、正文 L58 单条 224 字过密）及 `同房`→`同一协作会话` 等 5 项 P1，裁判 B 抓出 2 项配图 P0（图 2 左下 `构建前清密钥` 工程时序偏差→`打快照前清密钥`、图 1 漏字 `修复杂报错`）及 3 项 P1；合并修复重绘两图并润色口播气口至 `57.1s` 后，双裁判二轮均以 0 P0 / 0 P1 终审 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 **高风险 11/11 全部收官** 里程碑与 `Q05` 交付链接，确认下一步方向：① 顺势进入 **中风险 9 篇轻修队列**（补 1–2 张高清图 + 清理旧 `case`/`paper` 冗余电报口播，首篇建议 `01-foundations/02-react-and-feedback-loop.md` 或 `00-interview-questions/Q01-model-vs-harness-bottleneck.md`）；或 ② 切回 **Wave 2 新专题扩充**（填补 `04-tools-mcp-skills/` 空域：`MCP` vs `Skills` vs `CodeAct / PTC`）。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #10 单篇返修（10/20，全仓返修过半、高风险队列仅剩最后 1 篇 `Q05`！）：[00-interview-questions/Q04-eval-and-attribution.md](00-interview-questions/Q04-eval-and-attribution.md)**（0 P0 / 0 P1，`55.6s` 自然第一人称口播）。① 彻底拆碎旧版 3×3 密集提纲与 250–300 字巨段，以“季度复盘汇报省 93% 词元、抽测 10 条 90% 准被三连问打穿”贯通全篇，保持 11 个概念与 `GLOSSARY.md` 11 对 11 严格双射，并顺畅打磨 `55.6s` 口播末句；② 在 `00-interview-questions/assets/` 新增 2 张 2× Retina 高清图：`q04-four-traps-and-3x3-matrix.png`（4 大自嗨水分卡片 + 3×3 分层验收矩阵 + 三线同台对照底栏）、`q04-oracle-ablation-and-judge-locks.png`（两类真值对照 `Oracle` 隔离排错树 + Anthropic 8.3% 消融 + 像素级精确 `90.00% : 10.00%` 类别不平衡废柴裁判陷阱 + 防失真三道锁与 `n=10 [49%, 94%]` 小样本护栏）。首轮裁判 A 直接给出 0 P0 PASS（7 项轻量排版/措辞 P1），裁判 B 精准拦下 1 项旧文遗留的 Shopify 归因 P0（将“团队严查 30+ 候选”与“控制面改用不同模型实跑集成测试”拆清，并提醒下篇 Q05 同步核查 L56）；原地修正并吸收全部 7 项 P1 重绘两图后，双裁判二轮均以 0 P0 / 0 P1 终审 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `Q04-eval-and-attribution.md` 与 2 张新配图交付链接，确认后推进高风险队列收官之战——**#11 `00-interview-questions/Q05-background-agents-and-durable-harness.md`**（同步纠偏裁判 B 顺手标出的 L56 Shopify 归因细节，并保留打磨 50–60s 自然口播）。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #9 单篇返修（9/20，高频核心真题队列 2/4 完成！）：[00-interview-questions/Q03-long-term-memory-hygiene.md](00-interview-questions/Q03-long-term-memory-hygiene.md)**（0 P0 / 0 P1，`55.3s` 自然第一人称口播）。① 拆碎旧版 260–340 字双时间轴、六层硬删与多 Agent 并发巨段为清爽阶梯，补齐“行级乐观锁为何拦不住跨记录语义打架（两行记录版本号压根不碰头）”大白话桥接及首次术语释义（`向量库 / 双时间轴 / 语义近邻检索 / PG 数据库 / CAS / NLI`），保持 8 概念与 `GLOSSARY.md` 8 对 8 严格双射；② 在 `00-interview-questions/assets/` 新增 2 张与 `F03` 严格分工不重复的 2× Retina 高清图：`q03-five-defenses-anti-dirty-pipeline.png`（4 大病灶 → 五道防线带 `→` 箭头与病灶拦截映射流水线 + 四级真源金字塔 + 主被动边界与“写后 2 分钟开新窗”双通道补丁）、`q03-concurrency-and-hard-delete-guard.png`（多 Agent 并发写三关拓扑 + 轨 A/B 冲突软失效与隐私硬删分治 + 四项长稳验真指标）。首轮裁判 B 直接给出 0 P0 PASS（2 项轻量 P1），裁判 A 精准拦下 5 项 P0（图 1 孤字折行与“反覆写”错词、行锁跨行盲区因果桥接、首次术语大白话、追问 3 四项指标拆回 `①②③④` 及图 2 标题“三大硬核难点”对齐）；合并修复重绘两图并将口播精准打磨至 `CN=226, est=55.3s` 后，双裁判二轮均以 0 P0 / 0 P1 终审 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `Q03-long-term-memory-hygiene.md` 与 2 张新配图交付链接，确认后推进高频核心真题队列下一篇 **#10 `00-interview-questions/Q04-eval-and-attribution.md`**（同样保留并打磨 50–60s 自然口播稿）。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #8 单篇返修（8/20，高风险核心真题队列首篇收官！）：[00-interview-questions/Q02-kv-cache-and-compaction.md](00-interview-questions/Q02-kv-cache-and-compaction.md)**（0 P0 / 0 P1，`58.8s` 自然第一人称口播）。① 拆碎旧版 240–290 字多机制密集巨段为 ≤150 字清爽阶梯，保持 16 个核心概念与 `GLOSSARY.md` 16 对 16 严格双射，并清理 `本仓库` 等内部词；② 在 `00-interview-questions/assets/` 新增 2 张 2× Retina 高清图：`q02-sliding-vs-hysteresis-kv-cache.png`（第 10→11 步滑窗改 `stub` 击穿前缀缓存 vs 空调式双阈值锯齿波形图 + 亚像素级 `<1px` 误差的 Lab 01 `$33.26/$17.20/$5.81` 三柱图与腾讯 MUR `$77.3` 83% 重写堆叠条）、`q02-four-defenses-pipeline.png`（前缀锁死纪律 + 入口外置/高水位零成本占位/兜底增量摘要三层漏斗 + 五条红线 + 云端持久化与防失忆验收双卡）。首轮裁判 B 直接给出 0 P0 PASS（3 项轻量 P1），裁判 A 精准拦下 3 项 P0（`动作遮蔽`“打分清零”修正为“选中概率清零”、“双阈值批量滞回/单调边界”补齐首次大白话、图 1 消除第一段绿斜线压角与无据 `58 步`）及 8 项 P1（含 3 处口播顺口度润色）；合并修复重绘两图后，双裁判二轮均以 0 P0 / 0 P1 终审 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `Q02-kv-cache-and-compaction.md` 与 2 张新配图交付链接，确认后推进高频核心真题队列下一篇 **#9 `00-interview-questions/Q03-long-term-memory-hygiene.md`**（同样保留并打磨 50–60s 自然口播稿）。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #7 单篇返修（7/20，全部高风险底层坐标系 2/2 全部收官！）：[01-foundations/03-memory-architecture-and-eval.md](01-foundations/03-memory-architecture-and-eval.md)**（0 P0 / 0 P1）。① 拆碎旧版 250–340 字“形成/演化/八大基准”密集文献墙为清爽 ≤160 字阶梯，以“半年编码兼生活助理”5 类信息（8080 端口日志、搬家变迁、忌口与 v2 约定、修端口经验、删看病隐私）贯通全文，并补齐第 5 节 30 秒白板总导航、2 句高频直球追问与 `octop-memory` 源码剖析延伸链；② 在 `01-foundations/assets/` 新增 2 张 2× Retina 高清总地图：`memory-architecture-and-lifecycle.png`（三类记忆分仓 + 跨会话双仓分组 + 形成/演化/检索编排/装回工作台完整无交叉闭环 + 轨 A 双时间轴软失效 vs 轨 B 六层级联硬删与加密销毁）、`memory-benchmarks-and-eval-ladder.png`（9 根严格 0–100 比例误差 `<1px` 的 `LoCoMo`/`LongMemEval_S`/`MemBench`/`BEAM` 横向对比柱图 + 三层指标与三线对照 + 真值对照 `Oracle` 两步法）。首轮裁判 B 直接给出 0 P0 PASS（2 项溯源与单位对称 P1），裁判 A 精准抓出 2 项 P0（`Oracle`/`pp`/`RAG` 先抛后释、图 1 缺“步骤三→工作记忆”回流箭头与经验库连线）及 8 项 P1；合并修复重绘两图后，双裁判二轮均以 0 P0 / 0 P1 终审 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `03-memory-architecture-and-eval.md` 与 2 张新总地图交付链接，确认后进入高频核心真题返修队列首篇 **#8 `00-interview-questions/Q02-kv-cache-and-compaction.md`**（注意 `type: question` 保留并打磨 50–60s 自然口播稿）。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #6 单篇返修（6/20，第二梯队高风险底座与核心真题首篇收官！）：[01-foundations/01-four-paradigms-and-six-layers.md](01-foundations/01-four-paradigms-and-six-layers.md)**（0 P0 / 0 P1）。① 彻底撤掉旧版简陋 ASCII 框图，拆碎所有 250–360 字密集巨段为 ≤160 字清爽阶梯，并以“修支付回调接口偶发超时并提 PR”单一实战场景贯通四阶段演进、六大耦合职责与 3 条连锁故障链；② 补齐 `CLI`、`响应预填充`、`Meta-Harness` 白话释义、第 5 节 30 秒白板总导航 + 2 句高频直球追问反杀口径，并清除第 6 节内部 YAML 字段黑话；③ 在 `01-foundations/assets/` 渲染并逐像素验收 2 张 2× Retina 高清总地图（`four-paradigms-evolution-map.png` 四阶段演进与联合进化规律图、`harness-six-layers-coupling.png` 零交叉平面 SVG 六层运行时闭环 + 6a/6b 拆分 + 全程白盒观测条 + 3 条连锁故障链）。首轮裁判 A 抓出 3 项 P0（图 2 左侧回流框误塞“多租户隔离/白盒记录”、第 6 节泄露 `本仓库 YAML 代码`、第 5 节错词 `存量后台 Agent`）与 5 项 P1，裁判 B 抓出 1 项 P0（正文与图 2 连锁 2 混淆跨厂商 KV 缓存写入/未命中单价差与总账单倍数）与 3 项 P1；合并修复重绘图 2 后，双裁判二轮均以 0 P0 / 0 P1 签发 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `01-four-paradigms-and-six-layers.md` 与 2 张新总地图交付链接，确认后推进 M1.10 高风险 #7 `01-foundations/03-memory-architecture-and-eval.md`。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #5 单篇返修（5/20，第一梯队高风险案例/论文 5/5 全部收官！）：[02-harness-core/cases/openai-harness-engineering.md](02-harness-core/cases/openai-harness-engineering.md)**（0 P0 / 0 P1）。① Step 0 源码探针确认百万行内部 Beta 仓与自定义检查脚本闭源、底层 `openai/codex` CLI 开源；② 以“内部看板首屏超 2 秒且筛选按钮偶发白屏”构造场景串通三套机关，把原藏在折叠区的六层单向依赖（`Types → Config → Repo → Service → Runtime → UI` + `Providers`）提入正文，补齐 `[ARCH-01]` 自愈式自定义 Linter 报错样例，去掉 57s 冗余电报口播并新增 35 秒白板开场 + 3 张追问卡；③ 渲染并逐像素验收 2 张 2× Retina 高清拓扑图（`openai-harness-observability-and-boundaries.png` 4 步双眼自测演练图、`openai-harness-six-layers-and-linter.png` 统一向左 `import` 依赖拓扑图）。首轮双裁判精准拦下两图编号倒置、图 1 偏文字墙与图 2 绿/红箭头同向异义 3 项硬伤 P0；彻底重构图 1、按方案 A 统一图 2 全图 `import` 箭头语义并拆齐三套机关后，二轮双裁判均以 0 P0 / 0 P1 签发 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报高风险案例/论文 5/5 收官喜讯与 `openai-harness-engineering.md` 交付链接，确认后进入第二梯队高风险底座与面试真题第一篇 **#6 `01-foundations/01-four-paradigms-and-six-layers.md`**。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #4 单篇返修（4/20）：[02-harness-core/papers/2611.41417-no-reset-persistent-agents.md](02-harness-core/papers/2611.41417-no-reset-persistent-agents.md)**（0 P0 / 0 P1）。① Step 0 源码探针直查官方项目主页 `romainfrog.github.io/no-reset/`，核实官方已开源 `RomainFrog/swebench-pro-sequential` 与 `facebookresearch/meta-agents-research-environments` 两套连续评测基准与外壳，但 27K 人工训练场景与 `Seq-RL` 权重未公开；② 彻底拆碎旧版 380 字 `Seq-RL` 巨段与外榜堆砌，补齐带末题边界自洽的教学伪代码、去掉 55s 冗余电报口播，新增 35 秒白板总览与 3 张追问卡；③ 渲染并逐像素验收 2 张 2× Retina 真数据柱图与 `Seq-RL` 拓扑图（`2611.41417-no-reset-divergence-and-window.png`、`2611.41417-seq-rl-pipeline-and-transfer.png`）。裁判 A 首轮即以 0 P0 PASS；裁判 B 逐像素验准全部柱长（误差 ≤1 px）并精准抓出教学伪代码 2 项 P0（`i=5` 末题空切片违背 `R_N=r_N` 与“25% 成功率”反写成“25% 失败残留”）；原地修正并补齐双方 P1 释义后，双裁判 0 P0 / 0 P1 签收，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `2611.41417-no-reset-persistent-agents.md` 与 2 张新配图交付成果，确认后推进 M1.10 高风险 #5 `02-harness-core/cases/openai-harness-engineering.md`（第一梯队案例/论文最后 1 篇！）。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #3 单篇返修（3/20）：[02-harness-core/cases/stripe-minions-coding-agents.md](02-harness-core/cases/stripe-minions-coding-agents.md)**（0 P0 / 0 P1）。① Step 0 源码探针确认 Stripe `Minions` 为闭源内部基础设施、2024 年底 fork 自 Block 开源代理 `Goose`（`github.com/block/goose`），全文严守 Part 1（2026-02-09）与 Part 2（2026-02-19）一手边界；② 以 `billing/refund_tax.rb` 退款税额精度 Bug 单一贯穿案例重建 0→1 阶梯，砍掉旧版 57s 电报口播与工具名密集墙，补齐 15 行 `run_minion_blueprint` 教学伪代码；③ 渲染并高清验收 2 张 2× Retina 推演图（`stripe-minions-blueprint-walkthrough.png` 单任务混合状态机、`stripe-minions-infra-and-boundaries.png` QA 隔离围墙 × SVG Toolshed 工具漏斗 × 双闸门真拓扑图）；④ 新增 30 秒白板总览 + 3 张高频追问应答卡（含 Stripe vs Ramp 机制人话化对照）。首轮裁判 A 抓出图 2 缩微文字墙与追问 3 Ramp 专词堆叠 2 项 P0，裁判 B 抓出追问 3 `Rulesets` 归属串味 1 项 P0；彻底重构图 2 为三区真拓扑并逐项修正后，双裁判二轮均以 0 P0 / 0 P1 签发 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `stripe-minions-coding-agents.md` 与 2 张新配图交付成果，确认后推进 M1.10 高风险 #4 `02-harness-core/papers/2611.41417-no-reset-persistent-agents.md`（先跑 Step 0 源码探针）。

- **2026-12-31 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 #2 单篇返修（2/20）：[02-harness-core/cases/ramp-inspect-background-agent.md](02-harness-core/cases/ramp-inspect-background-agent.md)**（0 P0 / 0 P1），同时将「动笔前先查公众号/论文有无对应开源源码（Step 0 源码探针）」永久固化至全局 Skill 与 `AGENTS.md`（`fe695e0`）。本次返修：① Step 0 探针核实 Ramp `Inspect` 内部闭源、底层嵌入开源 `OpenCode`、社区有 `open-inspect/background-agents`（3.6K stars）复刻参考仓，严格隔离一手事实边界；② 以“Slack 改结账页折扣按钮与精度 Bug + 设计师同房圈选 + 个人令牌代开 PR”单一贯穿案例重建 0→1 阶梯，砍掉旧版 56s 电报口播与机关三客户端功能清单化段落，补齐 11 行 `tool.execute.before` 教学伪代码与推分支/开 PR 双令牌信任切缝；③ 渲染并高清验收 2 张 2× Retina 推演图（`ramp-inspect-sandbox-and-sync.png`、`ramp-inspect-auth-and-boundaries.png`）；④ 新增 30 秒白板总览 + 3 张高频追问应答卡（含 Ramp vs Stripe 混合蓝图对照）。首轮裁判 A 抓出 3 项 P0（4 处 >200 字块与顶栏内部流程词、图 2 单字折行 `审！`、追问 3 `Blueprint` 解释），裁判 B 抓出 1 项 P0（图 2 右栏底条漏标“本仓延伸”）及 3 项归属/措辞 P1；合并修复重绘后双裁判二轮均以 0 P0 / 0 P1 签发 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `ramp-inspect-background-agent.md` 与 2 张新配图交付成果，确认后推进 M1.10 高风险 #3 `02-harness-core/cases/stripe-minions-coding-agents.md`（先跑 Step 0 源码探针）。

- **2026-12-30 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **新增 `type: repo` 真源码剖析长文：[03-memory-and-context/repos/octop-memory.md](03-memory-and-context/repos/octop-memory.md)**（锁定 `TencentCloud/octop-memory` `main` @ `5dfa2d3f7db3ab9afa6679c55ade3b65567f8127` / `release/1.0.10`，0 P0 / 0 P1）。与姊妹篇 `tencent-octop-memory.md` 形成“理念复盘 + 真源码实战”双壁，打通 `Q03` / `Q04` / `INDEX.md` / `03-memory-and-context/README.md` / `repos/README.md` 双向链路，并一举清零全仓最后一个 `Questions with <3 evidence: Q03(2)` 园丁告警！全篇按用户拍板的 7 节大纲写作：① 以极简透明宿主 `pi-agent` 演示 4 根接线（含 KV-Cache 保命边界与 `dsh`/`claude-code` 真实适配器对照）；② 精读 4 块锁定源码（SQLite 14 表+5 FTS5 与 PG 行锁、实锤解密 `memory_save` 跳过 5 步闸门且 HTTP MCP `server/mcp.py:143` 临时实例化 `MemoryService(memory)` 未注册复核调度器、`reconcile_manual_documents` 4 重防误杀、`pipeline/recall/` 5 因子重排 + `_CONTRAST` 反极性去重 + 1500 Token 静态预算）；③ 拆解仓库自带 3 套 `evals/` 活体评测（33 条路由金标 / 18 条召回负例 / 40 轮检查点膨胀压测）；④ 同题硬核横评五大经典流派（Claude Code / Mem0 / Zep-Graphiti / Letta-MemGPT / octop-memory）；⑤ 配备 35 秒白板开场 + 4 张高频追问应答卡（无生硬 50s 口播）及完整折叠源码地图；⑥ 渲染并高清验收 3 张 2× Retina 配图（`pi-octop-wiring-architecture.png`、`octop-source-pipeline-internals.png`、`memory-five-paradigms-matrix.png`）。首轮裁判 A 抓出 3 项 P0（L0/L1/L2 前置铺垫与图 2 L0→L1 提炼节点、段落/术语密度、第 6 节孤儿数字），裁判 B 逐行抓出 6 项 P0（`PROJECT_MAP.md:205–207`、`suppress.py:83`、`host_files.py:401–430`、`server/mcp.py:48–110/128–146`、HTTP MCP `memory_save` 未注册调度器实锤、`sqlite.py` DDL vs 常规 `transaction()` 锁机制）；合并彻底修复并重绘 3 图后，双裁判二轮均以 0 P0 / 0 P1 签发 PASS，全仓 CI 0 报错通过。
  - **下一步原子动作**：向用户汇报 `octop-memory.md` 与 3 张配图交付成果，确认后推进 M1.10 高风险 #2 `02-harness-core/cases/ramp-inspect-background-agent.md`（或按用户指定新任务执行）。

- **2026-12-30 [agy + Upgraded 0→1 Dual Evaluators] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.10 高风险 Top 1 单篇返修（1/20）：[03-memory-and-context/cases/tencent-octop-memory.md](03-memory-and-context/cases/tencent-octop-memory.md)**（0 P0 / 0 P1）。彻底清除旧版 E1–E5 五项病灶：① 移除冗余 57s 电报口播；② 砍掉 417 字百科巨段与 9 配置旋钮/存储迁移清单（全部有序下沉 `<details>`）；③ 用“仅 v2 新接口改用 JSON，旧接口保持原样”单一记录的 L0 `RawEvent (evt_104)` → L1 `Candidate (cand_29 范围洗丢)` → L2 `AtomCard (mem_88 纠回与软失效)` 教学示意结构贯穿全文；④ 在 `03-memory-and-context/assets/` 新增 2 张 2× Retina 少字具象推演图（`octop-three-tier-promotion.png`、`octop-retrieval-and-async-gap.png`）。裁判 A 首轮直接 0 P0 PASS；裁判 B 精准揪出图 2 右下角 1 处 P0（“偏单机”→“偏单 Agent 私有本”）及 3 项归属/措辞 P1，修正重绘后双裁判 0 P0 / 0 P1 签收，全仓 CI 0 报错通过。
  - **下一步原子动作**：等用户冷打开验货新版 `tencent-octop-memory.md` 与 2 张架构图，确认后启动 M1.10 高风险 #2 `02-harness-core/cases/ramp-inspect-background-agent.md`。

- **2026-12-30 [agy + 3 Parallel Repo-Audit Subagents] INDEPENDENTLY_VERIFIED**：
  - **完成全仓 23 篇深度体检（M1.10）并将 5 类踩坑档案与 6 步纠偏 SOP 永久固化进双层记忆**：① 通过结构扫描器 + 3 路独立审计子代理全量精读其余 20 篇存量文档，确认 3 篇已达 0→1 + 配图标杆、11 篇高风险必返修、9 篇中风险建议补图与去冗余口播，完整诊断队列已归档至本文件 M1.10；② 将 5 类踩坑档案（E1–E5）与 6 步防滑坡纠偏 SOP 永久写入全局跨工具技能库 `D:\agent_skillry\skills\common\agent-tech-note\references\zero-to-one-visual-sop.md`（并在 `SKILL.md` 挂指针、执行 `sync-links.ps1` 同步全工具）以及本仓 [AGENTS.md](AGENTS.md) 第 6 节，跑通全仓 CI 门禁 0 报错。
  - **下一步原子动作**：向用户汇报全仓 23 篇体检矩阵，按用户确认的优先级（先按高风险队列逐篇返修旧文，或先推进 Wave 2 新专题）严格执行单篇闭环。

- **2026-12-29 [agy + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.9 Wave 1 收官第 5 篇（`deepseek-ai/deepseek-harness` 真源码剖析 + 3 张少字具象架构图 + 3 篇非安全实证体检，Wave 1 5/5 全部收官！）**：[02-harness-core/repos/deepseek-harness.md](02-harness-core/repos/deepseek-harness.md)（锁定 `master` commit `c66d0951286d8351e85186dc50d660ae2703ba4c`，0 P0 / 0 P1），完成 `Q01` / `Q05` / `INDEX.md` / `02-harness-core/README.md` / `02-harness-core/repos/README.md` 与第 4 篇第 6 节的双向直连，并同步写入 Wave 2–4 主题域候选排期池。全篇以“修 `pay.ts` 空指针 Bug → 跑测试 → 切远程沙盒/审批 → 流式报错重试 → 分叉试第二种修法”单一实战场景，按 0→1 教学阶梯补齐 Cordis 之上剩余 30%（叠层装配、三角色能力接缝、Turn/Step 与四道工具安检流水线、“凡模型可见必先落盘”的事件溯源 Session 日志与 30 行分叉源码），并结合 `2608.23953` / `2610.00917` / `2610.32813` 做冷酷实证体检，配 3 张 2× Retina 推演图（`dsh-layer-and-seams.png`、`dsh-turn-tool-pipeline.png`、`dsh-session-projection-bench.png`）。首轮裁判 A 拦下 4 项 P0（图文四道安检门编号错位、第 4 节及图 2 源码符号过载、外部缩写与框架名缺人话铺垫、5 处因果补全），裁判 B 逐行抓出 5 组 P0 硬事实/行号纠偏（`id: agent` 应为 `id: agent-loop`、`surfaceOp` 键为 `startSeq/endSeq`、6 个源码文件精确行号校准）；合并修订并重绘 3 张图后，双裁判 Round-2 均以 0 P0 / 0 P1 签发 PASS，全仓机械 CI 0 报错通过。
  - **下一步原子动作**：等用户冷打开验货第 5 篇与三张架构图，并从 Wave 2–4 候选排期池（`04-tools-mcp-skills/`、`06-agentic-rl/`、`07-harness-rsi/`）或服务器侧 M2 中确认下一波优先主题。

- **2026-12-29 [agy + Ring-4 Human Calibration + Upgraded 0→1 Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **环 4 真人冷读返修：按“0→1 新手入门 + 具象推演图”推倒重做第 4 篇（`arXiv:2608.25512`）并升级治理规范**：依据用户指出原版第 4 篇沦为“给已会的人看的 PLT 复习提纲”与配图偏文字墙、且论文类无需硬凑 50 秒口播的痛点，① 删除 `2606.20683` 口播并松绑 `verify_handbook.py`（仅 `question` 强校验口播，`d8131ee`）；② 升级 [AGENTS.md](AGENTS.md) 固化**0→1 教学阶梯红线（概念在前术语在后、贯穿案例 + 极简代码/剧本）**与**反文字墙具象推演配图红线**；③ 彻底重写 [02-harness-core/papers/2608.25512-cordis-spatiotemporal-composability.md](02-harness-core/papers/2608.25512-cordis-spatiotemporal-composability.md)（无强塞口播）：以 `db / llm / search-tool` 3 插件贯穿全文，用前后对比伪代码、4 步安全搬家剧本、4 文件 HMR 闭环与第 6 节“70% 微内核 vs 30% DeepSeek Harness 业务与数据面”拼图定位层层展开，并重绘 3 张少字具象推演 Retina 图（`cordis-spatiotemporal-paradigm.png`、`cordis-fiber-lifecycle-fsm.png`、`cordis-loader-hmr-boundary.png`）；经升级版双独立裁判两轮 0 P0 签收及全仓机械 CI 0 报错通过。
  - **下一步原子动作**：等用户冷打开验货新版 0→1 第 4 篇与三张推演图并确认后，按同套“0→1 实例带读 + 少字具象图 + 无硬凑口播”启动 Wave 1 收官第 5 篇 `02-harness-core/repos/deepseek-harness.md`（专打剩余 30%：Profiles/Bundles 叠层装配、三角色 Capability Seams、Turn/Step 三域事件拦截流水线与“凡模型可见必落盘”的事件溯源 Session & Projection，融合非安全实证论文）。

- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.9 Wave 1 第 4 篇（`arXiv:2608.25512` Cordis 时空可组合微内核原论文拆解 + 3 张高清架构图）**：[02-harness-core/papers/2608.25512-cordis-spatiotemporal-composability.md](02-harness-core/papers/2608.25512-cordis-spatiotemporal-composability.md)（`58.3s` 架构师口播，0 P0 / 0 P1），新增术语锚点 [spatiotemporal-composability](01-foundations/GLOSSARY.md#spatiotemporal-composability)，完成 `Q01` / `INDEX.md` / `02-harness-core/README.md` 双向挂载，并渲染经视觉验核的 3 张 2× Retina 架构图（`02-harness-core/assets/cordis-spatiotemporal-paradigm.png`、`cordis-fiber-lifecycle-fsm.png` 零交叉平面 SVG 状态机、`cordis-loader-hmr-boundary.png`）。通读 `2608.25512.pdf`（92 页）与 `deepseek-harness/docs/cordis-primer.md` 一手原件；首轮盲审裁判 B 直接 PASS（6 项 P1 精度微调），裁判 A 拦下 5 项 P0（清除主干与图 1/2 泄露的数学/希腊符号与私有演算代号、补全 `target / committed` 双视图与两阶段物理存活边界、拆透 HMR 传播与回滚语义、清理 3 处黑箱词及口播去电报化）并促成图 2 升级为完整平面状态转移图；第二轮裁判 A 签发 0 P0 PASS，裁判 B 精准揪出改写 HMR Phase 1 时引入的遍历方向失真（Algorithm 8 为沿 `stashed` 与直接 `import` 的正向子图不动点分类，非 Webpack 反向传播），同步修正正文与图 3 后双裁判均以 0 P0 / 0 P1 终审 PASS，全仓机械 CI 0 报错通过。
  - **下一步原子动作**：等用户冷打开验货第 4 篇与三张架构图并确认后，启动 Wave 1 收官第 5 篇——拉取并剖析 `02-harness-core/repos/deepseek-harness.md`（`deepseek-ai/deepseek-harness` 真源码拆解 + 融合 `2608.23953` / `2610.00917` / `2610.32813` 非安全实证 + 高清源码架构图）。

- **2026-12-29 [agy + Ring-4 Human Calibration + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **环 4 真人冷读返修 + 架构可视化升级（Wave 1 第 2 篇）**：根据用户指出旧版 `claude-vs-codex-goal-mode.md` 偏向“产品说明书 + 过度口水化”且缺可视化配图的痛点，① 升级 [AGENTS.md](AGENTS.md) 明确**50–80K 资深系统工程师专业人话底线**（严禁产品说明书与幼稚口水比喻）及**各专题域 `assets/` 高清架构 PNG 配图规范**；② 渲染并经视觉验核嵌入 3 张 2× Retina 高清架构图（`02-harness-core/assets/goal-loop-two-paradigms.png`、`goal-liveness-fault-fsm.png`、`goal-durable-wal-idempotency.png`）；③ 将 [02-harness-core/cases/claude-vs-codex-goal-mode.md](02-harness-core/cases/claude-vs-codex-goal-mode.md) 彻底重写为可直接上白板讲的四柱 Harness 控制面架构设计（外环控制与停机真值器、活性退避与三级故障状态机、跨小时 WAL 幂等恢复与双分支对账、权限正交与运行护栏，`57.2s` 架构师口播），经升级版双独立裁判两轮 0 P0 PASS 签收及机械 CI 0 报错通过。
  - **下一步原子动作**：等用户冷打开验货新版第 2 篇与三张架构图，确认达标后按同套“架构师水位 + 高清可视化配图”推进 Wave 1 第 4 篇（`arXiv:2608.25512` Cordis 原论文）与第 5 篇（`deepseek-harness` 真源码剖析）。

- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.9 Wave 1 第 3 篇（`arXiv:2611.41417`《No Reset》论文拆解）**：[02-harness-core/papers/2611.41417-no-reset-persistent-agents.md](02-harness-core/papers/2611.41417-no-reset-persistent-agents.md)（`54.6s` 第一人称口播，0 P0），完成 `Q01` / `Q04` / `INDEX.md` / `02-harness-core/README.md` 双向挂载。抓取 `arXiv:2611.41417` HTML 全文（93.5 KB）并逐表核验 Table 2–14；首轮盲审被裁判 A 拦下 `OpenClaw`/`Mini-SWE-Agent`/三测试集/`Seq-RL` 三步拆解/`MemoryArena` 与 `MRCR v2` 黑箱词、5 处核心因果桥与口播顺口度，被裁判 B 拦下 5 处 P0（1M 扩窗相对独立基线掉点、SWE-Bench Pro 基座 `-20.2 → -6.0` vs 单题 RL `-21.9` 统计无异、`MemoryArena/MRCR v2` 仅对比单题 RL 未含仅前缀对照组、1,574 次 Python 自动分页观察性统计、RL 阶段无软件工程修 Bug 数据）及 6 处精度微调；第二轮裁判 A 0 P0 PASS，裁判 B 精准拦下 1 处“仅前缀 vs 6 题序列输出差异”的超纲因果脑补并按原句收口定稿，全仓机械 CI 0 报错通过。
  - **下一步原子动作**：启动 Wave 1 第 4 篇——抓取并撰写 `02-harness-core/papers/2608.25512-cordis-spatiotemporal-composability.md`（DeepSeek-AI + 北大 Cordis 时空可组合编程范式原论文）。

- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.9 Wave 1 第 2 篇（持久目标自治循环架构对比）**：[02-harness-core/cases/claude-vs-codex-goal-mode.md](02-harness-core/cases/claude-vs-codex-goal-mode.md)（`52.7s` 第一人称口播，0 P0 / 0 P1），新增术语锚点 [persistent-goal-loop](01-foundations/GLOSSARY.md#persistent-goal-loop) 并完成 `Q01` / `Q05` / `INDEX.md` / `02-harness-core/README.md` 双向挂载。完整抓取并核验 Anthropic Claude Code `/goal` 官方文档、OpenAI `long-running-work.md`、`developer-commands.md`、`Introducing GPT-6.3 Astra` 及 Responses API `persistent-reasoning.md` 五份一手原件；首轮盲审被裁判 A 拦下 9 处 P0（`Conversations API/truncation/Responses API` 拆解、托管钩子与流式 JSON 假死因果、留空 `reasoning.effort` 与托管时钟双向因果、崩溃重放自洽、后台巡检退避与空闲巡检关系、换默认 Haiku 映射波及因果及口播顺口度）、被裁判 B 拦下 5 处 P0（去掉无源月份统一为 2026 年、拆清 ChatGPT 桌面端 `Resting`/`∞`/`/persistent` vs CLI/IDE `/goal` vs API 24h 时钟、区分 Claude `Met` 的达成与自有停机规则、修正 `KernelGen 1P` 为定制 AI 硬件、修正崩溃重放双分支）；修订后双裁判第二轮 0 P0 / 0 P1 签收，全仓机械 CI 0 报错通过。
  - **下一步原子动作**：启动 Wave 1 第 3 篇——抓取并撰写 `02-harness-core/papers/2611.41417-no-reset-persistent-agents.md`（`arXiv:2611.41417` *No Reset: Evaluating and Training Persistent Agents on Task Sequences*）。

- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.9 Wave 1 第 1 篇（多智能体架构论战正反合）**：[02-harness-core/cases/multi-agent-vs-single-agent-debate.md](02-harness-core/cases/multi-agent-vs-single-agent-debate.md)（`56.3s` 第一人称口播，0 P0 / 0 P1），新增术语锚点 [single-writer-multi-reader](01-foundations/GLOSSARY.md#single-writer-multi-reader) 并完成 `Q01` / `Q05` / `INDEX.md` / `02-harness-core/README.md` 双向挂载。一手抓取并交叉核验 Cognition 2025-06-12、Anthropic 2025-06-13、LangChain 2025-06-16、Cognition 2026-04-22 四篇原文；首轮盲审被裁判 A 拦下 10 处黑箱词/因果/口播长句 P0、被裁判 B 拦下 6 处溯源与角色纠偏 P0（移除与 Cognition 2026 原文冲突的 `self-evaluation-bias`、剥离附录落盘建议与 Claude Research 流水线、补齐 15× Token 相对普通对话基准、修正 Smart Friend 弱主控求助强顾问角色、修正耗时降 40% 与状态变更任务错别字）；修订后经双独立裁判第二轮复验 0 P0 / 0 P1 签收，全仓机械 CI 0 报错通过。
  - **下一步原子动作**：启动 Wave 1 第 2 篇——抓取并撰写 `02-harness-core/cases/claude-vs-codex-goal-mode.md`（Claude Code `/goal` vs OpenAI Codex `/goal` + GPT-6.3 Astra Persistent Mode）。

- **2026-12-29 [agy] LOCALLY_VERIFIED**：
  - **完成 M1.8 顶层主题域架构重构（Domain-First + 统一四格）**：经用户确认，将仓库顶层从旧“按体裁分”升级为 `00-interview-questions/` + `01-foundations/` + 六大业务主题域（`02-harness-core/`、`03-memory-and-context/`、`04-tools-mcp-skills/`、`05-eval-and-observability/`、`06-agentic-rl/`、`07-harness-rsi/`），每域内部统一 `papers / cases / repos / labs` 四格并补齐域总览 `README.md` 与空槽占位说明；使用 `git mv` 保留历史无损迁移全部 10 份原 `02–05` 内容资产，重写全仓 183 条相对链接；升级 [scripts/verify_handbook.py](scripts/verify_handbook.py) 支持 `00–07`、自动派生 `topic` 至 `docs-graph.json`、跨全仓扫描 `run_lab.py` 并豁免域导航与空槽占位 `README.md`；同步更新 [README.md](README.md)、[AGENTS.md](AGENTS.md)、[HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md) 与 [00-interview-questions/INDEX.md](00-interview-questions/INDEX.md)，全仓机械 CI + `--check-graph --garden` 0 报错验证通过。
  - **下一步原子动作**：按需向 `04-tools-mcp-skills/`、`06-agentic-rl/`、`07-harness-rsi/` 等新主题域填充一手论文/大厂实操/源码剖析与实验结果，或在服务器侧按更新后的 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md) 执行 M2。
- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 16 篇单篇翻新（Tier 3 与全库 16/16 核心文档按真人校准 v2 标准全部收官！）**：[01-foundations/03-memory-architecture-and-eval.md](01-foundations/03-memory-architecture-and-eval.md)（0 P0 / 0 P1），并同步完成文档园丁清理——移除 [01-foundations/GLOSSARY.md](01-foundations/GLOSSARY.md) 中已无引用的旧 `steelman` 术语词条（实现全库 `Unused glossary concepts: none`）。本篇彻底移除主干 8 行 Benchmark 大表与两张术语表（全量下沉 `<details>` 折叠证据库）；用“半年编码兼生活助理”5 条线索完整贯穿三类记忆、五种存法、冷热四档、Oracle 两步排错与八大公开基准四个成长关口；对照 `Q03/Q04/Octop/GLOSSARY` 及一手论文口径精准补全 `LoCoMo` 大模型裁判百分制协议与“回答端 P95 延迟（不含写入）”、`LongMemEval` `115K` 子集与全量直塞 `GPT-4o` `60.2%` 基线及短集输/长集赢反转因果、`MemBench`/`BEAM` 跌落机理、`HippoRAG 2` 静态套件综合口径与 `MemoryAgentBench` 四项全科；通过全新冷启动的升级版裁判 A（两轮 0 P0/0 P1 PASS）与裁判 B（两轮 0 P0/0 P1 无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：本机轻量化 v2 翻新队列（M1.7）已 100% 清零；后续可按需进入真人冷打开抽检/口播背诵压测（环 4），或在服务器侧按 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md) 推进 M2（真源码剖析 `mini-SWE-agent` / `octop-memory` + Lab 02）。
- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 15 篇单篇翻新（Tier 3 底层坐标系第 2 篇，全库 15/16 达成！）**：[01-foundations/02-react-and-feedback-loop.md](01-foundations/02-react-and-feedback-loop.md)（0 P0 / 0 P1）。彻底移除主干 LaTeX 公式（`0.95^50` 改纯中文直觉）与两张主干大表（三代演进表、三层验证阶梯表及防作弊配置细则下沉至 `<details>` 折叠证据库）；用“排查线上订单接口 HTTP 500 报错（追到优惠券空值根因）”主场景贯穿 2022/2024/2026 三代演进、三堵硬墙与三层验证阶梯，重绘经脚本校验像素对齐的分叉验证阶梯图（第 2 层出口显式区分“纯后端/可脚本验收直接放行”与“复杂交互/主观体验按需触发第 3 层”）；对照全库已验真案例精准校准 Anthropic“网页画布拖放填充漏触发”与“点下去只切换按钮状态、根本没采集麦克风声音”一手口径，补齐 20 处黑箱术语人话解释与 8 处因果桥梁；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照四篇已验真案例，两轮 0 P0/0 P1/0 P2 无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动最后一篇（第 16 篇，M1.7 全部收官！）——翻新 `01-foundations/03-memory-architecture-and-eval.md`（并同步清理 `GLOSSARY.md` 已无引用的 `steelman` 术语词条）。
- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 14 篇单篇翻新（Tier 3 底层坐标系第 1 篇）**：[01-foundations/01-four-paradigms-and-six-layers.md](01-foundations/01-four-paradigms-and-six-layers.md)（0 P0 / 0 P1）。彻底移除主干区全部希腊字母/LaTeX 公式与 6 行大表（将综述形式化六元组 `H = <I_obs, C, L, I_act, S, V>` 与四阶段速查表下沉至 `<details>` 折叠证据库）；让开篇“修支付回调偶发超时”具体场景完整贯穿全部 6 层职责并首尾呼应，重构经脚本校验全角像素对齐的竖向闭环流程图（按真实时序彻底拆开 `6a 事前拦截` 与 `6b 事后验真`）；对照 `arXiv:2606.20683` 与全库 `verified` 文档，校准四阶段演进主轴、阶段 4 完整原名 `Agent-Native Training and Co-Evolution` 及内化能力（移除未提的“部分记忆管理”）、第 4 层 MCP（本地+远程）与商业接口 vs 自托管动作遮蔽边界（精准改为“选中概率清零”并挂钩 Ramp + Manus），翻清 11 组黑箱术语与 4 处因果断层；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照论文原件与全库口径，两轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动第 15 篇（Tier 3 第 2 篇）——翻新 `01-foundations/02-react-and-feedback-loop.md`（去希腊字母与大表压缩）。
- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 13 篇单篇翻新（Tier 2 大厂案例 8/8 全部收官！）**：[03-industry-cases/tencent-octop-memory.md](03-memory-and-context/cases/tencent-octop-memory.md)（`57.4s` 第一人称口播，0 P0 / 0 P1）。彻底移除独立“双向钢人”板块、希腊字母与主干大表；对照腾讯技术工程公众号一手全文，还原 L22“工具当时返回的结果”、撤回未查源码就断言 `memory_save` 必绕过冲突检查、补齐硬边界三与双路写入的前置条件衔接、拆清官方 2.0 规划与本仓库并发推演边界；围绕“仅 v2 新接口改用 JSON，旧接口保持原样”一条主线彻底闭环双路写入/审核流/重复合并因果，补齐机关三单机与多团队运维故障画面，翻清全部 7 处黑箱术语（含 `JSON`、向量库、宿主/原子记忆、`Token 软预算`、`重复抑制阈值`、`SQLite/PostgreSQL`、改值泄漏/空白拒答/长轨迹基准并补挂 `GLOSSARY.md#abstention-accuracy`），重写 `57.4s` 自然口播并将精确对象/接口与三类助手配比下沉至 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照一手全文，两轮无回归 PASS）双签收及机械 CI 0 报错。（注：8 篇大厂案例全部移除独立“双向钢人”后，`--garden` 提示 `steelman` 术语锚点暂无引用，待 Tier 3 收官一并清理 `GLOSSARY.md`。）
  - **下一步原子动作**：按严格单篇闭环进入 Tier 3 底层坐标系第 1 篇（全库第 14 篇）——翻新 `01-foundations/01-four-paradigms-and-six-layers.md`（去希腊字母与大表压缩）。
- **2026-12-29 [agy + Upgraded Dual Evaluators] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 12 篇单篇翻新（Tier 2 大厂案例第 7 篇）**：[03-industry-cases/shopify-dispatch-security-harness.md](05-eval-and-observability/cases/shopify-dispatch-security-harness.md)（`57.9s` 第一人称口播，0 P0 / 0 P1 / 0 P2）。彻底移除独立“双向钢人”板块、希腊字母与主干 9 行大表（下沉至 `<details>` 折叠证据库）；对照 Shopify Engineering Blog（2026.07.29）一手全文，精准修正“证实/丢弃二选一”为原文的“驳回或降级为中低危”、删去未提的“几十万行代码”、厘清确定性编排层开分支与修复智能体写补丁分工、修正 `compiler flags` 编译期内存检测开关释义与“普通内部草稿 PR”口径；翻清 15 处黑箱术语（含 `Ruby on Rails`、安全微调、确定性代码与去重、全局共享依赖、数据模型、自动化集成测试、路由与鉴权拦截层、测试夹具与打桩、代码结构安检门禁、权限中间件/路由总表/核心基类/调用关系、样本偏斜、主干）并闭环 5 处因果与表面矛盾（模型越强越易乱报假警报、30+ 假高危噪音 vs 300+ 经验证分级交付、跨模块翻查留白原因、网页越权不报错画面、凭据防日志外泄），重写对齐三套机制的 `57.9s` 自然口播；通过全新冷启动的升级版裁判 A（三轮 0 P0/0 P1 PASS）与裁判 B（两轮 0 P0/0 P1 无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动第 13 篇（Tier 2 大厂案例收官！）——翻新 `03-industry-cases/tencent-octop-memory.md`（去“双向钢人” + 改「场景→机制→边界+折叠库」）。
- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 11 篇单篇翻新（Tier 2 大厂案例第 6 篇）**：[03-industry-cases/ramp-inspect-background-agent.md](02-harness-core/cases/ramp-inspect-background-agent.md)（`55.8s` 第一人称口播，0 P0 / 0 P1）。彻底移除独立“双向钢人”板块、希腊字母与主干大表；对照 Ramp Builders Blog（2026.01.12）一手全文，撤回原文未明示的“个人令牌绝不进沙盒”绝对承诺并精准划归本仓库安全加固对策、纠正子会话工具为自建自定义工具（去掉“内置”与虚构字面名）、统一前后端 ~30% 合并 PR 口径与 Cloudflare Durable Objects/Agents SDK 职责划分；翻清 10 处黑箱行话（预热池、`OpenCode` 引擎、`Durable Objects` 与空闲休眠、锁竞争、`Slack`、`DOM/React` 组件树与静默推送、硬熔断、14 天返工率、可观测性与功能开关解耦）并闭环 6 处运行画面与因果（选仓输入预热、二次开发读源码、提交署名 vs 个人令牌代开 PR、多人共享沙盒越权、组件树省 Token 因果、流水线脚本检查阶段高危性），将完整技术栈与本仓库防线下沉至 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照一手全文，两轮 0 P0/0 P1/0 P2 无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动第 12 篇——翻新 `03-industry-cases/shopify-dispatch-security-harness.md`（去“双向钢人” + 改「场景→机制→边界+折叠库」）。
- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 10 篇单篇翻新（Tier 2 大厂案例第 5 篇）**：[03-industry-cases/stripe-minions-coding-agents.md](02-harness-core/cases/stripe-minions-coding-agents.md)（`56.7s` 第一人称口播，0 P0 / 0 P1）。彻底移除独立“双向钢人”板块、希腊字母与主干大表；对照 Stripe Part 1（2026.02.09）与 Part 2（2026.02.19）两篇一手官博，精确解耦 Part 2 Blueprint 确定性节点与 Part 1 独立前后置环节、修正 `0 Token 开销` 与“按经验规则挑出的本地预推检查 <5 秒”口径、厘清 CLI/Web UI 分工与“隔绝任意公网直连 vs 受控内部工具网关”架构边界，补齐开篇与机关具象画面并翻清 14 处黑箱行话（含 Ruby 非 Rails/Sorbet、Bazel 与持续代码生成服务、`Cursor/Claude Code/goose`、状态机、守护进程、功能开关平台、容器镜像快照、服务端分支保护与代理审计、消融实验），将技术栈明细、蓝图节点划分与本仓库延伸防线下沉至 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照两篇一手官博，两轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动第 11 篇——翻新 `03-industry-cases/ramp-inspect-background-agent.md`（去“双向钢人” + 改「场景→机制→边界+折叠库」）。
- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 9 篇单篇翻新（Tier 2 大厂案例第 4 篇）**：[03-industry-cases/openai-harness-engineering.md](02-harness-core/cases/openai-harness-engineering.md)（`57.2s` 第一人称口播，0 P0 / 0 P1）。彻底移除独立“双向钢人”板块、希腊字母与主干大表；对照 OpenAI 官方工程博客一手原稿，解耦“常见单次 6 小时+ 夜间长跑”与“近期跨过门槛的 11 步端到端闭环（含人工升级与暂不可假设自动泛化）”、修正内部用户与外部 Alpha 测试者并列关系、显式标清折叠库 ④ 为本仓库延伸对策、翻清 11 处黑箱行话并理顺 7 处因果画面（含 3→7 人共享基建杠杆、Linter 与文档园丁分工、报错自带修法因果、审批权限隔离防跨 PR 放水），将仓库目录树、六层单向依赖明细、`LogQL/PromQL/OpenTelemetry/Ralph Wiggum` 与生产防线术语下沉至 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照 OpenAI 官博一手原稿，两轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动第 10 篇——翻新 `03-industry-cases/stripe-minions-coding-agents.md`（去“双向钢人” + 改「场景→机制→边界+折叠库」）。
- **2026-12-29 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 8 篇单篇翻新（Tier 2 大厂案例第 3 篇，全库半程 8/16 达成！）**：[03-industry-cases/anthropic-long-running-harness.md](02-harness-core/cases/anthropic-long-running-harness.md)（`58.3s` 第一人称口播，0 P0 / 0 P1）。彻底移除独立“双向钢人”板块、希腊字母与主干大表；对照 Anthropic 前传（2025.11）与续篇（2026.03）两篇官博一手原稿，删去旧版脑补的 `5K–15K Token` 交接文档与“放弃旧前缀缓存”口径、理顺 `Sonnet 4.5 → Opus 4.5 → Opus 4.6` 两条交叠时间线与阶段 0（单角色）vs 阶段 2（三角色）压缩差异、逐项翻清 9 处黑箱术语并补齐角色接力动线、大删翻车及 DAW 3 轮返工复验画面，将跨代演进总表、游戏制作器三类硬 Bug 源码行号与 DAW V2 完整分轮账单下沉至 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照两篇一手原稿，两轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动第 9 篇——翻新 `03-industry-cases/openai-harness-engineering.md`（去“双向钢人” + 改「场景→机制→边界+折叠库」）。
- **2026-12-28 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 7 篇单篇翻新（Tier 2 大厂案例第 2 篇）**：[03-industry-cases/manus-context-engineering.md](03-memory-and-context/cases/manus-context-engineering.md)（`55.6s` 第一人称口播，0 P0 / 0 P1）。彻底移除独立“双向钢人”板块、希腊字母与主干大表；开篇用“调研 10 家竞品写报告”具体画面讲透大模型无状态重发导致的 `100:1` 滚雪球因果，逐项翻清 11 处黑箱术语并严守 Manus 官博一手口径（修正口播文档留路径 vs 网页留链接、移除“闭源/单机沙盒”误伤、修正服务端缓存接口失真并列、将 `Hermes` 模板与自托管集群栈下沉至 `<details>` 折叠证据库）；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照 Manus 官博一手原稿，两轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动第 8 篇——翻新 `03-industry-cases/anthropic-long-running-harness.md`（去“双向钢人” + 改「场景→机制→边界+折叠库」）。
- **2026-12-28 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 6 篇单篇翻新（Tier 2 大厂案例第 1 篇）**：[03-industry-cases/tencent-mur-context-compaction.md](03-memory-and-context/cases/tencent-mur-context-compaction.md)（`58.5s` 第一人称口播，0 P0 / 0 P1）。彻底移除独立“双向钢人”板块、希腊字母与主干大表；开篇直接以 177 步烧 77.3 美元真账单破题，对齐微信一手原稿（删去原文未写的 5 分钟 TTL、标清双阈值批量压缩为本仓库补齐改法、区分 step 与 turn 击穿机制），补齐 188 条中段背景与稳定前缀检查点直觉，并将六大产品横评、Langfuse Step 5–58 原始日志与代码常量下沉至 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（两轮 PASS）与裁判 B（对照微信一手原稿，两轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动第 7 篇——翻新 `03-industry-cases/manus-context-engineering.md`（去“双向钢人” + 改「场景→机制→边界+折叠库」）。
- **2026-12-28 [agy + Upgraded Dual Evaluators] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 5 篇单篇翻新（Tier 1 全部 5 篇核心面试真题 `Q01–Q05` 收官！）**：[00-interview-questions/Q05-background-agents-and-durable-harness.md](00-interview-questions/Q05-background-agents-and-durable-harness.md)（`57.6s` 第一人称口播，0 P0 / 0 P1）。开篇用 10 年存量老系统三连踩雷破题，彻底切清 Stripe / Ramp / Shopify 原文机制与本仓库安全补丁归属，统一外网代理过滤边界、理顺 Shopify `30+` 候选 vs `300+` 高置信度发现语境、补齐代码平台禁止自审机理与 13 处架构词人话解释，并将三家精确技术栈与 Fine-Grained Token/Rulesets/RBAC 明细收进 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（第 1 轮 13 黑箱+5 因果 P0 → 第 2 轮 2 P0 → 第 3 轮 PASS）与裁判 B（第 1 轮 3 归因越界 P0 → 第 2 轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动 Tier 2 大厂实战案例第 1 篇（全库第 6 篇）——翻新 `03-industry-cases/tencent-mur-context-compaction.md`（去“双向钢人” + 改「场景→机制→边界+折叠库」）。
- **2026-12-28 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 4 篇单篇翻新**：[00-interview-questions/Q04-eval-and-attribution.md](00-interview-questions/Q04-eval-and-attribution.md)（`53.4s` 第一人称口播，0 P0 / 0 P1）。用季度复盘翻车现场破题，修正 `LoCoMo` 单段 26K 口径、拆分“验收测试只读 vs 留出评测集彻底隐藏”、校准 Shopify 30+ 候选判伪/降级定性、理顺三条对照基线与单轮 Oracle 冲突归因，并将 25 项专业指标英文名、八大基准梯度表与 Wilson/McNemar 统计学口径下沉至 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（第 1 轮拦截 4 条红线 P0 → 第 2 轮 PASS）与裁判 B（第 1 轮拦截 3 P0 → 第 2 轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动 M1.7 第 5 篇（Tier 1 面试考题收官）——翻新 `00-interview-questions/Q05-background-agents-and-durable-harness.md`。
- **2026-12-28 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 3 篇单篇翻新**：[00-interview-questions/Q03-long-term-memory-hygiene.md](00-interview-questions/Q03-long-term-memory-hygiene.md)（`58.3s` 第一人称口播，0 P0 / 0 P1）。用“三个月编码助理改坏老 v1 接口”真实场景破题，翻清原子记忆/向量索引/实体汇总页/实体图谱/重排/命名空间/语义近邻等全部黑箱词，补齐双时间轴延迟补录因果、冷热四档命名、被动预取与近期缓冲统一口径，拆分改值泄漏与空白拒答两类评测用例并修正 GDPR 通用架构边界及多 Agent 冲突/同义重复分流；通过全新冷启动的升级版裁判 A（第 1 轮拦截 14 P0 → 第 2 轮 PASS）与裁判 B（第 1 轮拦截 2 P0 → 第 2 轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动 M1.7 第 4 篇——翻新 `00-interview-questions/Q04-eval-and-attribution.md`。
- **2026-12-28 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 2 篇单篇翻新**：[00-interview-questions/Q02-kv-cache-and-compaction.md](00-interview-questions/Q02-kv-cache-and-compaction.md)（`58.8s` 第一人称口播，0 P0 / 0 P1）。用“60 轮修 Bug”具体画面破题，统一云端缓存三档计费标尺（`0.1× / 1.0× / 1.25× / 2.0×`）与 70%–80%–95% 水位口径，精准修正“整段后缀重写”与“1 小时 TTL 固定前缀前提”，将自托管集群组件与底层 API 下沉至 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（第 1 轮拦截 16 P0 → 第 2 轮 PASS）与裁判 B（第 1 轮拦截 2 P0 → 第 2 轮无回归 PASS）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动 M1.7 第 3 篇——翻新 `00-interview-questions/Q03-long-term-memory-hygiene.md`。
- **2026-12-28 [agy + Upgraded Dual Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.7 第 1 篇单篇翻新**：[00-interview-questions/Q01-model-vs-harness-bottleneck.md](00-interview-questions/Q01-model-vs-harness-bottleneck.md)（`55.2s` 第一人称口播，0 P0 / 0 P1）。清理了 `Vendor scaffold` 旧口径残留与主干黑箱框架堆砌，补齐三大具象画面、六层一线排错检查点与 `<details>` 折叠证据库；通过全新冷启动的升级版裁判 A（第 1 轮拦截 5 P0 → 第 2 轮 PASS）与裁判 B（两轮 PASS，0 回归）双签收及机械 CI 0 报错。
  - **下一步原子动作**：按严格单篇闭环启动 M1.7 第 2 篇——翻新 `00-interview-questions/Q02-kv-cache-and-compaction.md`。
- **2026-12-28 [agy + Upgraded Dual Evaluators + User Loop-4 Sign-off] INDEPENDENTLY_VERIFIED**：
  - **完成 M1.6（真人校准样板间与 v2 治理规范固化）**：
    - 依据真人冷打开 `2606.20683` 的卡壳反馈，定位出 LLM 裁判膨胀、黑箱报菜名、缺乏具象过程与生硬“双向钢人”板块四大执行病灶；
    - 重写 [02-papers/surveys/2606.20683-agent-harness-survey.md](02-harness-core/papers/2606.20683-agent-harness-survey.md) 为「1 个真实场景 → 3 组具体机制 → 挂总地图 → 3 条边界 → 50 秒第一人称口播 → `<details>` 折叠证据库」样板间，通过升级版裁判 A（严苛费曼读者 5 条 P0 红线）与裁判 B（一手溯源 + 防膨胀紧箍咒）两轮盲审（0 P0 / 0 P1），获用户真人验货确认（`c69e12c`）；
    - 将 v2 规范、升级版双裁判红线、去“双向钢人”与**单篇逐个翻新铁纪**固化写入 [AGENTS.md](AGENTS.md)，并建立 M1.7 16 篇逐个翻新优先级队列。
  - **下一步原子动作**：立即启动 M1.7 第 1 篇——单篇翻新 `00-interview-questions/Q01-model-vs-harness-bottleneck.md`，独立过完升级版双裁判 + 机械 CI 后提交。
- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1.5 第 2 批（Shopify Dispatch + Anthropic 前传融合）并推送（`7fd93f9`）。
- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1.5 第 1 批（Stripe Minions + Ramp Inspect + Q05 + 4 项术语）并推送（`52fee0d`）。
- **2026-12-28 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 3 批（记忆架构与八大基准 + Octop Memory + Q03 + Q04，解锁 Task S2）并推送（`10a19f8`）。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 2 批（ReAct 三层验证闭环 + OpenAI + Anthropic）并推送（`a2ac884`）。
- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M1 第 1 批（Manus + Q02 + 3 项术语锚点）并推送（`599a443`）。
- **2026-12-26 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M0 MVP 标杆闭环两轮双独立裁判全量返工与推送（`9fed227`）。
