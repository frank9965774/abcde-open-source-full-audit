# Round51 开发报告（OOS P2 修复 + P3 逐项 + RALLY_FADE 稳健性 + H1–H4 预注册）

日期：2026-12-31。基线 HEAD dd50d6d（Round50 独立审计
PASS 有条件：核心开发 c604418 + OOS 评估器 826b8ca，
1131 passed，manifest55 f77b7b1c drift={}，新增 P2×1、
P3×5）。预注册 experiments/round51/PREREGISTRATION.md
先单独提交 7e30f5e（SHA256 b41e69864553b161410db13f84
b5a1226c979e356787fa8297e32339f799b9d0），之后才写代码；
corecap/round51.py 运行前校验该 SHA。隔离：十二层独立，
禁 V2/V3.6/券商/订单/网络，不复用其他采集 Engine DB；
holdout 2/13 只计数、未读未看未评估，真实 13/13 本轮
未执行且在 P2 修复独立复审前禁止；P8 人工标签 0/100；
真实滑点 n=0；四脏文件原状未碰未提交（sha256 开始/
结束核对一致，见 §7）。**NOT DEPLOYABLE，不自称审计
PASS，待独立审计。**

## 1. 最高优先：OOS 一次性门 P2 修复（corecap/round50_oos.py）

假设/阈值/判定不变（640f79a 冻结 SHA 75823c90 未改）：
H1 唯一主假设 sep<=5.5799 信号级排除，H2/H3 描述性。
修复只动门禁/校验/一次性机制，逐项对应审计绕过路径：

- result_path=None / 换路径：真实模式 result_path 必须
  解析后恰为默认 experiments/round50_oos/results.json，
  None 或任意其他路径结构化 REFUSED，计算为零、不写
  文件、不占 claim。合成模式须显式 synthetic=True +
  symbol="SYNTHETIC" + 2099 保留区合法工作日 +
  非默认路径（真实 OOS 目录内任意路径拒绝），claim/
  result 标注 SYNTHETIC，永不触碰真实 claim/result；
  真实模式要求 symbol="NVDA" 显式传入，合成日期/
  标的混入真实模式拒绝，反之亦然。
- evaluate_days 公开绕过：公开名调用一律抛
  PermissionError；内部 _evaluate_days 须持模块私有
  门禁 token（仅 evaluate 在 claim 成功后传入），
  无/错 token 拒绝。group_signals 纯过滤保留。
- 计算前原子 claim：元数据门禁 → 选中前 13 完整日
  bar 内容校验 → O_EXCL 创建 claim（真实固定
  experiments/round50_oos/CLAIM.json，合成在 result
  同目录 <名>.claim.json，含 eval_days/输入内容哈希/
  预注册 SHA/模式标记，fsync 文件+目录）→ 计算 →
  O_EXCL 写 result。claim 已存在（含崩溃/写失败残留）
  或 result 已存在一律 REFUSED，绝不重跑窥看；claim
  创建失败（目录不存在等）在计算前 REFUSED。并发
  4 线程实测恰 1 个 EVALUATED、3 个 REFUSED、内部
  计算计数=1。计算抛错返回 CLAIMED_COMPUTE_FAILED、
  写失败返回 CLAIMED_RESULT_WRITE_FAILED，claim 保留，
  重复启动 REFUSED（测试锁定）。
- 输入校验（claim/计算前，拒绝计算为零）：日期严格
  YYYYMMDD 合法日历日+工作日+>20261228（合成 2099）+
  不重复+严格递增（99999900/20261242/周末/重复/倒序
  全拒）；每日 >390 根拒整批，完整日 380–390 根，
  <380 不计入（沿用预注册不插值）；只对选中前 13
  完整日做内容校验（不窥看其余日子）：start_ms int
  分钟对齐、严格递增、America/New_York 日期与声称
  日期一致、ET 09:30–15:59、OHLC 有限>0 且一致、
  volume 有限>=0、13 天内容哈希互异（整日复制拒绝）。
- 判定不用舍入：期望/PF/净额输出 raw 未舍入字段，
  verdict 只比较 raw；舍入翻转攻击单测（展示同为
  0.00、raw 0.00499 vs 0.0049）判定正确。逐笔
  net_usd 冻结模拟内美分舍入属模型口径，明示。
- claim_status() 只读监测（L11）：NO_CLAIM /
  CLAIMED_NO_RESULT（崩溃嫌疑报警、禁止自动重试）/
  EVALUATED / RESULT_WITHOUT_CLAIM，不触发计算/恢复。
