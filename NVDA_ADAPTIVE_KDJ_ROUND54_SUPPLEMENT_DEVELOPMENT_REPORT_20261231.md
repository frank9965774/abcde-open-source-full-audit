# NVDA Adaptive KDJ 第54轮补充开发报告（2026-12-31，北京时间）

基线：Round54 dev `4814381` / 独立审计 `88236f0` PASS
conditional（1245 passed，新 P3×3 披露），协调回填 HEAD
`92e24ac`。本补充按 frank 2026-12-31 23:26 指令补三项
缺口：交易日历残余、L1/L4/L5/L6/L8/L11 核心研究推进、
新 P3×3 可修项。**不自称审计 PASS，待独立审计。
NOT DEPLOYABLE。** Raw 待主协调上传（未上传 GitHub，
未改队列/状态/日报）。

隔离：只改本项目文件（清单见末节）；未碰 NVDA V2/V3.6/
四版本/formal executor/supervisor/systemd/正式 DB；
未连券商、未下单、未付费、未复用他系统。RF_low 与
预注册冻结未动；holdout 2/13 只计数，未读未开放日
（数据 ≤20261228）；未跑 H1-H4、未占真实 claim
（`experiments/round51_oos/CLAIM.json`/`results.json`
全程不存在）；P8 人工标签 0/100；真实滑点 n=0。
四脏文件未碰未提交，sha256 与开始一致：ALL.txt
`aa4d9b8d…`、ROUND41 报告 `922257c4…`、BOOTSTRAP
审计 `f1e42cb0…`、label_replacement_record
`e0a81d13…`。

## 1. 交易日历残余：核验结论与代码修复

### 核验（已知日期表对照，不伪造官方日历）

对照来源：NYSE Group 2025/2026/2027 假日与提前收盘
公告（Business Wire，经 Nasdaq 转载：
https://www.nasdaq.com/press-release/nyse-group-announces-2025-2026-and-2027-holiday-and-early-closings-calendar-2024-11 ）；
2026–2028 NYSE 日历汇总（
https://www.insiderfinance.io/stock-market-holidays ）；
Juneteenth 相邻日核验（
https://legalclarity.org/is-the-stock-market-closed-on-june-19th-juneteenth-hours/ ）；
周六元旦不补休的 Rule 7.2 口径见 NYSE Group
2022/2023/2024 公告（
https://www.nasdaq.com/press-release/nyse-group-announces-2022-2023-and-2024-holiday-and-early-closings-calendar-2021-12 ）；
仓内已知表 `validation/fetch_holdout.py`
NYSE_HOLIDAYS/NYSE_EARLY_CLOSE（2026–2027）。

核验结论（2026–2028 特殊日全表已钉入
`corecap/round54_supplement.py:KNOWN_2026_2028` 并由
测试逐日对照）：

- 2026：10 个全日休市，提前收盘仅 20261127、
  20261224；20260618（Juneteenth 前日）、20260702
  （Jul4 周六、0703 补休前日）、20261231 均为 FULL。
- 2027：10 个全日休市，提前收盘仅 20271126；
  20270617、20270702、20271223、20271230、20271231
  均为 FULL（Juneteenth 周六→0618 补休、Jul4 周日
  →0705 补休、Dec25 周六→1224 补休、Jan1 2028 周六
  不补休，1231 正常全日）。
- 2028：9 个全日休市（无元旦休市），提前收盘
  20280703、20281124；20280616、20281222、20281226
  均为 FULL。三年交易日（工作日−休市）各 251 天。
- 通则：提前收盘只有感恩节次日、Jul4 为周二至周五
  时的 Jul3、Dec25 为周二至周五时的 Dec24；Jul4/
  Dec25 为周一/周六/周日时相邻提前收盘**取消而非
  平移**；无新年/Juneteenth 相邻提前收盘；周六元旦
  不补休（Rule 7.2 年末例外），周日元旦顺延周一。

### 发现的真实错误与修复

