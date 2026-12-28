# VM替换模拟测试报告
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN。STAGING候选未部署。

判定 PARTIAL PASS。隔离模拟实际执行：tests/simulate_vm_replacement.py，原始日志 reports/vm_replacement_simulation.log，EXIT=0。旧lease存活新实例拒绝、过期接管epoch递增、旧写者fencing、四库资金保留、行情DATA_GAP不补造、并发重复supervisor拒绝。真实cell替换/开机自恢复 NOT VERIFIED。
