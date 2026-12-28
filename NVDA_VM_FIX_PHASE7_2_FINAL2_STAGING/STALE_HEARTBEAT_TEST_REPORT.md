# 旧心跳与启动宽限报告 (FINAL2)
边界: 仅 STAGING 修改; 正式只读; 未部署/迁移/启动正式 Writer/接管正式 Worker;
未连接券商; SAFETY_GATE=BLOCKED; watchdog 15 分钟未改; 手续费买 $2.10/卖 $2.10/往返 $4.20。
合成/加速测试不等于真实盘中验证。正式部署 BLOCKED / NOT DEPLOYED。

- 每 spawn 新 uuid generation_id 经环境注入, 心跳绑定 generation/PID/UID/GID/PPID/start_ticks/boot_id。
- 死进程旧心跳: spawn 前原子改名 heartbeat.stale.<ms> 隔离 (上一轮 test_6 四版预置旧心跳全隔离 PASS)。
- 活进程心跳 (本轮修复): PID 存活且 /proc start_ticks 与心跳一致 => 保留文件,
  spawn BLOCKED 拒绝重复 Worker (test_15 PASS; 修复前 FAIL 已保留)。
- 无 3 秒无条件 HEALTHY: SUPERVISOR_READY 仅全部身份心跳验证后打印, 20 秒未过 BLOCKED;
  宽限内无心跳保持 UNHEALTHY/STARTING 语义且暂停新 TICK (test_09 PASS)。
- Supervisor 重启不误认旧心跳: 新 generation + 隔离 + start_ticks/boot_id 校验 (test_06/07/08/12 PASS)。
判定: PASS (STAGING)。真实 VM 崩溃后心跳行为 NOT VERIFIED。
