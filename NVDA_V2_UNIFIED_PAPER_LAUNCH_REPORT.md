# NVDA V2 Unified Paper Launch Report

时间：2026-12-29 13:49 CST。只长桥 Demo `lb_papertrading`，无实盘、无 Mirror/Shadow。

## 账户与资金
- Demo channel 验证：`lb_papertrading`，买入前 NVDA 持仓 0。
- Demo 账户：HKD 现金 549286.55，buy_power 555552.47 HKD；USD available_cash 895.12、settling 258673.92（接口口径，订单以 HKD 购买力/融资额度成交，未虚构 USD 现金）。
- 统一策略资金：cap 78000 USD，实际权益/现金 77145.01 USD（保留历史已实现 -854.99，未重置 78000）。

## 首次买入（frank 立即买入授权，手动建仓后 V2 接管）
- 信号价：142.34 USD，夜盘 OVERNIGHT，行情 fresh。
- 数量：541 股 = floor((min(78000,77145.01)-2.10)/(142.34*1.0005))，全仓规则。
- 本地订单：V2U-BUY-1798523376-LAUNCH，reason MANUAL_LAUNCH_FRANK_UNIFIED_V2（不冒充 V2 金叉信号）。
- 长桥订单 ID：1322441362301267968
- 提交：2026-12-29 13:49:49 CST，LO 限价 142.48，outside_rth=OVERNIGHT
- 成交：541 股 @142.32 USD，FilledStatus，13:49:50 CST 确认。
- Demo 持仓复查：NVDA.US 541 股，available 541，cost_price 142.364。
- 本地 V2U 持仓 541 股，本地入价 142.41117（含 0.05% 滑点假设，与 Demo 成交价不同口径）。
- TP +0.15% 约 142.62（本地口径），SL -0.25% 约 142.06，90 分钟/预收盘退出由 V2 executor 接管。

## 故障修复记录
- runner 首单触发 LOOP_ERR：fast_engine import paper_mirror 模块缺失（runner.py 改名后未建链接）。已建 paper_mirror.py -> runner.py 链接后订单自动发出成交。未改策略参数。

## 后续
- 唯一 V2 执行器运行中（executor PID 14096、runner PID 14154），旧四版 entries_disabled 不再发新单。
- 后续买卖由 V2 规则决定：收盘 1m KDJ、3m/5m 结构、Regime、NewCycle、RiskGate。
- 风险：executor/runner 为 nohup，VM 替换会杀进程，需守护恢复；成本结论不变，不证明盈利。
