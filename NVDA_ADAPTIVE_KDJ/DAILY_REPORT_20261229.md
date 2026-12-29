# Daily Report 2026-12-29 (NVDA_ADAPTIVE_KDJ_SYSTEM, autonomous branch)
- Scope: L2-L12 real modules in isolation. Formal four versions untouched,
  no orders, no broker, PAPER-only.
- Tests: 90 -> 149 passed, one commit per layer (98a8d8f..41a1757).
- Real data: 2026-12-10 NVDA 390x1m, 0 gaps; pipeline 3 buys, fees $12.60,
  net +68.15 (0bp) / +57.38 (2bp) / -30.68 (5bp). One day only, candidate
  params unvalidated - slippage alone flips the sign; not evidence of edge.
- Audit fixes: account restore bug; entry-bar TP/SL optimistic bias.
- Risks/open: regime labels unverified, thresholds unvalidated, no live
  feed, no Nautilus integration, multi-day validation not done.
- Next: independent audit + frank approval before any wiring/deployment.

- 2026-12-29 14:18 CST cron P1轮：L2-L12独立审计修13项P1+2项P2（回测时序偏差/
  负参数造假/风控fail-open/PAPER绕过/订单状态回退等），新增21测试，全量172 passed
  主Agent复跑确认；密钥扫描无命中；隔离无违规。报告 P1_AUDIT_L2_L12_20261229.md。
  P8仍BLOCKED_HUMAN；P10终审在本次修复之前，验收前须重跑终审。NOT DEPLOYABLE。
- 2026-12-29 14:34 CST cron第2轮 P8样本包：真实2日600根仅生成20个独立样本，
  目标100差80（SHORTFALL如实披露，未插值/复制/合成凑数）；人工标签全空，
  validate-labels报BLOCKED_HUMAN 0/20，Regime准确率仍NOT VERIFIED；
  新增10测试，全量182 passed主Agent复跑，密钥/隔离/未来字段扫描无命中。
  下一轮优先重跑P10终审（旧终审在P1修复之前已失效）。NOT DEPLOYABLE。
- 2026-12-29 P10终审重跑（旧终审24aa6c7早于P1修复fd0014b与P8样本包29a1b1e已失效）：
  L1-L12占位/未来函数/隔离/密钥扫描无违规（仅文档与禁用词表守卫，无接线）；
  P1的13P1+2P2与P8样本包代码+测试抽查属实（21+10回归测试，SHA256复算一致）；
  全量182 passed，无新增P0/P1、无代码改动。P8仍BLOCKED_HUMAN 20/100、
  SHORTFALL 80、已标0/20，Regime准确率NOT VERIFIED。结论NOT DEPLOYABLE、
  不可验收为最终完成、不打最终冻结tag。报告 FINAL_AUDIT_20261229_RERUN.md。

## P1-P5 续跑（2026-12-29 下午）
- P1 性能: _atr O(n^2) 修复, 3900根 3.0084->0.4889s, 39000根 4.8989s, 指纹一致
- P2 数据: 14交易日真实1m共5280根, 缺根0重复0, 交叉核对均差<=0.0011
- P3 样本: 100/100 独立窗口, human_label全null, 待frank一次集中标注
- P4 验证: 14日OOS test 0/60格为正; 跨进程幂等修复并子进程实测
- P5 同步: 队列/状态/日报更新, 旧state标STALE; 全量204 passed; NOT DEPLOYABLE

## 15:45 OOS逐笔+消融轮
- test7逐笔: 0bp 11笔毛-28.25/费46.20/净-74.45; 2bp 12笔净-237.29;
  亏损主因毛方向负(PF0.81,盈亏比0.47)+费用占净亏62%+滑点放大
- 量能缺陷: 18/20日VWAP不可用回退SMA10, 可观测对照影响0信号
- 扩数据: +6日共20日7620根, Yahoo上限约30日(更早422); 滚动窗2bp 4/14正
- 消融: 评分关净-175/regime关-325/NewCycle无作用/多周期剩1笔; 不选参
- 修4阻断: 时间戳语义/put_order覆写/路径护栏/标注锚定; P8 HTML页
- 215 tests, NOT DEPLOYABLE

