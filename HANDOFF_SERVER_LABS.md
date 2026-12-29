# HANDOFF_SERVER_LABS.md — 服务器端源码剖析与实战 Lab 交接卡

> **交接对象**：高内存 / GPU 服务器上的 Gemini Agent（或其他编程 Agent）  
> **目标仓库**：`https://github.com/kaiykk/agent-harness-interview-guide`  
> **交接原因**：本机内存与 GPU 资源受限，本机侧负责论文反向拆装、业界实战复盘、双裁判审查与面试题图谱维护；服务器侧专门承接各主题域下的**真实开源仓库源码级剖析（`*/repos/`）**与**真实沙盒/模型运行级实验（`*/labs/`）**。

---

## 1. 上手前必读顺序（3 分钟对齐上下文）

1. 先读仓库根目录 [AGENTS.md](AGENTS.md)（掌握 Frontmatter 合法枚举、自包含拆装清单、双裁判契约与门禁命令）；
2. 再读 [PROGRESS.md](PROGRESS.md)（确认最新里程碑状态）；
3. 核对 [01-foundations/GLOSSARY.md](01-foundations/GLOSSARY.md) 与 [00-interview-questions/INDEX.md](00-interview-questions/INDEX.md)（确保术语锚点与已落地面试题号一致）。

---

## 2. 双机协同与 Git 防冲突纪律（强制）

1. **禁止直接在 `main` 上并发强推**：每个任务开独立短分支（例如 `feat/teardown-mini-swe-agent`、`feat/lab02-pge-loop`），验收通过后再合回 `main` 或提 PR。
2. **提交前先同步最新主干防冲突**：执行图谱生成前务必先运行：
   ```bash
   git fetch origin && git rebase origin/main
   ```
   若与本机 M1 并发修改了共享文件（`PROGRESS.md`、`Q01`、`docs-graph.json`），以“保留双方追加项 + 重跑 `--write-graph` 重新生成 `docs-graph.json`”为统一解冲突规则，**严禁手改 `docs-graph.json`**。
3. **源码克隆不入本仓库**：被剖析的第三方开源仓库一律克隆到服务器临时目录（如 `/tmp/agent-repos/` 或 `~/repos/`），**严禁把第三方仓库提交进本仓库**；本仓库只提交提炼后的源码剖析 Markdown（带精确 commit hash、文件路径与行号引用）和轻量自研 Lab 脚本。
4. **严守凭据安全红线**：严禁提交任何 `.env`、API Key、Token、Cookie 或含真实用户数据的日志。
5. **双裁判兜底规范**：如果服务器端环境支持派生 2 个独立子 Agent，必须运行裁判 A（冷读者）+ 裁判 B（一手源码溯源/80K 面试官）并将 `status` 标为 `verified`；如果服务器环境**不支持子 Agent**，请严格对照 `AGENTS.md` 清单自检，将新文档 `status` 保持为 `draft`、`PROGRESS.md` 标为 `LOCALLY_VERIFIED`，提 PR 交由本机侧补跑双裁判后合并。
6. **提交前必跑门禁**（Linux 若无 `python` 软链请使用 `python3`）：
   ```bash
   python3 scripts/verify_handbook.py --write-graph --check-graph --garden
   ```
   必须返回 `ALL CHECKS PASSED (0 errors)`。

---

## 3. 首批 3 张原子任务卡（按优先级依次执行）

### Task S1｜源码剖析：`02-harness-core/repos/mini-swe-agent.md`
- **背景与目标**：`arXiv:2606.20683` Table VII 显示：在同模型 `Claude Opus 4` 上，极简 `mini-SWE-agent`（67.6%）仍低于重型 `SWE-agent+tools`（73.2%）；但升级到 `Claude Opus 4.5`（扩展思考）后，仅 ~100 行 Python 的 `mini-SWE-agent`（76.8%）已几乎追平重型沙盒 `OpenHands + CodeAct 2.1`（77.6%），并在 `GPT-5.5` 单行报告中达到 82.6%（而官方对齐控制面 `Vendor scaffold` 在 Opus 4.5 上仍以 80.9% 领先）。你需要直接克隆官方仓库读源码，回答面试官最爱问的“它到底删掉了哪些复杂度、又靠哪些核心原语承重？”
- **输入源**：`https://github.com/SWE-agent/mini-swe-agent`（记录所读 commit hash）
- **产出要求**：
  1. 符合 `AGENTS.md` Frontmatter 契约（`id: R-mini-swe-agent`、`type: repo`、`answers_questions: [Q01]`）；
  2. 给出核心执行循环的**真实文件路径、关键函数名与行号范围**；
  3. 逐层映射到本仓库 [六大耦合运行时职责](01-foundations/01-four-paradigms-and-six-layers.md)（哪几层被它极致压缩？哪几层它刻意不做？）；
  4. 按 `AGENTS.md` v2 标准写清核心工程机关与不能盲抄的失效边界（取消独立“双向钢人”硬板块：说明为什么在强推理模型 + 强单元测试 Oracle 下极简原语逼近重型沙盒，以及在弱 Oracle / 云端多租户 / 复杂工具编排场景下的失效边界）；
  5. 附 45–55 秒 `<!-- spoken-script:start -->` 第一人称顺口口播，并在 `00-interview-questions/Q01-model-vs-harness-bottleneck.md`、`02-harness-core/README.md` 与 `README.md` 双向挂载。

