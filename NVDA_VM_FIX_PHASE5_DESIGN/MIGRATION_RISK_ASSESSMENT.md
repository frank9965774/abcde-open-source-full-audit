# MIGRATION_RISK_ASSESSMENT — 迁移风险评估（只评估，不迁移）

## 证据来源与源码行号
Phase 1 源码提交、Phase 2 STAGING（lease/db_guard/DATA_GAP/盘前账本）、Phase 3 STAGING（同 boot 接管/heartbeat 并发/DB fencing/fresh/账本并发，40 tests OK）、Phase 4（1400 cases，同 Cell PASS、跨 Cell NOT VERIFIED）；正式源码 SHA 实测（见 EVIDENCE_MANIFEST）；engine.py:38-48 启动迁移/初始化风险；restore_systemd.sh:62-131 恢复分工。

## 当前正式环境是否适合迁移
结论：**不适合直接迁移，FAIL/BLOCKED（当前时点）**。理由：
1. Phase 2/3/4 均未获部署批准，跨 Cell 锁 NOT VERIFIED，单写者 writer 尚无实现与测试。
2. 今晚 22:30 首个真实开盘验证未完成，盘中 fresh/模拟成交链路 NOT VERIFIED；迁移会污染首日执行正确性判断。
3. 正式 DB 启动自动迁移/初始化风险（engine.py:38-47）未修复部署，迁移窗口需 db_guard 先行。
4. VM 替换仍频繁（recovery.log 多次 CELL_REPLACED），迁移中途替换的回滚路径未演练。

## 迁移前置条件（全部满足才可评审部署）
1. ChatGPT 第五轮审计通过单写者设计，frank 明确批准 STAGING 实现与部署窗口。
2. STAGING 实现 writer+IPC，PHASE5_TEST_PLAN 全部实际执行 PASS，原始日志交付。
3. 四库迁移前一致性备份（SQLite backup API）+ integrity + 资金/持仓/历史计数核对 + 回滚演练。
4. 迁移窗口选休市时段，六进程有序停止、旧 writer/worker 身份确认、单实例确认。
5. 迁移后只读验证：资金 20000/20000/20000/18000、历史计数不减、trades 不变、safety BLOCKED、collector 只读白名单。
6. 观察期：至少一个完整交易日只判执行正确性，不判利润；异常可回滚到迁移前备份与旧代码 SHA。
7. watchdog 保持 15 分钟不变，除非 frank 单独批准；恢复延迟问题单独决策。

## 迁移步骤设计（未来执行，本轮不执行）
```
休市窗口 -> 备份四库+代码SHA清单 -> 有序停止六进程 -> 确认无旧进程
-> 部署 writer 版代码 (canonical unit更新+SHA) -> 启动 supervisor
-> collector/writer/worker 按序 -> 只读核对资金/历史/integrity
-> 休市 stale 禁成交验证 -> 盘前四阶段 -> 开盘 fresh 后观察
-> 异常: 停新版 -> 恢复备份DB+旧代码SHA -> restore -> 报告
```

## 风险清单
| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 迁移中 VM 替换 | HIGH | unit 丢失、进程全停、状态不明 | 休市窗口、watchdog restore、幂等恢复、回滚备份 |
| 旧实例未死双写 | HIGH | 跨 Cell 锁未证明 | 单实例确认、旧进程扫描、无法确认保持 BLOCKED |
| DB 迁移损坏/重置 | HIGH | 自动初始化/加列风险 | db_guard、备份校验、缺 account 拒绝启动 |
| 策略逻辑漂移 | MEDIUM | 重构改触发条件 | worker 计算层不变、回归测试逐笔对照 |
| IPC 命令丢失/重复 | MEDIUM | 漏成交/重复成交 | 幂等键、seq、writer 确认、队列持久化评估 |
| writer 单点故障 | MEDIUM | 四版停写 | fail-closed、supervisor 重启、状态恢复 |
| 首日盘中验证污染 | MEDIUM | 无法区分迁移 bug 与策略问题 | 先完成真实开盘观察再迁移 |

## 已验证 / 未验证 / 建议
- 已验证：正式 SHA、资金、integrity、恢复机制、Phase 2-4 测试结果（离线/同 Cell）。
- 未验证：writer 实现、迁移演练、回滚演练、真实盘中、跨 Cell。NOT VERIFIED。
- 建议：本轮只设计；下一阶段 STAGING 实现+测试；部署评审与迁移窗口由 frank 与 ChatGPT 审计决定。

判定：迁移就绪 FAIL/BLOCKED（当前）；设计路径 PARTIAL PASS。
