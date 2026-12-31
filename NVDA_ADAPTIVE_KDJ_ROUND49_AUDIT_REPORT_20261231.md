# NVDA Adaptive KDJ 第49轮独立审计报告（2026-12-31，北京时间）

结论：**PASS（仅第49轮范围）**。无 P0/P1/P2；新增 P3×3
（均为披露/证据强度级，不影响本轮数字与负结论）。
策略结论经独立复算成立：A–G 全部实验组训练与验证双切分
成本后期望均为负，S2 高半区双正排序但仍负期望，G 成本门
不 binding，sep>5.58 档双切分灾难性最差，RALLY_FADE 双切分
正期望但属同数据内发现。**NOT DEPLOYABLE。**

审计对象：开发 commit 53f6475，基线 66e4e02（第47轮独立审计
PASS；其父链含第48轮核心 e70c70e，本审计只审
66e4e02..53f6475 的第49轮 diff，不审第48轮）。
审计方独立：自写探针从原始 CSV 重实现 KDJ/因果特征/A–G
分组/去重/模拟成交/L6 五候选评分/成本矩阵/sep 分箱，
不调用 corecap.round49 与 corecap.evidence 的计算函数
（唯一借用黑盒为冻结层 regime classify_window/滞回引擎，
且其快慢等价已全 20 天复核）；隔离 worktree
/tmp/r49wt=53f6475、短 TMPDIR=/tmp/r49t 复跑。
严格隔离：未连接 NVDA V2/V3.6/formal executor，不连券商、
不下单、不付费、不联网。Raw 上传留主协调，本审计未上传。审计期间流水线 HEAD 已进
第48轮审计 8f1b45f（叠加于 53f6475 之上），本审计对象仍为
53f6475，报告提交叠加其上。

## 1. diff 范围与隔离

66e4e02..53f6475 只新增 5 文件、4985 行、零删除、零改既有
文件：开发报告、corecap/round49.py（747 行）、
experiments/round49_l5l6l4/PREREGISTRATION.md、
experiments/round49_l5l6l4/results.json、
tests/test_round49_l5l6l4.py（11 项）。冻结文件未动
（见第 6 节 manifest）。
round49.py 直接导入仅 hashlib/json/math/dataclasses/pathlib
+ corecap.evidence + regime.recognition + signal_engine.scoring；
全仓 grep 传递依赖（evidence/execution.paper/market_data/
monitoring/regime/signal_engine/indicators）无
longbridge/broker/requests/urllib/socket/http 实际引用
（仅 docstring 的 "no broker" 声明）。evidence 经传递导入
离线 PaperExecutor，但 round49 从不调用 L8/下单路径，
导入本身不产生订单。无 V2/V3.6 代码复用。

## 2. 预注册哈希与时间序

- PREREGISTRATION.md SHA256 实测
  1afee5fc1ebd3d484e0a8ecd92efc7b4aa4f6f7f34909ad62ba74ccd3254a877，
  与 round49.py 内嵌 PREREG_SHA256 及 results.json 的
  preregistration_sha256 三方一致；run_all 运行前校验。
- 隔离 worktree 篡改探针：预注册文件追加一行后
  verify_preregistration 抛 ValueError
  （preregistration drift: 8e0ec116…）拒绝运行，恢复后正常。
- 时间序证据：文件系统 mtime 预注册 09:36:36 UTC <
  round49.py 09:37:56 < results.json 09:38:08 <
  tests 09:38:25 < 开发报告 09:54:41，与"先预注册后运行"
  一致。但五文件同属单一 commit 53f6475，mtime 可伪造、
  无外部时间锚，哈希绑定只能证明"代码冻结后预注册未改"，
  不能密码学证明"计算前已冻结"。记 P3-a（见第 8 节）。
- 预注册内容与代码逐项核对无偏差：A–G 定义（B 趋势启动/
  C 结构 [0.40,0.85]+抬高低点/D Regime 三类/E 去重+10 根
  冷却/F 组合作用于过滤后序列/G 代理 sigma*sqrt(15)≥
  1.5×0.061%=0.0915%）、L6 S0–S4 公式与权重、成本网格
  6×4、L4 三参数 ×0.6–1.4 与事件定义、质量判定标准、
  验收纪律，代码均按冻结值实现，无事后改门槛
  （G 门失效、S3 波动甜点 0.09% 尺度错位均如实披露未改）。

## 3. 数据隔离与泄漏检查

