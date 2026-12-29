# NVDA 夜盘同参数试运行 2026-12-29

frank 批准：夜盘参数与盘中一样，只长桥 Demo `lb_papertrading`，正式 SAFETY_GATE=BLOCKED，不实盘。策略参数未改：KDJ 9,3,3、新金叉满额、止盈 +0.15%、止损 -0.25%、最长 90 分钟、V361 冷却 3 分钟、V362 冷却 5 分钟、V37A J>=90 回落 3 点盈利提前卖、手续费往返 4.20 美元。

## 改了什么
- 统一通道时段参数：REGULAR 市价 MO 不变；OVERNIGHT 限价 LO + `outside_rth=OVERNIGHT`；PRE/POST 限价 LO + `outside_rth=ANY_TIME`。限价缓冲信号价 0.10%（买 +0.10%、卖 -0.10%），这是执行参数不是策略参数，已明说。
- collector 夜盘行情：candlesticks 接口只返回盘中 K 线（实测各种 session 参数无效），改用 `over_night_quote` 逐秒报价自建真实 1 分钟 K 线，持久化 `extended_bars.json`；PRE/POST 同理用 pre/post quote。无插值无回填，缺口 DATA_GAP 禁止模拟成交。
- 预热披露：扩展时段需 >=9 根真实 1 分钟 K 线才有 KDJ 信号。本次 10:44 CST 启动 collector，10:52 满 9 根 fresh=True。
- 备份：`backups_overnight_20261229_1045/`。测试：test_overnight 5 passed + test_unified 9 passed。

## 试运行成交（真实金叉，不是手动单）
- 2026-12-29 10:56:11 CST 新金叉（K 45.2 > D 44.7，信号价 142.18），四版同批 LO OVERNIGHT 限价 142.32 发单，约 2 秒全部 FilledStatus @142.15：
  - V36 买 139 股，订单 1322397669515096064
  - V361 买 140 股，订单 1322397668793667584
  - V362 买 140 股，订单 1322397670295220224
  - V37A 买 124 股，订单 1322397670630780928
- Demo 持仓 543 股 cost 142.15，与四版 held 139/140/140/124 对齐。本地模拟成交价 142.25109（含 0.05% 滑点假设），与 Demo 实际价不同口径，不相加。
- 卖出尚未触发（报告时持仓中）：止盈约 142.46（本地入场价 +0.15%）、止损约 141.90（-0.25%）、最长持有到 12:26 CST。卖单走同一 LO+OVERNIGHT 路径；此前 1 股夜盘卖单已验证成交 @142.09（订单 1322394022311899136）。

## VM 替换实测
- 11:06 CST cell 再次替换，六进程+统一通道全停，持仓中。恢复：restore_systemd.sh 拉起六进程，extended_bars 持久化使夜盘 K 线未丢、fresh 立即恢复；统一通道重启 STARTUP_RECONCILE OK，held 543 = Demo 543，diff 0，未重复发单。
- 风险不变：统一通道无 systemd 自动恢复，cell 替换后靠人工/watchdog 拉起；今晚 22:30 盘中开盘前必须复查。

## 未验证
- 四版夜盘卖单大单成交未验证（等 TP/SL/90 分钟触发）。
- PRE/POST ANY_TIME 大单未验证。
- 长桥手续费接口不返回，Demo 盈亏未扣费口径。
- 收盘前禁新开仓修复未包含，等 frank 单独批准。
