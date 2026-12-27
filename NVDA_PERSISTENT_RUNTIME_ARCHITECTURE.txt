# NVDA PERSISTENT RUNTIME SOLUTION — PHASE 1 架构方案

日期：2026-12-28（Asia/Shanghai）｜阶段：只调查设计，不安装、不重启、不改代码、不改数据库
安全：SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN，只允许 Longbridge 只读行情+本地模拟
四套不变：V3.6 $20,000 / V3.6.1 $20,000 冷却3分钟 / V3.6.2 $20,000 冷却5分钟 / V3.7-A $18,000 J提前退出
手续费：买入$2.10 卖出$2.10 往返$4.20

## 1. 平台能力证据（~/docs 官方文档）

| 能力 | 结论 | 标记 | 证据 |
|---|---|---|---|
| persistent process 官方机制 | 文档无此机制；只有 cron/hook/systemd 三类 | CONFIRMED（文档范围内不存在） | ~/docs/chat/scheduling-and-watching.md「Choose the mechanism」只列 Crons/Hooks/systemd |
| startup hook / startup task | 文档无此机制 | CONFIRMED（文档范围内不存在） | 全 ~/docs grep startup 仅 client-surfaces 的 Mac/Windows app「Run on startup」，与 guest 无关 |
| saved recovery job | 真实存在：saved job（cron）作为恢复手段 | CONFIRMED | 同文档「Use the supported startup path. If a saved recovery job is needed, keep it bounded…Its interval provides another attempt, not a recovery deadline.」 |
| runtime 自动恢复范围 | 只恢复 saved jobs/subagents/crons/artifacts/resumable agent work；自定义程序必须自备 startup path | CONFIRMED | 「The runtime manages recovery for saved jobs, subagents, crons, artifacts and resumable agent work. Custom programs need a startup path…」 |
| 新 cell 创建后自动执行自定义程序 | 无官方保证；持久 unit 文件+Restart 本身不构成恢复路径 | CONFIRMED | 「Persistent unit files and Restart settings alone do not establish that path.」 |
| 长期后台进程 | guest 有 systemd，可监督需常驻的 collector/本地服务；但 boots minimal default.target，非 multi-user.target/登录会话 | CONFIRMED | 「systemd services supervise programs that need to remain running…boots a minimal default.target」 |
| 持续外部调度器 | cron/hook 均为轮询，非持续观察；时机宽松±分钟；两次检查间变化可漏检 | CONFIRMED | ~/docs/scheduling-and-watching.md「polling, not watching…Timing is loose」 |
| cron 可靠性 | 电脑常开、app 关闭也跑；用量耗尽时 recurring job 可跳过且不补跑；连续失败两次或 blocked 时 job 自暂停 | CONFIRMED | 同文档「Background work runs reliably」「pauses itself」 |
| hook | 轻量轮询脚本唤醒 agent；状态 ~/hooks/state/；无 connector 凭证；新建默认 disabled 需 dry_run 后 enable | CONFIRMED | chat/scheduling-and-watching.md Hooks 段 |
| cell 回收/空闲回收/运行时长限制 | 文档未给出任何数值或策略 | UNKNOWN | ~/docs 无 cell/idle/lifetime 条目；不得虚构 |
| /etc 易失、workspace 持久 | / overlay upperdir=/run/hatch/overlay/upper fsync=volatile；/home/hatch btrfs 持久卷 | CONFIRMED | 本机 mount/df 实测 2026-12-28 06:00 CST boot up 5min |
| 当前 unit WantedBy=multi-user.target 与 default.target 不匹配 | 即使 unit 存在，enable 也未必被拉起 | CONFIRMED（风险） | 根因报告+官方文档 default.target 说明 |

结论：平台没有「装好就永远常驻」的机制。唯一官方支持的组合 = guest systemd（cell 存活期内监督）+ saved recovery job（cron，cell 替换后下一次轮询时恢复）+ 持久 home 存储（canonical unit/程序/状态）。恢复延迟下限 = recovery job 间隔，无 deadline 保证（CONFIRMED）。把间隔从15分钟缩短只能减小空窗，不能消除（LIKELY，间隔越短 token/用量成本越高，跳过/自暂停风险仍在）。

