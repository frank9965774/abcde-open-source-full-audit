# NVDA SYSTEM RECOVERY V1.4 报告
时间: 2026-12-28 00:48-00:58 Asia/Shanghai (16:48-16:58 UTC)
结论: PARTIAL PASS（恢复与10分钟连续记录 PASS；LIVE真实行情/成交 NOT RUN 休市；VM整机重启自动恢复 NOT RUN 未做破坏性测试）
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN，未连接任何券商下单接口，未伪造行情/成交。

## 1. 恢复前状态
- nvda-experiment.service: Unit could not be found；/etc/systemd/system/nvda* 不存在（VM重启/替换丢失）
- Supervisor/Collector/V36/V361/V362/V37A: 全部未运行
- 四DB完好: second 2555/2557/2556/2555, minute 82, trades 0, integrity ok, 各380928B

## 2. 源文件逐个核对（launch/ 唯一可信源）
9个unit + watchdog.sh 逐个 cat 核对内容/SHA256/ExecStart/WorkingDirectory/User/环境/代理:
- nvda-experiment.service SHA 43fc1b5a... ExecStart=/usr/bin/python3 .../supervisor/supervisor.py WorkingDirectory=/home/hatch/workspace/NVDA_EXPERIMENT_V1 无User=（root运行，与文件root:root属主一致）代理 https_proxy=http://hatch-egress-proxy:3128 等4项 + SSL_CERT_FILE=/run/hatch/egress-tls/ca-bundle.pem Restart=always
- nvda-preopen-0915/0920/0925/0929.service SHA 07d2d947/cf37e8f8/f3837a65/d9ae6376 ExecStart=daily_preopen.py health/warmup/e2e/ready 同WorkingDirectory/代理/CA
- nvda-preopen-0915/0920/0925/0929.timer SHA 868a5d4b/f9ae8583/62139148/4ad02f7d OnCalendar=Mon..Fri 09:15/09:20/09:25/09:29 America/New_York
- watchdog.sh SHA 2f6b8487... 检查supervisor.pid存活否则alert+start.sh
- DB路径不在unit内，由各版本config/engine决定: NVDA_EXPERIMENT_V1/{V36,V361,V362,V37A}/db.sqlite；config核对 budget 20000/20000/20000/18000, fee_buy_usd=2.1, fee_sell_usd=2.1, broker_orders=FORBIDDEN；engine断言 safety_gate=BLOCKED 且手续费2.10+2.10=4.20

## 3. 恢复执行证据
新增幂等恢复脚本 launch/restore_systemd.sh SHA 5efd35ac005270cb6cf3bb074da2a8d42fa0ee415d8db23c3258742ffca95c84
（内嵌9个unit SHA256清单，校验失败中止不安装；cmp相同不重复安装；已active不重启）
实际输出:
SHA256 verified: 9/9 unit sources OK
installed 9个unit到 /etc/systemd/system/
daemon-reload; enable nvda-experiment.service + 4 timers（symlink已创建）
started nvda-experiment.service; is-enabled: enabled is-active: active
list-timers: 下次 Mon 2026-12-28 14:15/14:20/14:25/14:29 UTC (=09:15/09:20/09:25/09:29 ET)
list-unit-files: nvda-experiment.service enabled, 4 timer enabled, 4 preopen service static, 共9个
未重新开发Supervisor，未改策略/参数/手续费，未删/建替代DB，未清历史，未重置资金。

## 4. 进程状态（恢复后及10分钟内不变，无重复启动）
Supervisor PID2266, Collector PID2276, V36=2277, V361=2278, V362=2279, V37A=2280
10分钟每分钟采样PID集合完全一致，无Worker反复退出，无重复进程。

## 5. 连续10分钟观察 (16:48:28→16:58:28 UTC, 每60秒采样)
second_records: V36 2567→3125 (+558), V361 2569→3127 (+558), V362 2568→3123 (+555), V37A 2567→3123 (+556)
minute_records: 四套 83→93 (各+10)
trades/sim_orders/sim_fills/positions: 四套全程0（休市陈旧行情禁止模拟成交，未伪造）
integrity_check: 四套每分钟采样全部 ok；只读采样无锁冲突报错，写入持续
Collector: latest.json received_ts持续更新, price141.83, continuity=STALE_OR_MARKET_CLOSED, fresh=false
四套heartbeat: fresh=false, equity 20000/20000/20000/18000, pos_qty=0, K69.3144 D57.6389 J92.6655（陈旧）
四DB独立文件独立计数，互不影响。

## 6. 资金核对
account(initial,cash,realized): V36/V361/V362=(20000,20000,0), V37A=(18000,18000,0)，全程不变。
手续费配置 buy $2.10 / sell $2.10 / 往返 $4.20，未改。

## 7. SHA256
supervisor.py 96d65f38a7195b3ed41408b0aa60be75de1c59f812b3cfeacb9abccf65ef1037
engine.py 8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6
restore_systemd.sh 5efd35ac005270cb6cf3bb074da2a8d42fa0ee415d8db23c3258742ffca95c84
lab4.py a0b9634d88b88a8a6f13f5d1120f9de400014b4882ac0e041097ee599f263fe1（V1.3保留未改）

## 8. 跨VM持久恢复机制实施情况
- 工作区 launch/ 为唯一可信unit源，9个unit SHA256清单内嵌恢复脚本，校验后才安装: 已实施并实跑 PASS
- 幂等安装恢复脚本 launch/restore_systemd.sh: 已实施（本次恢复即用它完成）
- VM外Muse定时检查: cron nvda-experiment-watchdog 每15分钟 enabled（下次00:56 CST起），本轮已更新其指令为运行restore_systemd.sh+恢复后查DB integrity/资金/历史/秒级新增，异常报告frank
- 未声称VM外恢复已真实验证: VM整机重启/替换后watchdog自动恢复 NOT RUN（本次是人工授权触发恢复脚本；watchdog在下一次VM丢失时是否自动拉起，需真实事件验证，不做破坏性重启测试）
- /etc/systemd 跨VM替换仍会丢失（已多次复现），靠workspace源+watchdog重装，属已知限制

## 9. 学习实验室保护
lab4.py及V1.3测试结果保留未改；未训练模型，未启用定时学习，未部署候选策略。

## 10. 未完成/NOT RUN
- LIVE fresh行情/信号/本地模拟成交: NOT RUN（休市，周一22:25-22:30门禁验证）
- VM整机重启后systemd/watchdog自动恢复: NOT RUN（禁止破坏性测试）
- spread/滑点实测: NOT RUN
- 真实成交复盘/ML/候选结论: NOT RUN（0成交 INSUFFICIENT_DATA）
完成后停止进一步开发，等待Frank验收。四套持续运行不停止。