## P10 终审重跑 RERUN2（2026-12-29）
- 范围: 36c6982 全面审计 + 审计中并发落盘 c9d2a35 代码改动复核
- 无P0; 修P1两项: 队列train正18/60更正为存档22/60; OOS产物补
  12/14日volume置零/VWAP全日None回退SMA10披露, 全网格重跑逐格一致
- 独立复算: 性能指纹不变, 20日数据SHA全对, 盲标包100样本0重叠0已标,
  DurablePaperExecutor探针全过, 隔离/密钥/未来函数扫描干净
- tests/204 passed, tests+validation 217 passed(+2披露回归测试)
- P8仍BLOCKED_HUMAN 0/100, Regime准确率NOT VERIFIED
- 结论NOT DEPLOYABLE, 不打最终冻结tag; 报告FINAL_AUDIT_20261229_RERUN2.md

## 信号质量+风险结构实验（2026-12-29 16:17 frank 任务）
- 637候选金叉 TP先触64.8%/SL33.0%, 毛期望+0.0148%/笔 << 成本0.0633%
- Regime: UPTREND金叉最差(45.8%,n24), RANGE不差; UNKNOWN占41.9%标签弱
- 假金叉=追高(K/J/RSI高/已涨), 中周期确认方向相反, 多周期无证据
- 评分门单调逆选择但关门净-519.72更差; TP/SL 12格全净负; 滚动4/14正
- 预注册E1-E5+未来holdout协议 experiments/REGISTRY.md; 222 tests
- NOT DEPLOYABLE, 不选参不部署; P8仍BLOCKED_HUMAN 0/100

## 低位反转 E6-E10 + KDJ/MACD动能 E11-E15（2026-12-29，含独立审计同步）
- E6-E10(2381a3e): LOW n=162 TP先触67.3% CI[59.7,74.0] vs 追高 n=114
  58.8% CI[49.6,67.4] CI重叠, fwd30中位+0.035%<追高+0.085%; decay>=3
  68.1% vs <3 67.0%无分离; 前兆组TP65.7%<无前兆68.5%(基率99.86%);
  评分>=60毛-0.0017%/笔 vs <60 +0.0508%/笔; 18k/2bp净期望四毛基全负
- E11-E15(b7e9bf9预注册/1d1c60f结果): MACD确认是持续性事后标记
  (未来条件分组, 不可交易); 等确认延迟入场追价中位+0.10/+0.24/+0.24%,
  延迟净期望1m/3m/5m=-0.0515/-0.0539/-0.0772%/笔全负; 负柱缩短无信号
- 独立审计三提交: 无P0; 占位/未来函数(信号特征)/隔离/密钥扫描干净;
  存档JSON关键数字抽查复算一致, 数据SHA全对, P8标签100空0已标实测
- P1诚实披露: E6-E10注册表与结果同提交, 探索性预注册不可git验证
  (holdout预注册成立); E11-E15仅能验证提交顺序不能证明计算时点
- tests/204 passed, tests+validation 236 passed(含3披露回归); 探索性非样本外,
  holdout NOT AVAILABLE, P8仍BLOCKED_HUMAN, NOT DEPLOYABLE不选参

## SIGPURIFY P1修复+协议冻结 (17:00 CST)
审计P1五项修复: 未来条件披露入代码/JSON, 正格精确枚举纠正(全@5bp负),
PROTOCOL冻结sha 63c2c25d, j>=35 warmup敏感性, 94秒降级披露;
K<50xA高重叠无字面重复计分, 1m无增量; holdout积累器0日NOT_READY;
独立审计PARTIAL无P0, 审计P1两项同日整改; 250 tests; NOT DEPLOYABLE。

## SIGPURIFY协议冻结/holdout积累/审计 (17:06 CST)
工程: PROTOCOL sha63c2c25d重算一致; holdout门整改(连续分钟完整性/
原子写/manifest计数); 250 tests; cron enabled上轮16:48成功下轮~17:41。
实验: E1-E20探索结论不变全@5bp负, 1/3/5m记录全保留, 不选参。
Holdout: 实测0/13日NOT_READY, run_history已append, 未查看表现。
审计: 独立PARTIAL无P0; P8清单已生成100样本待人工BLOCKED_HUMAN。
报告 NVDA_ADAPTIVE_KDJ_SIGPURIFY_HOLDOUT_STATUS_20261229.md; NOT DEPLOYABLE。

