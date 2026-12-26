# AGENTS.md — 仓库精简控制地图（OpenAI Harness 渐进式披露入口）

> 本仓库用 **Harness Engineering** 理念运营自己：把仓库设为唯一记录系统（System of Record，不依赖任何仓库外私有路径），通过 **One Home Per Fact 知识图谱 + 双独立裁判 + 机械 CI 门禁 + 文档园丁巡检** 实现非线性持续进化。

## 1. 目录职责地图

- `00-interview-questions/`：面试灵魂拷问总控枢纽，每题双向挂载底层证据。
- `01-foundations/`：核心坐标系与统一术语真源（`GLOSSARY.md`）。每个 `concept_id` 仅在此处拥有完整定义。
- `02-papers/`：按四类论文分流（`surveys/`、`methods/`、`benchmarks/`、`empirical/`），反向拆装 + 双向钢人。
- `03-industry-cases/`：大厂一线工程复盘，强调真实事故数字、架构取舍与负责人挑刺。
- `04-repo-teardowns/`：真实开源仓库源码剖析（主要在服务器侧执行，见 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)）。
- `05-labs/`：可运行最小复现实验（`README.md` 纳入图谱，且 `run_lab.py` 无参数默认模式必须可零费用通过 CI）。
- `scripts/verify_handbook.py`：机械门禁与知识图谱生成器（报错信息自带 `FIX:` 修复指令）。
- `docs-graph.json`：由门禁脚本自动生成的机器可读知识图谱索引（CI 用 `--check-graph` 强制防陈旧）。
- `PROGRESS.md`：跨机/跨工具共享进度与验收记录。

## 2. One Home Per Fact 与冷打开硬规范

1. **强制 YAML Frontmatter 契约**：`00–05` 目录下的每篇 Markdown（除 `INDEX.md` / `GLOSSARY.md`）必须声明：
   - `id`：全库唯一编号（如 `Q01`、`F01`、`P-2606-20683`、`C-tencent-mur-compaction`、`R-mini-swe-agent`、`L01`）
   - `type`：仅允许 `question | foundation | paper | case | repo | lab`
   - `harness_layers`：YAML 列表，仅允许 `I_obs | C | L | I_act | S | V`
   - `concepts`：YAML 列表，每个 ID 必须在 `01-foundations/GLOSSARY.md` 中存在显式 `<a id="...">` 锚点
   - `answers_questions`：YAML 列表，仅允许引用已存在的 `type: question` 文档 ID（若对应考题尚未建立，暂留 `[]`）
   - `status`：仅允许 `draft | needs_revision | verified`（**严禁在未通过双独立裁判前标为 `verified`**）
2. **双向挂载防孤岛**：凡文档声明 `answers_questions: [Q01]`，对应面试题文档中必须存在指向该文档的反向链接；任何图谱节点不允许 0 入链。
3. **冷打开独立可读**：零历史聊天假设（严禁“上一篇 / 你刚背完 / 前面我们聊”等残余词）；跨篇引用仅作可选延伸阅读；正文不依赖仓库外私有 Skill。
4. **口播硬指标**：`question / paper / case / repo` 类型文档必须包含 `<!-- spoken-script:start --> ... <!-- spoken-script:end -->`，估时 `25–60s`、单句加权长度 `≤ 40`、零空洞套话。

## 3. 内容拆装内置检查清单（自包含）

- **业界实践 / 源码剖析（`03` / `04`）**：① 一句话破除误区与核心矛盾；② 术语人话速查（剥离厂商私有词）；③ 真实事故账单 / 精确 commit 与源码行号；④ 架构设计与云端/边界取舍；⑤ 双向钢人（正方价值 + 至少 3 个硬伤及面试破解答法）；⑥ 45–55 秒口播。
- **论文反向拆装（`02`）**：① 一句话去包装命题；② 最小背景与核心前提；③ 提炼可迁移坐标系与同模型干净实证表（主动标出快照/预算/多模型混杂项）；④ 双向钢人（正方不可替代价值 + 反方结构性盲区）；⑤ 45–55 秒口播。

## 4. 非线性 4 环持续进化工作流（双裁判对抗闭环）

1. **环 1｜多源反向拆装**：从一手原件或开源真源码产出独立初稿（`status: draft`）。
2. **环 2｜双独立裁判盲审 + 机械门禁**（**缺一不可**）：
   - **裁判 A（冷读者与治理裁判）**：不看外部原件、不看聊天记录，只读待审稿 + `GLOSSARY.md` + 治理脚本，专抓逻辑跳步、未解释术语、口播生硬与流程断层。
   - **裁判 B（一手溯源 + 80K 毒舌面试官裁判）**：同时读一手原件/源码 + 待审稿，专抓数字/快照/版本失真、跨版混比、臆造机制与挑刺漏洞。
   - **裁判 C（机械传感器）**：运行下方门禁命令，0 报错方可提交；仅当裁判 A + B 均无 P0 且复验通过后，才可将 `status` 升为 `verified` 并记为 `INDEPENDENTLY_VERIFIED`。
3. **环 3｜图谱重编与文档园丁（Doc-Gardening）**：每次通过 `--garden` 检查未引用术语、薄证据考题与正文/Frontmatter 漂移，小步 PR 持续还债。
4. **环 4｜真人复述压测修补**：用户口述卡壳或冷打开读不懂的句子，直接转化为仓库 Patch。

## 5. 双机协同与提交前必跑命令

- **本机（轻量读写）**：论文/业界拆装、双裁判审查、面试图谱维护与真人复述 Patch。
- **服务器（高内存 / GPU）**：按 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md) 开独立任务分支承接 `04-repo-teardowns/` 与重型 `05-labs/`，验收后合回 `main`。

```bash
# Linux 服务器如无 python 软链请改用 python3
python scripts/verify_handbook.py --write-graph --check-graph --garden
```
