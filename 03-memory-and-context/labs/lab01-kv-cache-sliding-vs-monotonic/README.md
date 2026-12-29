---
id: L01
type: lab
harness_layers: [C, S]
concepts: [kv-cache, stub, monotonic-boundary, ttl]
answers_questions: [Q01, Q02]
status: verified
---

# Lab 01｜KV Cache 滑窗击穿 vs 双阈值单调滞回成本模拟器

## 实验目标

用零外部依赖的轻量 Python 脚本（`run_lab.py`，~240 行，执行耗时 < 0.1 秒），在**完全相同的高水位触发阈值（110K tokens）**下，复现 177 步长程 Agent 在三种上下文策略下的前缀缓存命中行为与 API 账单差异：

> **核心结论**：即使在完全相同的 110K 压缩触发线，按步推进的滑窗替换仍会导致每次新增消息把一条旧记录挤出近端保护区、逐轮重写 7 万至 11 万 token，把 **91.3%** 的费用烧在单价 12.5 倍的 `cache_write` 上（\$33.26，甚至高于带超窗加价的不压缩基线 \$17.20）；改为**双阈值单调滞回（Monotonic Hysteresis）**后，整场任务仅触发 3 次计划内重建，总费用降至 **\$5.81（直降 82.5%）**。

## 对比的三种策略（同水位公平对照）

1. **策略 A（`no_compaction` · 不压缩基线）**：前缀 100% 稳定（0 次缓存重写），但上下文线性膨胀并在第 106 步撞穿 200K 上限（累计 72 步处于超 200K 区间，触发 2× 长上下文加价或直接 HTTP 400 溢出）。
2. **策略 B（`sliding_window` · 水平触发滑窗 `stub` 替换 · 反面教材）**：上下文首次触达 `110K` 后激活；此后每走一步都会把滑出近端 90K 保护区的旧工具输出替换成 40-token 的 [`stub`](../../../01-foundations/GLOSSARY.md#stub)，导致变动点之后的整段后缀在每一步全部缓存失效并触发 `cache_write`。
3. **策略 C（`monotonic_hysteresis` · 双阈值单调滞回 · 正确工程解法）**：在**完全相同的 `110K` 高水位**触发，一次性把 30K 近端保护区之外的历史批量压成永久 `stub` 并锁定，随后完全冻结修改，直到上下文重新爬升回 `110K` 才再次批量压缩。

## 运行方式

```bash
# 默认模式：确定性 177 步模拟（供本地与 GitHub Actions CI 自动验真）
python run_lab.py

# 进阶模式：叠加模拟 4 轮 59 分钟会话中 3 次跨轮停顿超过 5 分钟触发 Prompt Cache TTL 失效
python run_lab.py --simulate-ttl
```

## 实跑输出（177 步确定性对照）

```text
=== Lab 01: 177-Step KV Cache Simulation (same 110K trigger, write=12.5x read) ===
Strategy              |   Peak Ctx | Over200K | CacheRead(M) | CacheWrite(M) | RewriteEvts | Total($) | WriteShare
------------------------------------------------------------------------------------------------------------------
no_compaction         |    329,750 | 72 steps |        29.45 |          0.33 |           0 |    17.20 |      10.1%
sliding_window        |    106,400 |        0 |         7.00 |          8.10 |          87 |    33.26 |      91.3%
monotonic_hysteresis  |    109,760 |        0 |        11.56 |          0.41 |           3 |     5.81 |      26.6%
```

叠加 `--simulate-ttl`（模拟 3 次跨轮 >5 分钟缓存 [TTL](../../../01-foundations/GLOSSARY.md#ttl) 过期）后，`monotonic_hysteresis` 重写次数从 `3` 升至 `6`，总费用为 `$6.75`，仍比 `sliding_window`（`$33.60`）节省 **79.9%**。

## 计费与建模边界说明（诚实披露简化项）

- **标准档单价（≤ 200K，对齐 Anthropic Sonnet 级 5 分钟 TTL 比例）**：
  - `cache_read`：`$0.30 / 1M tokens`（基准 1×）
  - `cache_write`：`$3.75 / 1M tokens`（**12.5×** `cache_read`）
  - `output`：`$15.00 / 1M tokens`
- **超长窗口加价（> 200K）**：`cache_read` `$0.60 / 1M`、`cache_write` `$7.50 / 1M`、`output` `$22.50 / 1M`（若底层模型不支持超 200K 窗口，则直接在溢出步报错中止）。
- **已做的工程简化**：本脚本旨在隔离并复现“前缀失效机制”，未细分显式 `cache_control` 断点位置、1,024-token 最小缓存前缀门槛，以及未开启缓存写入的普通未命中输入（`$3.00 / 1M`）与 `cache_write`（`$3.75 / 1M`）之间的 25% 差价；模拟负载用于复现现象而非复刻某一真实业务的逐条消息日志。

## 关联阅读

- [腾讯 MUR AI 四级水位线上下文压缩实战](../../cases/tencent-mur-context-compaction.md)
- [Manus 上下文工程六大实战原则](../../cases/manus-context-engineering.md)
- [Q01 · 大模型越强，Agent 瓶颈到底在模型、Harness 还是耦合？](../../../00-interview-questions/Q01-model-vs-harness-bottleneck.md)
- [Q02 · 单会话上下文压缩怎么防止成本爆炸与模型失忆？](../../../00-interview-questions/Q02-kv-cache-and-compaction.md)
