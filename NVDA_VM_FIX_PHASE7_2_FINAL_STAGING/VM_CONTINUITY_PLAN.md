# VM 连续性方案（只分析，不改正式 watchdog/timer/systemd/数据库/进程）

## 1. 为什么 Cell 被平台替换
- 证据：recovery.log 记录多次 CELL_REPLACED，boot_id 变化（如 2026-12-28T05:28:50Z prev_boot=84ca5bc7… boot=3c00777c…）；当前 boot 3c00777c-56fd-4dd4-90b6-741508db23ae，开机 05:13:20 UTC；`/` 为 overlay（upperdir=/run/hatch/overlay/upper，fsync=volatile），`/home/hatch` 为 btrfs 持久卷（/dev/mapper/rv，subvol=/home/hatch）。
- 平台回收/替换的触发原因在 guest 内无证据（无 kernel panic/OOM/手动重启记录，journal/wtmp 仅当前 boot）。
- 判定：**平台回收原因 NOT VERIFIED**，不猜测。

## 2. 如何降低 15 分钟数据中断（方案，未实施、需 frank 批准）
现状：外部 watchdog 每 15 分钟检查，恢复延迟即缺口长度（历史 DB 实测 576.5–898.3 秒共 6 次）。本轮按指令不改 watchdog 周期。候选方案按风险排序：
1. **外部主机单写者**（Phase 5 推荐）：四版运行在不受 cell 回收影响的主机本地盘，cell 只做观察/审计。消除回收缺口；需 frank 批准新主机与迁移，当前 NOT VERIFIED/未批准。
2. **guest 内开机自恢复**：若平台提供持久化启动钩子（cloud-init/user-data/持久 /etc），开机即 restore_systemd.sh，缺口缩到开机+恢复（约 1–2 分钟量级，估计，未实测）。当前 /etc 在易失 overlay，guest 内无已验证的持久钩子，NOT VERIFIED。
3. **提高 watchdog 频率**：如 15 分钟→1 分钟，缺口上限随之下降；本轮明确禁止修改，且频率变更需 frank 单独批准，不在本方案实施。
4. **平台侧保活/防回收**：向平台确认 cell 回收策略与保活选项；guest 内无法验证，NOT VERIFIED。
在任一方案批准前，缺口只能如实记录，不能消除。

## 3. Cell 替换后 systemd unit 自动恢复（现状与证明）
- unit 源文件 9 个存于持久卷 `NVDA_EXPERIMENT_V1/launch/`；restore_systemd.sh 先 SHA256 校验 9/9 通过才安装到 /etc/systemd/system 并 enable/start，校验失败告警停止不安装。
- 实测（2026-12-28 13:28:50–13:28:52 CST）：watchdog 恢复，9 unit 安装，nvda-experiment.service 与 09:15/09:20/09:25/09:29 ET 四 timer enabled/active，六进程各 1 无重复/孤儿。
- 局限：恢复依赖外部 watchdog 周期；timer Persistent=false，错过触发不补跑；guest 开机自恢复 NOT VERIFIED。
- 判定：watchdog 驱动恢复 PASS（多次实证），开机自恢复 NOT VERIFIED。

## 4. 四版数据缺口准确记录、绝不伪造回填
- 每版 second_records/minute_records 以真实时间戳落库；中断区间无记录即缺口，DB 实测可精确量出（13:13:53–13:28:51 CST 四版各缺 898.2–898.4 秒）。
- recovery.log 每轮写 CELL_REPLACED/GAP … data_not_backfilled/restore_done；已知口径缺陷：GAP from 字段为上次 restore 时间而非最后心跳，实际缺口以 DB 为准（已在事故审计记录，本轮不改正式脚本）。
- collector 行情陈旧/断档时 fresh=false，禁止模拟成交，不插值、不合成回填；休市 market_ts 停滞不产生交易。
- 判定：缺口记录 PASS，数据完整性 PARTIAL（缺口真实存在），恢复延迟 FAIL（架构限制）。

## 5. 真实盘中中断时四版安全暂停与恢复（设计，未真实验证）
1. 中断期间：进程不存在，无新信号、无模拟成交；持仓状态以四库落盘为准，不猜测盘中价格。
2. 恢复后：先 DB integrity + 资金/持仓/订单/成交核对；collector 重新取行情，market_ts 持续推进且 fresh=true、continuity=OK 前禁止新模拟成交（陈旧/断档 fail-closed）。
3. 待确认请求：Outbox 原始 TICK exact 重发，幂等键不变，已提交返回原结果，不重复订单/成交/资金变化（STAGING 已验证，正式未部署）。
4. 缺口区间标记 DATA_GAP，KDJ 以恢复后真实 K 线重新预热，不用合成数据补齐；90 分钟/15:58 ET 退出规则按恢复后真实时间执行，错过的退出如实记录不回填成交。
5. 任一库损坏/身份不确定/行情不新鲜：对应版本保持 BLOCKED 等人工检查，其他版本独立运行。
- 判定：设计 PARTIAL，真实盘中中断恢复 NOT VERIFIED（从未在真实盘中发生并完整观察）。

## 未解决问题
平台回收原因 NOT VERIFIED；15 分钟恢复延迟未消除（watchdog 频率按指令不改）；guest 开机自恢复 NOT VERIFIED；timer Persistent=false 漏触发不补跑；真实盘中 fresh/成交/中断恢复 NOT VERIFIED；正式身份隔离部署 BLOCKED。