- 信任模型明示：防 API 层误用/绕过；能改源码或伪造
  时间戳重贴真实 bar 的代码所有者不在防护范围，
  不声称绝对不可绕过。

攻击/并发测试在 tests/test_round50_oos.py（25 项）：
None/换路径/真实目录合成路径/标的混淆/evaluate_days/
无错 token/非法日期五类/>390 根/379 根/时间戳错位/
重复 ts/OHLC 非法/NaN/整日复制/claim 与 result 已
存在/目录不存在/4 线程并发/计算崩溃后重跑/写失败
后重跑/舍入翻转，拒绝路径以持 token 计算计数探针
证明计算为零；真实 CLAIM.json/results.json 全程
不存在（测试断言）。

## 2. P3 逐项修复（修代码，非只改文字）

- P3-a LOCO 浮点并列：corecap/round50_core.py LOCO
  分数改剩余分量固定顺序直接求和、舍入 9 位后排名
  （并列平均秩）。重算 without-sep Spearman 训练
  -0.0716→-0.0702、验证 -0.1069→-0.0921，与审计
  独立复算逐字一致；旧三位小数作废。结论不变：
  去 sep 项排序消失/转负，S2 排序靠 sep 一项。
  distinct_scores 训练 43/验证 22（并列结构披露）。
- P3-b 段首口径：代码同时计数全部段首、i>=29 段首、
  i<29 排除数并标注 scope。训练 96=87+9、验证
  26=25+1，与审计 96/26、87/25 一致；峰值特征统计
  明确仅 i>=29（30 根窗可用）。
- P3-c sep 分档：D 分档对齐预注册 [0,1)/[1,2.87)/
  [2.87,5.5799]/(5.5799,8]/(8,inf)，sep=8.0 归
  (5.5799,8]，标签代码一致、边界单测锁定；本数据
  sep 恰等于 8 交易 0 笔，零数值影响（仅标签变）。
- P3-d OOS 输入校验：见 §1，代码实现。
- P3-e 传递导入：corecap/evidence.py 顶层对
  execution.paper / market_data.feed / monitoring.health
  改为使用函数内懒导入（L1 feed 演练/L8/L11）。
  Round51 import_closure() AST 区分顶层/懒导入实测：
  入口 round51/round50_oos/round50_core 顶层项目闭包
  = corecap{,.evidence,.round49,.round50_core,
  .round50_oos,.round51} + indicators.kdj +
  market_data.bars + regime.recognition +
  signal_engine.scoring；三者仅在懒导入清单；
  banned（broker/longbridge/socket/requests/urllib/
  subprocess）闭包内为空。子进程实测 import 后
  execution.paper/market_data.feed/monitoring.health/
  socket 均未加载（测试锁定）。表述改为"不实例化/
  不调用，懒导入仅在离线演练函数内"。滞回参数披露
  补全：confirm_bars=3、reversal_confirm_bars=5、
  min_dwell_bars=5、unknown_grace_bars=3、window=30。

Round50 核心 results.json 因 P3-a/b/c 重跑更新：
SHA dd34bc83 作废，新 SHA d107a94f56bd22bf134b4964ea701
bf16e722a9b4a8433ff5019392d9c4d061a（初版 8ed3cc05 后
补 segments_start_ge29 显式字段再重跑）；diff 仅 LOCO
两值、段首计数/scope、sep 标签、滞回注记，其余数字
不变；两次运行逐字节一致。Round51 results.json
SHA a4180b01f16301446c3d38dcffb942bb2c79fe5664cc97974e
09f25764895b0f（初版 95a43fc8 后补逐宇宙标签延迟/
符号一致性无 n 门槛/导入闭包外部导入检查/LOCO 旧值
全表再重跑），两次运行逐字节一致。

## 3. RALLY_FADE 稳健性（旧 20 天，探索性，验证复用）

宇宙：RF_trade（A 交易按 RF 过滤，Round50 可比）与
RF_signal（信号级过滤）本数据逐笔相同（98/29 笔，
忙碌跳过未产生差异，明示）；RF_low = RF 且
sep<=5.5799 且 dev_sma20<=0 信号级（§4 候选，阈值
预注册冻结，旧数据只描述不调参）。主成本 4.20+2bp。

