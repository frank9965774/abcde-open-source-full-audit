# NVDA Phase 7.1 独立审计整改报告

只隔离 STAGING。未部署、未迁移、未启动正式 Writer、未接管正式 Worker、未改正式 DB/策略、未连券商。SAFETY_GATE=BLOCKED，watchdog 15 分钟未改。手续费买 $2.10 / 卖 $2.10 / 往返 $4.20。

## 判定
- drop_privileges 身份验证：PASS（STAGING 真实进程证据）
- 长驻降权 Worker 入口：PASS（STAGING supervisor 形态）；正式环境 BLOCKED / NOT DEPLOYED
- 测试可移植性：PASS（无硬编码 home 路径；干净副本完整套件 EXIT=0）
- 真实 IPC 集成：PASS（STAGING UDS + SO_PEERCRED uid+gid）
- 完整套件：33 tests OK，EXIT=0（256.275s，干净副本 /tmp/clean71，NVDA_FORMAL_SUPERVISOR_DIR 定位）
- 正式环境：BLOCKED（源码/配置 SHA 无差异；仅 heartbeat.json/latest.json 自然变化；六进程 PID 1962/2000/2001/2002/2003/2004 未干扰；四库 integrity ok 资金不变持仓订单成交交易 0）
- NOT VERIFIED：跨 Cell、真实 VM 崩溃、真实磁盘满、真实盘中 fresh/成交、真实时长长跑、systemd User=/Group= 正式部署、cgroup/seccomp/Landlock 资源隔离、正式迁移。

## 1 drop_privileges 整改 (staging/common/common.py)
- 清除 ambient capabilities、bounding set 全部 cap、PR_SET_NO_NEW_PRIVS=1（setuid 前）。
- setgroups(预期 supplementary) -> setgid -> setuid。
- verify_identity：getresuid/getresgid 三元组 real/effective/saved 必须全等于目标；supplementary groups 必须精确等于预期；/proc/self/status CapInh/CapPrm/CapEff/CapAmb/CapBnd 全 0；NoNewPrivs=1；seteuid(0)/setuid(0)/setegid(0)/setgid(0) 必须全部 PermissionError（不可恢复 root 探针）。
- 任一无法确认直接 raise PermissionError("BLOCKED ...")；已是目标身份也完整验证，不再静默 no-op；非 root 且身份不符 BLOCK。
- Writer supplementary=[61011,61012,61013,61014]（仅为 socket chgrp），主 uid/gid=61001；Worker groups=[]。
- 证据：test_1 五进程 identity JSON 全量打印于 reports/test_raw_full.log。

## 2 长驻入口 (staging/worker/worker.py, worker_process.py, staging/supervisor/launcher.py)
- 删除一次性 spawn 的 worker_request.py；WorkerClient 每 (root,version) 维护一个长驻 daemon，pid 跨请求稳定（test_2 每版 6 请求同 pid，心跳文件新鲜）。
- daemon 降权后服务控制管道，真实 UDS IPC 到 Writer，outbox 持久化不变；daemon SIGKILL 后下次使用重启新 pid，未确认 TICK 靠 outbox exact resend。
- STAGING supervisor：启动 Writer+四 daemon，校验 /proc Uid 四元组、socket 0660 属组、DB 0600 writer 独占；SIGKILL worker/writer 后自动重启新 pid（test_3）。
- 正式部署仍需 systemd User=/Group= 或等效不可逆降权启动器：BLOCKED / NOT DEPLOYED，未伪造。

## 3 可移植性 (tests/formal_source.py)
- 删除全部 /home/hatch 硬编码（test_5 全树扫描 PASS）。
- 正式 Engine 定位：$NVDA_FORMAL_SUPERVISOR_DIR -> 相对 ../../NVDA_EXPERIMENT_V1/supervisor -> formal_source_snapshot；找不到 BLOCK。
- formal_source_manifest 记录 supervisor 全部 .py SHA256（engine.py 8ea5184f...，见日志 FORMAL_SOURCE_MANIFEST）。
- 干净副本完整套件：cp -a 到 /tmp/clean71 后 `NVDA_FORMAL_SUPERVISOR_DIR=... timeout 1500 python3 -u -m unittest -v tests.test_phase7_1 tests.test_phase7 tests.test_phase6_regression` -> Ran 33 tests OK EXIT=0。不是补跑单测。
- Phase7 初次失败+补跑日志保留 reports/phase7_initial_failure_and_rerun.log；本轮完整日志 reports/test_raw_full.log。

## 4 真实 IPC
- 四 daemon 真实 UDS、SO_PEERCRED：Writer 同时校验 peer uid 与 peer gid（新增 PEER_GID_VERSION_BINDING）；错误 uid/错误 gid/root peer 均拒绝（test_4）；冒充 100/100 拒绝（Phase7 B）。
- ACK 丢失+Worker SIGKILL+Writer 重启 exact TICK 100/100（D）；Writer 重启 exact 100/100（E）；双崩溃 25/25（F）；一订单一成交一次资金变化、原结果一致。
- 身份隔离 A 4/4；完整策略回归 G diff=0（合成）；备份恢复 H 4/4；合成长跑 I 1560 events（真实时长/行情 NOT VERIFIED）。

## 修改文件
- staging/common/common.py（drop_privileges/verify_identity/identity_evidence）
- staging/writer/writer.py（drop_privileges+supplementary、peer_gid 校验、READY identity）
- staging/worker/worker.py（长驻 daemon 客户端，删 one-shot spawn）
- staging/worker/worker_process.py（daemon 模式+心跳+identity）
- staging/worker/worker_request.py（删除）
- staging/supervisor/launcher.py（新增 STAGING supervisor）
- tests/formal_source.py（新增）、tests/test_phase7_1.py（新增 6 tests）
- tests/test_phase7.py、tests/test_phase6_regression.py（去硬编码）
- DIFF_PHASE7_1.patch 全量差异。

## 未解决问题
- 正式 systemd 身份部署、跨 Cell 锁/split-brain、真实盘中、真实 VM 崩溃、真实磁盘满、长时真实运行、cgroup/seccomp/Landlock：NOT VERIFIED / BLOCKED。
- Root 启动器本身可绕 DAC；生产必须 systemd 降权单元，STAGING supervisor 不得直接上正式。
- ResourceWarning 未关闭管道文件（测试 harness）不影响判定，后续可清理。

完成后停止，等待 ChatGPT 独立复审。绝不自行安装正式版。
