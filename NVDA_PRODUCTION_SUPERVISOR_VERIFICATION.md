# NVDA PRODUCTION SUPERVISOR VERIFICATION

只读代码审计 + 独立隔离测试。正式系统未修改、未终止任何正式进程、未改正式 DB、未删 journal、未重置资金。SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN。资金 20000/20000/20000/18000，费 2.10/2.10/4.20（config 核对）。

## 正式源码

- `NVDA_EXPERIMENT_V1/supervisor/supervisor.py` SHA256 `96d65f38a7195b3ed41408b0aa60be75de1c59f812b3cfeacb9abccf65ef1037`（审计前后一致）
- `NVDA_EXPERIMENT_V1/launch/restore_systemd.sh` SHA256 `dfd9a184ea4536b4bd3475748f11e9b7569e6e0e939503545e7d65cbd0b106e9`（未改）

## 代码审计（函数/行）

- flock 单实例：L12-15 `fcntl.flock(LOCK_EX|LOCK_NB)`，失败打印 SUPERVISOR_ALREADY_RUNNING 并 `sys.exit(0)`。注意退出码 0（非错误码），systemd Restart=always 下若锁被占会以成功退出被反复拉起——设计弱点，PARTIAL。
- 启动：L30-31 cmd_for（collector=market_collector.py，worker=worker.py <name>）；L38-52 start() Popen cwd=root close_fds，失败告警+退避排程；L56-57 启动 collector+四 Worker。
- 退出检测：L63-74 主循环每 1s poll()，退出清理 pid、restarts+1、delay=min(30,2**min(restarts,5))（2/4/8/16/30/30…），到期 start。collector 退出额外告警禁模拟成交 L72。
- 退避上限 30s：L46、L70。缺陷：restarts 永不重置，长期运行后任何单次退出都等满 30s。
- 重复防护：flock 只防第二个 Supervisor；Supervisor 本身不查已有 collector/worker 进程，启动即无条件 start 全部 5 个（L56-57）。孤儿子进程存在时会重复（隔离测试 F 实证）。
- 健康检查 L76-102：heartbeat/DB mtime/latest 只告警不盲重启；DB 只读连接。无 DB 时告警不崩溃（隔离环境实证）。
- 停止 L104-117：SIGTERM 后有序 terminate workers→collector，10s 超时 SIGKILL，释放 flock。
- systemd 恢复设计：unit Restart=always RestartSec=5 WantedBy=default.target，未设 KillMode（默认 control-group，理论上主进程退出时 systemd 清理同 cgroup 子进程后重启）。guest minimal systemd 是否真按此执行 NOT VERIFIED。

## 隔离测试（正式 Supervisor 源码复制 + fake collector/worker，/tmp/nvda_sup_iso）

命令：`python3 /tmp/test_prod_supervisor.py`（测试脚本清理 pkill 匹配到自身命令行被 SIGKILL，输出已完整，cleanup remaining=0；正式进程 PID 全程不变 1921/1930/1931/1932/2370/1934）

- A 正常启动六进程 PASS：sup11425 collector11426 V36=11427 V361=11428 V362=11429 V37A=11430 全存活
- E2 第二 Supervisor PASS（行为）：rc=0 SUPERVISOR_ALREADY_RUNNING，count=1
- B 终止 Collector PASS：11426→11435，2.2s 恢复，count=1
- C 分别终止四 Worker PASS：V36 2.8s、V361/V362/V37A 各 3.0s 恢复，count 各=1
- D 连续终止 V36 退避 PASS：恢复 5.0s→9.0s→17.0s（delay 4/8/16 + poll），指数退避实证；30s 上限由代码 L70 min(30,...) 保证，未实测到顶（需再杀 2 次约 50s）PARTIAL
- E 重复进程 PASS（正常路径）：五组件 count 各=1
- F 终止 Supervisor：SIGKILL 后五子进程全部成孤儿存活；直接重拉 Supervisor 后五组件 count 各=2（重复！）。即 Supervisor 自身无孤儿 reconcile，systemd 恢复正确性完全依赖 KillMode=control-group 真实清理子进程——本轮未在正式 systemd 实测，NOT VERIFIED，且为明确风险。

## 恢复脚本审计（未改）

- SHA 覆盖 9/9 unit，校验在安装前，失败 exit2 不安装 PASS（代码+上轮隔离测试）
- 失败非零退出、restore_failed 记录、restore_done 仅全成功后写 PASS
- 恢复锁 flock fd9，run_systemctl 关闭 fd 不泄漏 PASS
- 组件匹配锚定 $ROOT 全路径 + $ 结尾，V36 不误匹配 V361/V362 PASS；其他 checkout 路径不同不误匹配，但同路径第二套无法区分（靠 flock+duplicate 检查 exit4）
- 不直启 collector/worker、不启第二 Supervisor（supervisor 在而 service inactive exit7）PASS
- 弱点：count_of 用 pgrep -f 正则，ROOT 含正则元字符时可能误匹配（当前路径无）；pgrep 匹配自身脚本命令行风险由 $ 锚定缓解

## 结论

PARTIAL PASS。单组件恢复/退避/flock/恢复脚本 PASS；Supervisor 强杀后孤儿重复风险实证存在，systemd cgroup 清理 NOT VERIFIED；flock 拒绝退出码 0、restarts 永不重置为设计弱点。正式环境未被触碰（PID/SHA/资金/费不变，service enabled+active）。停等 Frank 审查，不进下一阶段。