Round53 的"观察日相邻提前收盘平移"与官方口径相反，
且周六元旦被误判补休：旧规则日历把 20260702、
20270702、20271223 等 FULL 日判为 EARLY_CLOSE
（评估器连续性门允许提前收盘日缺席 → 漏供这些
FULL 日不会被拒绝，窗口可平移），把 20271231 判为
HOLIDAY（真实供给该日会被误拒）；同时与仓内已知表
`fetch_holdout.py` 直接矛盾（该表本就正确）。
`corecap/round52_calendar.py` 已按上通则重写，
docstring 明示更正与来源；`tests/test_round52.py`、
`tests/test_round53.py` 中编码了错误口径的期望已
更正并注明，`corecap/round53.py` 证据文案同步更正
（历史 results.json 不改）。规则日历仍为**非权威
交叉核验**：特殊/临时休市不覆盖，真实运行前仍须
主协调全区间对照官方 NYSE 日历（README 与评估器
docstring 口径保留）。

回归证据：新增测试逐日对照 2026–2028 已知表、
与 `fetch_holdout` 已知表集合相等、11 个相邻 FULL
日、历史抑制案例（20231222/20220701 等 FULL、
20230102/20220620 补休 HOLIDAY）；合成元数据供给
漏供 20990702（Jul4 2099 周六，修正后 FULL）被
连续性门 REFUSED 并列明日期、无 claim 写入——旧
日历下该漏供会通过。旧 20 天在修正日历下：仅
20261224 为 EARLY_CLOSE，其余 FULL，区间内缺失
FULL 日 = []（研究结果不变，见 §4 产物对照）。

## 2. 核心研究推进（旧 20 天，完整矩阵，不调参不选优）

新增 `corecap/round54_supplement.py` +
`experiments/round54_supplement/results.json`
（sha256 `34d5da44…`，可复现重跑）。RF_low 冻结
（streaming RALLY_FADE、sep<=5.5799、dev<=0、TP
+0.30%/SL -0.25%/60 根/$4.20/2bp）：train 63 笔
净 +271.57 美元、validation（复用）20 笔 +296.46、
pooled 83 笔 +568.03、期望 +6.84 美元/笔，与既有
口径一致（非新证据、非盈利证明）。四项真实新增
分析（train/validation/pooled 三分完整矩阵）：

- **L5/L6 联合信号质量 sep×dev 4×3 矩阵**（Round53
  只有边际分桶）：pooled 12 格笔数和 = 83；sep<=0
  三格全空（无交叉）；最大格 0<sep<=2 & -0.2<dev<=0
  为 22 笔净 +587.78，-0.5<dev<=-0.2 三格全为负
  （15/12/6 笔，净 -241.14/-243.14/-102.09）。
  小格、复用数据，只披露不选格不调阈。
- **L4 Regime 转移矩阵**（Round53 只有一致率/段长/
  延迟）：pooled 流式标签转移 562 次；RALLY_FADE
  转出 118 次，去向 DIP_REBOUND 43（36.44%）、
  UNKNOWN 41（34.75%）、RANGE 17、DOWNTREND 15、
  UPTREND 2。描述性稳定度，无标签真值（P8 0/100），
  不宣称准确率。
- **L4/L5 入场延迟因果诊断**（特征/标签在金叉处
  冻结，入场推迟 k 根，去重/占用按冻结模拟器重算；
  k=0 即冻结规则且精确复现 83 笔/+568.03）：
  pooled 延迟 1/2/3/5 根净 -129.86/-511.09/
  -333.19/-494.05 美元（80/82/78/77 笔），train
  延迟 1 根即转负（60 笔 -289.88），validation
  延迟 2 根转负。结论：旧数据上的正期望对 1 根
  入场延迟极脆弱，时效性是该候选的首要风险之一；
  诊断不选延迟、不改入场规则。
- **L5/L8 MFE/MAE 捕获与非 TP 近失**（入场至出场
  根内，无出场后未来函数）：pooled TP 44 笔净
  +2095.79、DEATH_CROSS 26 笔 -722.32、STOP_LOSS
  13 笔 -805.44；TP 捕获比 gross/MFE 中位 0.9036；
  非 TP 39 笔中 MFE>=0.15% 有 19 笔（48.72%）、
  >=0.20% 仅 4 笔、>=0.25% 仅 2 笔、>=0.29% 0 笔，
  MFE>=0.30% 同根 SL 先检 0 笔——非 TP 单大多离
  TP 很远，下调 TP 救不回多少（与既有 TP 网格
  诊断一致），TP 不动。

