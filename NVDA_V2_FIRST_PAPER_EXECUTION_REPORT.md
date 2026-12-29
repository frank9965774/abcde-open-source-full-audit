# NVDA V2 FIRST PAPER EXECUTION REPORT
生成 2026-12-29 12:35 CST，只读监控，未改代码/配置，未重部署，无实盘。

## 状态：MONITORING，首笔 V2 买入 NOT VERIFIED
四版持仓中（旧信号入场），V2 信号尚未产生，信号≠提交≠成交。

## 心跳/PID/SHA
- V36 PID9648 V361 9655 V362 9664 V37A 9671，心跳逐秒 fresh，entry_engine=V2
- engine.py SHA256 76a92e4c0a3730f2dd2a32fcc2ef8bf93a436290b4227fcfcb55a50a1cfb608c
- entry_engine_v2.py SHA256 f6ef0a904751baa43ac059730b03b6d95fc5e31f16f5c0f42d538ce2faf8be89（与审计版一致）
- supervisor1852 collector1890 unified1967 held139/139/139/124 blocked=false

## V2 过滤记录（12:35）
regime=DOWNTREND s3=false s5=false cycle_ok=true closed_cross=false，四版一致。DOWNTREND 禁普通金叉买入，过滤生效中。V2_NEW_CYCLE_GOLDEN_CROSS 计数 0。

## DB/资金
integrity ok x4；initial 20000/20000/20000/18000；realized -205.26/-117.46/-139.19/-326.07；trades 33/33/32/42；持仓139/139/139/124。旧 reason NEW_GOLDEN_CROSS 为替换前记录。

## 通道
统一通道代码强制 channel=lb_papertrading 才发单，非模拟拒绝；held合计541与Demo对账（替换报告）。手续费接口不返回，成交时标未扣费口径，本地净扣4.20/轮。

## 监控排程
每5分钟只读检查：V2信号/订单ID/成交/退出净盈亏/归属/channel；异常冻结报警。首笔V2成交后更新本报告并上传Raw。
