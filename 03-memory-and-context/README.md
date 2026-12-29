# 03 · Memory and Context（上下文工程、KV 缓存压缩与长期记忆）

> **本专题收录范围**：单会话上下文工程、KV Cache 前缀缓存经济学、分级压缩与单调滞回边界、跨会话长期记忆分层、双时间轴冲突治理、隐私级联硬删除、检索编排器与记忆容量压测。

## 目录四格

| 子目录 | 职责 | 当前已收录 |
|---|---|---|
| [`papers/`](papers/) | 上下文工程与长期记忆论文拆解 | 待入库（如 `Mem0` / `Zep` / `HippoRAG 2` / `LongMemEval` / `BEAM`） |
| [`cases/`](cases/) | 大厂压缩与长期记忆生产复盘 | [Manus 上下文工程六大原则](cases/manus-context-engineering.md) · [腾讯 MUR AI 四级压缩实战](cases/tencent-mur-context-compaction.md) · [腾讯 Octop Memory 三层记忆内核](cases/tencent-octop-memory.md) |
| [`repos/`](repos/) | 开源记忆/上下文框架源码剖析 | 待入库（优先：`octop-memory`，见 [HANDOFF_SERVER_LABS.md](../HANDOFF_SERVER_LABS.md)） |
| [`labs/`](labs/) | 可运行模拟器与实跑结果归档 | [Lab 01 · KV Cache 滑窗击穿 vs 双阈值单调滞回模拟器](labs/lab01-kv-cache-sliding-vs-monotonic/README.md) |

## 关联面试枢纽与底座
- [Q02 · 单会话上下文压缩防爆与防失忆](../00-interview-questions/Q02-kv-cache-and-compaction.md) · [Q03 · 长期记忆防脏与适用范围丢失治理](../00-interview-questions/Q03-long-term-memory-hygiene.md)
- [底座坐标系 · 长期记忆架构与八大基准全景](../01-foundations/03-memory-architecture-and-eval.md)
