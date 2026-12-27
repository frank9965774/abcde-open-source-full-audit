# NVDA四版本最终代码独立审计

审计时间：2026-12-27 23:26 Asia/Shanghai起（只读审计，未修改、未重装、未停进程、未重置资金）
运行目录：`/home/hatch/workspace/NVDA_EXPERIMENT_V1`
进程证据：supervisor PID2746、collector PID2748、V36 PID2749、V361 PID2750、V362 PID2751、V37A PID2752，均为 `supervisor/worker.py <VERSION>` / `market_collector.py`，启动晚于源码mtime。

## 结论

**PARTIAL PASS（本地模拟实验代码）**：四套独立进程/DB/虚拟账户，策略规则主体与任务一致，无券商订单写代码。但有下列偏差/风险，不能写无条件PASS：

1. **无独立strategy.py**：运行目录没有四套strategy.py，实际策略、KDJ、模拟成交、DB全在共享`supervisor/engine.py`，四套差异仅各自`config.json`。`original_reference/*_strategy.py/*_executor.py`未运行，仅溯源。风险：共享engine缺陷同时影响四套；改engine等于同时改四套。
2. **04:58口径已改**：config仍写`preclose_exit_beijing:"04:58"`，但engine.py:76调用`market_time.is_preclose`（market_time.py:13-15，15:58-16:00 ET），即冬令时04:58北京、夏令时03:58北京。这是Phase2.1夏冬令时修复，与任务书字面“北京时间04:58”在夏令时不一致；config字段未被读取，易误导。
3. **TP/SL/90分钟硬编码**：engine.py:72-76硬编码1.0015/0.9975/90，config的take_profit_pct/stop_loss_pct/max_hold_min/kdj/kd_init/symbol/safety_gate/broker_orders均未被engine读取。当前数值一致，但改config不会生效，安全门字符串也不是强制检查；真正隔离靠无订单代码+collector只调quote接口。
4. **费用口径待确认**：config fee_round_trip_usd=2.1，买入fill fee=0（engine.py:102），卖出一次扣2.1（80-85行），只收一次；但与此前回测$4.2往返口径不同。滑点假设0.05%/边（config slippage 0.0005，买价*(1+slip)99行、卖价*(1-slip)80行），spread=NULL未验证、无bid/ask。
5. **J盈利判定为毛盈利**：engine.py:74 `price>entry_price`，entry_price含买入滑点，但未扣卖出滑点和2.1费用，J提前退出可能净亏。
6. **行情连续性不挡bar gaps**：collector.py:47-48只记录BAR_GAPS，continuity仍可OK；engine.py:54 fresh只查continuity=OK、market_ts≤120秒、received≤10秒。缺根K线时仍可能模拟成交。
7. **KDJ种子跨日**：engine.py:9-15对collector给的全部bars（最多400根，collector.py:39-43 count=390）从K=D=50递推，含隔夜/跨日旧bar；RSV窗口为最近9根。开盘初期KDJ受前日bar影响，是否符合预期需确认。
8. **通用call()能力**：外部helper longbridge.py:10-17 `call(path)`可拼任意Longbridge路径，collector实际只调用`/v1/quote/quotes`和`/v1/quote/candlesticks`（collector.py:36,39）。当前无订单写调用，但helper本身不是只读白名单。
9. **成交假设**：金叉tick以last_done price加滑点全量成交（engine.py:99-104），无部分成交、拒单、排队、盘口深度；qty=int(min(budget,cash)//fill_price)，利润不扩预算（budget固定），亏损后cash小于budget则按cash。卖出全量。
10. **重启幂等**：buy oid含market_ts+k*1000（97行），sell oid含entry_ts（78行），sim_orders主键防重复；prev_kd/wait_reset/cooldown_until持久化state表。进程崩溃在commit前可能丢该tick事件，DB无WAL显式设置（engine.py:32默认journal模式）。

## 逐项核对

| 项目 | 结果 | 证据 |
|---|---|---|
| 只交易NVDA | PASS | collector.py:36,39 NVDA.US；config symbol NVDA（未读取） |
| KDJ 9,3,3 K/D初始50 | PASS | engine.py:10-14 k=d=50，窗口i-8..i，K=2/3K+1/3RSV，D=2/3D+1/3K，J=3K-2D |
| RSV最近9根1m含形成中 | PASS* | engine.py:12-13用bar close；collector.py:49-54 continuity OK时以last price更新/新建形成中bar。*candlesticks约15秒刷新一次（38行），其间forming bar由quote price每秒更新 |
| 每秒更新 | PASS（盘中） | worker.py:20 sleep1；collector.py:64盘中sleep1，盘外最长30秒 |
| 金叉prev K<=D且current K>D | PASS | engine.py:50-52，prev_kd持久化109行 |
| 止盈+0.15% | PASS | engine.py:72 price>=entry*1.0015 |
| 止损-0.25% | PASS | engine.py:73 price<=entry*0.9975 |
| 最长90分钟 | PASS | engine.py:70,75 held>=90 |
| 收盘前退出 | PARTIAL | 15:58 ET（冬04:58/夏03:58北京），见偏差2 |
| 卖后K<=D重置 | PASS | engine.py:51,87,109 wait_reset |
| 无regime | PASS | engine无regime/RSI/VWAP/新闻门代码，grep仅注释3行 |
| V36无冷却 | PASS | config cooldown0 |
| V361止损冷却3m | PASS | config3；engine.py:90-95仅STOP_LOSS触发，冷却内金叉作废不补 |
| V362止损冷却5m | PASS | config5；同上 |
| V37A J峰值回落3盈利提前 | PASS* | config j_early_exit true；engine.py:68,74,103。*毛盈利判定见偏差5 |
| 非影子独立模拟 | PASS | 四worker独立进程，各自Engine(root,version)，各自DB/account/positions/sim_orders/sim_fills/trades |
| 资金独立 | PASS | V36/V361/V362各20000，V37A 18000；DB只读核对account各1行、cash=initial、realized0、positions/orders/fills/trades均0（审计时休市陈旧行情） |
| DB独立 | PASS | V36/db.sqlite、V361/db.sqlite、V362/db.sqlite、V37A/db.sqlite各69632B，SHA互不相同（见SHA文件，DB持续写入SHA会变） |
| 滑点/手续费/净值 | PARTIAL | 滑点0.05%/边、费用2.1一次、equity=cash+price*qty（111-112行）、unreal=(price-entry)*qty；spread未验证，费用口径待确认 |
| SAFETY_GATE=BLOCKED | PARTIAL | config字符串存在但代码不读取；无订单写代码实际隔离 |
| broker_orders=FORBIDDEN | PARTIAL | 同上；collector仅quote/candlesticks |
| 不接正式Executor | PASS | imports仅engine/latest_io/market_time/longbridge call，无executor导入 |
| 实时成交验证 | NOT RUN | 审计时行情141.83陈旧STALE_OR_MARKET_CLOSED，fresh=False，无信号无成交；周一22:30门禁验证 |

## 实际运行源码SHA256（导出时）

- supervisor/engine.py f518ae5d8fe1b026fe1fd29008359b8b80f9cee20044bcda730af8a6bccee628
- supervisor/worker.py 5778b115c4b310a6108204523fc3cf94472dc06ee4697175e0c6bec9a6f3e0fb
- supervisor/supervisor.py 2b4752e2aa873863dc1b5dbd89de425654a80383a02912fe2057a007b854e713
- supervisor/market_time.py 936055c54e391974ab496ebfa4470698b5ed08fed483b74d9c472302b185a19c
- supervisor/latest_io.py 493dcb9f5d3ee0f8de73905ae8095cacb1d5d38bbbf9ac52944ac3074c197fde
- common_market_data/market_collector.py d96ca5bf483f8e86fb049c69d6e9d62e4b39a946a3d3a3e9c06f0c9837305968
- V36/config.json 6e51ad024aaf823d4fa6f2da2bcddb5b9749b8eeec4366578ad979f51a4bd750
- V361/config.json 2307ffc500067c24eb460c33c3ee1f0cac8014851922d8411cf6f67c9b1b00d7
- V362/config.json 62c1ee641e78e225282de10ad291e1c2233282f48bc8d1dd048a3bfc59a8dcc0
- V37A/config.json aa6e9d97fd3e05071e3defa5150e77b567db22a8be941b47a8b04167a68a08a5

四份FULL_SOURCE.txt内每文件头标注SHA256，与上表一致；original_reference明确标注NOT_RUNNING_REFERENCE。
