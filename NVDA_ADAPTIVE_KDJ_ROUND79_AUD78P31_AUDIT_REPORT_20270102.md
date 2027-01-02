# Round79 AUD78-P3-1 独立审计报告（2027-01-02 北京时间）

审计主体：Round80 独立审计 Agent（开发以外主体）。
审计对象：AUD78-P3-1 处置线（Round79 AUD78 线）——
基线 d1c5d68 → 预注册 6e51dbb（仅 tests/test_round79.py
新增）→ ENG 3a72de1（market_data/bars.py +
market_data/interfaces.py）→ REPORT 8b41a9b，已 merge
主线（merge 07e3d5a），主线 HEAD cf9cb12，Round80 开发
HEAD 412d264。审计分支 round80-audit-20270102，独立
worktree ~/workspace/NVDA_ADAPTIVE_KDJ_R80_AUDIT，基于
412d264。本报告用区分名，不占用 test-runner 线原名
报告/Raw。不 merge 主线，整合由协调者做。
隔离/研究状态不变：未连 V2/V3.6/券商/API，未下单，
未读 holdout，未真实 H1-H4，未消耗 claim。
NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、**DEPLOYMENT=
NOT_DEPLOYABLE**。

## 结论：PASS conditional

无 P0/P1/P2。AUD78-P3-1（a)-(d) 处置经审计自写探针
与自跑测试验证成立。条件：新 P3x1 组
AUD79M-P3-1（候选命名，见 §4，均为开发已披露残余，
内部固定路径不可达或设计内行为）下轮处置；
normalization.py 冻结残余待协调者。此前未落盘的
审计结论数字未被引用，本报告全部以本次审计自有
证据为准。

## 1. 来源核实（自查）

- git log d1c5d68..8b41a9b：6e51dbb 预注册（只加
  tests/test_round79.py 990 行，先于生产代码）、
  3a72de1 ENG、8b41a9b REPORT，与开发报告自述一致。
- git diff 8b41a9b..412d264 对 market_data/bars.py、
  market_data/interfaces.py、tests/test_round79.py
  为空：主线/Round80 代码即 AUD78 线 ENG 代码，
  merge 与 Round80 未改动。
- 历史断言修改 4 处（test_round75/77/78 fills-count）
  自查 diff：全部为语义收紧（篡改期间 fills() 由
  len==1 改为抛 ValueError），披露属实，未掩盖回归，
  无放宽。

## 2. 审计自写探针（不复制开发测试）

experiments/round80_audit/probe_aud78.py，56 项
（核心 48 + hunt 8），同一脚本分别对基线 d1c5d68
独立 worktree 与修复后代码运行，日志
probe_aud78_baseline.log / probe_aud78_fixed.log：

- 核心：基线 **9/48** → 修复后 **48/48**。
  覆盖：Tick/OHLCV/Order/Fill/Bar property 数据
  描述符敌意 getter/setter（合法底层正常推进、
  非法/缺失 fail-closed、getter/setter 计数 0）、
  敌意 __setattr__ 构造、子类 __post_init__ 覆写
  不绕过、空实例/slots 子类、SimExecution/
  BarBuilder1m/ReconnectPolicy __getattribute__
  拦截内部状态全流程、_check_lock 覆写 + EvilLock
  不运行、内部 _orders property 绕过、fills()
  篡改 price/qty/fee/slippage/ts/order_id/id
  重校验 fail-closed 且修复可重试（状态不变）、
  重复 fill prev order_id 不存在/他单拒绝而合法
  重复幂等、Bar 篡改 open/high/symbol/completed/
  ts/volume/source 后 confirmable=False、open
  篡改 stale=True、缺失字段 fail-closed、修复
  恢复、敌意 getter 下 stale/confirmable 不抛、
  quality builder_stats EvilDict 精确拷贝不原样
  返回、负计数 ValueError、completed/events 预置
  junk flush/完成 tick/追加前 fail-closed 可重试、
  正常路径 characterization。
- hunt：基线 3/8 → 修复后 3/8，5 项失败全归
  §4 新 P3（开发已披露）。通过项：received_ts
  非法 stale fail-closed、transition 篡改 status
  ValueError、aggregate minutes 非 int ValueError。
- 探针期望两处经核实修正并记录：Bar source=""
  为构造合法（仅要求 str），改测 source=123；
  fills(order_id) 对 order_id 篡改至他单的 fill
  按过滤口径返回 []（不返回篡改 fill），fills()
  全量抛 ValueError——fail-closed 成立，口径与
  开发披露一致。

## 3. 自跑测试（真实 exit code）

- 定向基线复现：tests/test_round79.py 置于基线
  d1c5d68 worktree 自跑 **99 failed/23 passed
  EXIT=1**（baseline_directed79_aud78.log），与
  开发声称一致（审计自复现，非抄数）。
- 定向修复后：test_round79.py 122 项与
  test_round80.py 76 项合跑 **198 passed EXIT=0**
  （directed.log）。
- 相关回归（round62_formal/63/64/64_integration/
  65/69_formal/70-80 + test_runner）：**1224
  passed EXIT=0**（regression.log）。
- 完整 tests+validation 单进程：**3241 passed in 1233.01s EXIT=0** 单进程（attempt2；attempt1 约93%被 runtime 重启中断，日志 full_test_attempt1_interrupted.log 保留披露，full_test.log SHA256 66ba0b9f…）。
  覆盖关系明示：该全量在 Round80 审计 HEAD
  412d264 上运行，代码同时含 AUD78 线
  bars/interfaces 与 Round80 chunked_tests 修复，
  一次全量同时覆盖任务 A 与 AUD78 闭环，不冒充
  两次独立全量。开发 AUD78 线当时 validation
  未跑的 NOT VERIFIED 由本次全量补齐。
- manifest55 独立复算：f77b7b1c71c0741afe5924c6
  e8567f0ed31e53e38fbf483369d323c1c3e6fc8c =
  EXPECTED，drift={}。主工作区 dirty 4 文件
  SHA256 前后一致未碰（ALL.txt aa4d9b8d…2710d2
  等）。密钥/隔离扫描 diff 无命中（token_hex
  既有 nonce 生成除外）。

## 4. 新 P3：AUD79M-P3-1（候选命名）

任务所述 18 项 hunt 清单仓内无全文（自查 grep
AUD79M 仅 Round80 登记提及），不虚构条目；以下
依审计探针实测登记，均为开发报告 §5 已披露
残余，进程内敌意子类/外部访问面，内部固定
路径不可达：

1. dataclass eq/repr 仍按字段 getattr，敌意
   property 下 Tick eq/repr 抛 RuntimeError
   （非消费入口）。
2. fills(order_id) 他单 fill 字段 skip 口径：
   他单 price 篡改不影响本单 fills() 返回
   （fills() 全量仍 fail-closed）。
3. 同分钟合并 tick 不校验 completed 预置 junk
   （只挡发射不挡合并，既有口径）。
4. 外部调用方直接访问敌意子类属性仍运行其
   getter（内部路径已绕过，设计内）。

定级 P3x1 组，下轮处置或由协调者接受登记；
不阻断本线闭环（PASS conditional 条件项）。

## 5. 未验证事项

Windows 真实路径、真实 exit3、真实 OOM：
NOT VERIFIED（与残余登记一致，不写 PASS）。
normalization.py 同类 isinstance 残余在冻结
manifest55 内未动：OPEN，待协调者决定解冻/
重冻结。策略未验证、NOT DEPLOYABLE 不变。
