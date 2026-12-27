# NVDA四版本正式安装报告 2026-12-28 00:12 Asia/Shanghai
安装结果: PARTIAL (进程/DB/安全 PASS; LIVE行情 NOT RUN 休市陈旧)
systemd: enabled active, /etc/systemd/system/nvda-experiment.service 与 launch 一致 UNIT_MATCH, Restart=always
PID: supervisor2598 collector2605 V36=2606 V361=2607 V362=2608 V37A=2609
SHA: supervisor 96d65f38a7195b3ed41408b0aa60be75de1c59f812b3cfeacb9abccf65ef1037 engine 8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6 collector 4fd48084bb19bd62f5c1c37e0e80a8dd8c9c3a3ca61e04c142f7ae7170e41de5 unit c2b45ba05cc858bad18c16eab6d952e8deddd702f53ef6b639cc3eea65161974
备份: NVDA_EXPERIMENT_V1/backups/formal_install_20261228_0012/ 四DB四config源码unit SHA256SUMS
用户权限: 当前root运行, 目录root:root 2770, hatch用户不存在; 无root/hatch冲突但非最小权限
DB: /home/hatch/workspace/NVDA_EXPERIMENT_V1/{V36,V361,V362,V37A}/db.sqlite 各196608B integrity ok
资金: V36/V361/V362 cash20000 equity20000; V37A cash18000 equity18000; positions0 orders0 fills0 trades0 realized0
60秒写入: second_records V36 998->1053 (+55) V361 1000->1055 (+55) V362 snapshotA锁未读->1054 V37A 997->1052 (+55); minute 52->53 四套
行情: NVDA141.83 market_ts1798135200 STALE_OR_MARKET_CLOSED fresh=False, Longbridge quotes+candlesticks READ_ONLY, 禁模拟成交
安全: SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN 四config, fee_buy2.1 fee_sell2.1 round4.2, cooldown0/3/5 J V37A true
未完成: LIVE新鲜连续行情/金叉/模拟成交周一22:25-22:30门禁验证; VM重启自动恢复NOT RUN (/etc跨VM持久性未验证); V362 snapshotA DB锁读失败
明天准备: CONDITIONAL GO, 周一门禁market_ts更新 continuity=OK fresh=True才本地模拟