## 2. 当前架构失败原因

1. unit 只装在易失 /etc/systemd/system，cell 替换即丢（CONFIRMED）。
2. WantedBy=multi-user.target，guest 只到 default.target（CONFIRMED）。
3. 15分钟 watchdog 是唯一恢复路径，空窗最长约15分钟+执行耗时；2026-12-28 凌晨多次实测约11-13分钟停机（CONFIRMED）。
4. 每秒记录在 cell 存活期才有；根因报告：四 DB 各21个>60s缺口、合计约3.8小时无写入、最大834s（CONFIRMED，见 NVDA_VM_RESTART_ROOT_CAUSE_REPORT.md）。
5. cell 回收触发原因 guest 内无证据（UNKNOWN：空闲/宿主回收/迁移均无日志可证，dmesg 无 OOM/panic）。

## 3. 推荐新架构（待 Frank 批准后实施）

```
持久层 ~/workspace/NVDA_EXPERIMENT_V1/（btrfs，唯一可信源）
├─ launch/ canonical units（WantedBy=default.target）+ restore 脚本（SHA256校验、幂等）
├─ supervisor.py / collector / engine（不变）
└─ V36/V361/V362/V37A/db.sqlite（独立，不变）

运行层（cell 存活期内）
guest systemd system manager → nvda-experiment.service（foreground supervisor）
  supervisor → collector(只读) + 4 workers；Restart=always, KillMode=control-group,
  TimeoutStopSec, 资源/日志上限，绝对 ExecStart/WorkingDirectory

恢复层（cell 替换后）
saved recovery job（cron，间隔待批准：建议5分钟评估成本）→
  读 durable desired state → 校验 unit SHA → 安装到 /etc → daemon-reload →
  enable+start（default.target）→ 逐组件 reconcile（已运行不重复启动）→
  查 DB integrity/资金/历史/秒级新增 → 报告；失败保留日志不伪造
可选 hook：轻量检测 boot_id 变化/心跳陈旧 → wake agent 提前恢复（无凭证，只检测）
```

设计要点：
- 一个 Collector 只读行情，四 Worker 独立策略/资金/信号/模拟成交/PnL/DB，不共享交易状态（不变）。
- 每秒指标更新、每分钟持久化观测（不变）；中断期间明确记 GAP 事件，不补造数据。
- cell 替换检测：持久文件记录 last_boot_id+last_heartbeat；恢复时 boot_id 变化即记 CELL_REPLACED 事件与空窗时长。
- 不重复启动：supervisor flock 单实例 + 恢复前先查进程/unit 状态，逐组件 reconcile（官方恢复步骤1-4）。
- 检查点原子写、定期写；强杀可能跳过 shutdown handler（CONFIRMED 官方文档），状态以 DB 事务为准。
- 停止语义：先写 stop state 再停服务+recovery job，恢复不得撤销 Frank 的停止决定。
- 凭证：不复制 secret 进 unit/参数/env/日志；collector 用 supported access path（官方要求）。

诚实边界：此架构把空窗从「最长15分钟」压到「recovery 间隔+恢复耗时」，不能做到零空窗、不能保证开盘瞬间在跑（CONFIRMED 无 deadline）。若要求真正常驻每秒不断，Muse 平台内无官方机制，需外部常驻主机（VPS/自有电脑）跑四套、Muse 只做调度报告——此为备选方案 B，需 Frank 决定成本与凭证托管，本阶段不实施。

## 4. cell 替换后恢复流程

1. recovery job 触发（或 hook wake）→ 读 desired state（应运行/已停止、资金、历史基线）。
2. SHA256 校验 9 unit 源文件，失败告警停止、不安装。
3. 安装 unit（default.target）→ daemon-reload → enable → start；fresh tool call 复查 readiness（官方：mount/manager 变化后旧 invocation 可能看不到）。
4. 逐组件 reconcile：supervisor/collector/四 worker 已活不重复拉起；单组件超时不阻塞其他。
5. 验证：DB integrity、资金20000/20000/20000/18000、trades 历史不清零、second_records 新增、行情 fresh/continuity；休市陈旧禁模拟成交。
6. 记录空窗（last_heartbeat→恢复完成）、boot_id 变化；报告 Frank。部分成功逐项标记，下次不重复已完成部分。

