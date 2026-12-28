# VM 中断连续性分析 (只读, FINAL2)
边界: 仅 STAGING 修改; 正式只读; 未部署/迁移/启动正式 Writer/接管正式 Worker;
未连接券商; SAFETY_GATE=BLOCKED; watchdog 15 分钟未改; 手续费买 $2.10/卖 $2.10/往返 $4.20。
合成/加速测试不等于真实盘中验证。正式部署 BLOCKED / NOT DEPLOYED。

NOT VERIFIED — 平台回收根因无法由现有证据确认。不得猜测, 未声称已解决。
## 证据
- recovery.log 共 12 次 CELL_REPLACED (2026-12-27T22:42Z 至 2026-12-28T06:42Z);
  本任务开始时 boot_id=033c850a... 为第 13 个新 cell, 正式 units 丢失、六进程未运行,
  期间既有 watchdog 恢复六进程。含 14:19/14:29 两次恢复在内, 模式一致。
- / 为 overlay, upperdir 在 /run tmpfs, fsync=volatile: /etc/systemd/system 在易失层,
  cell 替换即丢失 nvda units 与 enable 链接 (实测 0 个 nvda unit file)。
- /home/hatch 为持久卷 (144G 可用): workspace/DB/canonical unit 源/恢复脚本保留。
- watchdog 为 VM 外 15 分钟定时检查: 恢复延迟由检查周期决定 (历史缺口 576-898 秒,
  及 13:13:53-13:28:52 约 898 秒), 非脚本执行慢 (restore 本身约 2 秒)。
- 四 preopen timer Persistent=false: 中断跨触发点则漏触发不补跑。
## 共同特征
boot_id 变更; units 丢失; 六进程全停; DB/资金/历史完好; 缺口未回填;
恢复后各进程 count=1 无重复/孤儿/双 Writer; 陈旧行情 fresh=false 不触发买卖。
## 降低延迟/自动恢复方案 (仅提案, 本轮未实施, 需 frank 批准)
1. guest 开机自恢复: 平台若支持持久 /etc 或开机钩子, 在 boot 时校验 SHA 后安装
   canonical units (当前能力 NOT VERIFIED)。
2. 缩短 watchdog 周期: 本轮指令禁止修改 15 分钟; 任何变更需 frank 明确批准。
3. 外部单写者主机: 消除 cell 替换影响 (未批准, NOT VERIFIED)。
4. timer Persistent=true 评估: 需单独批准与盘前语义复核, 本轮未改。
## 缺口记录与防伪造
四版各自 second_records 时间戳断档即缺口证据; recovery.log GAP 行记录区间
(注: GAP from 为上次 restore 时间口径缺陷已记录, 实际缺口以 DB 最后记录为准);
禁止插值/合成回填; fresh=false/continuity 异常时禁止模拟成交, 陈旧行情不触发买卖;
恢复后先核 DB integrity/资金/持仓/订单/成交再放行, 待确认请求 exact 恢复优先。
真实盘中中断暂停/恢复 NOT VERIFIED。
