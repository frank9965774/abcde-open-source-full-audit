# NVDA Adaptive KDJ 第55轮开发报告（2027-01-01，北京时间）

基线 HEAD `d0824d9`（第54轮补充审计 `26ea619` PASS
conditional、新 P3×2）。本轮按 frank 2027-01-01 命令，
严格隔离只用十二层独立代码/数据/环境；未碰
V2/V3.6 系列、券商、任何订单，未复用其他系统
collector/Engine/DB/缓存/运行时/配置。未上传 Raw、
未更新队列/状态（主协调做）。本报告不自称 PASS，
待独立审计。**NOT DEPLOYABLE**。

## 结论摘要

- P3-1 动态导入列明盲区：审计具名的拼写
  （`builtins.__import__` 属性调用、元组解包、注解
  赋值、海象、容器取值、默认参数、类属性、别名
  赋值链）已用作用域感知 AST 绑定分析修复并有独立
  攻击测试；无法可靠识别的拼写明确具名披露，
  **不声称覆盖全部**。真实闭包 13 文件
  `banned=[]`、`dynamic={}`。
- P3-2 `crosses` 语义：确认为 RF_low 金叉数
  （pooled 87），非全部金叉（pooled 593）。已加
  显式 `rf_low_crosses` 别名与 `all_crosses` 分母、
  修正文档/说明并加一致性测试；历史冻结 results
  文件未篡改（补充 results sha256 仍 `34d5da44…`）。
- 近重复：均匀 tick 偏移、等比缩放、仿射变换复制
  现于 claim 前拒绝（差分/比率/仿射不变量，90%
  阈值冻结未调整）；>10% 局部修改仍可绕过（边界
  明示）；重复行多重集误拒已用唯一行 ≥50% 门槛
  缓解。评估器 claim 前 REFUSED、compute=0 语义
  不变（合成攻击测试钉住）。
- RF_low 延迟敏感完整矩阵（旧 20 天探索、非 OOS）：
  pooled 延迟 0/1/2/3/5 根净收益
  +568.03 / -129.86 / -511.09 / -333.19 / -494.05
  美元；延迟 1 根转负精确复现第54轮补充数字。
  入场价平均多付随延迟上升（信号级隐含滑点
  3.38/7.09/7.34/7.57bp），TP 笔数 44→34→30→29→30，
  止损笔数 13→19→20→17→21；扣费滑点后正期望只在
  延迟 0 且滑点 ≤ 约 3.7bp/边时成立，bootstrap
  95% CI 仍跨零。**不挑组、不选延迟、不改阈值**，
  RF_low 冻结定义不变。
- 日历：规则日历非官方权威，真实 H1-H4 前官方
  NYSE 全区间核对前置条件保持披露、未冒充满足。
- Holdout 2/13 只计数：未读未开放日、未运行
  H1-H4、未创建/消耗 claim、未生成真实 results、
  未换窗口未调标准。P8 人工标签 0/100，真实
  滑点 n=0。

## 1. P3-1 动态导入扫描盲区（corecap/round52.py）

`_dynamic_import_calls` 重写为作用域感知 AST 绑定
分析：module/function/class/lambda/comprehension
作用域、别名 fixpoint 传播、global/nonlocal 重定向、
参数与内层定义遮蔽外层别名。覆盖拼写：

- 属性调用 `<obj>.import_module(...)`、
  `<obj>.__import__(...)`（含 `builtins.__import__`）；
- `from importlib import import_module [as x]`、
  `from importlib import *`、`from builtins import
  __import__ [as x]`；
- 赋值别名全形式：普通、多目标、元组/列表解包
  （嵌套、逐元素）、注解赋值、海象（绑定与立即
  调用）、for/推导式目标遍历含该 callable 的容器
  字面量、函数/lambda 默认参数；
- 类属性：`class C: f = ...`、`C.f = ...`、
  `self.f = ...` 后 `<obj>.f(...)`（属性名全文件
  追踪）；
- 容器取值：`[im][0]`、`(im,)[-1]`、
  `{"f": im}["f"]`、`box = [im]; box[0]`、
  `box[0] = im; box[0]`；
