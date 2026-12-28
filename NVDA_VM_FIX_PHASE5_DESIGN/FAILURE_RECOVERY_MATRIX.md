# FAILURE_RECOVERY_MATRIX — 故障恢复矩阵（只设计）

## 证据来源与源码行号
supervisor.py:36（flock）、95-124（孤儿 reconcile）、128-159（PDEATHSIG/拉起/退避）、181-201（死亡检测/告警）、224-240（有序停止）；restore_systemd.sh:21-42（flock/boot/GAP）、62-65（case A-D）、81-131（SHA/装 unit/验证）；engine.py:65-71（fresh/DATA_GAP）、92-126（成交条件）；data_gap.py:13-29；market_collector.py:61-66（断线标记）；recovery.log 实测 boot 链与 GAP。

## 故障恢复流程图（文本）
```
故障发生
  -> 谁发现? supervisor轮询 / watchdog 15min / systemd Restart
  -> 冻结写入 (fail-closed: 拒成交, 只记事件)
  -> 身份检查: flock? 孤儿扫描? boot_id变化? 旧进程存活?
  -> DB检查: integrity_check x4, 资金/持仓/幂等键核对
  -> 行情检查: market_ts推进? continuity=OK? DATA_GAP?
  -> 全部通过 -> 按序恢复 collector -> writer -> worker x4
  -> 任一不确定 -> 保持 BLOCKED, 记录, 等人工检查
```

## 矩阵
| # | 场景 | 谁恢复 | 恢复前检查 | 防双 writer | DB 完整性 | 防重复成交 | 缺口记录 | 重启条件 / BLOCKED 条件 |
|---|---|---|---|---|---|---|---|---|
| 1 | VM 回收/重建 | VM 外 watchdog + restore_systemd.sh + systemd | boot_id 变化、unit 丢失、六/七进程全无、9 unit SHA | 新实例 flock；旧 Cell  presumed dead 但未证明，残余风险 NOT VERIFIED | 四库 integrity、资金 20000/20000/20000/18000、历史计数只增 | 幂等键+持仓核对；缺口期无成交 | CELL_REPLACED+GAP data_not_backfilled | 检查全过才启动；DB 异常保持 BLOCKED 人工 |
| 2 | supervisor 退出 | systemd Restart=on-failure；PDEATHSIG 终止子进程 | 孤儿扫描、flock 释放、DB integrity | 新 supervisor flock+孤儿 reconcile 后才拉 writer | 同上 | writer session epoch 递增，旧命令拒绝 | PROCESS_RESTART 事件 | 孤儿清不掉保持 BLOCKED |
| 3 | collector 退出 | supervisor 退避重启（≤30s） | latest 陈旧、continuity | 不涉及 writer | 不写 DB | fresh=false 拒成交 | COLLECTOR_DOWN 告警+DISCONNECT 标记 | 行情 fresh 恢复才允许成交 |
| 4 | 任一 worker 退出 | supervisor 单组件重启 | 该版 heartbeat/DB 状态 | writer 仍唯一 | 该库 integrity | 幂等键防重发；状态经 writer 恢复 | PROCESS_RESTART | 其他三版不受影响继续 |
| 5 | DB 写中途崩溃 | writer 重启后事务回滚检查 | journal/WAL 状态、integrity、半提交检查 | writer 独占打开 | integrity_check+外键/计数核对 | 事务原子性+幂等键 | 崩溃事件+时间戳 | integrity 失败冻结该版 BLOCKED |
| 6 | 持久卷重挂载 | watchdog/restore | 挂载点、卷标识、文件 SHA | 确认单实例后启动 | 四库 integrity | 同上 | GAP 记录 | 卷标识不符保持 BLOCKED |
| 7 | systemd unit 丢失 | restore_systemd.sh 重装 canonical unit | 9 unit SHA 校验 | restore flock 防并发恢复 | 不触碰 DB | 不涉及 | recovery.log | SHA 不符停止并告警，不安装 |
| 8 | watchdog 发现不完整 | restore case A/B/C/D 分工 | 组件计数、service 状态 | supervisor 在则不启动第二个 | 恢复后查四库 | 不补造成交 | case 与结果入日志 | supervisor 在但 service inactive 人工 reconcile |
| 9 | 恢复发现旧进程仍存 | supervisor 孤儿 reconcile | /proc 精确 cmdline+pid+starttime 复核 | 旧进程终止确认后才拉新 writer；清不掉拒绝启动 | 同上 | epoch 递增 | ORPHAN_* 事件 | 无法确认旧 writer 隔离保持 BLOCKED |
| 10 | 行情时间缺口 | collector+engine DATA_GAP 机制 | bars 连续性、market_ts、received_ts | 不涉及 | 记录 data_gap 标记 | 缺口期禁买卖（engine.py:71,92,111） | DATA_GAP 事件，分钟真实缺失 | 真实连续窗口重建才恢复成交 |

## 通用规则
- 不伪造缺失行情、不补造历史成交、不回填分钟记录。
- 停机时间与缺口以 recovery.log GAP + signal_events + second/minute 真实缺失为准。
- 允许重启 worker 的条件：writer 身份确定、四库 integrity ok、行情状态明确（fresh 或明确 stale 禁成交）、幂等状态核对完成。
- 必须保持 BLOCKED 等人工：DB integrity 失败、资金与配置不符、旧 writer 无法隔离、unit SHA 不符、卷标识不符、重复成交嫌疑。

## 已验证 / 未验证 / 风险 / 建议
- 已验证：场景 1/3/4/7/8/10 现有机制有实测日志；孤儿/PDEATHSIG/退避有隔离测试（Phase 2B）。
- 未验证：writer 进程场景（新设计）、真实盘中崩溃恢复、跨 Cell 旧进程存活判定。NOT VERIFIED。
- 风险：VM 替换缺口 HIGH；旧实例 split-brain HIGH；单组件崩溃 LOW-MEDIUM。
- 建议：下一阶段按矩阵逐场景做隔离故障注入测试。

判定：恢复机制设计 PARTIAL PASS；真实盘中与跨 Cell NOT VERIFIED。
