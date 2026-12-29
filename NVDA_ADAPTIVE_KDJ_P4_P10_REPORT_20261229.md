# NVDA Adaptive KDJ P4-P10 执行报告（2026-12-29）

隔离：独立研发，未接 V2/四版本/券商，未真钱，未付费。结论：**NOT DEPLOYABLE**。

## cron 真实触发检查
- `nvda-adaptive-kdj-autonomous-pipeline` enabled，每1小时，next 2026-12-29 14:41:40 CST。
- 检查时 last_run=null（计划首轮未到）；另有一轮手动触发的真实 run 正在 running（14:18:23 CST 启动，trigger 为三轮验证手动触发）。本轮 P4-P10 由当前任务直接执行，不冒充 cron 轮次；三轮 cron 证据仍待后续轮次积累，NOT VERIFIED。

## P4 参数敏感性/样本外
- 代码 `validation/p4_p10.py`，45格：TP 0.10/0.15/0.30/0.40/0.60% × SL 0.15/0.25/0.40% × 滑点 0/2/5bp；train=2026-12-10（390根），test=2026-12-24（210根早收盘）。
- train 正收益 30/45 格，test 正收益 0/45 格（test 全格 0 笔买入 net 0）。最佳 train 格 TP0.40/SL0.25/0bp net +67.69（仅1笔）。
- KDJ 金叉数（两日合计）：9周期54、14周期49、21周期44。
- 判定：2日样本 INSUFFICIENT，样本外无交易，不选参、不证明有效性，过拟合风险未排除。

## P5 压力测试
- 缺口注入8根：gap_report missing=8/390，gap_rate 2.05%，流水线 net 0（fresh 门挡单）。
- 相同重复 bar：normalize 去重接受；冲突重复按源码抛 NormalizationError；乱序输入 normalize 排序接受（流式 check_stream 另报 NOT_STRICTLY_INCREASING）。
- 极端 -10% 注入10根：net +19.17，1笔，空仓结束（合成注入，非真实行情）。
- stale：bar end+120s is_fresh=False，fail-closed。

## P6 故障恢复
- PaperExecutor 同 client_id 同参幂等（fills=1），异参冲突拒绝；Account snapshot/restore 一致，损坏快照（cash<0）拒绝。
- 限制：幂等仅内存，跨进程/DB 幂等 NOT VERIFIED（P1 PARTIAL 遗留）；真实 VM 替换恢复未在本轮发生，不冒充。

## P7 性能
- 390根：0.281s，1388 bars/s，peak 34KB。
- 3900根（重复10日仅测性能）：31.62s，123 bars/s，peak 246KB。吞吐随长度骤降，疑 O(n^2)（滚动窗口全量重算），多日回测前需优化——新发现缺陷，未修复。

## P8 BLOCKED_HUMAN
- Regime 人工盲标100样本需人工，标记 BLOCKED_HUMAN，未阻塞其他任务。

## P9 集成 E2E
- 2026-12-10：390根 net +19.17，1笔，费4.20，空仓，gaps0。
- 2026-12-24：210根 net 0，0笔，gaps0。

## P10 最终审计/冻结
- 隔离扫描 PASS：无 Longbridge/V2 真实调用路径（仅 FORBIDDEN 列表与 NotImplementedError 预留桩）。
- 全量测试 **164 passed**（含新增4）。
- Git commit `24aa6c7`，tag `p4-p10-validation-20261229`。
- 未解决：P8 盲标、2日样本不足、阈值未验证、跨进程幂等、O(n^2) 性能、cron 三轮真实证据、真实 VM 恢复。最终验收不通过，不可部署；cron 继续每小时推进剩余项。
