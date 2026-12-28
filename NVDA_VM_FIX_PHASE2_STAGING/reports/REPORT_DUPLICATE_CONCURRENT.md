# 六进程重复启动和并发恢复测试报告
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN。STAGING候选未部署。

判定 PARTIAL PASS（隔离假进程/lease）。TestLeaseFencing+TestDuplicateStartIsolated+模拟脚本并发段：双实例竞争拒绝、过期接管、旧写者fenced、同boot重启、lease损坏拒绝、并发supervisor双拒绝、restore幂等标记。未触碰正式六进程。真实双cell NOT VERIFIED。