### Task S2｜源码剖析：`03-memory-and-context/repos/octop-memory.md`
- **依赖状态（已解锁）**：对应面试题 [Q03](00-interview-questions/Q03-long-term-memory-hygiene.md) 与官方博客拆解 [tencent-octop-memory.md](03-memory-and-context/cases/tencent-octop-memory.md) 均已合并进 `origin/main`，执行 S2 时可直接完成双向挂载（并补齐 `Q03` 的第 3 条实证证据链）。
- **背景与目标**：核验腾讯开源 `octop-memory` 的真实代码实现，对比博客宣传与源码落地细节，重点剖析 `RawEvent → Candidate → AtomCard` 三层闸门与防“范围丢失（Scope Erosion）”机制。
- **输入源**：`https://github.com/TencentCloud/octop-memory`（记录 commit hash）
- **产出要求**：
  1. 核查真实存储 Schema（SQLite / PostgreSQL 表结构）、入口清洗逻辑（去回显/脱敏）、冲突判定与 `reconcile_manual_documents`（手动强记忆压制）的真实源码位置；
  2. 核查文章宣传与代码实际实现的差异或未完成部分（如 Eval 基准、并发锁处理、隐私级联硬删除支持度），逐项对照 [tencent-octop-memory.md](03-memory-and-context/cases/tencent-octop-memory.md)；
  3. 符合 Frontmatter 契约（`id: R-octop-memory`、`type: repo`、`answers_questions: [Q03]`）与真人校准 v2 标准，附 45–55 秒第一人称口播，并在 `00-interview-questions/Q03-long-term-memory-hygiene.md`、`03-memory-and-context/README.md` 与 `README.md` 双向挂载。

### Task S3｜可运行实战实验：`02-harness-core/labs/lab02-planner-generator-evaluator/`
- **背景与目标**：复现 Anthropic Long-Running Harness 的最小 GAN 式三 Agent 对抗闭环（`Planner + Generator + 独立 Evaluator`），与单 Agent 基线在同一具体任务（例如生成一个可运行带交互与单测的轻量 Web 小工具或 CLI 引擎）上对比。
- **产出要求**：
  1. `README.md` 必须带标准 Frontmatter（`id: L02`、`type: lab`、`answers_questions: [Q01]`）并在 `Q01` 与 `README.md` 双向挂载；
  2. 提供 `run_lab.py`：**无参数直接执行 `python3 run_lab.py` 必须默认进入 `--dry-run` 确定性校验模式（零 API Key、零网络请求、5 秒内退出码 `0`）**，以确保本地与 GitHub Actions CI 自动通过；真实模型/本地开源模型压测通过显式 `--live` 参数开启；
  3. 在 `README.md` 记录真实服务器 `--live` 实跑结果表：单 Agent vs 三 Agent 的**真实耗时、Token 消耗分布（验证 QA 成本占比）、真实抓出的 Bug 清单**。

---

## 4. 服务器 Agent 开工提示词（可直接复制发给服务器上的 Gemini）

```text
请先读取仓库根目录的 AGENTS.md、PROGRESS.md 和 HANDOFF_SERVER_LABS.md。
遵循双机 Git 分支纪律，先同步 origin/main 并创建新分支 feat/teardown-mini-swe-agent，开始执行 Task S1（剖析 SWE-agent/mini-swe-agent 真源码并产出符合 v2 标准的 02-harness-core/repos/mini-swe-agent.md）。
完成后：
1. 若环境支持子代理，派两个独立裁判（冷读者裁判 + 一手源码溯源/80K 面试官裁判）盲审并修复全部 P0/P1 缺陷；若不支持，按 AGENTS.md 清单自检并保持 status: draft、标明 LOCALLY_VERIFIED 交由本机复审；
2. 同步把新文档双向挂载到 Q01 与 README.md；
3. 先 git fetch origin && git rebase origin/main，再运行 python3 scripts/verify_handbook.py --write-graph --check-graph --garden 确保 0 错误；
4. 更新 PROGRESS.md 后提交分支并汇报结果。
```