- 跨绑定形式与跨作用域的别名链。

保守误报（明示）：任意对象的 `.import_module`/
`.__import__` 属性调用不论类型均列明；同作用域把
别名重绑定为非 callable 仍列明（与顺序无关）；
属性名全文件追踪而非按对象。参数遮蔽与内层定义
遮蔽已不再误报（第54轮审计指出的保守误报之一
已消除，测试钉住）。

无法可靠识别、明确 out-of-scope（docstring、
results 与本报告三处具名，**不声称覆盖全部**）：
eval/exec/compile；getattr/setattr 计算名；
`__builtins__`/`globals()`/`locals()`/`vars()`/
`__dict__` 下标取值；functools.partial 等包装；
函数返回值、作为参数传入无动态默认值的形参；
计算容器键/下标、append/extend/update 变异、
跨模块属性传递；描述符/元类 `__getattr__`；
monkeypatching；
`importlib.util.spec_from_file_location`/
`exec_module`（评估器因此列为显式闭包入口）。

真实代码闭包扫描（入口 round55 + supplement +
round53 + round52 + calendar + evaluator）：13 文件，
`banned_anywhere=[]`，
`dynamic_import_calls_not_followed={}`；lazy 函数级
导入仍为 evidence.py 的
execution.paper/market_data.feed/monitoring.health
（列明不跟随，既有口径）。列明仅为证据清单，
不作 banned 判定。

攻击测试：`tests/test_round55.py` 参数化 26 种
列明拼写 + 7 种不误报对照 + out-of-scope 残余
钉住测试，全部通过（见测试节）。

## 2. P3-2 crosses 字段语义

核实：`corecap/round54_supplement.joint_sep_dev`
与 `corecap/round53.signal_quality` 的 per-cell/
per-bucket `crosses` 输入列表均为 RF_low 过滤后
金叉，故计数是 RF_low 金叉数（train 67 /
validation 20 / pooled 87），全部金叉为
392 / 201 / 593，RF 金叉 105 / 29 / 134。
数字本身正确，字段名与 note 未明示口径（审计
P3-2 属实）。

修复（兼容优先）：

- 每格/每桶新增显式 `rf_low_crosses`，`crosses`
  保留为 legacy 别名（值恒等，一致性测试钉住）；
- 新增 `all_crosses` 全信号分母与
  `crosses_field_semantics` 说明字段，note 同步
  明示；
- 历史冻结结果文件不篡改：补充
  `experiments/round54_supplement/results.json`
  sha256 仍 `34d5da44…`（测试钉住前缀）；重跑
  round52/53/补充的 diff 仅 import_closure 说明/
  别名字段/semantics 说明，数值不变（逐项核对，
  见测试节）。新研究（round55 results）字段命名
  一律用 `rf_low_crosses`/`all_crosses` 明示口径。

## 3. 近重复检测增强（experiments/round51_oos/evaluator.py）

90% 匹配阈值与 ≥300 根重叠**冻结未调整**，未做
事后调参。新增三条对齐不变量判据（任一 ≥90%
即 claim 前 REFUSED 并列明两日与判据）：

- 均匀 tick 偏移：对齐行差分向量 B-A 的众数
  占比（差分不变量；众数为零即行相同，含头/尾
  截断）；
- 等比缩放：收盘比值 B/A 落入某个 2bp 窗口的
  行占比（比率不变量）；
- 仿射变换：收盘价距候选直线 `a*A+c` ≤2 分钱
  的行占比（锚点对生成候选直线）。

多重集判据加唯一行门槛：仅当两日唯一行占比均
≥50% 时才拒绝，少量重复行构成的同多重集不同
顺序真实不同日不再误拒（P3-c 缓解）；高唯一行
乱序复制仍拒绝。

筛选与性能：共享行/差分多重集/差分符号三重
筛选后才做不变量扫描。精确变换复制（偏移/
缩放/仿射 + ≤10% 改动行）在命中偏移处差分符号
匹配 ≥约 80%（改动行外符号保持或归零），75%
符号筛选不会漏检此类攻击；旧 20 天真实不同日
符号匹配最坏 64.9%。13 天合成不同日扫描
<0.1 秒量级（测试上限 5 秒）。