L1 日历证据见 §1；L8/L11：真实 claim 状态 NO_CLAIM、
claim/result 不存在，import 闭包（补充模块为入口）
12 文件 banned=[]、dynamic={}。

## 3. P3 修复报告（合并节：第54轮审计新 P3×3）

- **P3-a 动态导入拼写未列明：已修。**
  `corecap/round52.py:_dynamic_import_calls` 新增
  绑定名追踪：`from importlib import import_module`
  及别名、`from builtins import __import__` 及别名、
  `x = importlib.import_module` / `x = __import__`
  简单赋值别名（含链式 fixpoint）、`name=` 关键字
  参数具名。9 种拼写变体测试全部列明且不跟随、
  不判 banned；实际闭包 dynamic 仍 {}。残余边界
  明示：同名本地函数 `def import_module` 不列明
  （非 importlib 绑定，测试钉住）；eval/exec/
  getattr(importlib,…)/spec_from_file_location 仍
  out of scope（既有披露不变）。
- **P3-b 全 bar 均匀 tick 偏移复制绕过近重复：具名
  披露。** 评估器代码注释与 README 已明示"全部
  OHLC 均匀偏移（如 +0.01，收益序列相同）可绕过"，
  90% 阈值冻结不为此调参，属协调信任边界残余
  （审计建议即明示，不要求改算法）。
- **P3-c 重复行同多重集理论误拒：具名披露。**
  评估器与 README 已明示构造、真实旧 20 天共享
  行 0、拒绝在 claim 前可核对重试（保守方向）。

## 4. 测试与产物对照（原始计数）

- 定向 `tests/test_round54_supplement.py`（45 项：
  日历已知表/相邻 FULL/特殊日/连续性漏供拒绝、
  动态拼写 9 变体+无误报+实际闭包、P3-b/c 披露
  存在、联合矩阵/转移/延迟0复现/MFE 不变量、
  results 产物一致性）：与更正的 round52/53 日历
  测试合跑 **47 passed in 2.93s**。
- 回归 round51+52+53+54+补充：**145 passed in
  57.79s**。
- 全量 `.venv/bin/python -m pytest tests validation
  -q`：**1290 passed in 754.87s exit 0**（第54轮
  1245 + 本轮新增 45，计数吻合）。
- manifest55：`f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c`
  不变，55 文件，`_drift()={}`。
- 既有产物重跑（写 /tmp，未覆盖历史）：results52
  重跑 `f270d8d3…` 与第54轮重跑相同，逐字段 diff
  6 处全在 import_closure 证据子树；results53 重跑
  `74c88a0a…`，diff 8 处 = import_closure 7 处 +
  observance_early_close 更正文案 1 处。全部数值/
  研究结论零变化（日历更正不影响旧 20 天分类与
  任何交易数字）。
- 补充 results 重跑可复现：`34d5da44…`（见 §2）。
- 密钥扫描只报计数：round52.py 2、calendar 0、
  round53.py 1、round54_supplement.py 0、evaluator
  11、README 2、补充测试 1（均为既有词面引用，
  未贴任何值）；新增代码 TODO/FIXME/
  NotImplemented/placeholder 计数 0。

## 5. 改动文件与残余状态

改动：`corecap/round52_calendar.py`（日历更正）、
`corecap/round52.py`（P3-a）、`corecap/round53.py`
（证据文案更正）、`corecap/round54_supplement.py`
（新增研究）、`experiments/round54_supplement/
results.json`（新增产物）、`experiments/round51_oos/
evaluator.py` + `README.md`（P3-b/c 与日历口径
披露）、`tests/test_round54_supplement.py`（新增）、
`tests/test_round52.py` + `tests/test_round53.py`
（错误日历期望更正）、本报告。

残余：规则日历非权威（特殊休市不覆盖，官方全区间
核对仍必需）；近重复 >10% 改动/等比缩放/均匀 tick
偏移绕过与重复行误拒为披露残余；动态导入 eval/
exec 等 out of scope；入场延迟脆弱性为旧数据诊断，
未证伪也未证明 RF_low。holdout 2/13 只计数，P8
0/100，真实滑点 n=0，策略未证盈利，
**NOT DEPLOYABLE**，待独立审计，不自称 PASS。
Raw 待主协调上传；队列/状态/日报由主协调回填。
