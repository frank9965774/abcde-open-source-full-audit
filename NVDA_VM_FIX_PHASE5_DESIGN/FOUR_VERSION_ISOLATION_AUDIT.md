# FOUR_VERSION_ISOLATION_AUDIT — 四版本隔离审计（只读）

## 证据来源与源码行号
config 实测四版；engine.py:34-48（按 version 打开本版目录/DB、safety 断言、account 初始化）、57-148（tick 写本版库）；worker.py:6-7（version 参数）；supervisor.py:20,55,149-159（四 worker 独立拉起）；readonly_api.py:5；latest_io.py:7-24；DB 只读 count/integrity 实测。

## 逐版隔离
| 版本 | 目录 | DB | 资金 | 差异参数 | 持仓/交易 | 日志 |
|---|---|---|---|---|---|---|
| V36 | V36/ | V36/db.sqlite | 20000 | 冷却0、J关，唯一正式候选 | 0/0 | V36/runtime.log+heartbeat |
| V361 | V361/ | V361/db.sqlite | 20000 | 冷却3分钟 | 0/0 | 独立 |
| V362 | V362/ | V362/db.sqlite | 20000 | 冷却5分钟 | 0/0 | 独立 |
| V37A | V37A/ | V37A/db.sqlite | 18000 | J提前卖开 | 0/0 | 独立 |
共同：KDJ 9,3,3、kd_init 50、止盈0.15%、止损0.25%、最长90分钟、15:58 ET 平仓、手续费2.10/边、safety BLOCKED/FORBIDDEN。config SHA 四版各异（见 EVIDENCE_MANIFEST）。

## 专项检查
1. 一版崩溃影响其他：现有 supervisor 单组件退避重启（supervisor.py:181-193，告警注明 other_workers_unaffected）；worker 独立进程、独立 DB。判定 PASS（单 Cell 内，隔离测试与实测恢复支持）。
2. 一版 DB 损坏影响其他：四库独立文件，engine 只打开本版库（engine.py:38）；损坏只影响该版启动/tick。现有代码无跨库事务。判定 PASS（设计与代码）；真实损坏注入本轮未做，NOT VERIFIED（不破坏正式库）。
3. 一版交易异常污染其他：成交写本版 sim_orders/sim_fills/positions/account（engine.py:92-126），无跨版写路径。判定 PASS（代码审计）。
4. 共享可变对象：四 worker 独立进程，无共享内存；collector bars 在 collector 进程内，latest.json 文件传递，worker 各自解析副本。判定 PASS。
5. collector 数据只读：readonly_api 白名单仅 quotes/candlesticks（readonly_api.py:5-10）；latest.json 原子写、worker 只读（latest_io.py:7-24；worker.py:13）。判定 PASS。
6. 四版重复写同一 DB：worker 以 version 参数打开 root/version/db.sqlite（worker.py:6、engine.py:35-38），路径互不相同；second/minute 计数相近但不完全相同（20031/20041/20022/20021），证明独立写入。判定 PASS（单实例前提）；重复实例跨 Cell 时同版双写风险 NOT VERIFIED。
7. 策略逻辑不因重构改变：单写者设计保留 worker 计算层全部参数与触发，writer 只校验落账。判定 PARTIAL PASS（设计承诺，需下一阶段回归测试证明）。

## 已知隔离弱点
- engine.py:46-47 缺 account 时自动按 budget 初始化——正式库已有 account 不触发，但迁移/损坏场景有重置风险，Phase 2 db_guard 已在 STAGING 修复，未部署。风险 MEDIUM。
- engine.py:38-44 启动自动建表/加列迁移，无备份校验报告。风险 MEDIUM。
- 四 worker 各自写 heartbeat/runtime.log 于本版目录，隔离但无统一轮转。风险 LOW。
- 共享 collector 单点：collector 故障四版同时 stale 禁成交（fail-closed，安全但可用性受影响）。风险 MEDIUM。

## 已验证 / 未验证 / 建议
- 已验证：目录/DB/资金/配置/日志隔离、collector 只读、无跨版写路径。
- 未验证：DB 损坏注入、真实交易异常、跨 Cell 同版双写。NOT VERIFIED。
- 建议：单写者 writer 按版队列+独立事务保持隔离；worker 去 DB 写权限；db_guard 随下一阶段部署评审。

判定：四版本隔离 PASS（单 Cell 内）；跨 Cell 同版双写 NOT VERIFIED。