## UNIFIED-SIGPURIFY-SLIP-20261229 首轮 (17:14 CST)
E21-E25预注册52488e1+修正案2c7c9f9; D/E三周期@2bp全负不选参;
滑点两池n=0 INSUFFICIENT_DATA(轶事+7.23bp排除); holdout 0/13;
审计PARTIAL无P0 P1整改; 259 tests; NOT DEPLOYABLE。
报告 NVDA_ADAPTIVE_KDJ_UNIFIED_SIGPURIFY_SLIPPAGE_REPORT_20261229.md

## LOCAL-DEPLOY 首轮 + 独立审计 (17:41 CST, 同步补齐)
- 首轮(b1c0657): 数据家布局+SHA256备份恢复+指纹钉值5000f05a+
  install/start脚本+systemd/Windows任务+迁移手册; 未迁移不连券商
- 审计: 无P0; P1修复9项(子目录符号链接泄漏/恢复半破坏/Layout护栏
  绕过/Store env=/放行/非规范路径与重复zip成员/声明大小造假/
  残缺备份残留/指纹不比对/Windows任务引号注入); Windows原生
  NOT VERIFIED已标注; 指纹亲自复算逐字一致; 备份恢复探针(/tmp)
  往返+篡改拒绝实测
- 口径更正: b1c0657时272=tests+validation(tests单独217);
  修复后tests 231 / tests+validation 286 passed
- holdout实跑0/13 NOT_EVALUATED_ACCUMULATION_ONLY, 未查看表现;
  P8 BLOCKED_HUMAN; 报告NVDA_ADAPTIVE_KDJ_LOCAL_DEPLOY_AUDIT_20261229.md
- NOT DEPLOYABLE

## ENG-CLOSEOUT第二/三轮 (18:41 CST cron, 含第二轮同步)
- 第二轮(1ff8d23): 单实例锁接入真实入口run_autonomous.py(第二实例
  exit75不触状态,持锁SIGKILL后内核释放实测); holdout+状态迁入数据家
  data/holdout+data/autonomous_state; 全量293连跑3次无偶发失败;
  真实VM恢复NOT VERIFIED
- 第三轮: deployment/logrotate.py日志轮转(大小10MB/年龄7天触发,
  gzip校验后删明文, 保留14份/总200MB/90天, 活动日志与最新归档保护,
  symlink拒绝, 原子rename+O_EXCL, os.link无覆盖, 独立锁);
  CLI rotate-logs接入; +13测试
- tests 251 / tests+validation 306 passed(主Agent复跑); holdout实跑
  0/13未查看表现; P8 BLOCKED_HUMAN 0/100; 滑点两池n=0
- L1-L12: PASS 6层/PARTIAL 6层(矩阵docs/L1_L12_ACCEPTANCE_MATRIX.md);
  本地部署完成度: 数据家/备份/指纹/单实例/日志轮转已备, 未迁移,
  Windows原生NOT VERIFIED; 长期运行证据: 模拟故障注入通过,
  真实VM替换恢复NOT VERIFIED
- NOT DEPLOYABLE, 不下单, 隔离完整

## ENG-CLOSEOUT第四轮 (19:06 CST)
- 第四轮此前不存在(HEAD第三轮39dc6d3); 本轮冻结holdout一次性
  评估器: 达门前不算统计/主组n>=30 cap30/O_EXCL占位/E16-E18+
  E21/E22同评+warmup/协议与代码sha漂移门/伪造日拒绝
- 独立审计首版NOT PASS P0x5同轮全修; 317 tests passed
- holdout实跑0/13未查看表现; 滑点n=0; P8 BLOCKED_HUMAN 0/100
- L1-L12 PASS6/PARTIAL6; Windows/真实VM恢复NOT VERIFIED
- NOT DEPLOYABLE, 不下单, 隔离完整

## ENG-CLOSEOUT第五/六/七轮 (同步补齐)
- 第五轮(02e75b4): 外部锚协议族键(audit P0x3同轮修), E1-E15
  判据冻结+drift gate, 320 tests, holdout 0/13
- 第六轮(7ee123b): E1-E15统计适配器冻结同claim输出, audit
  NOT PASS P0x2/P1x3同轮修, Linux干净install实测, 325 tests