误报边际（旧 20 天 190 对全扫描实测，results
`near_duplicate`）：相同行占比 0、众数差分占比
≤0.67%、比值窗口占比 ≤8.1%、符号匹配 ≤64.9%，
均远低于 90%；唯一行占比最小 99.74%，多重集
门槛对真实流动日不生效。合成 distinct 随机
游走 13 天不误拒。

边界/漏报（明示，信任模型不变）：改动 >10% 行
仍绕过全部判据（39/390 改动被拒、40/390 通过，
含偏移复制）；时变非均匀偏移、非线性变换、
低唯一行日（<50%）乱序复制可绕过；仿射候选
直线来自锚点对，改动命中全部锚点可绕过仿射
判据（偏移/缩放判据不受影响）；同多重集不同
顺序且唯一行 ≥50% 仍拒绝（理论误拒可能，拒绝
在 claim 前、不消耗 claim、可核对重试，保守
方向）。协调者信任边界与首日身份确认不变。

语义保持：合成供给攻击（偏移 +0.01/+1.37、
缩放 ×1.001/×1.01/×0.95、仿射、偏移+39 行
改动、截断偏移/缩放）全部 REFUSED、
compute 计数 =0、无 claim/result 文件生成
（测试钉住）。

## 4. RF_low 延迟敏感完整矩阵（corecap/round55.py）

口径：复用第54轮补充研究代码/数据口径
（`prepare`/`universes`/`_simulate_variant`），
RF_low 冻结 streaming RALLY_FADE AND sep<=5.5799
AND dev_sma20_pct<=0，TP +0.30%、SL -0.25%、
最长持有 60 根、费用 $4.20 往返、主滑点
2bp/边；信号特征/标签在金叉处冻结，仅入场
索引后移，去重/占用由冻结模拟器重算（无未来
函数）。延迟 0/1/2/3/5 根（1/2/3 为主敏感性，
5 与补充轮连续性对照），train 13 天 /
validation 7 天 / pooled 20 天三分完整矩阵，
不挑组、不选延迟。旧 20 天为复用探索数据，
**非 OOS**。产物 `experiments/round55/results.json`
sha256 `620b8919…`，重跑字节一致。

### 4.1 收益与出场贡献（pooled）

| 延迟 | 笔数 | 净收益$ | 期望$/笔 | 胜率 | TP笔/净$ | DEATH笔/净$ | STOP笔/净$ |
|---|---|---|---|---|---|---|---|
| 0 | 83 | +568.03 | +6.84 | 54.2% | 44/+2095.79 | 26/-722.32 | 13/-805.44 |
| 1 | 80 | -129.86 | -1.62 | 48.8% | 34/+1618.81 | 27/-570.57 | 19/-1178.10 |
| 2 | 82 | -511.09 | -6.23 | 42.7% | 30/+1428.60 | 31/-691.31 | 20/-1239.73 |
| 3 | 78 | -333.19 | -4.27 | 43.6% | 29/+1381.51 | 31/-636.54 | 17/-1053.99 |
| 5 | 77 | -494.05 | -6.42 | 42.9% | 30/+1429.04 | 26/-621.26 | 21/-1301.83 |

（延迟 2/3 另有 END_OF_DAY 1 笔。train/validation
分拆见 results：延迟 1 根 train +271.57→-289.88、
validation +296.46→+160.02，转负主要由 train
驱动；各延迟 train+validation 净收益与 pooled
相加一致，测试钉住。）

机制分解：延迟后 TP 笔数单调减少、止损笔数
增加，DEATH_CROSS 净亏大体稳定。延迟交易的
交叉集合是延迟 0 交易的子集（only-at-delay
=0），延迟 1/2/3/5 分别有 3/1/5/6 笔延迟 0
交易因占用/去重消失；匹配交易净变化
-774.12/-1141.06/-874.83/-988.02 美元，说明
转负不是笔数变化，而是同一批信号入场变晚后
出场结构恶化。

