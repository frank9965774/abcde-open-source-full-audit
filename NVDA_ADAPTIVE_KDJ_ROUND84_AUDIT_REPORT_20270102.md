# Round84 独立审计报告（2027-01-02 北京时间）

审计主体：开发以外独立审计 Agent。基线 4c36ddd
（Round83 PASS conditional），开发链 PREREG 967da18 ->
ENG 81c443c -> REPORT b6c1bb3。审计 worktree
~/workspace/NVDA_ADAPTIVE_KDJ_R84_AUDIT、分支
round84-audit-20270102（基于 b6c1bb3）；基线 worktree
/tmp/r84base（detached 4c36ddd）。主仓 .venv/bin/python
+ PYTHONPATH=对应 worktree，探针日志首行验证 import
指向对应 worktree。开发自报数字未作证据，全部自跑/
自写探针复核。审计未改生产代码、未 merge、未上传
GitHub（Raw/整合归协调者）。

## 结论：PASS conditional（无 P0/P1/P2，新 P3 两项）

- AUD83-P3-1 敌意元类 __mro__：审计确认关闭。
- add_fill/fills 口径不一致：审计确认关闭。
- normalization 冻结：零修改核实，OPEN 不解冻成立。
- 新 P3 AUD84-P3-1：敌意元类 __dict__ property 仍经
  两份 _instance_dict 的 type.__getattribute__(cls,
  "__dict__") 触发（计数 1、RuntimeError fail-closed，
  基线与 HEAD 相同，非回归）。与 AUD83-P3-1 同级，
  下轮候选 pinned type.__dict__["__dict__"] 描述符。
- 新 P3 AUD84-P3-2：全簿校验只验 Fill 字段+引用订单
  存在+双簿一致，不重验引用/目标订单其余字段。他单
  qty=-1 / mode="LIVE" / status 垃圾值时 fills() 与
  add_fill 两路一致放行；目标单 mode 篡改为 "LIVE"
  时 add_fill 仍成交（PAPER 门在 submit/SafetyGate）。
  基线与 HEAD 相同、两路口径已一致，非回归；进程内
  篡改面与既往 P3 同级，下轮候选。
- 研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=3/13
  COUNT_ONLY（未读）、P8=0/100 BLOCKED_HUMAN、滑点
  n=0、KDJ RETIRED、RF_LOW 冻结、RV20
  RESEARCH_FEATURE_ONLY、NOT_VALIDATED、
  NOT_DEPLOYABLE。工程修复不证明策略有效。

## 范围核查（预注册 vs diff）

git diff 4c36ddd..b6c1bb3 共 18 文件，与预注册范围
逐项一致，无超范围改动：生产代码仅 market_data/
bars.py（+7/-1）与 market_data/interfaces.py
（+83/-94）；测试 test_round84.py 新增、test_round77/
78 各一处断言收紧（见下）；文档 PREREG/开发报告/
残余 register/normalization 决策；experiments/
round84 日志 6 份；queue/status/daily 纯追加
（删除行 0）。normalization.py、manifest、历史报告/
历史 FAIL 零改动。提交链顺序属实；ENG 对
test_round84 一行修正（on_tick 期望 None->[]，纠正
预注册测试笔误，非放松生产断言）已核。diff 密钥/
隔离扫描：无 token/secret/password/凭证命中；V2/
broker/systemd/supervisor/formal 字样仅隔离声明
文字。测试无 skip/xfail/占位/特判 PASS。

## 任务一 AUD83-P3-1（自写探针，非复制 test_round84）

探针 experiments/round84_audit/probe_audit84.py，
20 项固定契约检查 + hunt/残余观察，基线与 HEAD
同脚本双跑（日志 probe_baseline_4c36ddd.log /
probe_head_b6c1bb3.log）：

- 基线 7/20 PASS：敌意元类 __mro__（抛错型）使
  Tick/OHLCV/Bar/Order/Fill 构造/字段/astuple/
  validate/repr 抛 RuntimeError，SimExecution/
  BarBuilder1m/ReconnectPolicy 子类路径同样触发；
  错误 MRO 型（(object,)/None/str/()/非 type 元组/
  重复元组）基线计数=1 且抛 AttributeError/
  TypeError。
- HEAD 20/20 PASS：5 种 __mro__ 敌意模式计数均为
  0，五类构造+字段+astuple/asdict+eq/repr（+Tick
  hash/validate、OHLCV validate、Bar confirmable、
  Order transition）真实值逐项核对；内部三类子类
  submit/add_fill/fills/on_tick/next_delay 正常；
  EvilDict __dict__+敌意 property+敌意元类叠加
  真实值；缺失字段 AttributeError（hasattr False、
  getattr 默认生效）、validate ValueError，无伪造/
  递归/吞噬错误值。
- hunt：敌意元类 __getattribute__（dunder 拦截）
  HEAD 计数 0（基线经 __mro__ 触发）；__getattr__
  计数 0；__dict__ property 仍触发 -> AUD84-P3-1。

