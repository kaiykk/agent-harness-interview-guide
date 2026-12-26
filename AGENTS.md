# AGENTS.md — 仓库控制地图（~100 行，OpenAI Harness 风格渐进式披露入口）

> 本仓库用 **Harness Engineering** 理念运营自己：把仓库设为唯一记录系统（System of Record），通过 **One Home Per Fact 知识图谱 + 双独立裁判 + 机械 CI 门禁 + 文档园丁巡检** 实现非线性持续进化。

## 1. 目录职责地图

- `00-interview-questions/`：面试灵魂拷问总控枢纽，每题双向挂载底层证据。
- `01-foundations/`：核心坐标系与统一术语真源（`GLOSSARY.md`）。每个 `concept_id` 仅在此处拥有完整定义。
- `02-papers/`：按四类论文分流（`surveys/`、`methods/`、`benchmarks/`、`empirical/`），反向拆装 + 双向钢人。
- `03-industry-cases/`：大厂一线工程复盘，强调真实事故数字、架构取舍与负责人挑刺。
- `04-repo-teardowns/`：真实开源仓库源码剖析（主要在服务器侧执行，见 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)）。
- `05-labs/`：可运行最小复现实验（必须可通过 `run_lab.py` 实跑验真）。
- `scripts/verify_handbook.py`：机械门禁与知识图谱生成器（报错信息自带 `FIX:` 修复指令）。
- `docs-graph.json`：由门禁脚本自动生成的机器可读知识图谱索引。
- `PROGRESS.md`：跨机/跨工具共享进度与验收记录。

## 2. One Home Per Fact 与冷打开硬规范

1. **强制 YAML Frontmatter 契约**：`00–04` 目录下的每篇正文（除 `INDEX.md` / `GLOSSARY.md`）必须声明 `id`、`type`、`concepts`、`answers_questions`、`harness_layers`、`status`。
2. **概念唯一归属**：`concepts` 中引用的每个 ID 必须在 `01-foundations/GLOSSARY.md` 中存在对应 `<a id="...">` 锚点；正文不再大段重复定义，仅给语境短释并外链。
3. **双向挂载防孤岛**：凡文档声明 `answers_questions: [Q01]`，对应面试题文档中必须存在指向该文档的反向链接。
4. **冷打开独立可读**：零历史聊天假设（严禁“上一篇 / 你刚背完 / 前面我们聊”等残余词）；跨篇引用仅作可选延伸阅读。
5. **口播硬指标**：`<!-- spoken-script:start -->` 块估时必须 ≤ 60 秒、单句 ≤ 40 字符、零空洞套话。

## 3. 非线性 4 环持续进化工作流（双裁判对抗闭环）

1. **环 1｜多源反向拆装**：按全局 `agent-tech-note` 分支 E（业界）/ 分支 F（论文）从一手原件产出独立初稿。
2. **环 2｜双独立裁判盲审 + 机械门禁**：
   - **裁判 A（冷读者裁判）**：不看原件、不看聊天记录，只读待审稿 + `GLOSSARY.md`，专抓逻辑跳步、未解释术语与口播生硬。
   - **裁判 B（一手溯源 + 80K 毒舌面试官裁判）**：同时读一手原件 + 待审稿，专抓数字/版本失真、结论夸大、挑刺不够狠与跨文档结论打架。
   - **裁判 C（机械传感器）**：运行 `python scripts/verify_handbook.py --write-graph --garden`，0 报错方可提交。
3. **环 3｜图谱重编与文档园丁（Doc-Gardening）**：定期运行 `--garden` 扫描孤立节点、证据不足的考题与缺失术语，以小步重构 PR 持续还债。
4. **环 4｜真人复述压测修补**：用户口述卡壳或冷打开读不懂的句子，直接转化为仓库 Patch 修复术语表或因果说明。

## 4. 双机协同分工

- **本机（轻量读写）**：信息录入、论文/业界拆装、双裁判审查、面试图谱维护与真人复述 Patch。
- **服务器（高内存 / GPU）**：按 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md) 开独立任务分支承接 `04-repo-teardowns/` 与重型 `05-labs/`，验收后合回 `main`。

## 5. 提交前必跑命令

```bash
python scripts/verify_handbook.py --write-graph --garden
```