### 4.2 入场价变化与潜在滑点

信号级（全部 87 个 RF_low 金叉）入场价平均
多付：延迟 1/2/3/5 根隐含滑点
3.38/7.09/7.34/7.57bp；匹配交易入场价中位
多付 0.0264%/0.0417%/0.0628%/0.0743%。即金叉
后价格平均继续上行，晚入场系统性买贵，且
TP 距离被压缩、SL 距离被拉近——与 TP 笔数
下降、止损上升一致。真实滑点仍 n=0，以上为
延迟本身的隐含成本，不含券商滑点。

成本网格（重模拟，pooled）：延迟 0 在
0/2/3/5bp 滑点净收益 +1230.26/+568.03/
+236.95/-425.25，盈亏平衡滑点约 3.72bp/边；
延迟 1 盈亏平衡约 1.59bp/边（主口径 2bp 已
转负），延迟 2/3/5 约 0.44/0.93/0.39bp/边。
费用翻倍（$8.40）延迟 0 净 +219.43，延迟 ≥1
全部为负。

### 4.3 Regime 标签相对金叉时间

stream 标签在金叉处恒 RALLY_FADE（构造）；
入场根仍为 RALLY_FADE 的占比随延迟
96.5%→95.3%→82.4%→68.2%→52.4%（分母为入场
根在日内的金叉）。raw 标签在金叉处仅 56.3%
为 RALLY_FADE（其余 UNKNOWN 24 个等，见
results），即 streaming 平滑标签与 raw 即时
标签本就经常不一致，延迟进一步放大标签
陈旧。标签年龄/段延迟分位数、交易出场根
标签分布见 results `regime_timing`。P8 人工
标签 0/100，不声称标签准确率。

### 4.4 非 TP 为何难达 TP

pooled 非 TP 笔数 39→46→52→49→47，MFE 中位
0.1386%/0.1388%/0.1267%/0.1233%/0.1107%，距
TP +0.30% 的中位距离约 0.16-0.19 个百分点；
MFE≥0.25% 的近失笔数仅 2/12/8/10/4，
MFE≥0.29% 为 0/5/4/1/0。多数非 TP 交易入场
后最大顺行幅度只有 TP 的一半左右便被死叉/
止损带走，不是差一口气——固定 +0.30% TP 对
这类信号的典型顺行幅度偏远，正期望依赖
少数走满 TP 的交易（延迟 0 TP 净 +2095.79
覆盖 DEATH+STOP 合计 -1527.76）。诊断口径，
TP 不改、不选新 TP。

### 4.5 市场状态集中度与正期望稳定性

pooled 延迟 0：20 天中 13 天净正，最佳日
20261218 净 +142.78（占总净 25.1%），去掉
最佳日剩 +425.25，留一日期望范围
+5.32~+9.45 美元/笔；但 bootstrap 交易级
95% CI [-3.01, +16.20]、日聚类 CI
[-1.11, +15.65] 均跨零，正概率 91%/96%——
旧数据正期望不显著。延迟 ≥1 后正概率降至
37%/11%/20%/11%（交易级），正期望不稳定。
按当日涨跌（收盘后才知，仅描述集中度）：
延迟 0 交易集中于 day_ret>0.5%（42 笔，
+610.73）与 day_ret<=-0.5%（35 笔，+43.46）
两端，中间状态样本极少；延迟 1 后
day_ret>0.5% 仍 +300.43、其余状态转负。
按 raw regime、标签年龄、sep/dev 桶、入场
时段的完整集中度矩阵见 results，不选桶。

结论：RF_low 旧 20 天正期望对 1 根入场延迟
脆弱、对滑点 >约 3.7bp/边脆弱、统计不显著；
这强化而非削弱「未证盈利、NOT DEPLOYABLE」
口径。不据此调阈值/TP/SL/预注册窗口。

## 5. 日历与 holdout 证明

