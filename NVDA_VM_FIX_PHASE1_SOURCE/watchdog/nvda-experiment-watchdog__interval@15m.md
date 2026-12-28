---
id: nvda-experiment-watchdog
title: NVDA四版本长期运行看门狗
enabled: true
owner: goal:goal
mode: task
schedule:
  kind: interval
  timezone: Asia/Shanghai
  at: 2026-12-28T00:41:44
  every: 15m
metadata:
  tags: [cron:automatic-interval-anchor]
  originating_chat_context_json: [REDACTED chat/device identifiers - not needed for audit]
  presentation_locale: zh-CN
---
NVDA四版本长期运行看门狗（VM外Muse定时检查，每15分钟）：检查 ~/workspace/NVDA_EXPERIMENT_V1 四套进程（supervisor/collector/V36/V361/V362/V37A）、systemd nvda-experiment.service及09:15/20/25/29 ET preopen timers是否enabled/active。若VM重启/替换导致/etc/systemd/system单元丢失或服务未运行，运行幂等恢复脚本 ~/workspace/NVDA_EXPERIMENT_V1/launch/restore_systemd.sh（先SHA256校验9个unit源文件，校验失败则告警停止、不得安装），恢复后检查四套DB integrity、资金20000/20000/20000/18000、历史trades不被清零、秒级记录持续新增。保留DB/资金/历史不重置不清库不覆盖配置。若一切正常只简短记录不打扰；若发生恢复或异常，报告frank。SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN，禁止任何券商订单，只本地模拟；休市陈旧行情禁止模拟成交不得伪造。
