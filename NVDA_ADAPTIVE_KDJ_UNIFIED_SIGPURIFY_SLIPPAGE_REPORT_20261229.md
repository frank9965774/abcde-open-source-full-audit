# 十二层统一任务首轮报告：信号净化 A–E + 执行滑点校准 + Holdout + 工程

日期：2026-12-29 17:14 CST
统一任务编号：**UNIFIED-SIGPURIFY-SLIP-20261229 v1（实验 E21–E25）**
结论：**NOT DEPLOYABLE。D/E 探索集三周期 @2bp 净期望全负；真实
执行滑点两池 n=0，INSUFFICIENT_DATA，不虚构分布；Holdout 0/13
NOT_READY，未查看表现、未选参。隔离完整，未接 V2/四版本/券商，
未下单未付费，基准策略未改。**

## 1. 任务登记与排程
- 预注册提交 `52488e1`：E21 D 低位结构 / E22 E 融合 / E23 滑点
  校准 / E24 统一成本 / E25 消融，计算 D/E 与滑点统计之前登记；
  审计 P1 修正案提交 `2c7c9f9`（分箱/溯源冻结，首条成交记录前）。
- 已登记 `AUTONOMOUS_PIPELINE_QUEUE.md`，纳入每小时流水线
  `nvda-adaptive-kdj-autonomous-pipeline`（VM 外 cron interval@1h，
  enabled）：每轮先积累 holdout，再推进最高优先级未阻塞项；
  P8 人工标注不阻塞其他项。
- 负责模块：`validation/unified_signal_groups.py`（D/E/E24/E25）、
  `validation/slippage_calibration.py`（E23）、
  `validation/fetch_holdout.py`（积累）、`experiments/REGISTRY.md`。
- SIGPURIFY 冻结协议重算 SHA256 =
  `63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22`，
  与冻结值逐字一致，冻结代码未触碰。

## 2. 研究进度（探索集 20 日已触碰，诊断非选择证据）
A/B/C 与既有 `signal_purification_results.json` 12 格深度相等
（审计复跑确认），数据 SHA256 `b65a7ade…e632`。净期望 %/笔
（费 $4.20 往返 @$18k + 滑点/边）：

| 组 | 1m n / net@2bp | 3m n / net@2bp | 5m n / net@2bp |
|---|---|---|---|
| baseline | 640 / -0.0485 | 202 / -0.0557 | 123 / -0.0857 |
| A 早期 | 144 / -0.0536 | 41 / -0.0109 | 23 / -0.0351 |
| B 同步 | 186 / -0.0426 | 56 / -0.0901 | 34 / -0.1369 |
| C 延迟确认 | 139 / -0.0529 | 33 / -0.0755 | 16 / -0.1477 |
| D 低位结构 K<30+更高低点 | 103 / -0.0371 | 34 / -0.0354 | 16 / -0.1133 |
| E 融合 (A或B)+K<50+更高低点 | 137 / -0.0316 | 48 / -0.0300 | 27 / -0.0763 |

- 全部组 @2bp 为负，@5bp/@10bp 更负；D/E 均不满足注册成功标准
  （>baseline 且 >0）。E 三周期优于 baseline 但仍为负，5m D/E
  n<30 小样本；探索集不得选参、不得宣布有效。
- E25 消融（诊断）：1m D-K<50 变体 -0.0275、3m -0.0255 为各
  周期最不差格，仍为负；去 K<50 后 E 明显变差（1m -0.0435、
  3m -0.0581），K<50 是融合的主要区分项；评分重复计分维持
  E9 结论，旧评分与 >=60 门未改。
- E24 成本分解（gross/费/滑点/net、TP/SL 计数、MFE/MAE、
  maxDD、bars-to-barrier）在
  `validation/unified_signal_groups_results.json` 全表存档；
  经验滑点场景因 E23 未达门未加入，正确。

## 3. 真实执行滑点数据量（E23）
- 项目内已核实成交记录：**REAL n=0、PAPER_DEMO n=0**，两池
  INSUFFICIENT_DATA；模拟记录排除数 0。无记录即不报分布，
  不以模拟价格冒充成交价。
- frank 观察案例 138.32→138.42：信号偏差 +7.23bp（高于 5bp
  模型、低于 10bp），仅作量级参考，已标记
  ANECDOTE_EXCLUDED_FROM_STATS，不进任何统计；补齐时间戳、
  提交时 bid/ask、股数、订单/成交 ID 后才可入池。
- 模块口径：REAL/PAPER_DEMO 分池永不合并，SIMULATED_MODEL 只
  计数排除；偏差分 vs 信号价与 vs 可执行报价（买 ask/卖 bid），
  事后最低价等极值字段不进统计；按 side/ET 时段/tf/波动桶/
  量能桶分组报 mean/中位/P75/P90/max 与 2/5/10bp 覆盖率；
  校准门 n>=100 且每侧 >=30/池，溯源强制 NVDA + 订单/成交 ID
  唯一 + 经济重复拒绝（修正案 `2c7c9f9` 冻结）。

## 4. Holdout 积累进度
- 本轮实跑 `validation.fetch_holdout`：today_et=20261229，
  written_new_days=[]，**holdout 0/13 日**，NOT_EVALUATED；
  manifest run_history 已追加，完整性/SHA 字段齐全。
- 首个可积累完整日为 2026-12-29 美股收盘后；>=13 完整日且
  主组 n>=30 后一次性评估 E1–E25（上限 30 日，Holm-Bonferroni），
  此前不查看表现、不调参。

## 5. 工程进度与审计状态
- 新增代码 + 9 测试，全量 `.venv/bin/python -m pytest tests
  validation -q`：**259 passed**。
- 独立只读审计：**PARTIAL，无 P0**；D/E 定义、因果性（已完成
  桶、无未来函数）、A/B/C 一致性、滑点核心口径与全部数字复跑
  通过。P1 三项（E23 分组完整性、分箱未预注册、溯源不强制）
  已同日整改：修正案 `2c7c9f9` 冻结分箱/溯源，代码补双偏差
  分组（含量能桶）、订单/成交 ID 溯源与重复拒绝，测试全过。
- P8：100 样本 human_label 全空（实测 100 null / 0 已标），
  BLOCKED_HUMAN，等 frank 一次集中标注，未伪造。
- 真实 VM 替换恢复仍 NOT VERIFIED；密钥/隔离扫描干净。

## 6. Git SHA
- 预注册：`52488e1`；E23 修正案：`2c7c9f9`；首轮结果提交见
  队列/日报记录（本报告随结果一并提交）。
- 协议 SHA256：`63c2c25d…0a22`（全文见第 1 节）；
  探索数据 SHA256：`b65a7ade…e632`。

## 7. 下一阶段自动执行计划
1. 每小时流水线先跑 holdout 积累（完整日门、manifest/SHA），
   不查看表现；同时推进工程审计剩余 P2 与 L1–L12 回归。
2. 有已核实成交记录供给时按 E23 口径入池统计；达 n 门后才
   增加经验滑点成本场景（新版本，不改写 E16–E20）。
3. Holdout >=13 日 + 主组 n>=30 后一次性评估 E1–E25；
   不达标如实否定，不强行优化历史数据。
4. P8 标注包已备齐，frank 集中标注一次后评估 Regime 准确率。
