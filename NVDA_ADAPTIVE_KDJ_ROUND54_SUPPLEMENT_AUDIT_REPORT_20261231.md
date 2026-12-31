# NVDA Adaptive KDJ 第54轮补充独立审计报告（2026-12-31，北京时间）

审计对象：补充开发 commit `d0f8099`（基线 `92e24ac`，
第54轮 dev `4814381` / 独立审计 `88236f0` PASS
conditional、新 P3×3），开发报告
`NVDA_ADAPTIVE_KDJ_ROUND54_SUPPLEMENT_DEVELOPMENT_REPORT_20261231.md`。
审计方与开发方独立，只读审计代码/测试/报告，未改开发
代码；本报告与交叉复核报告为唯一提交文件。未改队列/
状态/日报（主协调回填），未上传 GitHub（Raw 待主协调）。

## 结论

**PASS conditional。无 P0/P1/P2；新 P3×2（均为披露级
残余，实际闭包干净、保守方向）。** 日历更正真实且
重要（Round53 平移提前收盘确为错误、曾让 FULL 日漏供
绕过连续性门，现已堵）；P3-a 列明拼写真实修复；
P3-b/c 具名披露属实；新研究矩阵复算抽查一致、完整
矩阵无调参选优。本结论**不**表示可部署、**不**表示
可跑真实 H1-H4；holdout 2/13 只计数（未读未开放日，
数据 ≤20261228），P8 人工标签 0/100，真实滑点 n=0，
策略未证盈利，**NOT DEPLOYABLE**。

隔离：只在本项目；改动清单 11 文件与开发报告一致
（`git diff 92e24ac..d0f8099` 核）；未碰 NVDA
V2/V3.6/四版本/formal executor/supervisor/systemd/
正式 DB；未连券商、未下单、未付费；新增代码无
socket/subprocess/urllib/requests 导入（grep 核，
`socket` 仅出现在测试的动态导入字符串样本与披露
文案）。真实 `experiments/round51_oos/CLAIM.json` 与
`results.json` 全程不存在（开始/中途/结束均核，
`claim_status=NO_CLAIM`）；合成供给只用元数据/
2099 SYNTHETIC，未写真实 claim。四脏文件未碰未提交，
sha256 与开发报告一致：ALL.txt `aa4d9b8d…`、ROUND41
报告 `922257c4…`、BOOTSTRAP 审计 `f1e42cb0…`、
label_replacement_record `e0a81d13…`。

## 方法

自写攻击探针（/tmp，不入库）272 项检查通过、7 项
初判失败经逐项甄别全为探针期望错误（Jan1 周六年
1 月休市计数期望写错 4 项；20271231 漏供探针供给
区间未覆盖该日 2 项、改起始日后正确拒绝；等差价格
序列 rescale 被对齐扫描意外捕获 1 项、不规则价格
复测确认绕过），修正后无真失败。另跑定向测试、
round51–54+补充回归、隔离全量（见末节），补充
results 独立重跑字节对照，manifest drift 独立复算。

## 1. 交易日历 2026–2028 与相邻日：更正确认

- 2026–2028 已知表逐日对照：2026 休市 10、提前
  20261127/20261224；2027 休市 10、提前仅
  20271126；2028 休市 9（周六元旦不补休）、提前
  20280703/20281124；三年交易日各 251，与
  `KNOWN_2026_2028` 及仓内 `fetch_holdout.py`
  2026–2027 已知表集合相等（独立复算）。
- 相邻 FULL 日全核：20260618/20260702/20261231、
  20270617/20270702/20271223/20271230/20271231、
  20280616/20281222/20281226 均为 FULL；无新年/
  Juneteenth 相邻提前收盘。历史案例独立核：
  20211231 FULL、20230102 HOLIDAY（元旦周日顺延）、
  20220617 FULL/20220620 HOLIDAY、20221223 FULL、
  20231222 FULL、20230703/20240703/20251224
  EARLY_CLOSE、20210618 非休市（Juneteenth 2022
  起）均正确。