## 5. 数据库安全方案（本阶段不改 journal_mode、不删 journal、不迁移）

- V3.7-A hot journal：LIKELY 为 delete journal 模式下事务中途 cell 强杀所致；禁止手动删除，下次 SQLite 打开自动回滚（CONFIRMED SQLite 语义）；本轮只读检查时 V37A integrity 曾 NOT RUN，恢复后以 integrity_check 实测为准。
- WAL 评估：WAL+synchronous=FULL 在强杀下通常更抗中断、读写并发更好，但 -wal/-shm 文件同样在持久卷、checkpoint 时机需管理；切换 journal_mode 是 DB 迁移，须 Frank 批准+备份+停机窗口验证，本阶段不执行（建议列入 Phase 2 候选）。
- synchronous=FULL：每事务 fsync，牺牲写入速度换耐久；当前每秒4 DB写入量小，可承受（LIKELY，需实测延迟）。
- 事务恢复：单事务原子提交；强杀后未提交事务回滚、已提交保留；模拟成交+资金+事件必须同事务，防半笔账。
- 隔离：四 DB 独立文件/独立连接，一套损坏/锁不影响其他（CONFIRMED 现状）；禁止跨库事务。
- 备份：定期一致性备份（sqlite backup API）到持久卷+校验恢复，Phase 2 实施。

## 6. 部署步骤（Phase 2，待批准）

1. 备份 launch/ 与四 DB 快照（只读复制+SHA）。
2. unit 改 WantedBy=default.target（源文件+restore 脚本 SHA 清单同步更新），其余参数不变。
3. recovery job 间隔评估后调整（15→5分钟需 Frank 批准用量成本）；可选加 hook 检测 boot_id。
4. 幂等 restore 实跑验证；观察至少一个完整 cell 替换周期由 recovery 自动拉起（不做破坏性重启测试，等自然发生或 Frank 批准的受控测试）。
5. WAL/synchronous 变更单独批准、单独窗口、单独验收，不与 unit 变更同批。

## 7. 回滚方案

- unit 源文件与 restore 脚本保留旧版备份+SHA，恢复旧版后 daemon-reload+restart。
- recovery job 改回15分钟或 pause；hook disable。
- DB 若已迁 WAL：回滚需停机 checkpoint 后切回 delete 并 integrity 校验（故迁移须单独批准）。
- 资金/历史/策略参数全程不变，回滚不触碰 DB 数据。

## 8. 验收测试

- 进程监督：kill 单 worker，supervisor 拉起，其他三套不受影响（只测监督，不等于 cell 恢复）。
- cell 恢复：自然替换或批准的受控测试后，recovery job 在一个间隔内拉起六进程，空窗有记录、GAP 不补造、资金/历史不变。
- 不重复：恢复时已有进程不双开（flock+reconcile 证据）。
- DB：强杀模拟（临时 DB）后 integrity ok、事务不半笔；V37A journal 自动回滚证据。
- 安全：全程 BLOCKED/FORBIDDEN、无券商订单、陈旧行情0成交。
- 未实际发生的写 NOT VERIFIED，调度成功不等于交易成功。

## 9. 尚未解决的风险

- cell 回收触发/频率/时长上限 UNKNOWN，平台无文档；空窗只能减小不能消除（CONFIRMED）。
- cron 用量耗尽跳过、连续失败自暂停（CONFIRMED），recovery 本身可能停摆需人工发现。
- 开盘瞬间 cell 替换仍可能错过开盘信号；每秒连续性在 Muse 平台内不可保证（CONFIRMED）。
- 跨 cell 双写：flock 在持久卷，LIKELY 低风险但不能完全排除（根因报告）。
- 真正常驻需外部主机（方案 B），成本/凭证/运维待 Frank 决策。

本阶段只提交方案，未安装、未重启、未改代码、未改数据库。等待 Frank 批准。