- load_days 只读 validation/data{,_extra} 本地 20 天
  （20261130–20261228），任一 >20261228 文件抛错拒绝：
  隔离 worktree 放入伪造 nvda_20261229_1m.csv 实测
  ValueError: holdout day refused，删除后恢复。
  holdout 1/13 未看未 fetch 未调参；P8 0/100；
  真实滑点 n=0，全部滑点为模拟假设，报告/results 均明示。
- 切分严格时间序：训练 13 天至 20261216、验证 7 天
  20261217–20261228（含 1224 半日 210 根），无重叠无洗牌。
  验证集被 Round48 报告过聚合、非新鲜 OOS，预注册/代码/
  报告/results 四处一致披露，未冒充样本外。
- L6 四分位/中位阈值只用训练集：审计探针仅以训练分数
  重算阈值套验证，五候选 Spearman 与高-低半区差全部
  复现（第 4 节）；sep 阈值 1.0244/2.8732/5.5799 与
  results 一致，确为训练四分位。
- 因果性：特征只用金叉根及之前（SMA/ATR14/ sigma30/
  区间位置/抬高低点逐行核）；fwd_* 仅出现在
  signal_quality/诊断/L4 评估，不进入分组、评分、成本
  （grep 全部 fwd_ 引用点核实）。截断探针：第 1/13/20 天
  全部金叉信号截断未来后 12 项因果特征逐一不变，
  1080 项检查 0 泄漏，截断后 fwd_* 消失。
- regime 快慢等价：开发测试只验 1 天，审计全 20 天
  窗口切片版 vs 全历史版逐根标签一致，0 天不一致。
- 完整矩阵不删亏损：A–G×双切分 14 组全报（含 F 训练
  -23.33 最差组）；L6 五候选×双切分四分位全报
  （训练每档 46、验证档 n 合计 105）；特征非线性 6 特征
  全报；成本矩阵 A/F/G×双切分各 24 格全在 results；
  L4 三参数×五因子全报。无只报最佳格。

## 4. 关键数字独立复算（探针 142/142 全对）

自写探针与 results.json 逐项比对 142 项全部一致
（信号数/交易数/期望/净额/毛期望/PF/盈亏平衡/成本格/
Spearman/高-低差/sep 分箱/RALLY_FADE），容差内无一偏差：

A–G 期望（美元/笔，费用 4.20+滑点 2bp/边）：
训练 A -9.67（363 笔）/B -17.82/C -9.93/D -19.44/
E -6.87/F -23.33/G -23.33；验证 A -5.92（183 笔）/
B -5.90/C -10.95/D -6.32/E -6.82/F -2.50/G -2.50。
双切分无一正期望；E 训练提质、验证变差；F 训练最差
验证最好但仅 18/9 笔，方向不一致，开发判定成立。

- 成本盈亏平衡：验证 A 毛期望 +6.25、每 1bp/边成本
  3.99 美元，盈亏平衡滑点 (6.25-4.20)/3.99=0.514bp/边
  复现；训练 A -0.425bp（0 滑点扣费已负）、验证 F
  1.373bp 复现。成本格抽查 0/2/20bp×0/4.20/8.40 费
  全部复现（如验证 A 0bp+4.20 费 +2.05、2bp -5.92）。
- S2 双正高半区仍负：Spearman 训练 +0.1949/验证
  +0.0692、高-低半区差 +13.52/+3.44 双正复现，为唯一
  两指标双切分同正候选（S1/S3 Spearman 双正但高-低差
  训练为负）；S2 高半区期望训练 -2.80（92 笔）/验证
  -3.47（63 笔）仍负，最高四分位验证 -7.38 非单调，
  "相对排序改善≠可交易盈利"成立。S0 逆选择双切分
  （-0.2236/-0.0982，高-低 -13.65/-10.76）复现。
- G 门不 binding：全部 A 信号预期边际代理最小值训练
  0.1903%/验证 0.1233%，均 > 门槛 0.0915%，
  392/392 与 201/201 通过，F 与 G 逐笔成交完全相同。
  代理高估方向边际约一个数量级的解释与毛期望
  （约名义 0.01%–0.03%）相符。
- sep>5.58 灾难档：训练四分位阈值 1.0244/2.8732/
  5.5799；四档平均净训练 -9.47/-0.96/-0.27/-27.55、
  验证 -1.14/-2.08/-1.29/-17.05 逐格复现，最高档
  双切分最差且与次档差距一个数量级，非线性阈值效应
  为本轮最稳健单特征发现的定性成立（仍属同数据发现，
  须新数据预注册验证，报告已明示）。