- 2022–2035 穷举健全性：休市/提前收盘恒为工作日、
  提前收盘不与休市重叠、感恩节次日恒提前、
  Jul3 提前 ⟺ Jul4 周二至周五、Dec24 提前 ⟺
  Dec25 周二至周五、周六元旦年（2022/2028/2033/
  2039）前一 Dec31 恒 FULL 且当年无元旦休市，
  全部成立。抑制而非平移的通则实现与披露一致。
- 残余（既有披露，非新缺陷）：规则日历非权威，
  特殊/临时休市不覆盖，真实运行前仍须官方 NYSE
  日历全区间核对；`fetch_holdout` 已知表只到
  2027 且超覆盖 fail-closed，评估器规则日历可
  外推——两者口径差已在 README/docstring 明示。

## 2. 连续性门漏供：堵漏确认

真实模式元数据探针（不写 claim）：2027-06-14 起
26 完整日基线通过；漏供 20270617 或 20270702
（修正后 FULL）均 REFUSED 并列明
`supply_continuity_missing_full_days:<日期>`；
2027-11-22 起基线通过（20271126 提前收盘缺席
允许），2027-12-01 起漏供 20271223/20271230/
20271231 逐一 REFUSED（旧日历下前两者为
EARLY_CLOSE 可缺席、20271231 为 HOLIDAY 供给反被
误拒，现供给完整日正常通过）；20271126 以完整日
供给被 `nyse_early_close_counted_complete` 拒绝。
合成 20990702 漏供拒绝由定向测试覆盖（47 项内）。
既有披露残余复测属实：FULL 日以不完整（210 根）
供给计为已供给、连续性不拒绝；第 26 完整日之后
漏供不查连续性——均已明示，属协调信任边界。

## 3. P3-a 动态导入拼写：已修确认 + 新 P3-1

开发声称的拼写独立复测全部列明且不判 banned：
`from importlib import import_module` 及别名、
`from builtins import __import__` 别名、
`x = importlib.import_module` 赋值别名及链式
（`f = im`）、`name=` 关键字（常量具名、非常量
`<non-constant>`，`**{...}` 亦列明为非常量）、
函数内 from-import 别名。实际闭包（补充模块等
5 入口，12 文件）`banned=[]`、`dynamic={}` 独立
复算一致；本地 `def import_module` 不列明（无
误报）属实。

**新 P3-1（披露级）**：列明启发式仍有未具名拼写
盲区——`builtins.__import__(...)` 属性调用、元组
解包 `im, x = importlib.import_module, 1`、注解赋值
`im: object = ...`、海象 `(im := ...)(...)`、容器
`[importlib.import_module][0](...)`、默认参数
`def g(f=importlib.import_module)`、类属性
`C.f(...)` 均不列明（探针实测）；`getattr/eval/
__builtins__` 字典式为既有 out-of-scope。反之有
保守误报：from-import 后重绑定本地函数、任意对象
`.import_module` 赋值别名、参数遮蔽同名别名均被
列明。实际文件无任何动态导入、列明仅为证据清单
不作 banned 判定，故 P3 披露级；建议下轮把上述
拼写写入 out-of-scope 具名清单或补绑定追踪，
不要求改判定逻辑。

## 4. P3-b/c 近重复残余：具名披露确认

评估器注释与 README 均已具名 uniform tick-shift
与 repeated-row multiset（定向测试钉住，人工复读
属实），90% 阈值未动。探针直测
`_near_duplicate_pair`：全 bar +0.01 均匀偏移
绕过（P3-b 属实，收益序列相同）；不规则价格
×1.001/×1.01/×0.999 等比缩放绕过（既有披露）；
改动 11.3% 行绕过、9.7% 行被捕获（阈值边界
属实）；两行重复多重集（交替 vs 分块同多重集）
被误拒（P3-c 构造属实，拒绝在 claim 前、保守
方向）；反序复制被多重集捕获、亚分钱差异经
cent 舍入同行、真实不同日无误拒。无新缺陷。

## 5. 研究矩阵复算抽查

- 补充 results 独立重跑（写 /tmp）sha256
  `34d5da44…` 与入库产物字节一致。