## 任务二 add_fill/fills（同探针）

- 基线复现不一致：他单 fill price=-9/qty=0/fee=-1/
  slippage=-9/ts=-5/order_id 不存在/price=NaN 共
  7 种篡改，fills()/fills(id) ValueError 而 add_fill
  放行、目标单 FILLED 带病成交；重复 id 他单损坏
  时直接返回 prev 不检；拒绝路径不存在故簿长 2->3
  静默带病入簿。
- HEAD 全簿 fail-closed：11 种他单篡改（上 7 种 +
  order_id 非 str、id/key 不一致、非 Fill 条目、
  非 str key）add_fill 与 fills()/fills(id) 均
  ValueError，状态不变（filled_qty/status/簿长/
  篡改值不被静默改写），修复后重试成功 FILLED；
  重复 id 须全簿有效才幂等返回 prev；正常顺序/
  费用分摊（0.63+1.47=2.10）/未知订单
  OrderNotFoundError/超量 OverfillError/非 Fill
  ValueError 不变。共用 _validate_all_fills 单一
  函数，订单级去重不改变口径（同订单对象同结果）；
  校验顺序提前与重复收紧已在预注册/代码注释披露；
  入参 fill id/order_id exact 化写回在拒绝时可能
  已发生（既有行为，代码注释披露，簿状态不变）。
- test_round77/78 两处断言变更逐行核：均由 skip
  放行改为 pytest.raises(ValueError)+状态不变+
  修复重试+原 FILLED 断言保留，确为收紧非放松/
  删除，函数名保留并注释口径取代。
- 无静默丢数据/吞异常：拒绝时条目保留原值、簿长
  不变（探针核）。

## 任务三 normalization

git diff 4c36ddd..b6c1bb3 -- market_data/
normalization.py 为空；SHA256 c33475de17b0... 与
manifest 登记一致。决策文档完整：原因（冻结面/
调用链 L3/L4/回测/validation 依赖 end-label）、
影响（破 manifest55/历史断言连锁/证据链）、替代
（调用方硬化/新模块并行/维持 OPEN）、验证成本
（约一整轮）、回滚（弃分支/revert 恢复旧
manifest）、人工审批 4 项；6 项同类残余具名且
诚实标 NOT VERIFIED 未实测。本轮不解冻结论成立，
OPEN 继续。

## 任务四残余标记

ROUND84_RESIDUAL_REGISTER 逐项对 ROUND83 register
+ Round83 审计核：AUD83-P3-1/add_fill 标 CLOSED
（开发侧待审计，本报告确认）；normalization OPEN
不变；外部敌意子类属性（__getattr__ 伪造 999.0、
__getattribute__ 覆盖 777.0、新增字段、monkey-
patch 555.0、__class__ 赋值、敌意 __deepcopy__）
ACCEPTED 不变，审计探针抽查实测值一致（999.0/
777.0/555.0 后恢复 10.0/__class__ 变更/deepcopy
计数 1 抛 RuntimeError）；丢弃 tick、nonce/shell
等 ACCEPTED 不变；AUD79M 18 项/Windows/exit3/
OOM/86400/性能 NOT VERIFIED 不变，无 ACCEPTED/
NOT VERIFIED 改写冒充 CLOSED。性能门：未改性能
代码（diff 无 perf/benchmark/holdout_evaluator），
240 NOT RERUN 标注诚实；影响分析（pinned 描述符
一次调用、add_fill 全簿校验增量为他单字段+订单
一致性且订单去重）成立，不写 PASS。

## 测试（审计自跑，日志 experiments/round84_audit/）

- 定向 test_round84：基线 41 failed/22 passed
  EXIT=1 -> HEAD 63 passed EXIT=0。
- 回归 round74-84+test_interfaces：976 passed
  EXIT=0（开发口径 round74-83+interfaces=913，
  差 63 为本轮定向）。
- 完整单进程 tests+validation：3476 passed in 1131.50s EXIT=0，2027-01-02 08:46:34-09:05:26 UTC 单进程（full.log）。
- manifest55 独立复算：files=55，frozen SHA
  f77b7b1c71c0... == EXPECTED，drift={}。
- 主仓 4 脏文件 SHA256 复核一致未触碰：
  ALL.txt aa4d9b8d...2710d2、ROUND41_REAUDIT
  922257c4...、BOOTSTRAP f1e42cb0...、
  docs/label_replacement_record.md e0a81d13...。
  worktree 20 个 validation CSV CRLF 检出 M 未
  提交未触碰（审计提交不含）。
- Round81-83 已关闭项：回归全绿无回归，历史
  FAIL/历史报告未改写。

## 交付

本报告 + 探针/日志（experiments/round84_audit/）+
queue/status/daily 审计行追加，审计 worktree 内
提交；不 merge、不上传 GitHub，Raw/整合归协调者。
新 P3 AUD84-P3-1（元类 __dict__）/AUD84-P3-2
（引用订单字段未重验）登记下轮候选。