- 日历证据复用补充轮（2026-2028 已知表对照、
  相邻 FULL 日、旧 20 天连续性），results
  `calendar.precondition` 明示：规则日历非权威，
  真实 H1-H4 前须官方 NYSE 日历全区间核对，
  本轮不满足也不豁免该前置条件。
- Holdout 2/13 只计数：`load_days` 数据
  ≤20261228（results `data_days` 最大值核），
  未读未开放日；未运行 H1-H4；真实
  `experiments/round51_oos/CLAIM.json` 与
  `results.json` 不存在，`claim_status=NO_CLAIM`
  （开始/结束均核，目录只有 evaluator.py 与
  README.md）；未创建/消耗 claim、未生成真实
  results、未换窗口、未调标准。
- P8 人工标签 0/100，真实滑点 n=0，
  manifest55 `f77b7b1c…` drift={}（归一化
  SHA 复算，测试钉住）。

## 6. L1/L4/L5/L6/L8/L11 层状态

- L1 数据 PARTIAL：旧 20 天连续性/日历证据
  复用；规则日历非权威，官方核对仍前置。
- L4 Regime PARTIAL：标签相对金叉/延迟/入场/
  出场时序矩阵新增；P8 0/100，无准确率声称。
- L5 信号 PARTIAL：延迟敏感完整矩阵确认
  1 根脆弱性；无候选选出。
- L6 评分 PARTIAL：sep/dev 联合与桶集中度，
  crosses 语义修正；无评分/阈值变更。
- L8 执行生命周期 PARTIAL：评估器近重复
  不变量 claim 前硬化；真实 claim/result 不存在，
  未跑 H1-H4。
- L11 监控 PARTIAL：claim_status NO_CLAIM；
  动态导入闭包列明扩展，out-of-scope 具名。
- 其余层不变；PASS6/PARTIAL6/FAIL0 不变，
  不声称任何层通过。

## 测试（原始计数）

- 定向 round55：53 passed。
- 回归 round51+52+53+54+补充+55：198 passed
  （145+53）。
- 全量 `.venv/bin/python -m pytest tests -q`：
  **733 passed in 169.19s exit 0**（本轮命令口径
  为 tests 目录；第54轮补充的 1290 为
  tests+validation 口径，两者不可直接相减）。
- results55 重跑字节一致，sha256 `620b8919…`；
  results52/53/补充重跑 diff 仅 import_closure
  说明/别名字段/semantics 说明，数值不变。
- 密钥扫描：本轮文件无密钥/Token/密码命中
  （grep 模式扫描，gate token 仅为既有代码
  标识符）；四脏文件未碰，sha256 与审计报告
  一致（ALL.txt `aa4d9b8d…`、ROUND41 报告
  `922257c4…`、BOOTSTRAP 审计 `f1e42cb0…`、
  label_replacement_record `e0a81d13…`）。

## 改动文件

- `corecap/round52.py`：动态导入绑定分析。
- `corecap/round53.py`、`corecap/round54_supplement.py`：
  crosses 语义别名/分母/说明。
- `experiments/round51_oos/evaluator.py` + `README.md`：
  近重复不变量判据、唯一行门槛、披露更新。
- `corecap/round55.py` + `experiments/round55/results.json`：
  延迟敏感完整矩阵与 P3 证据。
- `tests/test_round55.py`：53 项定向测试。
- 本报告。未改队列/状态/日报，未上传 Raw。

## 未完成项 / 残余

- 独立审计未做（本报告不自称 PASS）；Raw 上传
  与队列/状态回填待主协调。
- 动态导入 out-of-scope 拼写（eval/getattr/
  __builtins__ 字典/partial/返回值等）仍不可靠
  识别，已具名披露，不声称覆盖全部。
- 近重复 >10% 改动、时变偏移、非线性变换、
  低唯一行乱序、仿射锚点全命中仍可绕过；
  90% 阈值冻结不为此调整，属协调信任边界。
- 官方 NYSE 日历全区间核对、P8 人工标签
  100 个、真实滑点积累、holdout 凑满 26 完整
  日与协调授权均未完成；RF_low 未证盈利，
  **NOT DEPLOYABLE**。
