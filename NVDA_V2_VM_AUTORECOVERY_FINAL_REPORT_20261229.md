# NVDA V2 VM自动恢复加固报告 2026-12-29

结论：故障注入恢复 PASS；guest开机自恢复 NOT VERIFIED（靠VM外cron，恢复延迟上限约5分钟+脚本约6秒）。

## 平台调查
- /etc/systemd/system在cell替换后丢失（多次实证），workspace持久。guest内无持久化启动脚本证据。
- VM外watchdog：Muse cron调度在cell外，定义不随cell丢失（watchdog多次在替换后触发恢复为证）。已更新 nvda-v2-first-execution-monitor（每5分钟）第一步运行 autorecover.sh。

## 实现 ~/workspace/NVDA_V2_UNIFIED/launch/autorecover.sh
flock防重；boot_id对比识别CELL_REPLACED；健康检查（两服务active+/etc单元存在+双心跳<30s+PID存活）健康no_action；
不健康先对账（Demo真实持仓/未完成订单/runner held/本地OPEN/channel=lb_papertrading），不一致exit75 BLOCK不启动不下单；
collector缺失才恢复experiment层；旧四版entries_disabled逐版校验；unit源SHA256校验后重装enable启动（ExecStartPre二次对账，RestartPreventExitStatus=75）；
恢复后验证心跳/held。脚本本身不下单；processed持久化防重复买入。

## 故障注入实测（2026-12-29 13:54 CST）
- BLOCK注入：伪造runner held=0（临时state，未动真实state）→ RECONCILE broker=541 runner_held=0 local_open=541 → exit75。PASS
- 服务丢失注入：stop executor+runner、删除/etc两单元、daemon-reload（进程0、单元不存在）→ autorecover 6.0秒恢复：UNHEALTHY→RECONCILE_OK→RECOVERED，rc=0。
- 恢复后：两服务active+enabled，新PID executor15114/runner15119，心跳age0.3s，pos541，regime UPTREND s3/s5=true cycle_ok=false。
- 防重复买入：processed恢复前后均为 [V2U-BUY-1798523376-LAUNCH]，held541不变，Demo持仓541未完成订单0，无新订单。PASS
- TP+0.15%/SL-0.25%/90分钟/预收盘：config未改（78000 cap），executor每秒tick监控恢复；VM中断期间不监控，如实标注。
- 旧四版entries_disabled=true保持。未启动Mirror/Shadow，未改策略参数。

## 限制
- 真实cell替换未在本轮发生，注入模拟的是服务+单元丢失；boot_id变化路径代码已备、待真实替换验证。
- 恢复延迟：cron间隔5分钟内不监控TP/SL，极端行情可能错过止损价；独立持久VM仍是根治方案。
- 对账依赖Longbridge GET可用；接口失败exit75 BLOCK（宁停不乱买）。
