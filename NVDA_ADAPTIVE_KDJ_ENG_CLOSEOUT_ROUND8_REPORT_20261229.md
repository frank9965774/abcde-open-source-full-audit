# NVDA Adaptive KDJ ENG-CLOSEOUT 第八轮报告（2026-12-29，L11 soak）

结论：**NOT DEPLOYABLE**。holdout 0/13 NOT_READY 未查看表现，滑点
REAL/PAPER_DEMO 两池 n=0 INSUFFICIENT_EXECUTION_DATA，P8
BLOCKED_HUMAN 0/100。隔离完整：不接 V2/四版本/formal executor/
supervisor/systemd 正式单元/正式 DB，不连券商不下单不付费。
注：本轮原定第七轮 soak，执行期间并发第七轮（613fd98 独立审计
修复）先行提交，故本报告顺延为第八轮，不覆盖并发报告。

## 本轮任务：L11 主循环长期运行 soak 验证（加速重放）
L11 PARTIAL 原因之一「无实时主循环常驻验证」。此前只有批处理
run_pipeline，无增量主循环入口。新增 monitoring/soak.py：真实
历史 1m 逐根驱动真实增量路径 IndicatorEngine -> RegimeDetector
-> strategies.evaluate_all -> SignalEngine -> RiskGate ->
DurablePaperExecutor(SQLite 纸面) -> Account，Monitor 每根心跳
feed/engine/db。语义与 run_pipeline 对齐（信号下一根开盘、TP/SL
仅入场后根、fresh/风险门）；常驻差异声明：跨日连续（VWAP/日
计数重置、隔夜 pending 丢弃、指标不重置），与逐日回测口径
不同，净值不可直接比。
恢复/幂等：每根原子写状态（tmp+fsync+os.replace）；client_id
确定性 soak-<ts>-buy/sell/tp/sl，SIGKILL 在 SQLite 提交后、
状态写前时重启重处理该根，durable 执行器返回原成交不重复
下单，账户按处理前快照只应用一次。ts<=last_ts 重复跳过；
陈旧根（now-ts>120s）不进指标不下单且不刷新 feed 心跳，
Monitor unhealthy/HALT_ENTRIES；未来根拒绝不推进 last_ts。
重启靠真实历史重放重建指标（仅指标），根数与状态不符拒绝
恢复。另修 Monitor.alerts 无界增长：max_alerts=1000 有界环，
soak 每根 drain 入计数器。

## 实测数字（加速重放，非真实时间）
- 20 交易日（2026-11-30..12-28）7620 根，10.6s，56 笔纸面
  订单，费 $117.60，realized -$205.27，期末 0 股（工程证据，
  不证明盈利能力）。
- 状态文件首日末 8593B -> 末日 22918B：ledger/decisions 各
  56 条随交易线性增长未截断，如实非严格有界；history 截断
  128、decisions 环 512、alerts drain 后 0、DB 4096B、RSS
  峰值约 25MB。
- SIGKILL 实测：paced 子进程 866 根后 kill -9（processed=866/
  orders=8），重启 rebuilt=866 续跑至 7620，fills 与不间断
  参考逐笔一致，cash $17735.93/orders 56 一致，无重复下单。
- 陈旧注入：now=ts+600s 根 STALE_SKIP，指标不变、无订单、
  unhealthy 含 feed；未来根拒绝后可重投。尾部 10 根重复
  投递全 DUPLICATE_SKIP，账户/fills 不变。

## 未验证（分开报告）
加速重放 != 真实常驻：真实 feed 常驻、真实 VM 替换恢复、
Windows 原生/WSL2、systemd 正式单元均 NOT VERIFIED。重放
模拟时钟随根跳跃，隔夜不触发陈旧告警（alerts_total=0 为
重放产物），陈旧路径仅注入测试覆盖。

## 测试与自审
新增 tests/test_soak_round7.py 4 项（多日有界+重复幂等、陈旧/
未来+重建排除、alerts 有界环、真实子进程 SIGKILL 与参考
逐笔一致）。全量 tests 单独 260 passed；tests+validation
332 passed（基线 613fd98 collect 328 +4；含并发第七轮 +3）。
自审：无占位/假实现、无未来函数、隔离扫描仅 docstring
提及、无密钥入仓。偶发失败未复现，风险保留。

## 分项状态
- 完成：L11 soak 驱动与恢复/幂等/陈旧验证（重放口径）；
  status/daily 同步补齐第五/六/七轮。
- 执行中：holdout 积累 0/13（12-28 根 cutoff 跳过，未查看
  表现）；E21-E25 待 >=13 日+主组 n>=30 一次性评估。
- 阻塞：P8 BLOCKED_HUMAN 0/100；滑点 n=0；Windows/VM 缺环境。
- L1-L12 PASS 6/PARTIAL 6/FAIL 0（L11 备注更新，仍 PARTIAL）。
- 本地部署：数据家/备份/指纹/单实例/日志轮转/soak 已备，
  未迁移，Windows NOT VERIFIED。
- 长期运行证据：20 日 7620 根重放+SIGKILL 逐笔一致；
  真实常驻 NOT VERIFIED。
- Git 基线 613fd98，本轮提交 SHA 见 git log（报告随提交
  入库无法自引用）。