| 宇宙/切分 | n | 期望$/笔 | PF | 胜率 | 净额$ | 盈利日 | 去最佳日 | 去最佳2日 | 留一逐周 min~max | 盈亏平衡bp | 费用翻倍 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RF 训练 | 98 | +2.39 | 1.111 | 51.0% | +234.10 | 9/13 | +1.17 | +0.33 | +0.58~+3.20 | 2.599 | -1.81 |
| RF 验证 | 29 | +3.63 | 1.201 | 51.7% | +105.37 | 3/7 | -0.96 | -5.37 | -4.41~+10.40 | 2.911 | -0.57 |
| RF_low 训练 | 63 | +4.31 | 1.209 | 52.4% | +271.57 | 9/13 | +2.15 | +0.58 | +0.20~+8.29 | 3.081 | +0.11 |
| RF_low 验证 | 20 | +14.82 | 2.303 | 60.0% | +296.46 | 4/7 | +9.04 | +3.60 | +3.60~+20.19 | 5.717 | +10.62 |

- 逐日分布：RF 训练逐日净额中位 +19.20（q1 -11.81/
  q3 +61.49，最佳 20261208 +130.31 占总净 55.7%）；
  RF 验证中位 -12.16（最佳 20261218 +128.33 占
  121.8%，去最佳日转负，集中度未解）。RF_low 最佳日
  训练 20261211 +142.73/验证 20261218 +142.78
  （各 3 笔全 TP），占比 52.6%/48.2%，去最佳日仍正
  但样本极小（63/20 笔），不得外推。逐日全表在 JSON。
- 成本网格（费用 4.20，期望$/笔）：RF 训练
  0/2/3/5/10/20bp = +10.37/+2.39/-1.60/-9.58/
  -29.53/-69.43；RF 验证 +11.61/+3.63/-0.35/-8.33/
  -28.27/-68.15；3bp 即转负，费用翻倍转负。
  RF_low 训练 +12.29/+4.31/+0.32/-7.66/-27.60/
  -67.50；验证 +22.80/+14.82/+10.83/+2.86/-17.08/
  -56.97。线性恒等假设，真实滑点 n=0。
- 极端止盈主导：TP 占比 RF 50.0%/44.8%、RF_low
  52.4%/55.0%，TP 净额占总盈利 98–100%，非 TP
  期望 -42.88/-32.07（RF）、-43.36/-25.21（RF_low）；
  去最佳 5 笔 RF 转负（-0.05/-5.54），RF_low 仍正
  （+0.56/+3.87）但靠少数 TP 笔（每笔约 +47.6，
  名义 20000 的 +0.30% 止盈机械结果）。退出结构
  本质是"约半数 TP 覆盖死叉/止损亏损"，脆弱性明示。
- 时段：RF 训练 13:00–14:00ET 最差 -11.78（12 笔），
  15:00 后 +15.35（9 笔）；RF 验证 10:05–11:00
  -12.91（14 笔）拖累、午后小样本全 TP。RF_low
  类似。时段格子 n 小、双切分不一致，不作规则。
- 特征稳定（冻结分档，符号一致性无 n 门槛，另报
  n>=5 变体）：RF 中
  dev (-0.2,0] 双正（+14.56/+16.68）、sep [1,3)
  双正（+21.77/+7.69）、sep>5.5799 双负
  （-15.38/-15.74）、K [30,45)/J [30,60)/run10
  (-inf,-0.2] 双正；K<30、J<30、dev<=-0.2、
  run10 (-0.2,0]、sep [0,1) 符号翻转。特征均值
  双切分接近（K 32.0/31.0、J 39.5/37.7、dev
  -0.159/-0.120、run10 -0.267/-0.218、sep
  3.74/3.32），构成稳定但分档期望不全稳定。
  RF_low 内 dev (-0.2,0] 双正、dev<=-0.2 翻转，
  sep [3,5.5799] 翻转（-1.63/+22.22）。
- 标签延迟：RF 交易标签年龄中位 5 根（双切分），
  年龄 0 档小样本全 TP（训练 4 笔 +47.63、验证
  1 笔），年龄 10+ 双切分翻转（+3.88/-9.52）。
  段首（i>=29）到段内首个 RF 金叉延迟中位训练
  4 根（75 段，12 段无金叉）/验证 3.5 根（24 段，
  1 段无）。首个 streaming RF 减首个 raw RF 中位
  训练 -3 根/验证 +2 根（方向不一致）。延迟敏感性
  （用更旧标签过滤）：训练 delay0/1/3/5 期望
  +2.39/-0.48/-2.45/-0.88，延迟 1 根即翻负；
  验证 +3.63/+3.63/+8.38/-2.78（RF_trade 与
  RF_signal 逐宇宙同值）。RF_low 逐宇宙延迟敏感性：
  训练 delay0/1/3/5 期望 +4.31/+0.82/-1.14/+4.74
  （n 63/63/56/47），验证 +14.82/+14.81/+21.17/
  +10.64（n 20/20/16/14），小样本波动大。标签时点
  敏感、双切分不一致，实时识别稳健性未证明。

