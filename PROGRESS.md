# PROGRESS.md — 仓库建设与验收进度

## 阶段概览

| 里程碑 | 内容 | 状态 | 证据等级 |
|---|---|---|---|
| **M0 · MVP 标杆闭环 + 双裁判两轮全量审计** | 仓库骨架 + `AGENTS.md` + `verify_handbook.py` + 基础坐标系 + 术语词典 + Q01 + `2606.20683` + 腾讯压缩 + Lab 01 + `HANDOFF_SERVER_LABS.md` | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · Batch 1（单会话上下文压缩闭环）** | `Manus` 上下文工程六大原则 + `Q02` 单会话上下文压缩防成本爆炸与模型失忆 + 3 项新术语（`logit-masking` / `reversible-compression` / `attention-recitation`）+ 全图双向反链 | `DONE` | `INDEPENDENTLY_VERIFIED` |
| **M1 · Batch 2–3（长程 Harness + 记忆与评测）** | 待迁入并双裁判验收：OpenAI Harness / Anthropic Long-Running Harness / 控制论基础 / 腾讯 Octop Memory + 飞书记忆架构 + 记忆评测体系 + `Q03` / `Q04` | `PENDING` | — |
| **M2 · 源码剖析与实验扩展（服务器侧）** | `mini-SWE-agent` / `octop-memory` / `learn-claude-code` 真源码剖析 + Lab 02（Planner–Generator–Evaluator 最小闭环） | `PENDING` | — |

## 交接日志

- **2026-12-27 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：
  - **完成 M1 Batch 1 并通过两轮双独立正交裁判签收**：
    - 新增 [03-industry-cases/manus-context-engineering.md](03-industry-cases/manus-context-engineering.md)（`55.4s` 口播）与 [00-interview-questions/Q02-kv-cache-and-compaction.md](00-interview-questions/Q02-kv-cache-and-compaction.md)（`56.6s` 口播），并在 `01-foundations/GLOSSARY.md` 新增 `logit-masking`、`reversible-compression`、`attention-recitation` 三项显式概念锚点，同步更新 `Q01`、`tencent-mur`、`Lab 01`、`01-four-paradigms`、`INDEX.md`、`README.md` 双向挂载。
    - **Round 1 双裁判审查**：裁判 B 核验 Manus / 腾讯 / Lab 01 全部一手数字 100% 准确，同时抓出 3 项 80K 级架构硬伤（Response Prefill vs 严格 Logit Masking / BPE Token Healing / 商业原生 API 限制；原则三事后删正文与原则一只追加缓存冲突 + 活 URL 不可逆；双阈值滞回后期压缩下限塌陷与系统前缀不可原地改写状态槽）及 5 项深水追问缺口（300+ MCP 延迟发现、前缀与负载感知路由 + 分级 KV 卸载、前缀共享 Subagent Fork、5m vs 1h TTL 盈亏平衡数学、`INDEX.md` 同步）；裁判 A 抓出 5 项冷读断层（Q02 四道防线跨节顺序不一致、口播标题时长偏差、Q02 独立冷读缺少腾讯背景铺垫、`预填充` 一词两义、术语簇缺人话注释）。
    - **Round 2 复验签收**：全量修补后，裁判 A（PASS，0 P0 / 0 P1）与裁判 B（PASS，0 P0 / 0 P1 / 0 回归）双双签收通过；`python scripts/verify_handbook.py --write-graph --check-graph --garden` 返回 `ALL CHECKS PASSED (0 errors)`（19 显式术语锚点、7 图谱节点、0 孤岛、0 漂移）。
  - **下一步原子动作**：启动 M1 Batch 2（`OpenAI Harness` + `Anthropic Long-Running Harness` + `01-foundations/02-react-and-cybernetics.md`），继续严格走“初稿 → 机械门禁 → 双独立裁判 → 修补复验 → 推送”闭环；或启动 M1 Batch 3（`Octop Memory` + 记忆评测体系 + `Q03` / `Q04`）以解锁服务器侧 Task S2。
- **2026-12-26 [agy + Dual Independent Evaluators Round 1 & Round 2] INDEPENDENTLY_VERIFIED**：完成 M0 MVP 标杆闭环两轮双独立裁判全量返工与推送（`9fed227`）。
- **2026-12-26 [agy] LOCALLY_VERIFIED（已由双裁判审计修复）**：升级仓库 Harness 治理底座（v0.2）与服务器交接卡 [HANDOFF_SERVER_LABS.md](HANDOFF_SERVER_LABS.md)。
- **2026-12-26 [agy + cold-reader subagent] LOCALLY_VERIFIED（已按双裁判标准降级更正）**：初始化公开仓库 `kaiykk/agent-harness-interview-guide` MVP 骨架。
