---
id: R-octop-memory
type: repo
harness_layers: [C, I_act, S, V]
concepts: [harness, kv-cache, scope-erosion, truth-hierarchy, soft-invalidation, retrieval-orchestrator, sse-observability, abstention-accuracy, capacity-cliff, deterministic-verifier]
answers_questions: [Q03, Q04]
status: verified
---

# 基于极简 `pi-agent` 宿主从 0 搭建生产级 Memory 体系：`octop-memory` 真源码解剖、五大流派横评与面试表达指南

> - **剖析对象与锁定版本**：[`TencentCloud/octop-memory`](https://github.com/TencentCloud/octop-memory)（Python，本文全部源码路径、表结构与行号锁定核验自 `main` 分支 commit `5dfa2d3f7db3ab9afa6679c55ade3b65567f8127` / `release/1.0.10`，2026-12-30）
> - **姊妹篇分工**：[腾讯 Octop Memory 实战复盘](../cases/tencent-octop-memory.md) 按官方公众号讲清了“三层分仓与防脏理念”；本篇直接**动手搭体系 + 钻真源码**——用最透明的极简宿主 `pi-agent` 演示“4 根接线怎么把 Memory 装进 Agent 主循环”，再用真源码实锤解开公众号留下的 **`memory_save` 到底绕不绕审核** 悬案，最后拿同一道研发难题横评五大经典 Memory 流派，给出直接能上白板的面试表达卡。
> - **关联面试枢纽**：[Q03 · 长期记忆防脏与适用范围丢失治理](../../00-interview-questions/Q03-long-term-memory-hygiene.md) · [Q04 · 评测闭环与误差归因](../../00-interview-questions/Q04-eval-and-attribution.md)

---

## 1. 全景与 0→1 起点：为什么用极简 `pi-agent` 搭台，再拆 `octop-memory` 内核？

很多同学读完一堆记忆框架文档，真要在面试白板上从 0 画出一套能上线的 Memory 系统，还是会卡壳——因为大型编码 Agent 自身包着几十层 UI、权限和多代理代码，你很难一眼分清**哪些活归宿主（Agent 外壳）管，哪些活归记忆内核管**。

要看清边界，最好的办法是选一个“透明得像玻璃壳一样”的极简宿主 **`pi-agent`**（`pi-coding-agent`）：
- **极简骨架**：底层只有模型调用 `pi-ai`、主循环 `pi-agent-core`、终端界面 `pi-tui`，以及只带 4 个基础工具（`read / write / edit / bash`）与 JSONL 会话日志的编码壳；
- **零黑盒记忆，只留钩子**：它天生不内置复杂记忆黑盒，只在主循环关键节点暴露清晰扩展钩子——如**回合启动前（`before_agent_start`）**、**回合结束后（`turn_end`）**，外加自定义工具注册口。

接下来整篇文章，我们只盯住**同一个贯穿 3 周的研发助手任务**，亲手给这个“失忆的透明壳子”装上一套生产级长期记忆：
- **第 1 周（拍板）**：你在终端里对 `pi-agent` 说：“团队定了，**仅 v2 新接口改用 JSON，旧接口保持原样**。”
- **第 2 周（跨会话写码 + 查原话）**：你新开会话让它写一个 v2 接口；写完又追问：“旧接口真不用动吗？上周为什么这么定？”
- **第 3 周（反悔推翻 + 防脏防膨胀）**：团队改主意了，你在工作区手写文件 `MEMORY.md` 里写下“**v2 接口暂缓改 JSON**”，同时系统已经连续跑了几十轮长对话——怎么保证旧约定立刻退场、数据库不越撑越大？

### 先花 10 秒建立核心心智：数据在 `octop-memory` 里的三层旅程
在动手接线前，先把我们第 1 周那句约定在库里的 **3 个台阶（L0 → L1 → L2）** 记牢，后面所有代码和图表都会围绕它展开：
1. **L0 原话层（`raw_events`）**：每轮聊完原封不动落底存证（顺手洗掉噪音和密钥），专门留着以后翻“当时为什么这么定”；
2. **L1 候选层（`candidates`）**：后台提炼器趁空闲从 L0 抽出来的**待审草稿**（如“仅 v2 新接口改 JSON”），每条草稿必须死绑指向 L0 原话的证据编号；
3. **L2 正式原子层（`atoms`）**：只有闯过 5 道审核闸门（防洗丢前提、防新旧打架）的草稿，才能转正成一条不可再拆的独立事实（`AtomCard`）。**系统每轮自动塞进提示词的被动预取，只准读干净的 L2！**

---

## 2. 搭体系第 1 步：用 4 根接线把 `octop-memory` 装进 `pi-agent`

先定一条最硬的架构纪律——**宿主管“什么时候叫”，内核管“怎么存、怎么审、怎么查”**。

`octop-memory` 甚至用自动化测试（`tests/test_architecture_boundaries.py`）锁死了**六边形架构**（核心领域规则与外部接入协议彻底解耦：领域层和存储层严禁反向导入宿主代码）。因此同一套核心运行时 `MemoryRuntime` 可以零改动切两种传输形态：
- **进程内直调**：Python 宿主直接调统一门面 `MemoryService`；
- **跨语言服务**：通过无状态 HTTP 的 **MCP**（Model Context Protocol，大模型标准工具协议，`server/mcp.py`）或 JSON-RPC Bridge，接给任意语言写的宿主（比如 TypeScript 写的 `pi-agent`）。

看下面这张接线总图，4 根线分别焊在哪一目了然：

![用极简 pi-agent 宿主接出生产级 Memory：4 根接线与 KV-Cache 隔离边界](../assets/pi-octop-wiring-architecture.png)

下面用一段不到 30 行的**教学伪代码**（展示 `pi-agent` 扩展钩子接线形态，非真实 SDK 方法签名）把这 4 根线具象化：

```ts
// 教学示意伪代码（基于 pi-agent TypeScript 扩展钩子模型，演示 4 根线接往 octop-memory HTTP MCP）
export default function octopMemoryExtension(pi: ExtensionAPI) {
  // 接线 ①：回合启动前被动预取（严守 KV-Cache 铁律——绝不改写顶部 System Prompt！）
  pi.on("before_agent_start", async (event) => {
    const recalled = await mcpCall("octop-memory", "memory_search", {
      query: event.userPrompt,
      corpus: "atom",          // 自动预取只允许查 L2 正式记忆，绝不灌未清洗原话
      max_results: 5,
    });
    if (!recalled.hits.length) return;
    // 只追加到本轮动态 User 输入尾部，保住前面所有轮次的前缀缓存命中
    event.appendUserContext(formatRecalledAtoms(recalled.hits));
  });

  // 接线 ②：给模型挂 3 个主动工具（深查原话 + 显式快车道保存）
  pi.registerTool("memory_search", (args) => mcpCall("octop-memory", "memory_search", args)); // 支持 evidence/raw
  pi.registerTool("memory_get",    (args) => mcpCall("octop-memory", "memory_get", args));    // 按路径读原话切片
  pi.registerTool("memory_save",   (args) => mcpCall("octop-memory", "memory_save", args));   // 用户喊“记住”秒级入库

  // 接线 ③：回合结束后异步静默留底（不卡用户下一轮打字）
  pi.on("turn_end", async (event) => {
    void bridgeCaptureTurn({
      session_id: event.sessionId,
      turn_id: event.turnId,
      user_text: event.userMessage,
      assistant_text: event.assistantMessage,
    }); // 入口内置幂等去重 + 撤回指令清洗，落入 L0 raw_events
  });
}
// 接线 ④：独立后台 Worker（cron / 空闲触发），脱离聊天热路径跑 L0→L1 提炼、5 步晋升与 MEMORY.md 核对
```

每一根线背后都卡着一条真实生产命门：
1. **接线 ①（被动预取）死守 [KV Cache（前缀缓存）](../../01-foundations/GLOSSARY.md#kv-cache) 与延迟底线**：
   - *保缓存*：每轮预取到的记忆都在变，如果宿主把记忆拼进最顶部的 `System Prompt`，整段历史缓存就会每轮失效重算、费用暴涨（详见 [Manus 上下文工程](../cases/manus-context-engineering.md)）。必须让顶部 `System Prompt` 只读不动，把当轮记忆追加到最新 User 消息尾部；
   - *控延迟*：`MemoryService.recall()`（`service.py:103`）默认硬锁 **`atom_only=True`** 且总耗时预算卡在 **200 毫秒**（`docs/agent/PROJECT_MAP.md:205-207`），超时触发阶段降级或空返回，绝不拖慢首字延迟。
2. **接线 ②（主动工具）解开“当时为什么这么定”**：第 2 周用户追问原因时，模型主动调 `memory_search`（`server/mcp.py:48`）切换检索范围——`corpus="evidence"` 按主题核验历史对话证据、`corpus="raw"` 按字面直查原始事件（此时 `atom_only=False`，开启向量模型时工具深查会在 200 ms 词法预算外额外放宽 **1500 ms** 向量查询预算，`PROJECT_MAP.md:205-207`），再用 `memory_get` 精准读出第 1 周的原话切片。
3. **接线 ③（被动留底）自带幂等收据与“别记这个”撤回锁**：网络重试会让同一轮对话被发两次，怎么防写重？翻开 `domain/capture.py`，内核用 `capture_event_key`（源键或 SHA-256 哈希）和 `receipt_key`（按调用方 + 会话 + 来源生成的防重放收据）保证幂等；更绝的是 `protect_delivery()`，一旦识别到“别记这个”撤回指令，不仅打码用户原话，还会用 `reply_guard_key` 连带把助手复述敏感信息的配对回复一起打码挡住。
4. **接线 ④（后台治理）对照真实大厂宿主的两种接法**：仓库 `plugins/` 目录落地了 **10 个主流宿主的独立适配器**（含 `claude-code`、`codex`、`cursor`、`dsh`、`openclaw`、`antigravity` 等，另带统一安装器 `plugins/harness/`），归根结底就两种形态：
   - **原生插件派（DeepSeek Harness · `plugins/dsh/adapter.json`）**：`transport: "native-plugin"`，通过独立包 `dsh-octop-memory` 把钩子和提炼直接焊进宿主进程；
   - **HTTP MCP + 外部钩子派（Claude Code · `plugins/claude-code/adapter.json`）**：`transport: "http-mcp"`，对话前挂 `UserPromptSubmit`、回合后挂 `Stop` 两个外部脚本钩子，后台提炼交由服务端执行——正好就是上面 `pi-agent` 的跨语言接法。

---

## 3. 搭体系第 2 步：钻进 `octop-memory` 4 块核心真源码（锁定 `5dfa2d3f`）

线接好了，现在掀开引擎盖，顺着第 1–3 周那条“v2 接口改 JSON”约定，逐块核验 `octop-memory` 最值钱的 **4 块真源码**：

![octop-memory 真源码数据流：三层分仓、快车道旁路、手动压制与 5 因子召回漏斗](../assets/octop-source-pipeline-internals.png)

### 源码块 A｜存储与并发：无 LLM 也能跑的 SQLite 14 表 + PG 行锁双后端
很多人一做记忆系统就先搭向量库加图数据库，单机开发环境根本装不起来。`octop-memory` 反过来做到：**默认关闭向量模型（`embedding.enabled = false`），可选开启本地轻量 ONNX 向量模型（不强依赖外部 Embedding API）；即使完全不配模型，光靠关系库加全文检索也能跑通读写和召回**。

- **单机 SQLite 后端（`storage/backends/sqlite.py`）**：
  - 打开连接即锁死 4 条生产级 PRAGMA（L158–L164）：`busy_timeout`（防锁冲突秒崩）、`auto_vacuum=INCREMENTAL`（增量回收磁盘空洞）、**`journal_mode=WAL`**（预写日志模式，允许读写并发不互卡）和 `foreign_keys=ON`；建表初始化、FTS 升级与 schema 迁移用 `BEGIN IMMEDIATE`（L245, L656, L715）提前拿写锁防并发建表撞车，常规业务写事务则在 `transaction()`（L197–L222）内由进程级 `RLock` 串行配合普通 `BEGIN` 提交；
  - 共建 **14 张核心表**（主干为 L0 `raw_events` → L1 `candidates` → L2 `atoms` + 实体表 `entities` + 审计流水 `journal`，全量 14 表清单见文末折叠库）与 **5 张 FTS5 全文检索表**（L495–L529），并注册 `hm_cjk_seg()` 函数逐字切分中文解决 SQLite 中文分词老痛点；
  - **防卡死侧边索引（`application/host_files.py:134, 401`）**：为了把工作区手写的 `MEMORY.md` / `USER.md` 也纳入搜索，`HostFilesIndex` 用**每 30 秒轮询文件修改时间 `stat`**（不引入重型 `inotify` 原生依赖，专为双核小机器优化），并**单开一条独立 SQLite WAL 连接**写侧边表 `{ns}_host_files`，绝不阻塞主连接上的回合留底。
- **多实例 PostgreSQL 后端（`storage/backends/postgres.py`）**：
  - 扩到多端并发服务时无缝切 PG：建表与索引升级用全局 `_DDL_LOCK_KEY` 的事务咨询锁 `pg_advisory_xact_lock`（L246, L706）并设 `SET LOCAL lock_timeout` 防多实例启动撞车（预 1.0 遗留迁移另有按命名空间加锁 `postgres_legacy.lock_namespace`，L975）；更新单条 Atom 关联主题时用 **`SELECT 1 FROM atoms ... FOR UPDATE`**（L1833）行级排他锁；全文检索用 `TSVECTOR GENERATED ALWAYS AS ... STORED`（L285, L319）。

### 源码块 B｜5 步晋升闸门 + 实锤解密 `memory_save` 悬案
姊妹篇 [腾讯 Octop Memory 实战复盘](../cases/tencent-octop-memory.md) 留下了一个最大悬案：**“被动留底要闯 5 步闸门，那模型主动调 `memory_save` 到底走不走冲突检查？”**

直接翻真源码，挖出两层实锤：
1. **实锤一：`memory_save` 确实走同步快车道，跳过 5 步晋升闸门！**
   - 调用链：`server/mcp.py:128`（`memory_save`）→ `service.py:276`（`MemoryService.save()`）→ `core.py:245`（`Memory.store(level="leaf")`）→ **`core.py:2325`（`_store_manual_atom()`）**。
   - 在 `_store_manual_atom()` 里，内核用单事务直接连续落盘 `RawEvent → Candidate(status="promoted") → AtomCard`（挂中立占位实体 `UNASSIGNED_ENTITY_ID`“General”）→ `MemoryNode` + `JournalEntry`，**完全跳过 `PromotionWorker` 5 步检查**，也不在热路径比对 `MEMORY.md`。
2. **实锤二（跨语言部署隐蔽盲区）：HTTP MCP 路径下连异步复核调度器都没注册！**
   - 进程内 Python 宿主调用 `MemoryService.save()` 时，末尾会触发已注册的 `self._manual_review_scheduler()`，通知后台异步跑 `review_new_memory()` 与 `MEMORY.md` 对账；
   - 但翻开 **`server/mcp.py:140–144`**，HTTP MCP 每次收到 `memory_save` 都是**临时 `new` 一个 `MemoryService(memory)`**，从未注册调度器（`_manual_review_scheduler` 恒为 `None`）！也就是说，像 `pi-agent` / Claude Code 这类走 HTTP MCP 的宿主调用 `memory_save` 时，**连异步复核都不会自动触发**，必须靠外部后台维护任务定时显式跑 `reconcile_manual_documents` 才能清掉脏写！
3. **被动路径的 5 步降级晋升闸门（`pipeline/promotion/__init__.py:270` + `checks.py:145`）**：
   - 先看第 1 周那句“仅 v2 新接口改 JSON”草稿怎么过 5 关：**价值不低放行 → 查到第 1 周原话且没被撤回/没正反颠倒放行 → 认出归属实体“v2 接口项目” → 扫描该实体下现有记忆无重复也无冲突 → 正式转正写入 L2 `atoms`**。
   - 源码 `PromotionWorker._promote_one()` 奉行**“只降级、不轻易丢”**策略（宁可挂起等人工审，也不乱删长尾事实）：
     - **① `check_value`（`checks.py:145`）**：仅 `importance="low"` **且** `confidence="low"` 同时满足才当闲聊丢弃；
     - **② `check_evidence`（`checks.py:172`）**：验 L0 原话存在、未撤回打码、非报错噪音、非临时例外，并用 `direct_opposition()` 拦截“草稿结论与原话正反颠倒”；
     - **③ `check_entity`（`checks.py:233`）**：先查实体别名，拿不准时单条候选最多允许 **1 次**模型消歧（单次最多喂 20 个候选实体）；
     - **④⑤ `check_duplicate` & `check_conflict`（`checks.py:362, 409`）**：每实体最多拉 **200 条**活跃 Atom（`limit=200`）做属性键、精确查重、表面相似度 `_near()`（`SequenceMatcher.ratio() >= 0.8`）与极性反向检查；命中冲突就挂起标为 `conflict`。**一个极细的并发巧思**：代码把耗时的外部 LLM 调用放在获取 `self._memory._review_writer(caller)` 写锁**之前**执行，模型返回后再加锁复核草稿有没有被中途改掉或撤回，防止长推理把写锁卡死。
   - **官方自承的天花板（`docs/agent/KNOWN_RISKS.md`）**：① **引用存在 ≠ 语义蕴含**：就算原话在库里、字面也没直接反义，提炼模型偷摸把“仅 v2 用 JSON”洗掉前提变成“全改 JSON”，普通自动晋升仍可能放行；② **200 条扫表与改写盲区**：单实体活跃记忆超 200 条、或新旧两句完全换了措辞（相似度低于 0.8 且无相同属性键），冲突检查仍会漏网。

### 源码块 C｜第 3 周反悔推翻：`MEMORY.md` 最高真源压制怎么防“模型瞎删”？
第 3 周你在 `MEMORY.md` 里亲笔写下“**v2 接口暂缓改 JSON**”。怎么让旧记录立刻退出召回，同时又防止核对用的辅助模型抽风把正常记忆全删光？

翻看 `operations/retention.py:96` 的 **`reconcile_manual_documents()`**，它写出了教科书级的 **4 重防误杀保险**：
1. **双上限控成本**：只认 `USER.md` 和 `MEMORY.md`；文档总长超 **100,000 字符**直接返回 `too_large` 拒审；单次最多核对 **100 条**未查 Atom，每 20 条打包喂给轻量模型（`tier="light", temperature=0.0`）。
2. **哈希游标增量跑**：先用规则秒筛字面重复（不删库，只在匹配该文档版本时于召回阶段抑制重复注入）；每条 Atom 哈希与文档版本号记入 `meta` 表，下次跳过未变动记录。
3. **强制“原句回引 + 双真核验”（L203–L217）**：模型口头判冲突**一律作废**！代码硬校验返回 JSON 必须同时满足：① `quote` 长度 4–1000 字且**一字不差存在于文档原文**；② `confidence == "high"`；③ **`same_subject is True` 且 `same_scope is True`**（同一主体且同一适用范围）。
4. **失败 3 次转 `uncertain`、冲突只[软失效（Soft Invalidation）](../../01-foundations/GLOSSARY.md#soft-invalidation)**：辅助模型报错或 JSON 乱输出时，代码注释写死 *“A failed auxiliary model must never retire a fact”*——连续失败 3 次（`_MAX_COMPARE_ATTEMPTS=3`）标为 `uncertain` 跳过，绝不误删；坐实冲突则在事务内弃用旧 Atom（`deprecate_atom`）、生成带原句证据的 `conflict` 候选并写 `Journal` 审计账本。

### 源码块 D｜混合召回漏斗：5 因子打分、反极性去重与 1500 Token 静态预算
第 2 周你在新会话问“帮我写个 v2 接口”，查询在 `pipeline/recall/` 里要连闯 **5 道白盒漏斗**：
1. **路由与双源收集（`recall/__init__.py:356`）**：自动预取硬锁 `atom_only=True`，剔除本会话刚说过的话防回显；优先走 FTS5 词法查，开启本地 ONNX 向量时在 200 ms 总预算内双路收集。
2. **五因子线性重排（`recall/rerank.py:45`）**：默认权重白盒可调——`BM25` **0.40**（`1/(1+rank)`）+ `重要度` **0.20**（`0.3/0.6/1.0`）+ `置信度` **0.15**（`0.4/0.7/1.0`）+ `时效` **0.15**（**30 天半衰期** `2^(-Δdays/30)`）+ `层级先验` **0.10**（`atom=1.0, episode=0.65, raw=0.5`）。
3. **单实体多样性截断（`recall/__init__.py:364`）**：默认 **`per_entity_cap = 3`**，防止单个高频项目把所有召回名额占满、挤掉全局编码规范。
4. **反极性防误删去重（`recall/suppress.py:43, 83`）**：
   - 很多系统只算字符串重合度（**Jaccard 相似度**：共同词汇除以总词汇），容易把“v2 接口改 JSON”和“v2 接口**不**改 JSON”当重复句误合并；
   - `suppress.py:83` 写了一行神来之笔的 **`_CONTRAST` 正则守卫**（提取数字与中英文否定词 `no/not/never/.../不/无/禁止/非/未/没`）：哪怕两句 Jaccard ≥ `0.85`，只要数字或正反极性不同就坚决不并！同时调 `duplicates_manual_context()` 剔除与当前 `MEMORY.md` 重复的条目省 Token。
5. **零分词器延迟的静态分桶预算（`recall/budget.py:69`）**：热路径不加载笨重 Tokenizer，用极简字符代理估算（**中文 2 字 ≈ 1 Token，英文 4 字符 ≈ 1 Token**），默认软预算 **1500 Token**，按 **70%（Atom/Raw 共享）/ 20%（原话引用）/ 10%（预留实体页头条 `page_headline`）** 原子扣减。

---

## 4. 搭体系第 3 步：`evals/` 真源码拆解——怎么证明你的记忆没自嗨？

公众号文章里没放量化评测，但翻开 `octop-memory` 仓库的 `evals/` 目录，团队其实已经落地了 **3 套非常扎实、值得直接抄进自己项目的离线验收套件**（答好 [Q04 评测闭环](../../00-interview-questions/Q04-eval-and-attribution.md) 的一手弹药）：

| 评测套件（锁定 `5dfa2d3f`） | 测什么核心问题？ | 真实用例与关键防翻车设计 |
|---|---|---|
| **① 写入路由金标集**<br>`evals/routing/` | 测**“一句话该不该存、该进哪一层”** | 共 **33 条**（`R01`–`R32` 含 `R22b`）覆盖 **14 类**路由标签（含 `episode`/`episode_low` 细分共 15 个路由值）。把**误存率**定为 #1 核心指标（“记忆污染比漏存难清理十倍”）。专埋 4 类陷阱：`R15 vs R16`（建议“考虑一下”丢弃 vs “就这么办”入库）、`R08/R23`（反稀释：绝不洗掉“不做 Replace / 先别动”否定词）、`R21`（防 Prompt 注入持久化：自指令强制转 `needs_review`）、`R31/R32`（多事件拆分与里程碑双写）。 |
| **② 召回负例隔离集**<br>`evals/recall/negative_cases.py` | 测**“不该召回时能不能管住嘴（[拒答与抑制](../../01-foundations/GLOSSARY.md#abstention-accuracy)）”** | 共 **18 条**中英各半用例，严格 **6 闲聊 / 6 跨项目干扰 / 6 正向提问**。死盯 `correct_abstentions`（正确闭嘴率）、`false_injections`（误注入次数）与 `questions_with_off_project_hits`（跨项目串台题数）。 |
| **③ 检查点膨胀压测**<br>`evals/checkpoint_growth/run.py` | 测**“连跑 40 轮数据库会不会越撑越大”** | 搭带子代理分支的 LangGraph（多步编排图）工作流连跑 40 轮，每 5 轮裁剪历史并回收废弃二进制大对象（Blob），同测 SQLite/PG 磁盘体积、协作维护锁以及裁剪后回放是否 100% 完整（核心判据：`root_checkpoints <= 1`、`subgraph_checkpoints == 0` 且回放通过）。 |

**但冷静挑刺——仓库自己还缺哪 2 块生产必测账本？**
1. **缺写入侧成本总账**：上述 3 套套件分别验了路由、召回负例和磁盘体积，但还没把“异步提炼 + 实体消歧 + 手动文档比对”烧掉的**写入 Token 与延迟**和检索准确率摆进同一张投入产出表；
2. **缺超长改值泄漏与写后读空窗压测**：还没纳入类似 **BEAM（千万级超长对话记忆压测）** 的改值旧值泄漏与[容量拐点（Capacity Cliff）](../../01-foundations/GLOSSARY.md#capacity-cliff)回归，也未定量测出异步提炼空窗期的跨会话失忆率。

---

## 5. 五大经典 Memory 流派硬核横评：同一道题，谁赢谁翻车？

回到我们贯穿全篇的 3 周研发题（**“仅 v2 新接口改 JSON” → 跨会话追问原话 → 第 3 周在 `MEMORY.md` 推翻决定**），把 2026 年最主流的 **5 大 Memory 流派** 拉上同一个擂台，优劣势一眼看透：

![五大经典 Memory 架构流派硬核横评与工程选型决策树](../assets/memory-five-paradigms-matrix.png)

逐个看它们在这道题上的真实表现：
1. **① 文件直读派（Claude Code Auto-Memory：`CLAUDE.md` / `MEMORY.md`）**
   - *怎么干*：规则直接写成 Markdown 文件，入口把 `MEMORY.md` 索引（约前 200 行）注入提示词，细节靠 Agent 用 `grep / read` 按需翻目录。
   - *统治区 vs 致命伤*：第 3 周人类直接改 `MEMORY.md` **最爽、零延迟、天然走 Git 评审**；但规则过百条后索引装不下、`grep` 搜不到同义表述，也缺原话编号溯源。
2. **② 轻量事实提取派（Mem0）**
   - *怎么干*：每轮对话后用 LLM 抽事实碎片，实时调 `ADD / UPDATE / DELETE` 写入向量库（高配版可选挂图谱），查询走 Top-k 向量检索。
   - *统治区 vs 致命伤*：**接入最快、中小对话量最省心**；但它默认缺不可变 L0 原话防线与人工审范围闸门，且公开实测反差极大——在单段仅 **26K Token 的短对话基准 `LoCoMo`** 上，现代大窗口直接全量塞进去（同 LLM 裁判协议 `72.90` 分）反而高于抽取折损细节后的 `Mem0`（`66.88` 分）；而拉到 **1,000 万 Token 的超长压测 `BEAM`** 时，`Mem0 v3` 总分跌至 **`48.6`**，专考前后顺序的时间推理题直接崩到 **`16.3`**（详见 [Q04](../../00-interview-questions/Q04-eval-and-attribution.md)）。
3. **③ 双时间轴图谱派（Zep / Graphiti）**
   - *怎么干*：把记忆建成带时间窗的**时序知识图谱**，每条关系边记录现实世界生效/失效时间（`valid_at / invalid_at`）与系统入库时间，新事实到来把旧边置失效而非覆盖，检索走语义 + BM25 + 图多跳遍历。
   - *统治区 vs 致命伤*：**时序回溯与跨项目多跳推理的天花板**（“两周前旧方案是什么、谁推翻的、波及哪些服务”）；代价是**写入最重**（多步 LLM 抽三元组与建边），图库运维与写入账单最高。
4. **④ OS 自管理内存派（Letta / MemGPT）**
   - *怎么干*：类比操作系统——提示词常驻可编辑的 `Core Memory`，外围挂 `Recall`（对话史）和 `Archival`（归档库），**由 Agent 自己调工具管理内存分页与改写**。
   - *统治区 vs 致命伤*：最适合需要**独立演化人格与状态的长寿智能体**；短板极明显——强绑定自家有状态运行时，很难轻巧嵌入第三方 IDE 宿主，且弱模型经常忘写或错改核心区。
5. **⑤ 可治理分仓内核派（`octop-memory`，本文主讲）**
   - *怎么干*：L0 原话 → L1 候选 → L2 原子三层分仓 + 5 步降级晋升 + `MEMORY.md` 最高真源压制 + 被动只注 L2 / 主动穿透原话 + 零向量也能跑的 SQLite/PG 双后端。
   - *统治区 vs 致命伤*：**精准卡住“严谨研发助手 + 多宿主便携挂载 + 控成本防脏”的甜点区**；真实短板也很清晰——**缺 Zep 的原生双时间轴多跳图谱**，HTTP MCP 下 `memory_save` 存在无自动复核的脏写空窗，单实体 200 条扫表外仍有改写冲突漏网风险。

---

## 6. 读者可直接拿去说的「面试表达弹药库」

不用死背生硬的 50 秒逐字稿——面试官要看的是你的**架构骨架 + 源码实证 + 权衡判断**。下面给你一套可直接上白板的开场框架和 4 张高频追问应答卡：

### 35 秒白板总览开场（先画“宿主 ⇄ 内核”边界，再报三层防脏）
> “让我给极简 Agent 从 0 搭生产级 Memory，我绝不把记忆揉进主循环，而是拆成**无状态宿主 + 可移植内核**。宿主只接 4 根线：回合前预取挂在 User 尾部保住 KV Cache、回合后异步留底、挂 3 个主动工具查原话和快车道保存、外加后台异步治理。内核侧采用 `octop-memory` 的 L0 原话 → L1 候选 → L2 原子三层分仓，被动预取死锁只看 L2，再把人类手写的 `MEMORY.md` 定为最高真源压制自动提炼——从根上治住脏数据和适用范围丢失。”

### 4 张高频追问应答卡（`直接结论 → 因果机制 → 源码/竞品硬锚点`）

| 面试官追问 | 直接结论 | 因果机制展开 | 必甩出的源码 / 竞品硬锚点 |
|---|---|---|---|
| **追问 1｜“为什么不直接把对话全扔向量库，或者全靠 `MEMORY.md`？”** | **单靠向量库治不住脏数据和范围丢失，单靠 `MEMORY.md` 过百条后召回崩盘——生产要的是“手写文件定真源 + 结构化库管溯源与检索”。** | 聊天直接进向量库，废话、回显和旧决定混在一起，摘要一偷懒就把“仅 v2 用 JSON”洗成“全改 JSON”；纯靠文本文件过百条后 `grep` 搜不到同义表述且无法溯源。 | 点出 `octop-memory` 的 **`HostFilesIndex` 30 秒轮询 + `reconcile_manual_documents`**（以 `MEMORY.md` 为最高真源，核对冲突强制原句回引且原子弃用旧 Atom），把两派优点合二为一。 |
| **追问 2｜“你真读过 `octop-memory` 源码吗？它最容易踩坑的地方在哪？”** | **读过，它防脏设计很克制，但源码里藏着 3 个上线前必须补防线的真实缺口。** | ① 快车道旁路：`memory_save` 走单事务直写正式层，跳过 5 步检查；更隐蔽的是走 HTTP MCP 时甚至没注册异步复核调度器，全靠外部维护任务兜底；② 扫表与蕴含盲区：单实体冲突检查最多扫 200 条，且原话存在不等于没洗丢条件；③ 核对上限：手动文档核对单次限 100 条 Atom、文档限 10 万字。 | 直接报出锁定符号：`server/mcp.py:143` 临时实例化 `MemoryService(memory)`、`core.py:2325 _store_manual_atom()`、`checks.py` `limit=200`、`operations/retention.py:96` 与 `docs/agent/KNOWN_RISKS.md`。 |
| **追问 3｜“Mem0、Zep/Graphiti、Letta、Claude Code 和 Octop 到底怎么选？”** | **没有银弹，看 3 个工程坐标拍板：规则规模、时序多跳复杂度、是否多宿主嵌入。** | 单仓规则少于百条要 Git 评审，直接用 Claude Code `MEMORY.md`；跨年强时序多跳追查选 Zep/Graphiti，但提前扛好高写入账单；独立长寿人设运行时选 Letta；多 IDE 研发助手要低基建防脏选 `octop-memory` 分仓架构。 | 顺手甩公开实测震场：26K 短对话基准 `LoCoMo` 上全量上下文还赢 Mem0（`72.90 vs 66.88`），而千万 Token `BEAM` 压测下 `Mem0 v3` 时间题崩到 **`16.3`**，证明选型必须看轨迹长度与时序需求。 |
| **追问 4｜“怎么验收你们搭的 Memory 没越用越脏、也没乱烧钱？”** | **别只报总准确率，拆成“写入误存率 + 召回误注入率 + 长程膨胀回放 + 写入总账”四把尺子。** | 记忆污染比漏存难清理十倍，所以写入先压**误存率**；召回不能只看命中率，必须拿闲聊和跨项目干扰题测**正确闭嘴率**；长跑还要测数据库体积和删旧后回放完整度，并把提炼和核对烧的 Token 算进总账。 | 报出 `octop-memory/evals/` 三板斧：`routing/golden_dataset.jsonl`（33 条，含 R21 防注入与 R08/R23 防洗丢否定词）、`recall/negative_cases.py`（18 条 6+6+6 测 `false_injections`）、`checkpoint_growth/run.py`（40 轮 SQLite/PG 压测）；再补出需外加写入成本总账。 |

---

## 7. 折叠证据库（按需展开：锁定源码行号地图、`plugins/` 清单、`evals/` 命令与五派细表）

<details>
<summary>展开查看：commit 5dfa2d3f 源码精确行号总表、10 宿主适配器清单、evals 实跑命令及五大流派全量对照</summary>

### ① `TencentCloud/octop-memory` 锁定核验源码地图（`main` @ `5dfa2d3f7db3ab9afa6679c55ade3b65567f8127`）

| 模块 | 仓库相对路径 | 精确核验行号 | 关键类 / 函数 / 实锤事实 |
|---|---|---|---|
| **进程内统一门面** | `src/octop_memory/service.py` | L103–L165, L196–L222, L276–L301, L303–L332 | `MemoryService.recall()`（默认 `atom_only=True`、200 ms 预算）；`review_new_memory()` & `reconcile_manual_documents()`；`save()` 直调 `Memory.store()` + 通知已注册 `_manual_review_scheduler()`；`capture_turn()` |
| **核心存储与快车道直写** | `src/octop_memory/core.py` | L150, L245–L328, L2325–L2442 | `Memory.store()`（`leaf` 分支调用 `_store_manual_atom()`）；单事务直写 `RawEvent → Candidate(promoted) → AtomCard(UNASSIGNED_ENTITY_ID) → MemoryNode` + 计数/脏页/审计日志与可选向量索引，跳过 5 步检查 |
| **捕获幂等与撤回保护** | `src/octop_memory/domain/capture.py` | L1–L128 | `capture_event_key`（SHA-256）、`receipt_key`（防重放收据）、`protect_delivery()`（识别“别记这个”撤回指令并用 `reply_guard_key` 连带打码配对助手回复） |
| **5 步晋升编排与检查** | `src/octop_memory/pipeline/promotion/__init__.py` & `checks.py` | `__init__.py` L270–L381; `checks.py` L145–L539 | `PromotionWorker._promote_one()`（只降级策略、LLM 推理放在获取 `_review_writer` 写锁之前）；`check_value`（L145，low+low 丢弃）、`check_evidence`（L172，含 `direct_opposition`）、`check_entity`（L233，单次 ≤20 实体）、`check_duplicate`（L362，`limit=200`）、`check_conflict`（L409–L539，每实体 `limit=200`、`_near` `SequenceMatcher >= 0.8`） |
| **手动真源核对** | `src/octop_memory/operations/retention.py` | L35, L96–L385 | `reconcile_manual_documents()`：仅限 `USER.md`/`MEMORY.md`、总长上限 `100_000` 字符、单次上限 `100` 条 Atom、每批 20 条调 `tier="light"`、强制回引原句且 `same_subject & same_scope` 双真（L203–L217）才弃用旧 Atom 并生成 `conflict` 候选；失败重试 `_MAX_COMPARE_ATTEMPTS=3` 次转 `uncertain` |
| **召回漏斗（重排/去重/预算）** | `src/octop_memory/pipeline/recall/` (`__init__.py`, `rerank.py`, `suppress.py`, `budget.py`) | `__init__.py` L356–L483; `rerank.py` L45–L213; `suppress.py` L43–L167; `budget.py` L30–L144 | `recall_for_prompt()`（L356–L426，`per_entity_cap=3` L364, `total_budget_ms=200` L368）与 `recall_with_status()`（L429–L483）；`DEFAULT_WEIGHTS`（L45）+ `score_candidate`（L172–L197）+ `rerank`（L200–L213）；`duplicates_manual_context()`（L43–L60）、`DEFAULT_JACCARD_THRESHOLD=0.85`（L63）、`_CONTRAST`（L83）、`suppress_duplicates()`（L127–L167）；`DEFAULT_TOTAL_TOKENS=1500`（L69，CJK 2 字/ASCII 4 字符，`70/20/10` 分桶） |
| **SQLite / PG 双存储后端** | `src/octop_memory/storage/backends/sqlite.py` & `postgres.py` | `sqlite.py` L112, L158–L529, L656, L715; `postgres.py` L244–L646, L705–L706, L975, L1833 | SQLite：`WAL` + `busy_timeout` + DDL/迁移 `BEGIN IMMEDIATE`（常规 `transaction()` L197–L222 用 `RLock` + `BEGIN`）+ **14 张核心表**（`meta`, `memory_nodes`, `raw_events`, `raw_capture_keys`, `candidates`, `atoms`, `atom_topics`, `entities`, `aliases`, `entity_pages`, `thread_active_entities`, `episodes`, `digests`, `journal`）+ **5 张 FTS5**（`memory_fts`, `raw_events_fts`, `candidates_fts`, `atoms_fts`, `episodes_fts`）+ `hm_cjk_seg()`；PG：全局 `_DDL_LOCK_KEY` `pg_advisory_xact_lock` + `SET LOCAL lock_timeout` + 遗留迁移 `lock_namespace`（L975）+ `set_atom_topics` 行锁 `FOR UPDATE`（L1833）+ `TSVECTOR STORED`（L285, L319） |
| **宿主文件侧边索引** | `src/octop_memory/application/host_files.py` | L65–L218, L311–L430 | `HostFilesIndex`：`__init__`（L134–L156 独立 WAL 连接）、建表 `{ns}_host_files` & FTS（L162–L218）、`scan_once`（L311–L395）、30s `stat` 轮询 `start_polling(..., interval=30.0)`（L401–L430） |
| **HTTP MCP 服务面** | `src/octop_memory/server/mcp.py` | L48–L110, L113–L126, L128–L146 | 无状态 `FastMCP` + `SpaceRegistry` 空间令牌鉴权；`memory_search`（L48–L110，L95–L106 控制 `atom_only`）、`memory_get`（L113–L126）、`memory_save`（L128–L146，**L143 临时 `MemoryService(memory)` 未注册调度器**） |
| **预算规范与官方已知风险** | `docs/agent/PROJECT_MAP.md` & `KNOWN_RISKS.md` | `PROJECT_MAP.md` L205–L207; `KNOWN_RISKS.md` L32, L37–L38, L180, L191–L192, L214, L223–L224 | 自动预取向量阶段收束在 200 ms 总预算内，显式工具搜索向量阶段另加 `query_budget_ms=1500`（叠加 200 ms 词法预算）；明确坦承引用 ≠ 蕴含、200 条扫表可漏改写冲突、200 ms 不限本地 ONNX 线程与 SQL 竞争、撤回规则为启发式 |

### ② `plugins/` 宿主生态分布（10 个独立宿主适配器 + 1 个统一安装器包）
- **10 个含 `adapter.json` 的宿主适配器**：`antigravity`、`claude-code`、`codebuddy`、`codex`、`cursor`、`dsh`、`hermes`、`kiro`、`openclaw`、`wally`。
- **1 个统一安装与运行时包**：`plugins/harness/`（`octopmemory_harness` 含 `install.sh` / `install.ps1` 与 stdio/桥接启动器）。
- **典型传输对比**：`dsh` 用 `native-plugin`（`dsh-octop-memory` 原生插件）；`claude-code` 用 `http-mcp` + `UserPromptSubmit` / `Stop` 钩子脚本。

### ③ `evals/` 实跑命令与关键指标速查
- **路由评测**：`evals/routing/golden_dataset.jsonl`（33 条用例 `R01`–`R32` 含 `R22b`，14 类路由标签 / 15 个去重路由值，首位指标为误存率）。
- **召回负例评测**：`evals/recall/negative_cases.py`（18 条用例：6 `small_talk` / 6 `cross_topic` / 6 `interrogative`，每组 3 英 3 中，核心指标 `correct_abstentions`、`false_injections`、`top1/top5`、`questions_with_off_project_hits`）。
- **检查点膨胀压测**：
  ```bash
  python -m evals.checkpoint_growth.run --turns 40 --prune-every 5
  python -m evals.checkpoint_growth.run --backend postgres --postgres-dsn "$TEST_POSTGRES_DSN" --json
  ```
  验证指标：`growth_controlled`（`root_checkpoints <= 1`、`subgraph_checkpoints == 0`、`replay_ok == True`）+ 协作锁检测 `run_sqlite_guard_check()`。

### ④ 五大经典 Memory 流派完整维度对照

| 维度 | Claude Code Auto-Memory | Mem0 | Zep / Graphiti | Letta / MemGPT | `octop-memory` |
|---|---|---|---|---|---|
| **底层数据模型** | Markdown 文件 + 索引 | 向量碎片（可选图谱） | 双时间轴时序知识图谱 | Core / Recall / Archival 分层 | L0 原话 → L1 候选 → L2 原子 + 树 + 审计流水 |
| **无 LLM / 无向量可运行？** | ✅ 纯文本 + grep | ❌ 强依赖 LLM 抽事实 + 向量 | ❌ 强依赖 LLM 建图 + 图库 | ❌ 强依赖模型自管理调用 | ✅ SQLite FTS5 零 LLM 可跑读写召回 |
| **原话证据溯源** | ❌ 需人工手写链接 | ⚠️ 弱（易在抽取中洗丢前提） | ✅ 边关联 Episode 来源 | ⚠️ 靠翻 Recall 日志 | ✅ `quote_event_id` 强绑 L0 原话 |
| **人类最高真源压制** | ✅ 天然（文件即真源） | ❌ 无内置文件压制机制 | ❌ 需外层自建策略 | ⚠️ 依赖手动改 Core Block | ✅ `reconcile_manual_documents` 原生压制 |
| **写入侧成本** | 极低 | 中高（每轮 LLM 抽 + 判改） | 最高（多步 LLM 抽图与消歧） | 中（消耗主循环工具调用步数） | 可调（异步空闲/定时批处理 + light 模型） |
| **跨宿主可移植性** | 高（纯文件约定） | 高（REST / SDK） | 高（服务端 API / MCP） | 较弱（偏独立有状态 Agent 运行时） | 极高（单运行时 + Python/MCP/Bridge，10 宿主实装） |

</details>

---

## 延伸证据链

- [姊妹篇｜业界复盘：腾讯 Octop Memory 三层晋升闸门与范围防丢实战](../cases/tencent-octop-memory.md)
- [底层架构与评测全景：三类记忆、生命周期与八大基准](../../01-foundations/03-memory-architecture-and-eval.md)
- [关联真题：Q03 · 长期记忆越用越脏、旧事实冲突与适用范围丢失怎么治理？](../../00-interview-questions/Q03-long-term-memory-hygiene.md)
- [关联真题：Q04 · 怎么证明你做的记忆、压缩或 Harness 真的有效，而不是自嗨？](../../00-interview-questions/Q04-eval-and-attribution.md)
- [对照阅读：DeepSeek Harness（`dsh`）真源码剖析（同生态原生宿主参考）](../../02-harness-core/repos/deepseek-harness.md)
