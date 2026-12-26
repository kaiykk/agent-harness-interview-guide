# Lab 01｜KV Cache 滑窗击穿 vs 单调边界成本模拟器

## 实验目标

用不到 120 行零外部依赖的 Python 代码，直观复现多轮长程 Agent（177 步）在三种上下文策略下的精确前缀缓存行为与 API 账单差异，验证一个反直觉的工程真相：

> **每走一步把最老的工具输出换成占位符（滑窗替换），会因为前缀字节步步变动而击穿 KV Cache，反而比“单调边界跳跃压缩”贵出数倍，且超过 80% 费用浪费在 `cache_write` 上。**

## 对比的三种策略

1. **策略 A（不压缩基线）**：前缀 100% 稳定，但输入 Token 随步数线性暴涨（总消耗呈二次增长），很容易撞穿 200K 上下文窗口。
2. **策略 B（滑窗 `stub` 替换 · 反面教材）**：永远只保留最近 `N=10` 步工具原文，每走 1 步把滑出窗口的第 `t-N` 步原文改成极短占位符 `stub`。由于前缀中段每步发生字节变动，变动点之后的整段上下文全部缓存失效并触发 `cache_write`。
3. **策略 C（单调边界跳跃压缩 · 正确工程解法）**：平时完全不修改历史前缀（100% 吃满 `cache_read`）；仅当活跃 Token 触及高水位阈值时，一次性把保护区之外的历史批量标为永久 `stub` 并持久化锁定（只产生极少数几次大跳重写，其余 95%+ 步骤几乎零 `cache_write`）。

## 运行方式

```bash
python run_lab.py
```

## 计费模型假设（对齐真实 Claude Sonnet 级别定价比例）

- `cache_read` 单价：`\$0.30 / 1M tokens`（基准 1×）
- `cache_write` 单价：`\$3.75 / 1M tokens`（**12.5×** `cache_read`）
- `output` 单价：`\$15.00 / 1M tokens`

## 关联阅读

- [腾讯 MUR AI 四级水位线上下文压缩实战](../../03-industry-cases/tencent-mur-context-compaction.md)
- [Q01 · 大模型越强，Agent 瓶颈到底在模型、Harness 还是耦合？](../../00-interview-questions/Q01-model-vs-harness-bottleneck.md)
