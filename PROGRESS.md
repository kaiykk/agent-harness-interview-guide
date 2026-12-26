# PROGRESS.md — 仓库建设与验收进度

## 阶段概览

| 里程碑 | 内容 | 状态 | 证据等级 |
|---|---|---|---|
| **M0 · MVP 标杆闭环 + 双裁判两轮全量审计** | 仓库骨架 + `AGENTS.md` + `verify_handbook.py`（显式锚点 / 多行 YAML / `--check-graph` / `\$` 机械检测 / 增强 `--garden`）+ 基础坐标系 + 术语词典 + Q01 + `2606.20683` + 腾讯压缩 + Lab 01（同水位双阈值滞回版）+ `HANDOFF_SERVER_LABS.md` | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · 核心实践补全** | 迁入并冷打开重写：Manus / OpenAI Harness / Anthropic Harness / 腾讯 Octop Memory / 控制论 / Memory 评测体系 + Q02–Q04 | `PENDING` | — |
| **M2 · 源码剖析与实验扩展** | `mini-SWE-agent` / `octop-memory` / `learn-claude-code` 真源码剖析 + Lab 02（Planner–Generator–Evaluator 最小闭环） | `PENDING` | — |

## 交接日志

- **2026-12-26 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **两轮双独立正交裁判全量审计通过**：
    - **Round 1**：补跑裁判 A（冷读者与治理审计）+ 裁判 B（一手溯源与 80K 毒舌面试官），累计捕获 **12 项 P0**（含 `mini-SWE-agent` 76.8% vs `SWE-agent+tools` 73.2% 跨版本误判、`Claude 3.5 Sonnet 20240620` 跨快照混杂、`WebArena AgentSymbiotic` 多模型混杂、腾讯水平触发四级架构被臆造为阶跃重建、Lab 01 异水位/超 200K 未计加价、`verify_handbook.py` 锚点/多行 YAML/内联代码口播计数 Bug、`HANDOFF_SERVER_LABS.md` Task S2 强绑不存在的 Q03 等）及全部 P1/P2 问题并逐项修复。
    - **Round 2**：裁判 B 给出 **PASS（0 P0, 0 P1）**，核验全部论文表数据（含 Table VII/VIII/IX）与腾讯原件完全一致；裁判 A 确认全部 Round 1 缺陷已清零，同时拦截出 1 处新建段落中反引号内 `\$` 回归；修复该回归并将 `\$` 反引号检测永久固化进 `verify_handbook.py` 后，裁判 A 复验签收 **PASS（0 P0, 0 P1）**。
  - **机械门禁实跑通过**：`python scripts/verify_handbook.py --write-graph --check-graph --garden` 返回 `ALL CHECKS PASSED (0 errors)`（16 显式术语锚点、5 图谱节点含 Lab 01、0 孤岛、0 漂移）。
  - **下一步原子动作**：等待用户确认启动 M1（按同样双独立裁判纪律逐批迁入 Manus / OpenAI / Anthropic / Octop Memory + Q02–Q04），或启动 Loop 4 对 Q01 做真人复述压测与服务器端 Task S1。
- **2026-12-26 [agy] LOCALLY_VERIFIED（已由上方双裁判审计修复）**：升级仓库 Harness 治理底座（v0.2）与服务器交接卡 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)。
- **2026-12-26 [agy + cold-reader subagent] LOCALLY_VERIFIED（原标 INDEPENDENTLY_VERIFIED 已按双裁判标准降级更正）**：初始化公开仓库 `kaiykk/agent-harness-interview-guide` MVP 骨架。
