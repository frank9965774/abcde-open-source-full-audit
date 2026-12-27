# NVDA PREOPEN RECOVERY 20261228
结论 PARTIAL PASS：恢复与10分钟连续记录PASS；真实行情NOT VERIFIED（休市）；22:15前进程READY，行情READY NOT VERIFIED。
VM boot_id 59dd2656-81fb-48b8-a260-175001727c43，启动2026-12-27 20:39:32 UTC。检查时systemd 9 unit已存在、service enabled/active，六进程已由既有恢复/看门狗拉起，未创建第二Supervisor，未重装/清库/重置。
六进程：Supervisor2299 Collector2308 V36 2309 V361 2310 V362 2311 V37A 2312，10分钟同PID。
DB基线 second 5739/5737/5730/5727 minute153 trades0；10分钟后6293/6292/6285/6281（+554/+555/+555/+554）minute163（+10）integrity ok。
资金20000/20000/20000/18000 realized0；fee_buy2.10 fee_sell2.10；SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN。
Longbridge只读quotes+candlesticks，price141.83 STALE_OR_MARKET_CLOSED fresh=false，禁模拟成交，0笔未伪造。
Timers 09:15/20/25/29 ET enabled，下次2026-12-28 14:15/20/25/29 UTC（北京22:15/20/25/29）；09:30不中断正常Worker。
未验证：LIVE fresh行情/信号/成交、开盘性能、VM无人恢复长期稳定性 NOT VERIFIED。
