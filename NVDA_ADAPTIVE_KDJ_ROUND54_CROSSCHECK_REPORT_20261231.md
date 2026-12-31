# NVDA Adaptive KDJ 第54轮第二交叉复核报告（2026-12-31，北京时间）

复核范围（Round54 整体）：dev `4814381`（基线
`d23787e`）+ 独立审计 `88236f0` PASS conditional
（新 P3×3）+ 协调回填 `92e24ac` + 补充 dev
`d0f8099` 及其独立审计（同日补充审计报告）。
本复核为第二交叉：不重复第一审计的全部探针，
以独立抽查核「审计结论是否仍成立、补充是否引入
回归、残余是否如实披露」。只读，未改开发代码；
本报告与补充审计报告为唯一提交文件。未改队列/
状态/日报，未上传 GitHub（Raw 待主协调）。

## 结论

**PASS conditional（与第一审计一致）。无 P0/P1/P2；
新 P3×2 披露级（见补充审计报告 P3-1/P3-2）。**
第53轮 P3×2（条件导入闭包盲区、近重复复制）在
补充后仍关闭；第一审计新 P3×3 中 P3-a 已修、
P3-b/c 已具名披露；补充的日历更正堵上 Round53
遗留的 FULL 日漏供绕过。holdout 2/13 只计数，
P8 人工标签 0/100，真实滑点 n=0，策略未证盈利，
**NOT DEPLOYABLE**，不表示可跑真实 H1-H4。

隔离：只在本项目；未碰 NVDA V2/V3.6/四版本/formal
executor/supervisor/systemd/正式 DB；未连券商、
未下单、未付费。真实
`experiments/round51_oos/CLAIM.json`/`results.json`
全程不存在（`claim_status=NO_CLAIM`）。四脏文件
未碰未提交，sha256 与既往一致（ALL.txt
`aa4d9b8d…`、ROUND41 `922257c4…`、BOOTSTRAP
`f1e42cb0…`、label_replacement `e0a81d13…`）。

## 交叉抽查（独立于第一审计探针）

1. **P3-1 条件导入闭包仍关闭**：独立变体复测——
   try 内 `import socket`、if 内 `import subprocess`、
   class 体内 `import socket` 均检出 banned；函数级
   import 仍 lazy 列明不误报；`__main__` 守卫
   `import sys` 不误报。补充对 `round52.py` 的改动
   仅 `_dynamic_import_calls` 绑定追踪，未动闭包
   跟随逻辑（diff 复读），回归 round54 测试在
   145 项内全过。
2. **P3-2 近重复仍关闭**：直测
   `_near_duplicate_pair`——全同、反序（多重集）、
   改动 9.7% 行均捕获；真实不同日无误拒；亚分钱
   差异 cent 舍入同行。残余绕过（均匀 tick 偏移、
   等比缩放、>10% 改动）与多重集误拒构造均复现
   且已在评估器/README 具名（P3-b/c 披露属实），
   90% 阈值冻结未调。
3. **动态导入列明（P3-a）**：from-import/别名/
   赋值链/`name=` 拼写列明复测通过，实际闭包
   12 文件 banned=[] dynamic={}；未具名拼写盲区
   （`builtins.__import__` 属性、元组解包、注解
   赋值、海象、容器、默认参数、类属性）与保守
   误报为新 P3-1，披露级，实际文件干净。
4. **日历与连续性（补充新增面）**：2026–2028
   已知表、11 个相邻 FULL 日、历史抑制案例、
   2022–2035 通则穷举全过；真实模式元数据漏供
   20270617/20270702/20271223/20271230/20271231
   逐一 REFUSED 并列明，提前收盘缺席允许、
   提前收盘冒充完整日拒绝，探针未写 claim。
   Round53 平移口径确为错误、补充更正方向正确，
   且与仓内 `fetch_holdout` 已知表由矛盾转为一致。
5. **研究面**：补充 results 重跑字节一致
   （`34d5da44…`）；联合矩阵/转移/延迟/MFE 三分
   内部一致性复算全过，pooled 83/+568.03、
   延迟 1 根 -129.86 脆弱性、非 TP 近失分布与
   报告一致；完整矩阵无调参选优，RF_low 与
   预注册冻结未动。`crosses` 口径未明示为新
   P3-2（数字正确）。
6. **manifest/holdout/CLAIM**：manifest55
   `f77b7b1c…`、`_drift()={}` 独立复算；holdout
   2/13 只计数、数据 ≤20261228；真实 CLAIM/
   results 不存在。第一审计「results52/53 重跑
   diff 仅 import_closure」在补充后扩展为
   results53 另含日历文案 1 处，数值不变——与
   日历对旧 20 天分类不变（仅 20261224 提前、
   缺失 FULL=[]）互相印证，未见数值漂移证据。

## 测试（原始计数，独立复跑）

- 定向补充+日历更正：**47 passed in 2.65s**。
- 回归 round51+52+53+54+补充：**145 passed in
  58.91s**。
- 隔离全量 `pytest tests validation -q`：
  **1290 passed in 1168.18s exit 0**（独立隔离复跑，与开发 1290 一致）。
- 自写探针 272 项通过（7 项初判失败甄别为探针
  期望错误，修正后无真失败；明细见补充审计
  报告方法节）。

## 与第一审计结论的对照

- 一致：PASS conditional、无 P0/P1/P2、
  NOT DEPLOYABLE、holdout/P8/滑点状态、manifest
  与 CLAIM 状态。
- 推进：P3-a 由「未列明」变为「已修 + 新盲区
  具名待披露（新 P3-1）」；P3-b/c 由审计具名
  变为代码/README 具名；日历残余由「NewYear/
  Juneteenth 相邻未核」变为「已核验更正、规则
  日历仍非权威」。
- 无分歧项；未发现第一审计漏报的 P2 级问题。
  条件不变：真实 H1-H4 前须官方 NYSE 日历全
  区间核对 + 协调授权，本复核不解除任何闸门。
  **NOT DEPLOYABLE**。Raw 待主协调。