- RALLY_FADE 双正：A 交易训练 98 笔期望 +2.39
  （胜率 51.02%、PF 1.111）、验证 29 笔 +3.63
  （51.72%、PF 1.201）复现，为双切分唯一正期望 Regime；
  L6 宇宙内训练 77 笔 +0.94、验证 26 笔 +1.23 亦双正。
  D 组排除 RALLY_FADE 故过滤方向反了的解释成立；
  样本小、同数据内发现、不证明标签准确，披露充分。
- L4 其余数字与 results 一致：基线逆向率 RALLY_FADE
  40.12%/DIP_REBOUND 35.47%，shape_move_pct 最敏感、
  shape_min_retrace_pct 近乎不 binding（一致率
  99.55%–99.99%），峰/谷事件 58/62 段、漏检 20/17、
  中位滞后 7/9 根，标签段反向率与平均后续收益方向
  弱甚至反向。P8 0/100 无准确率宣称。

## 5. 确定性与测试复跑

- 隔离 worktree 两次运行 round49 输出与提交的
  results.json 逐字节一致，SHA256
  6b23f8c7a59e4fbea79903b99f05bdb357c8cb0dca3fd12ccc5bce38bcda9be5
  （单次约 15 秒）。worktree 内 20 个 CSV 因 CRLF 存储
  与 eol=lf 属性显示 modified，数值解析不受影响，
  重跑结果逐字节一致即为证。
- 定向：test_round49+test_round48=23 passed；开发方口径
  （+L4/L5/L6/regime/kdj）58 passed in 2.13s，逐项复现。
- 全量 tests+validation（隔离 worktree，TMPDIR=/tmp/r49t）：
  1106 passed in 702.41s，退出码 0，与开发方声称一致
  （1083 基线+Round48 12+本轮 11，算术成立）。

## 6. manifest 与四脏文件

- validation/FROZEN_SHA256.json SHA256 实测
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  55 文件逐项以 _normalized_sha256 独立复算 drift={}，
  与 EXPECTED_MANIFEST_SHA256 一致，本轮未改冻结文件。
- 四脏文件审计开始/结束 sha256 原状未碰：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…、
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4…、NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb0…、docs/label_replacement_record.md e0a81d13…。
  本审计只新增本报告文件并提交，不夹带其他文件。

## 7. 交叉复核要点

- 开发结论方向与证据强度匹配：负结果如实、未挑格、
  未把 S2/sep/RALLY_FADE 讲成可部署信号、下一轮候选
  明确要求预注册+新数据、禁止在本验证集继续调参。
- 模型口径披露完整：KDJ 9,3,3 已收盘、预热 35 根、
  次根开盘、TP +0.30%/SL -0.25% 同根先止损、死叉出场、
  最长 60 根、日末平仓、名义 20000 美元单仓位、
  量能清零未用、E 实际只有 10 根冷却（同周期重复恒 0）
  均明示，无藏设定。
- 局限披露充分：20 天单标的、验证复用、F/G 小样本、
  多重比较、退出网格未测、真实滑点 n=0、P8 0/100、
  holdout 未触碰。

## 8. P0–P3

- P0：无。P1：无。P2：无。
- P3-a 预注册时间序无外部锚：五文件单 commit，
  mtime 顺序与声称一致但可伪造；哈希绑定防改不防
  事后补写。建议下轮预注册先单独 commit（或外部
  时间戳）再运行，使"先于运行"可密码学核验。
- P3-b 弱金叉率/MFE/MAE 分母为有 fwd15 数据的信号数
  而非全部信号（如 F 训练弱率 58.82%=10/17 而非 /18），
  报告未明示分母口径；数值本身正确，建议标注 n。
- P3-c 两处文字精度：开发报告 L4 "rebound 反而从
  35.47% 升到 34.96% 附近"实为微降，数字无误措辞
  反向；成本矩阵为固定 exit_raw 的线性恒等式，
  真实滑点会移动 TP/SL 触发价，results note 已披露
  线性假设，报告正文可再明示一句。

## 9. 状态

holdout 1/13 未看，P8 人工标签 0/100 BLOCKED_HUMAN，
真实滑点 n=0，真实环境五项 NOT VERIFIED，
NOT DEPLOYABLE。本 PASS 仅覆盖第49轮实验的
预注册一致性、隔离、数据纪律与数字可复现性，
不构成策略有效性、审计整系统通过或任何部署授权。
