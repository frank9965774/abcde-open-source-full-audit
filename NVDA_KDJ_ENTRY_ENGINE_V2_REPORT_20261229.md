# NVDA KDJ ENTRY ENGINE V2 STAGING 报告 2026-12-29

正式 engine.py SHA256 8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6，与审计报告一致，未改。STAGING 目录 KDJ_ENTRY_ENGINE_V2_STAGING/，无正式 import/DB/长桥引用（grep 无命中），未重启、未下单、未部署。等 Frank 审核。

## 五层架构
L1 Regime：已收盘5m分形摆动(wing=2) HH+HL=UPTREND、LH+LL=DOWNTREND、其余RANGE、不足UNKNOWN；DOWN/UNKNOWN禁普通金叉。L2 NewCycle：卖出记录反弹高点，收盘突破才新周期，一周期一入场，深低不重置。L3 已收盘1m KDJ(9,3,3)，forming不触发，金叉消费一次，次根开盘成交。L4 3m/5m仅已收盘结构。L5 RiskGate：费用4.20、TP空间须覆盖费用、持仓/过期/资金不足拒绝；0.10%单边滑点时TP0.15%<成本0.20%+费用，gate全拒（结构性发现）。

## 45日回测（16976根，同ABCD数据口径，扣4.20，零滑点）
A 1M收盘：914笔 20.31/日 净-4759.83 每笔-5.21 胜60.7% 止损38.2% 回撤-5066.70 止损后低价重买138
B +5M Regime：467笔 10.38/日 净-2322.76 每笔-4.97 胜61.0% 止损37.5% 重买60
C +3M+5M结构：199笔 4.42/日 净-246.26 每笔-1.24 胜65.8% 止损32.7% 回撤-700.23 重买15，上涨日+155.83
D 新周期+1M：151笔 3.36/日 净-1294.61 每笔-8.57 胜57.0% 止损43.0% 重买0，达0.4%比例8.6%
E 新周期+5M：129笔 2.87/日 净-771.72 每笔-5.98 胜59.7% 连亏3 重买0
原ABCD对照：A-4752.33/915、B(3m)-1915.99、C(5m)-1998.71、D联合-1144.57。V2-C明显优于旧过滤但仍亏。

## 滑点敏感性（净）
0.05%：A-18385 B-10232 C-4189 D-4011 E-3194。0.10%：A-26719 B-16520 C-7467 D-6236 E-5016。全部深度亏损，+0.15/-0.25结构无法承受滑点。
参数敏感性：E wing1 149笔-707.02，wing2 129笔-771.72，wing3 119笔-1388.95，不稳定。

## 结论
新周期层证明能拒绝下跌重复金叉（重买138→0），C层降频且每笔期望改善（-5.21→-1.24），但五组零滑点全亏、滑点后崩塌。未通过盈利验收，不得部署。下一步研究须改盈亏比/目标波段（0.4-0.6%）并先回测批准。
测试：python3 tests/test_v2.py -> ALL TESTS PASS (regime/newcycle/riskgate/isolation/kdj)
SHA256：entry_engine_v2.py f6ef0a90… backtest_v2.py f891e7d9… test_v2.py 9f9c6f2b… results_v2.json 2a7d9bee…（全值见 results 与目录 sha256sum 输出，逐笔 trades_v2_A-E.csv 同目录）
四版本兼容：VersionState 独立 cash/pos/cycle/consumed，V361/V362冷却、V37A J退出为配置字段，未接正式。
