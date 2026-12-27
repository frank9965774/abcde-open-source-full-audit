# NVDA AUTO-LEARNING LAB V1.3 定点修复报告

时间：2026-12-28 00:44 Asia/Shanghai 起。范围：只改 AUTO-LEARNING LAB 目录；不重装、不重启四套 Worker、不改 V3.6/V3.6.1/V3.6.2/V3.7-A、不训练模型、不启用定时、不部署候选。
SAFETY_GATE=BLOCKED，broker_orders=FORBIDDEN。

## P0 保护运行中的四套：FAIL（当前不在运行，本轮按指令未重启）

只读检查实测（本轮开始与结束各一次，结果一致）：

- Supervisor/Collector/四个 Worker：进程不存在（ps 无匹配）。
- systemd：`nvda-experiment.service` = not-found / inactive；`/etc/systemd/system/nvda*` 不存在。
- 原因：VM 再次重启/替换，/etc 下 unit 丢失（与此前多次相同）。本轮指令明确"不重启现有进程、只读检查"，故未恢复、未重装；恢复需 Frank 另行授权（此前恢复流程：从 launch/ 重装 9 个 unit 到 /etc，daemon-reload+enable+start，不清库）。
- 四套 DB 完好未变：V36 second 2555/minute 82，V361 2557/82，V362 2556/82，V37A 2555/82；integrity_check 全部 ok；资金 20000/20000/20000/18000，realized 0，trades 0，历史未动。因进程不在运行，记录未持续新增（FAIL 项，非本轮造成）。
- 安全门：源码 grep 确认 SAFETY_GATE=BLOCKED、broker_orders=FORBIDDEN、fee_buy/fee_sell 2.10；本轮未连接任何券商接口。

## P1 回测成交时序：PASS（lab4.py，lab3 保留未改供审计）

- lab3 缺陷确认：金叉在当前 bar 收盘识别并以同一收盘价成交。
- lab4 模型：信号在 bar 收盘生成（signal_time=bar_ts+60，signal_price=close），在下一根 bar 开盘成交（fill_time=下一 bar_ts，raw 价格=下一 open）。买卖两侧均记录 signal_time/signal_price/signal_bar、fill_time/fill_bar/raw_price/fill_price、滑点、手续费。
- 无下一根 bar：信号记 UNFILLED_NO_NEXT_BAR，不伪造价格成交（测试覆盖）。
- 禁止未来数据：成交价只用下一根 open，信号只用当前及以前 bar；KDJ 窗口只用最近 9 根（含当前）。

## P2 完整滑点与净利润：PASS

- buy_slippage_pct / sell_slippage_pct 分别计算、分别记录金额 buy_slippage_amt / sell_slippage_amt。
- 手续费买 2.10、卖 2.10、往返 4.20。
- 统一净口径（回测与复盘共用 net_pnl）：pnl_net=(exit_fill-entry_fill)*qty-4.20 = pnl_raw-buy_slippage_amt-sell_slippage_amt-4.20；分项保留 4 位小数避免分币恒等误差（测试曾差 0.01，已修）。
- V3.7-A J 退出门：est_net=(signal_price*(1-sell_slippage_pct)-entry_fill)*qty-4.20，entry_fill 已含买入滑点，即扣买费+卖费+买滑点+卖滑点后 >0 才触发；惩罚性滑点（1%/边）下 J 退出被阻断（测试覆盖）。

## P3 时间切分状态：PASS

- segmented_backtest：60/20/20 评分窗口 + embargo（默认 900s）作用于同一条连续状态机。
- 预热：warmup_bars（默认 30 根）只更新 KDJ、不评分、不交易；<9 根标记 INSUFFICIENT_WARMUP_LT9；报告给出预热区间与各评分窗口 signal_ts 范围。
- 持仓/冷却/K/D 跨 train/validation/OOS 连续携带，不重置；embargo 期间禁止新开仓，但退出、KDJ、冷却继续运行；边界不强制平仓，未平仓位以 open_position_at_end + unrealized_at_end 报告。
- initial_state/end_state 支持分段续跑携带状态（测试覆盖）。
- 参数在 OOS 评分前固定；候选样本 <30 笔仍 REJECTED_INSUFFICIENT_DATA。