结论：RF 双正但集中、成本脆弱（3bp/费用翻倍转负）、
标签延迟敏感；RF_low 旧数据数字更好但 n=63/20、
最佳日占比约半、选择偏差明确，只是 §4 假设生成，
不是证据。策略期望仍未证明，NOT DEPLOYABLE。

## 4. H1–H4 预注册（新数据一次性，本轮不评估）

候选 RF_low 冻结定义与样本/判定见预注册 §4：
完整 holdout 日第 14–26 个（Round50 首 13 窗口之后）、
n>=100 否则 INSUFFICIENT、独立 claim/result
（experiments/round51_oos/，评估器未建）、主成本、
未舍入判定。H1 净期望>0 且 PF>1；H2 去最佳日>0 且
最佳日占比<50%；H3 截断 mismatch=0、平均 K 低于
非 RF >=10 点、平均 dev 低 >=0.10pp、标签年龄中位
<=10 且年龄<=9 占比>=50%；H4 5bp 期望>0、费用翻倍
>0、2/3/5/10/20bp 严格递减。四项全报不挑选，失败
即放弃不调参；全过也不构成部署依据。旧验证集未
用于调参（阈值来自 Round49 训练字面量/自然边界/
预注册稳健性门槛）。

## 5. L1/4/5/6/8/11 缺口推进

L1：OOS 严格输入校验（§1）+ 旧 20 天审计汇总
（7620 根、完整 390 日 19/20、缺根 0；loader 排序/
拒重复使 dup/ooo 零值部分结构性，沿用 Round48 P3
披露）。L4：标签延迟/段首全口径/特征稳定（§3）。
L5：逐日分布/集中度/时段/极端止盈（§3）。L6：LOCO
修正 + sep 分档对齐（§2）。L8：claim 原子生命周期
并发/崩溃/写失败/重复启动幂等证据（离线文件状态机，
非券商订单）+ 费用翻倍/滑点网格。L11：claim_status
只读监测、CLAIMED_NO_RESULT 报警口径。十二层
PASS6/PARTIAL6/FAIL0 不变，不自称层级通过。

## 6. 测试与复现

- 定向：tests/test_round51.py（14）+ test_round50_oos
  （25）+ test_round50_core（14）+ test_round49_l5l6l4
  + test_round48_corecap = 76 passed（31.64s，退出码 0；
  初版 69 passed 后补 7 项攻击/逐宇宙测试）。
- 全量：tests+validation 1159 passed in 930.93s
  （15m32s wall），退出码 0（原始输出尾行
  `1159 passed in 930.93s (0:15:30)`；初版 1152 passed
  696.74s 后因补缺改代码全量复跑）。
- 复现（一条命令）：
  `.venv/bin/python -m corecap.round51 experiments/round51/results.json`
  与 `.venv/bin/python -m corecap.round50_core experiments/round50_core/results.json`；
  各两次运行逐字节一致（cmp 无差异，SHA 见 §2）。
- manifest55：只读复算 55 文件 drift={}，SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369
  d323c1c3e6fc8c 与 EXPECTED_MANIFEST_SHA256 一致；
  本轮未改冻结文件。
- diff 密钥扫描：无 token/密钥/.env（提交前复核）。

## 7. 状态与下一步

holdout 2/13 只计数未评估；P8 0/100 BLOCKED_HUMAN；
真实滑点 n=0；真实环境五项 NOT VERIFIED；策略期望
未证明。NOT DEPLOYABLE。四脏文件 sha256：
ALL.txt aa4d9b8d…、REAUDIT 922257c4…、BOOTSTRAP
f1e42cb0…、label_replacement e0a81d13…（开始/结束
一致，未碰未提交）。Raw 待主协调上传，本轮未自行
上传。下一步：(1) 独立审计 Round51（重点 P2 绕过
攻击复探 + 并发/崩溃 + RF 数字复算），复审通过前
禁止真实 13/13；(2) holdout 继续只计数至 >=13
完整日后按 640f79a 一次性评估 H1；(3) RF_low
H1–H4 只在第 14–26 完整日窗口一次性评估；
(4) P8 等 frank 本人；(5) 真实滑点积累。