- 内部一致性独立复算（train/validation/pooled
  三分全查）：联合 sep×dev 12 格笔数和 = RF_low
  笔数（63/20/83）、格净和 ≈ 总净（271.57/
  296.46/568.03，pooled = train+validation）；
  转移矩阵行和/占比和=1、pooled 总转移 562 =
  train+validation；入场延迟各档 exit_reasons 和
  = 笔数，pooled 延迟 0/1/2/3/5 笔数/净
  83/+568.03、80/-129.86、82/-511.09、78/-333.19、
  77/-494.05 与报告一致，延迟 0 精确复现冻结
  规则；MFE/MAE 按 exit_reason 笔数和 = 总笔数、
  净和 ≈ 总净，pooled TP44/+2095.79、
  DEATH_CROSS26/-722.32、STOP_LOSS13/-805.44、
  非 TP 近失 19/4/2/0（≥0.15/0.20/0.25/0.29%）、
  TP 捕获中位 0.9036 与报告一致。
- 因果口径复读：入场延迟特征/标签在金叉处冻结、
  仅移 `idx` 后由冻结模拟器重算去重/占用，无
  未来函数；MFE/MAE 只用入场至出场根、raw 入场
  价，TP gross 恒 +0.30% 故捕获比 ≤1。完整矩阵
  三分呈现、无选格/调阈/选延迟，脆弱性结论
  （延迟 1 根 pooled 转负）与数字一致，不夸大。
- **新 P3-2（披露级）**：联合矩阵 `crosses` 为
  RF_low 金叉数（pooled 87）而非全部金叉，字段
  名与 note 未明示口径，易误读为全信号分母；
  数字本身正确。建议下轮 note 补一句口径，
  不影响结论。

## 6. manifest / holdout / CLAIM / 隔离

- manifest55：`validation/FROZEN_SHA256.json`
  sha256 `f77b7b1c…`、55 文件、`_drift()={}`
  独立复算一致；补充未动冻结文件。
- holdout 2/13 只计数：补充代码 `load_days`
  数据 ≤20261228（results `data_days` 最大值核），
  未读未开放日；P8 0/100、滑点 n=0 与 results
  字段一致。
- 真实 CLAIM/results 不存在、`claim_status=
  NO_CLAIM`（见结论节）；未跑 H1-H4。
- 隔离见结论节；import 闭包 12 文件 banned=[]
  dynamic={}（§3）。

## 测试（原始计数）

- 定向补充 45 + 日历更正 2：**47 passed in
  2.65s**（独立复跑）。
- 回归 round51+52+53+54+补充：**145 passed in
  58.91s**（独立复跑，与开发 145 一致）。
- 隔离全量 `pytest tests validation -q`：
  **1290 passed in 1168.18s exit 0**（独立隔离复跑，与开发 1290 一致）。
- 开发声称 results52/53 重跑 diff 仅
  import_closure/日历文案、数值不变：本审计以
  回归 145 全过 + 补充 results 字节一致 + 日历
  对旧 20 天分类不变（仅 20261224 EARLY_CLOSE、
  缺失 FULL=[]，results 字段核）佐证，未逐字
  重跑 results52/53（全量已覆盖其测试面）。

## 分级汇总

- P0：无。P1：无。P2：无（Round53 日历错误
  本可致 FULL 日漏供绕过连续性门，属补充已修复
  的历史缺陷，修复经探针确认，不计现行 P2）。
- P3：新 ×2（P3-1 动态导入列明未具名拼写盲区
  + 保守误报；P3-2 联合矩阵 crosses 口径未明示），
  均为披露级；既有披露残余（规则日历非权威、
  近重复 >10%/缩放/tick 偏移绕过与多重集误拒、
  eval/exec 等 out-of-scope、不完整 FULL 计供给、
  26 日后不查连续性）维持明示。
- 条件：真实 H1-H4 前仍须官方 NYSE 日历全区间
  核对 + 协调授权；本 PASS conditional 不解除
  任何闸门。**NOT DEPLOYABLE**。Raw 待主协调。
