# NVDA PHASE 2B — PRODUCTION DEPLOYMENT REPORT

时间：2026-12-28 06:53–07:03 北京时间（2026-12-27 22:53–23:03 UTC）
结论：**部署验收 A–I 全部 PASS；总体 PARTIAL PASS**（cell 替换自动恢复、真实开盘行情仍 NOT VERIFIED，见末尾）
安全边界：SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN。只本地模拟，未连接券商下单接口，未改策略/资金/手续费/DB 结构，未删 journal，未启用 WAL（journal_mode 仍 delete）。

## 1. 部署前检查 PASS
- 六进程各 1：supervisor2399 collector2437 V36=2438 V361=2439 V362=2440 V37A=2441，systemd enabled+active。
- 四 DB integrity ok，资金 20000/20000/20000/18000，持仓0、trades0、sim_orders0、sim_fills0。
- 正式 supervisor SHA `96d65f38a7195b3ed41408b0aa60be75de1c59f812b3cfeacb9abccf65ef1037`
- 正式 unit（launch 与 /etc 一致）SHA `672f6a9ce25426ed2f3c358cab1361cfa4dc5d48bfd9b35a4fcdaba5cf8ffa01`
- 修复版 supervisor SHA `71915b6cc7bbacf1740cadbcc4ffa7e63d3fa0878e76e32fe5ef2787db678074`，与批准值一致。
- 修复版 unit SHA `1f344f8f79cfb022e8a554cd9e80ccf636e592c55e05f8cb64b07121b3e899b6`，含 KillMode=control-group、Restart=on-failure、RestartPreventExitStatus=75、WantedBy=default.target。
- restore 脚本 SHA（部署前）`dfd9a184ea4536b4bd3475748f11e9b7569e6e0e939503545e7d65cbd0b106e9`，SHA 清单含旧 unit SHA。

## 2. 备份 PASS
目录 `NVDA_EXPERIMENT_V1/backups/phase2b_deploy_pre_20261227_225301/`：正式 supervisor.py、launch unit、/etc unit、restore_systemd.sh、SHA256 清单、四 DB 一致性备份（SQLite backup API，逐个 integrity ok）、部署脚本、SHA256SUMS.txt。核验通过后才部署。回滚方案预置于部署脚本（停服务→恢复备份 supervisor/unit/restore→daemon-reload→enable→start→验六进程各1；不回滚 DB 以免丢失历史记录），本轮未触发。

## 3. 正式部署 PASS
部署全程持有 restore 锁，15 分钟 watchdog 无法中途干扰。先 systemctl stop 旧版并确认六组件全 0（无新旧重叠、无第二 Supervisor），再安装修复版 supervisor 与 unit（launch 持久源 + /etc），restore 脚本 SHA 清单仅更新 nvda-experiment.service 一行（旧 672f6a9c…→新 1f344f8f…，restore 新 SHA `184376da1ec83ea3c2d4aa37f1f6469f0e2034b57ef5a212a7c55ef66dbd04e8`），daemon-reload、enable、start。
注：修复版 unit 内含 Phase2B 候选阶段注释（"NOT deployed" 字样），为保持已审查文件 SHA 原样部署，未改一字；该注释不影响 systemd 行为。
部署后实跑 restore 脚本验证：Case D 幂等，9/9 unit SHA OK，PID 不变，EXIT=0，watchdog 后续恢复将使用新 unit。

## 4. 正式环境验收 A–I
- A 六进程严格各一：PASS（supervisor3735 collector3736 V36=3737 V361=3738 V362=3739 V37A=3740；systemd 显示 Restart=on-failure、RestartPreventExitStatus=75、KillMode=control-group、active/running）。
- B SIGTERM 有序清理：PASS。对 MainPID 3735 发 SIGTERM，1.41s 后六组件全 0；服务 inactive/dead、Result=success、NRestarts=0，干净退出未被自动重启（on-failure 语义正确）。随后手动 start 恢复六进程各一（3758–3763）。
- C SIGKILL Supervisor：PASS。对 MainPID 3758 发 SIGKILL。
- D 五子进程清零：PASS。0.1s 时 collector/V36/V361/V362/V37A 全部为 0，零孤儿（PDEATHSIG + control-group 真实 systemd 环境实证）。
- E systemd 自动启动新 Supervisor：PASS。5.39s 后新 MainPID 3772（旧 3758），NRestarts=1。
- F Collector 与四 Worker 各一：PASS（3773/3774/3775/3776/3777），全程 0.1s 采样未出现任何组件 count>1。
- G 四 DB 完整性：PASS。SIGKILL 恢复后及观察结束 integrity 均 ok，journal_mode 仍 delete。
- H 资金/持仓/历史不变：PASS。account 四套与部署前逐项一致（20000/20000/20000/18000，cash 不变，realized 0），positions/trades/sim_orders/sim_fills 均为 0 未变；signal_events 每套 +2 为重启 PROCESS_RESTART 追加事件，历史只追加未覆盖。
- I 连续观察 10 分钟：PASS。22:53:13–23:03:13 UTC 每 30s 采样六组件恒各 1、PID 不变（3772–3777）；second_records 增长 V36 +555、V361 +556、V362 +556、V37A +556，minute_records 215→225。

## 5. 固定配置核对
V3.6 $20,000 / V3.6.1 $20,000 / V3.6.2 $20,000 / V3.7-A $18,000；买入 $2.10、卖出 $2.10、往返 $4.20；策略参数未改。

## 6. NOT VERIFIED（不得冒充 PASS）
- VM/cell 替换后自动恢复：本轮未发生 cell 替换，仍靠 15 分钟 watchdog + restore 脚本，空窗风险未消除。NOT VERIFIED。
- 真实开盘行情驱动模拟成交：休市（141.83 STALE_OR_MARKET_CLOSED、fresh=false），0 笔成交，未伪造。NOT VERIFIED，等今晚 22:15–22:30 门禁。
- 滑点实测：NOT VERIFIED。

## 7. 证据
- 部署日志 `NVDA_EXPERIMENT_V1/audit_logs/phase2b_deploy_20261227_225301.log`
- 结果 JSON `NVDA_EXPERIMENT_V1/audit_logs/phase2b_deploy_20261227_225301.json`
- 备份 `NVDA_EXPERIMENT_V1/backups/phase2b_deploy_pre_20261227_225301/`
- 正式 supervisor.py 现 SHA `71915b6cc7bbacf1740cadbcc4ffa7e63d3fa0878e76e32fe5ef2787db678074`（与隔离审查版逐字一致）
- 正式 unit 现 SHA `1f344f8f79cfb022e8a554cd9e80ccf636e592c55e05f8cb64b07121b3e899b6`（launch 与 /etc 一致）

部署结束，停止，等待 Frank 审查。不自动进入下一阶段。
