# E_LAYER_STAGING Phase2 账户级安全专项补测
MOCK/offline only，非真实券商验证。SAFETY_GATE=BLOCKED，未接入A/B/C/D/executor，未连Longbridge，未下单。核心未改，等待修复指令。
命令: python3 -m unittest -v tests.test_e_layer (原6 PASS EXIT0) ; python3 -m unittest -v tests.test_phase2 (7 tests, 1 PASS 6 FAIL EXIT1)
完整日志 RAW_PHASE2_LOG.txt SHA c0960ba236f97c7337e97ef373c34e444b78e9b5e97d3b4b104dc3e03ecc0b61
测试代码 tests/test_phase2.py SHA c522a624c485317cf9de6d9b15a5003a5605e4d05d82ba8f93fadf3ba86fd251
修改前后: e_layer_core.py 9c0fa38e...未变, tests/test_e_layer.py c859b2d8...未变, e_layer.db 2d112346...未变 (CORE_UNCHANGED)

## 四组结论
G1 账户隔离 FAIL (3/3 fail)
G2 并发fencing FAIL (acquire两进程epoch递增+旧token拒绝 PASS; 并发journal链断 FAIL)
G3 未知订单 FAIL (状态机禁重提/重复fill拒绝 PASS部分; 无mark_unknown冻结待对账API FAIL)
G4 断线恢复 FAIL (状态表/reconcile差异信号 PASS部分; 无recover() runner FAIL)

## 缺陷清单
P0-1 epoch未绑holder/boot/account身份: acctA与acctB同为epoch1时，用A的epoch写B journal未拒绝 (test_g1_journal)。复现: acquire A,B各得1; journal(B,...,epochA) 成功。check_epoch只比数值。
P0-2 journal prev_hash全局链非账户隔离: B首条prev=A的hash (同测试后续断言，未达因P0-1先失败，代码 journal() SELECT hash ORDER BY lsn DESC 无account过滤)。
P0-3 record_fill不验intent归属/account: acctB fill引用acctA intent iA被接受 (test_g1_orders_fills)。无FK/查询校验。
P0-4 并发journal链断: 8进程同epoch并发写，verify_chain=False chain break (test_g2_concurrent)。prev读取与insert不在同一BEGIN IMMEDIATE事务，竞态同prev。
P0-5 无UNKNOWN冻结/待对账API: 只有transition_order纯函数，无mark_unknown持久化+freeze+禁止重提的执行路径 (test_g3)。
P0-6 无recover()恢复runner: 只有TRANSITIONS表+reconcile()，证据收集/对账/评估/fail-closed未实现为可运行流程 (test_g4)。
P1-1 used_nonce全局非账户作用域: A用nonce1后B同nonce被replay拒绝，跨账户互相影响 (test_g1_freeze)。
P1-2 anchor表无account_id单行全局，无法账户级锚定/隔离 (schema检查，未达断言因P1-1先失败)。
P1-3 freeze scope为调用方自由字符串，无account绑定校验；recovery表无API写入/隔离验证。NOT RUN: 真实断线/券商事件、锁过期TTL(无expiry字段)、claim_gen并发。
结论: E层不具备已验证账户级保护，不能接入executor，BLOCKED保持。等待修复指令，本轮未改核心。
