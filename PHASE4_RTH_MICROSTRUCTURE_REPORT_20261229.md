# NVDA KDJ V2 PHASE4 RTH 微观结构报告

生成：2026-12-29 12:20 CST 起。STAGING ONLY，STRICT NO ORDER：未发送任何 Longbridge 订单（含 Demo），未改正式 engine/配置/DB/资金，未重启六进程，entry_engine_v2.py 冻结未改。

## 结论：INSUFFICIENT DATA（不通过部署验收）

报告时 RTH（OPEN/REGULAR/MIDDAY/CLOSE）样本 = 0。完整正常盘数据不存在，按验收标准不得 PASS。本阶段交付的是已实测可用的多日采集框架 + 今晚首场计划 + 用现有成本口径重跑的回测审计；RTH 实测价差必须等采集达标后替换夜盘代理再判定。

## 1. 采集框架（已实测）

- `collect_rth.py`：只读 GET quotes+depth，append 写 `rth_quotes.csv`（多日续写），字段含 UTC 事件/接收时间、ET 时间、时段分类、bid/ask/last/mid、spread、spread%/mid、bid/ask 量、累计深度量、深度档数、140 股覆盖率、quote_age、RTT、stale 标记（age>5s）、error。
- 时段（ET）：OPEN 09:30–10:00、REGULAR 10:00–11:30/13:30–15:30、MIDDAY 11:30–13:30、CLOSE 15:30–16:00、PRE/POST/OVERNIGHT 分开。
- 验证样本：2026-12-29 夜盘 12 条实测成功，spread 中位 0.05 美元（0.0352%/mid），P90 0.07，RTT 中位 1.56 秒，quote_age 中位 0.51 秒，深度每侧 1 档（LV1 顶档限制确认），bid 量中位 40、ask 量中位 17，140 股覆盖率中位 bid 28.6%/ask 12.1%，完整覆盖率 0%。可见量不等于可成交量。
- `analyze_depth.py`：分时段 spread 中位/P75/P90/P95/max、quote_age/RTT 分布、stale 比例、140 股覆盖、高/低波动三分位分层；n=0 时段标 unavailable 不估计。当前 OPEN/REGULAR/MIDDAY/CLOSE/PRE/POST/HIGH_VOL/LOW_VOL 均为 n=0。
- 今晚首场与多日门槛见 `COLLECTION_PLAN.md`：今晚 22:25 CST 启动 5 秒间隔全 RTH；至少 5 个完整交易日、每时段样本门槛、缺口率 <5%；排程方案（Muse cron VM 外触发推荐）待 frank 批准安装，本阶段未安装。VM/cell 替换会杀采集进程，append 续写+时间戳断档即缺口证据，不回填。

## 2. 成本模型（cost_model.json）

- A 手续费 4.20 美元/轮；B 实测价差：仅夜盘（中位 0.0352%/mid），RTH UNAVAILABLE；C 深度不足：LV1 顶档，140 股覆盖率见 depth_statistics；D 假设滑点 0/0.025/0.05/0.10% 单边；E 延迟：quote_age/RTT 分布，stale>5s 拒绝规则。
- market impact = UNKNOWN，无合格 RTH 成交校准，不伪造。实测半价差与假设滑点是替代情景，禁止相加重复计成本。

## 3. C 入场六组回测（45 日 16976 根，扣 4.20/轮，固定退出）

| 配置 | 笔数 | 仅手续费净 | 夜盘中位半价差净（非RTH） | 假设滑点0.025%净 | PF(0.025%) | MDD(0.025%) |
|---|---|---|---|---|---|---|
| TP0.40/SL0.25 | 158 | +781.66 | -96.82 | -922.07 | 0.825 | -1338.03 |
| TP0.50/SL0.25 | 141 | +1179.83 | +459.49 | -183.98 | 0.962 | -1034.83 |
| TP0.60/SL0.25 | 130 | +1418.40 | +53.87 | -564.31 | 0.884 | -1285.70 |
| TP0.40/ATR | 176 | +1341.84 | +378.02 | -235.26 | 0.953 | -1070.18 |
| TP0.50/ATR | 155 | +1395.72 | +571.70 | +71.94 | 1.015 | -986.22 |
| TP0.60/ATR | 147 | +1289.36 | +203.71 | -436.14 | 0.911 | -1207.58 |

- 结构破坏/60 分钟退出全组合在 results_phase4.json。利润集中上涨日（如 TP0.50/ATR 上涨日 +2108、下跌日 -318、震荡日 -395，仅手续费口径）。
- train+valid 排名（0.025% 滑点）六组全负（最优 TP0.50/ATR -347.66），test 段转正属段间失稳，不得用 test 挑参数。滚动 15 日窗口（TP0.50/SL0.25，0.025%）净收益 -738 至 +452 不等，MDD -384 至 -903，早期窗口全负。
- 审计：收盘信号次根开盘成交、3M/5M 只用已收盘、同根 TP/SL 先判 SL、滚动 MDD 逐笔权益（Phase2 的 0.0 bug 已修复并持续验证）、逐笔权益曲线 equity_curve_C_TP5_SL25_slip0025.csv。

## 4. 验收判定

- 完整 RTH 数据：无（0 样本）→ 不满足。
- 可信成本模型：夜盘代理不等于 RTH，impact UNKNOWN → 不满足。
- 稳定样本外：train+valid 全负、滚动窗口失稳 → 不满足。
- 结论 INSUFFICIENT DATA。下一步：批准排程后今晚起采集 ≥5 个完整 RTH 日，达标后用实测 RTH spread 重跑判定；在此之前禁止部署。

## 5. 正式环境对照

- engine.py SHA256 前后均为 8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6。
- entry_engine_v2.py SHA256 前后均为 f6ef0a904751baa43ac059730b03b6d95fc5e31f16f5c0f42d538ce2faf8be89。
- 六进程前后 PID 1852/1890/1891/1892/1893/1900 均运行，未重启未干扰。
- 测试：tests/test_phase4.py ALL TESTS PASS（时段分类、spread 恒等、覆盖率界、split 无重叠、滚动 MDD 非零、impact UNKNOWN）。
