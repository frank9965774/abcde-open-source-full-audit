# 心跳身份故障注入报告 (FINAL2)
边界: 仅 STAGING 修改; 正式只读; 未部署/迁移/启动正式 Writer/接管正式 Worker;
未连接券商; SAFETY_GATE=BLOCKED; watchdog 15 分钟未改; 手续费买 $2.10/卖 $2.10/往返 $4.20。
合成/加速测试不等于真实盘中验证。正式部署 BLOCKED / NOT DEPLOYED。

校验字段: PID/UID/GID/PPID/进程启动时间(start_ticks)/心跳时间戳/generation ID/boot_id/version。
身份来源: 实测 /proc/PID/status (PPid, real/effective Uid/Gid) + /proc/PID/stat start_ticks,
与心跳文件、spawn 注册表三方交叉; 心跳 vs /proc 直接比对。任意不一致/缺失/不可读
=> UNHEALTHY + 暂停该版本新 TICK; Writer 异常全局暂停; 健康版本不受单版本异常影响。
| 项目 | 判定 | 证据 |
|---|---|---|
| 1 错误 UID | PASS | hb+proc 均拒绝 |
| 2 错误 GID | PASS | hb+proc 均拒绝 |
| 3 错误 PPID | PASS | hb+proc 均拒绝 |
| 4 错误 PID | PASS | hb+proc 均拒绝 |
| 5 启动时间不匹配 | PASS | start_ticks 拒绝 |
| 6 旧 generation | PASS | 拒绝 |
| 7 旧心跳 | PASS | 陈旧+boot 不符拒绝; 缺失/不可读拒绝; 活心跳保留+BLOCKED |
| 8 PID 复用模拟 | PASS | 同 PID start_ticks 不符拒绝 |
| 9 宽限无心跳 | PASS | 不判 HEALTHY |
| 10 正确新鲜心跳 | PASS | 全 HEALTHY 且 TICK ok |
| 11 单 Worker 异常 | PASS | V362 UNHEALTHY 暂停, 其他三 HEALTHY 且可 TICK |
| 12 Supervisor 重启 Outbox | PASS | 原始请求 duplicate=True 不重复 |
| 13 ACK 丢失 | PASS | 一订单一成交一持仓资金只变一次 |
| 14 Worker 重启 | PASS | 新 PID restarts=1, worker=4 writer=1, 旧 PID 不存在, 无孤儿 |
修复前: reports/final2_prefix_failure.log (14 tests, 1 failure, EXIT=1)。
修复后: reports/final2_postfix.log (14 tests OK, EXIT=0)。
完整套件: reports/test_raw_full.log (61 tests OK, EXIT=0, 干净副本)。
