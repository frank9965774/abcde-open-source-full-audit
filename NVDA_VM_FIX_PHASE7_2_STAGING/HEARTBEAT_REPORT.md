# 心跳失效测试报告
- Worker/Writer 每 0.5 秒独立心跳（pid/ppid/uid/gid/ts/requests）。
- Supervisor 验证 ts 年龄、heartbeat_pid==registry pid、uid 绑定。
- SIGSTOP V36（进程存活、心跳停止）：>3 秒标记 UNHEALTHY alive=True，
  其他三版 HEALTHY 且可继续交易；SIGCONT 后恢复 HEALTHY、暂停清除、
  新 TICK 成功。证据：reports/test_raw_full.log test_3。
- Writer 心跳异常：暂停全部版本新 TICK；TICK 先持久化 Outbox，
  恢复后 exact 原始 TICK 先行恢复，不丢事件、不重复成交。
