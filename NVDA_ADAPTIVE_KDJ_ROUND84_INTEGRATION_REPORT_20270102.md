# Round84 整合报告（2027-01-02 北京时间）

frank 2027-01-02 16:26 授权 Round84 及本项目内
Git/测试命令。整合对象两条线，基线同为 4c36ddd
（Round83 Raw backfill）：

- 已审计线：worktree NVDA_ADAPTIVE_KDJ_R84_AUDIT，
  分支 round84-audit-20270102，链
  4c36ddd->967da18（预注册）->81c443c（ENG）->
  b6c1bb3（报告）->e0cda6e（独立审计 PASS
  conditional，无 P0/P1/P2，新 P3 AUD84-P3-1
  敌意元类 __dict__ property / AUD84-P3-2 引用
  订单字段未重验，全量 tests+validation 单进程
  3476 passed EXIT=0，开发+审计各一次）。
- 并发主线：autonomous-12layer-20261229 自主
  流水线推进 f7016c9（预注册）->74066be（ENG，
  仅 AUD83-P3-1，pinned __mro__/__dict__ 双
  描述符，add_fill/normalization OPEN 未动，
  full tests 2848）->e983db3（报告），待审计，
  整合前核实主线 HEAD=e983db3，无既有 Round84
  审计/整合提交，不重复整合。

## Merge 与冲突处理

merge e0cda6e 入主线，保留双亲历史，不
reset/rebase/force。冲突 9 文件：

- market_data/bars.py、market_data/interfaces.py、
  tests/test_round84.py、
  NVDA_ADAPTIVE_KDJ_ROUND84_DEVELOPMENT_REPORT_20270102.md、
  ROUND84_RESIDUAL_REGISTER.md、
  experiments/round84/PREREGISTRATION.md：
  已审计版保留原名（theirs）。
- AUTONOMOUS_DEVELOPMENT_STATUS.md、
  AUTONOMOUS_PIPELINE_QUEUE.md、
  DAILY_REPORT_20270102.md：双线尾部追加 union
  保留（基线+并发追加+已审计追加），只追加
  整合行与 Round85 候选登记行。
- 并发版 9 文件完整副本存
  experiments/round84/concurrent_mainline_e983db3/
  （PREREGISTRATION.md、开发报告、残余登记、
  test_round84.py、bars.py、interfaces.py、
  status/queue/daily 全文），历史不删除不覆盖；
  并发提交 f7016c9/74066be/e983db3 为 merge
  祖先保留。并发版报告同名冲突，Raw 上传用
  区分名，不覆盖已审计原名。

## AUD84-P3-1 口径（重要）

并发版 _instance_dict 同时 pin 了 __dict__
描述符，表面上覆盖 AUD84-P3-1（敌意元类
__dict__ property），但未经独立审计。本整合
以已审计版代码为准，不静默采纳并发实现，
不宣称 AUD84-P3-1 关闭；并发实现作为
Round85 候选证据保留登记，须独立审计后
才可关闭。

## 整合后验证

- 整合代码（market_data/、tests/、validation/、
  deployment/）与已审计版 e0cda6e 逐字节一致
  （git diff 为空）；相对已审计版的全部差异
  仅并发保留副本、status/queue/daily union
  追加与本整合报告。据此全量引用开发+审计
  各一次单进程 tests+validation 3476 passed
  EXIT=0，不重跑全量，依据即代码逐字节一致。
- 定向 tests/test_round84.py：63 passed EXIT=0。
- 相关回归 round74-83（含 test_round79_test_runner）
  + test_interfaces：990 passed EXIT=0（选择集
  宽于开发版 913/审计版 976，如实记录）。
- manifest55 复算：frozen f77b7b1c71c0... ==
  EXPECTED，drift={}。
- 4 脏文件 SHA 前后一致，未触碰未提交：
  ALL.txt aa4d9b8d...2710d2、922257c4...、
  f1e42cb0...、e0a81d13...。
- diff 密钥/隔离扫描干净（命中仅扫描说明
  文字与并发副本内既有未启用 LongbridgeAdapter
  NotImplemented 声明）；不连 V2/券商不下单。

## Round85 候选登记

- AUD84-P3-1 敌意元类 __dict__ property
  （并发 pinned 实现为候选证据，须独立审计）。
- AUD84-P3-2 引用订单字段未重验。
- normalization 解冻人工审批 4 项，OPEN，
  不自动解冻。
- ACCEPTED：外部属性、子类 __getattribute__/
  __getattr__、新增字段、monkey-patch、
  __class__、deepcopy、丢弃 tick、nonce、
  shell -c、continue-on-collection-errors、
  exit2+deselected。
- NOT VERIFIED：AUD79M 18 项、Windows、
  exit3、OOM、timeout=86400、性能（240
  NOT RERUN）、Enum 敌意元类。

## 研究状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13
COUNT_ONLY、P8=0/100、滑点 n=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW
FROZEN_FAILED_BASELINE、RV20
RESEARCH_FEATURE_ONLY、NOT_VALIDATED、
NOT_DEPLOYABLE。工程可靠性修复不证明
策略有效。
