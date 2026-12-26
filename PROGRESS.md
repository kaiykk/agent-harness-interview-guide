# PROGRESS.md — 仓库建设与验收进度

## 阶段概览

| 里程碑 | 内容 | 状态 | 证据等级 |
|---|---|---|---|
| **M0 · MVP 标杆闭环** | 仓库骨架 + `AGENTS.md` + `verify_handbook.py` CI 门禁 + 基础坐标系 + 术语词典 + Q01 + `2606.20683` + 腾讯压缩 + Lab 01 + 独立冷读者盲审与全量修复 + GitHub 推送 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 核心实践补全** | 迁入并冷打开重写：Manus / OpenAI Harness / Anthropic Harness / 腾讯 Octop Memory / 控制论 / Memory 评测体系 + Q02–Q04 | `PENDING` | — |
| **M2 · 源码剖析与实验扩展** | `mini-SWE-agent` / `octop-memory` / `learn-claude-code` 真源码剖析 + Lab 02（Planner–Generator–Evaluator 最小闭环） | `PENDING` | — |

## 交接日志

- **2026-12-26 [agy] LOCALLY_VERIFIED**：升级仓库 Harness 治理底座（v0.2）：① 在 `AGENTS.md` 固化**双独立裁判机制**（冷读者裁判 + 一手溯源/80K 毒舌面试官裁判）；② 全文接入 YAML Frontmatter 契约并升级 `verify_handbook.py --write-graph --garden`，强制校验 One Home Per Fact（`concepts → GLOSSARY` + 面试题双向反链 + 孤岛检测 + 报错自带 `FIX:` 指令），生成机器可读 `docs-graph.json`；③ 新增服务器交接卡 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)（含 Task S1–S3 与双机 Git 防冲突纪律），可直接交接给高内存/GPU 服务器上的 Gemini 执行源码剖析与重型 Lab。
- **2026-12-26 [agy + cold-reader subagent] INDEPENDENTLY_VERIFIED**：
  - 完成公开仓库 `kaiykk/agent-harness-interview-guide` 建设与 M0 标杆闭环；
  - 通过不继承聊天历史的独立冷读者子 Agent 盲审，修复全部 6 项 P0 逻辑/口径硬伤（含 `Opus 4 / 4.5` 与 `Vendor scaffold 80.9%` 完整口径、Llama 3.1 `7.0M → 30.84M H100h` 收益边际递减实证、腾讯 `177 步` 与 `step 5–58` 抽样范围、单调边界与四级水位跃迁桥接、`Redis 30 分钟 TTL` 前文交代、六层控制流架构图重绘）及 P1/P2 冷读断点与口播细节；
  - `python scripts/verify_handbook.py` 全部返回 `PASS`（0 死链、0 断锚点、0 聊天残余词、0 套话、3 段口播均在 49–58s、Lab 01 实跑验证通过），已推送至 `origin/main` 并配置 GitHub Actions 自动 CI。
  - **下一步原子动作**：按 M1 顺序将 Manus / OpenAI Harness / Anthropic Harness / 腾讯 Octop Memory / Memory 评测体系分批冷打开入库并挂载至 Q02–Q04。
