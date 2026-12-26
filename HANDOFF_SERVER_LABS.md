# HANDOFF_SERVER_LABS.md — 服务器端源码剖析与实战 Lab 交接卡

> **交接对象**：高内存 / GPU 服务器上的 Gemini Agent（或其他编程 Agent）  
> **目标仓库**：`https://github.com/kaiykk/agent-harness-interview-guide`  
> **交接原因**：本机内存与 GPU 资源受限，本机侧负责论文反向拆装、业界实战复盘、双裁判审查与面试题图谱维护；服务器侧专门承接**真实开源仓库源码级剖析（`04-repo-teardowns/`）**与**真实沙盒/模型运行级实验（`05-labs/`）**。

---

## 1. 上手前必读顺序（3 分钟对齐上下文）

1. 先读仓库根目录 [AGENTS.md](AGENTS.md)（~100 行，掌握 Frontmatter 契约、冷打开规范与门禁命令）；
2. 再读 [PROGRESS.md](PROGRESS.md)（确认最新里程碑状态）；
3. 核对 [01-foundations/GLOSSARY.md](01-foundations/GLOSSARY.md) 与 [00-interview-questions/INDEX.md](00-interview-questions/INDEX.md)（确保术语锚点与面试题号一致）。

---

## 2. 双机协同与 Git 防冲突纪律（强制）

1. **禁止直接在 `main` 上并发强推**：每个任务开独立短分支（例如 `feat/teardown-mini-swe-agent`、`feat/lab02-pge-loop`），完成验收后再合回 `main` 或提 PR。
2. **源码克隆不入本仓库**：被剖析的第三方开源仓库一律克隆到服务器临时目录（如 `/tmp/agent-repos/` 或 `~/repos/`），**严禁把第三方仓库大文件提交进本仓库**；本仓库只提交提炼后的源码剖析 Markdown（带精确 commit hash、文件路径与行号引用）和轻量自研 Lab 脚本。
3. **严守凭据安全红线**：严禁提交任何 `.env`、API Key、Token、Cookie 或含真实用户数据的日志。
4. **提交前必跑门禁**：
   ```bash
   python scripts/verify_handbook.py --write-graph --garden
   ```
   必须返回 `ALL CHECKS PASSED (0 errors)`，并在 `PROGRESS.md` 追加交接记录，标明证据等级（`LOCALLY_VERIFIED` 或 `INDEPENDENTLY_VERIFIED`）。

---

## 3. 首批 3 张原子任务卡（按优先级依次执行）

### Task S1｜源码剖析：`04-repo-teardowns/mini-swe-agent.md`
- **背景与目标**：`arXiv:2606.20683` 显示在强模型（如 `Opus 4 / 4.5`、`GPT-5.5`）上，极简的 `mini-SWE-agent`（76.8% / 82.6%）反超了复杂第三方重型脚手架。你需要直接克隆官方仓库读源码，回答面试官最爱问的“它到底简在哪里、又靠什么承重？”
- **输入源**：`https://github.com/SWE-agent/mini-swe-agent`（记录所读 commit hash）
- **产出要求**：
  1. 符合 `AGENTS.md` Frontmatter 契约（`type: repo`、`answers_questions: [Q01]`）；
  2. 给出核心执行循环的**真实文件路径、关键函数名与行号范围**；
  3. 逐层映射到本仓库 [六大耦合运行时职责](01-foundations/01-four-paradigms-and-six-layers.md)（哪几层被它极致压缩？哪几层它刻意不做？）；
  4. 写清双向钢人（为什么在强模型 + 强单元测试 Oracle 下极简有效，以及它在弱 Oracle / 云端多租户场景下的失效边界）；
  5. 附 45–55 秒 `<!-- spoken-script:start -->` 独立口播，并在 `Q01` 延伸证据链中双向挂载。

### Task S2｜源码剖析：`04-repo-teardowns/octop-memory.md`
- **背景与目标**：核验腾讯开源 `octop-memory` 的真实代码实现，对比博客宣传与源码落地细节，重点剖析 `RawEvent → Candidate → AtomCard` 三层闸门与防“范围丢失（Scope Erosion）”机制。
- **输入源**：`https://github.com/TencentCloud/octop-memory`（记录 commit hash）
- **产出要求**：
  1. 核查真实存储 Schema（SQLite / PostgreSQL 表结构）、入口清洗逻辑（去回显/脱敏）、冲突判定与 `reconcile_manual_documents`（手动强记忆压制）的真实源码位置；
  2. 核查文章宣传与代码实际实现的差异或未完成部分（如 Eval 基准、并发锁处理）；
  3. 符合 Frontmatter 契约与冷打开独立可读标准，挂载至 `Q03`（长期记忆防脏）并附 45–55 秒口播。

### Task S3｜可运行实战实验：`05-labs/lab02-planner-generator-evaluator/`
- **背景与目标**：复现 Anthropic Long-Running Harness 的最小 GAN 式三 Agent 对抗闭环（`Planner + Generator + 独立 Evaluator`），与单 Agent 基线在同一具体任务（例如生成一个可运行带交互与单测的轻量 Web 小工具或 CLI 引擎）上对比。
- **产出要求**：
  1. 提供 `README.md` 与 `run_lab.py`（支持 `--dry-run` 零 API 费用的确定性校验模式供 CI 跑通，以及 `--live` 真实模型/本地开源模型运行模式）；
  2. 在 `README.md` 记录真实服务器实跑结果表：单 Agent vs 三 Agent 的**真实耗时、Token 消耗分布（验证 QA 成本占比）、真实抓出的 Bug 清单**；
  3. 确保 `python scripts/verify_handbook.py` 在无 API Key 的 GitHub Actions CI 环境下也能通过默认模式退出码 `0`。

---

## 4. 服务器 Agent 开工提示词（可直接复制发给服务器上的 Gemini）

```text
请先读取仓库根目录的 AGENTS.md、PROGRESS.md 和 HANDOFF_SERVER_LABS.md。
遵循双机 Git 分支纪律，先创建新分支 feat/teardown-mini-swe-agent，开始执行 Task S1（剖析 SWE-agent/mini-swe-agent 真源码并产出冷打开独立可读的 04-repo-teardowns/mini-swe-agent.md）。
完成后：
1. 派两个独立裁判（冷读者裁判 + 一手源码溯源/80K 面试官裁判）盲审并修复全部 P0/P1 缺陷；
2. 同步把新文档双向挂载到 Q01；
3. 运行 python scripts/verify_handbook.py --write-graph --garden 确保 0 错误；
4. 更新 PROGRESS.md 后提交分支并汇报结果。
```