## P4 原始策略规则忠实度：PARTIAL PASS（近似回测，明确标注）

- 四版预设：V36 20000 无冷却；V361 20000 冷却 180s；V362 20000 冷却 300s；V37A 18000 J>=90 记峰值、回落>=3 且完整净盈利提前退出。共同：KDJ 9,3,3 初始 K=D=50、金叉 prev K<=D 且 current K>D、止盈 +0.15%、止损 -0.25%（以含买滑点成交价为基准，与 engine entry_price 口径一致）、最长 90 分钟、卖出后等 K<=D 重置、冷却内信号作废不补单、preclose 15:58 ET 仅在 preclose_et=True 且真实 epoch bar 时启用（默认关，合成 bar 不误触发）。
- 1 分钟 OHLC 无法还原原系统每秒更新、含形成中 K 线的信号逻辑：所有结果标记 APPROXIMATE_1M_OHLC_NEXT_OPEN_NOT_EQUIVALENT_TO_PER_SECOND_FORMING_BAR，不得冒充完全等价。真实等价验证 NOT RUN（需逐秒行情回放）。

## P5 VM 重启 systemd 丢失：研究结论（未做破坏性重启测试）

- 实测复现：/etc/systemd/system 下 unit 跨 VM 替换丢失，workspace 内 launch/ 源文件（9 个 unit + watchdog.sh）完好保留。
- 现有 watchdog.sh 只能在被调用时拉起 supervisor，本身无持久触发器；此前 15 分钟 watchdog cron 是否仍存在本轮未核实（NOT RUN）。
- 持久化方案（待 Frank 批准后实施，本轮未安装）：1) 以 workspace launch/ 为唯一源，幂等安装脚本（校验 SHA、复制 unit、daemon-reload、enable、start，不清库不重置）；2) 由 VM 外的 Muse 定时任务周期检查进程/unit，丢失即按脚本恢复并告警——这是唯一能跨 VM 替换的触发层，VM 内 systemd/cron 都随 /etc 一起丢失；3) 恢复后核对 DB 记录数与资金再报 GO/NO-GO。
- VM 整机重启自动恢复：NOT RUN（禁止在实验运行期破坏性测试，且当前进程已不在运行）。

## P6 测试：PASS

独立临时测试 DB + 人工构造行情，命令：`python3 -m unittest discover -s tests -v`，结果 Ran 28 tests OK EXIT=0（lab/lab2/lab3 回归 + lab4 新增 11 项）。原始输出：audit_logs/test_v13.log。
lab4 覆盖：下一根开盘成交（人工跳空开盘证明 raw=next open≠signal close）、无下一根不成交、止盈、止损、冷却 3 分钟/5 分钟作废且 V3.6 同信号可成交、J 提前退出及完整净盈利门、90 分钟退出、手续费 2.10/2.10/4.20、双边滑点分开计算、最大回撤以初始资金为起点、时间区间隔离/预热/状态携带/边界不强平、独立测试 DB 往返、四版预设。

## 代码清单与 SHA256

- lab4.py SHA256 a0b9634d88b88a8a6f13f5d1120f9de400014b4882ac0e041097ee599f263fe1（新增，V1.3 执行器）
- tests/test_lab4.py SHA256 c30c7794ad6948df5cfd0a36974df3b5443cb985836cac83aa5160c3ebd898ca（新增）
- lab3.py SHA256 5ff081d4bd2e5d539f6aea1a22850ff5fdd4c2c004c665daaa2c13c5445b0bbc（未改，保留审计；其同收盘成交回测已被 lab4 取代，候选评估应使用 lab4）
- 备份：backups/pre_v13_20261228_0044/（lab3.py、test_lab3.py）

## 未完成 / NOT RUN

- P0：四套当前不在运行，恢复未执行（等 Frank 授权）；周一 22:25-22:30 LIVE 门禁前必须先恢复。
- LIVE fresh 行情/信号/模拟成交验证 NOT RUN（休市，0 成交，INSUFFICIENT_DATA）。
- 逐秒形成中 K 线等价回测 NOT RUN；spread/滑点实测 NOT RUN（回测滑点为假设参数）。
- VM 重启自动恢复 NOT RUN；watchdog cron 存续未核实。
- 模型训练、定时学习、候选部署：未启用（按指令等待 Frank 验收）。
