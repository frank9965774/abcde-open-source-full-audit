# NVDA FIRST REAL SESSION FINAL REPORT — 2026-12-28

STRICT MODE冻结观察预报告（生成于2026-12-28 05:45 CST，开盘前）。收盘后由2026-12-29 05:10 CST调度补全为完整报告。

## 安全边界
- SAFETY_GATE=BLOCKED
- broker_orders=FORBIDDEN
- 只允许Longbridge只读行情和本地模拟；禁止真实订单及券商模拟订单；不连接券商下单接口。
- 买入手续费$2.10，卖出手续费$2.10（四套config核对）。
- 资金：V3.6 $20,000 / V3.6.1 $20,000 / V3.6.2 $20,000 / V3.7-A $18,000，未修改。
- 行情不新鲜或不连续禁止新模拟成交；无信号记录0笔；不伪造行情或成交。

## 当前状态（05:45 CST只读检查）
- VM再次重启，systemd unit not-found/inactive，六进程不在运行，待15分钟watchdog恢复（今晚多次同类恢复已验证watchdog可拉起，但开盘时段仍有最长约15分钟空窗风险）。
- 行情141.83，continuity=STALE_OR_MARKET_CLOSED，休市陈旧，禁模拟成交，成交0笔。
- DB：V36/V361/V362 integrity ok，second约7289/7288/7277、minute各184、trades/orders/fills各0，资金20000/20000/20000；V37A只读检查遇hot journal报错，本轮integrity NOT RUN（不删库不强行修复）。

## 调度覆盖（调度验证 ≠ 交易验证）
- 22:15健康 / 22:20行情KDJ预热 / 22:25本地门禁+临时DB端到端 / 22:29 READY / 22:30正式审计闸门（与本地模拟分开）/ 22:35开盘+5 / 23:00开盘+30 / 12-29 04:55收盘前 / 12-29 05:10收盘完整报告（本文件）/ 每15分钟watchdog。全部enabled。
- 调度验证：PARTIAL PASS（已配置enabled，尚未实际触发今晚时段）。

## 五类验证（开盘前）
- 真实行情验证：NOT VERIFIED（休市，fresh/continuity/时间戳推进未在开盘验证）
- 模拟成交验证：NOT VERIFIED（0笔，未发生；手续费实扣未验证）
- 数据库验证：PARTIAL PASS（三套integrity ok持续记录历史保留；V37A本轮NOT RUN；开盘写入/锁/串线未验证）
- 调度验证：PARTIAL PASS（配置enabled，未触发）
- VM自动恢复验证：PARTIAL PASS（watchdog今晚多次实际恢复成功；但VM反复重启、空窗约11-15分钟，未消除）

## 各观察时段
- 盘前/开盘/+5/+30/收盘前/收盘：全部 NOT RUN（尚未到达），不得写PASS。

未实际发生的测试一律NOT VERIFIED；调度成功不等于交易测试成功；休市测试不冒充真实开盘测试。
