# 心跳身份测试报告

命令：`timeout 300 python3 -u -m unittest -v tests.test_phase7_2_final`，8 tests OK，EXIT=0，原始日志 reports/test_phase7_2_final_raw.log。完整套件见 FULL_TEST_REPORT.md。

| 场景 | 结果 | 证据 |
|---|---|---|
| 身份全正确 | 接受，reasons=[] | test_1 |
| 错误 GID（心跳 gid=99999） | 拒绝 hb_gid_mismatch | test_2 |
| 错误 GID（/proc egid=99999） | 拒绝 proc_gid_mismatch | test_2 |
| 错误 PPID（心跳 ppid=222） | 拒绝 hb_ppid_mismatch | test_3 |
| 错误 PPID（/proc ppid=222） | 拒绝 proc_ppid_mismatch | test_3 |
| 篡改真实心跳 GID（SIGSTOP 后改文件） | V36 UNHEALTHY reasons=[hb_gid_mismatch 99999!=61011]，其他三版 HEALTHY 且可正常 TICK | test_7 |
| 心跳恢复正确（SIGCONT 后 Worker 重写） | HEALTHY，pause 清除，新 TICK ok | test_7 |

校验字段：心跳 PID/UID/GID/PPID/generation_id/proc_start_ticks/boot_id/version/新鲜度 + 实测 /proc PPid、real/effective Uid/Gid、start_ticks。任意不一致/缺失/不可读 => UNHEALTHY + 暂停该版本新 TICK；Writer 异常暂停全部；健康版本不受单版本异常影响。
判定：PASS（STAGING，合成 tick）；正式部署 BLOCKED。
