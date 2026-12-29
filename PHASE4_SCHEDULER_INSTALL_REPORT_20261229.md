# PHASE4 RTH 采集排程安装报告

安装时间：2026-12-29 12:24 CST（2026-12-28 23:24 EST）。授权范围：仅行情采集，无交易授权。未下任何订单，未改正式文件/数据库/资金，未重启正式六进程。

## 已安装的外部触发器（Muse cron，VM 外调度）

| 任务 ID | 排程 | 时区 | 下次运行 |
|---|---|---|---|
| phase4-rth-collector-start | 周一至周五 09:25 ET 启动采集 | America/New_York | 2026-12-29 09:25 EST（22:25 CST） |
| phase4-rth-collector-guard | 每15分钟守护：RTH窗口内心跳过期/进程不存在则重启，窗口外静默 | America/New_York | 安装后约2分钟起周期检查 |
| phase4-rth-daily-report | 周一至周五 16:10 ET 每日完整性报告 | America/New_York | 2026-12-29 16:10 EST |

时区使用 IANA America/New_York，自动处理夏令时（EST/EDT 切换由调度器按时区规则计算）。

## 独立性核查（如实说明）

- Muse cron 调度器运行在 VM/cell 之外：已有证据是 VM 多次被替换后，15分钟 watchdog cron 仍能触发并恢复六进程。触发器本身不依赖 guest 内的 systemd unit（unit 会随 cell 替换丢失，cron 定义不会）。
- 但采集进程本身运行在 VM 内：cell 替换会杀掉采集进程，守护 cron 最迟15分钟内发现心跳过期并重新启动，CSV append 续写，中断期间样本缺失、如实计入缺口率，不回填不伪造。
- 因此：**触发与恢复机制独立于 VM，但不能保证零缺口**；单日缺口率可能因 cell 替换超过5%，届时该日不计完整日，顺延采集。不得宣称已解决 VM 替换问题。

## 防重复 / append / 心跳 / 异常记录（已实测）

- `start_collector.sh`：flock 独占锁，重复启动直接跳过。实测：持锁状态下运行输出 `ALREADY_RUNNING`，lifecycle 日志记录 `ALREADY_RUNNING skip duplicate start`。
- CSV append 续写：`collect_rth.py` 以 append 模式打开 rth_quotes.csv，重启不覆盖；现有12条夜盘验证样本保留，错误行0。
- 心跳：启动器每30秒写 collector_heartbeat.json（pid/heartbeat_utc/csv_lines）；守护以90秒新鲜度判定。
- 生命周期：collector_lifecycle.log 记录 START/EXIT(rc)/ALREADY_RUNNING，含 UTC 与 ET 时间；采集器异常退出 rc 如实记录。
- 每日报告：daily_report.py 已实测运行，生成 PHASE4_DAILY_COLLECTION_STATUS.md（样本数/时段/缺口率/spread/quote_age/覆盖率/重复/倒退/错误/SHA256）。

## 采集参数

- 09:25 ET 启动，09:30–16:00 ET 每5秒只读 GET quotes+depth（LV1 顶档1档，如实记录不推算订单簿），预期约4320样本/日。
- 至少5个完整RTH交易日（样本>=4000且缺口率<5%计1日；12-31半日单独标记不计完整日），OPEN/REGULAR/MIDDAY/CLOSE 各时段样本门槛见 COLLECTION_PLAN.md。
- 节假日无行情如实记录，不伪造。

## 正式环境对照

- 正式 engine.py SHA256 安装前后一致：8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6
- entry_engine_v2.py SHA256 一致：f6ef0a904751baa43ac059730b03b6d95fc5e31f16f5c0f42d538ce2faf8be89
- 正式六进程安装前后 PID 不变：1852/1890/1891/1892/1893/1900 均运行，未重启未干扰。

## 未验证项

- 首场 RTH 采集尚未运行（今晚22:25 CST首次触发），RTH样本仍为0。
- VM 替换后守护恢复采集的实际缺口时长未实测（机制与 watchdog 恢复六进程相同，采集侧待首场验证）。
- 5个完整日达成前，Phase4 结论保持 INSUFFICIENT DATA，不部署。