- 第七轮(613fd98并发): 独立审计NOT PASS P0x5/P1x7, 修fwd_n
  等待门/drift传递依赖/伪造日拒绝 +3测试, 残余P0达门前关闭
- 滑点两池n=0; P8 BLOCKED_HUMAN 0/100; NOT DEPLOYABLE

## ENG-CLOSEOUT第八轮 L11 soak (19:41 CST cron, 原定第七轮顺延)
- monitoring/soak.py增量主循环: 真实20日7620根加速重放10.6s,
  56纸面单费117.60, 状态8593->22918B(ledger线性如实), RSS~25MB
- SIGKILL@866重启rebuilt866, fills与不间断逐笔一致无重复下单;
  陈旧注入STALE_SKIP不触发; Monitor.alerts有界环1000
- tests 260 / tests+validation 332 passed; holdout实跑0/13
  未查看表现; 滑点n=0; P8 BLOCKED_HUMAN 0/100
- L1-L12 PASS6/PARTIAL6; 真实常驻/VM恢复/Windows NOT VERIFIED
  (加速重放不冒充常驻); NOT DEPLOYABLE, 不下单, 隔离完整

## ENG-CLOSEOUT DB并发可靠性 (20:41 CST cron)
- 选任务: P8/holdout/滑点/本地部署均外部阻塞; 并发审计轮占用
  validation/*, 本轮做零重叠的L10 DB并发(并发轮后提交105a556)
- 探针复现: put_order终态竞态10/10双写覆写; 并发首开WAL locked/
  v1迁移duplicate column; put() dedupe并发无竞态未改
- 修复: put_order单BEGIN IMMEDIATE原子化; 首开DDL+迁移单事务+
  WAL 30s重试fail-closed; +6真实多进程测试
- tests 266 passed(主Agent复跑, 本轮未跑validation); holdout实跑
  0/13未查看表现; 滑点n=0; P8 BLOCKED_HUMAN 0/100
- L1-L12 PASS6/PARTIAL6; 线程共享连接不支持、v1 dedupe无UNIQUE、
  真实VM/Windows NOT VERIFIED; NOT DEPLOYABLE, 不下单, 隔离完整
- 报告 NVDA_ADAPTIVE_KDJ_ENG_CLOSEOUT_DB_CONCURRENCY_REPORT_20261229.md

## 21:41 cron ENG-CLOSEOUT Store 线程安全+dedupe UNIQUE
- RLock 串行化 14 公开方法（handler 内写拒绝/读允许）；v1 迁移
  events/fills dedupe_key 补 UNIQUE，存量重复 fail-closed 不删数据
- +9 测试；全量 430/431（矩阵 SHA 补齐后失败项复跑通过，未整套重跑）
- 重冻结 manifest 0b8e493d（仅 store.py 哈希变化）；holdout 补跑
  0/13 未查看表现；滑点 n=0；P8 BLOCKED_HUMAN；NOT DEPLOYABLE
- 报告 NVDA_ADAPTIVE_KDJ_ENG_CLOSEOUT_STORE_THREAD_SAFETY_REPORT_20261229.md

## 22:41 cron ENG-CLOSEOUT 日志轮转孤儿恢复
- 选任务: 并发轮占用 validation/* 与矩阵/注册表, 本轮做零重叠的
  第三轮遗留项「轮转中途被杀孤儿自动恢复」(原 NOT VERIFIED)
- deployment/logrotate.py 新增 _recover_orphans(): 持锁入口先恢复;
  shift中断硬链接对完成shift、rotating孤儿提升归档槽1+重建活动
  日志、半成品/完整gz tmp凭同pid/哈希证明删除、已放置归档的重复
  rotating保留为重复归档(宁重复不删唯一副本)、同inode temp删名;
  symlink/损坏gz tmp/非相邻硬链接等无法安全判断者保留并报告
  recovery.unresolved 不静默删除; 恢复幂等
- +13测试含真实子进程SIGKILL定点恢复; test_logrotate 26 passed,
  tests/ 全量 288 passed(主Agent复跑; validation/ 并发轮占用未跑)
- holdout实跑 0/13 未查看表现; 滑点n=0; P8 BLOCKED_HUMAN 0/100
- Windows原生/断电耐久/写者旧fd NOT VERIFIED; NOT DEPLOYABLE
