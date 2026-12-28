# GID身份验证
- Writer入口: SO_PEERCRED取uid+gid，process()同时校验peer_uid与peer_gid版本绑定，错误GID拒绝 PEER_GID_VERSION_BINDING。PASS
- Worker heartbeat.json含gid，writer_heartbeat.json含gid。字段存在 PASS
- Supervisor _check_health: healthy=alive and age<=3 and hb.pid==info.pid and hb.uid==exp_uid。未校验hb.gid、未读/proc/PID/status、未校验ppid。registry gid为期望常量直接写入status，非实测比对。FAIL/PARTIAL
- drop_privileges(7.1): real/effective/saved UID/GID+groups+capabilities全验，PASS（STAGING证据）
- 正式进程: 六进程UID/GID均为0/0（/proc实测），无身份隔离，正式部署BLOCKED。
判定: STAGING数据面PASS，Supervisor监控面PARTIAL，正式BLOCKED。
建议: _check_health增加hb.gid==exp_gid且hb.ppid==supervisor pid，spawn前删除旧heartbeat，取消或缩短3秒宽限。
