# Round85 整合报告（2027-01-02 北京时间）

## 结论

Round85 开发+独立审计 PASS conditional 已整合进
主线 autonomous-12layer-20261229。无 P0/P1/P2；
AUD84-P3-1/AUD84-P3-2 审计确认 CLOSED；新 P3
AUD85-P3-1/AUD85-P3-2 登记 Round86 候选（本轮
不开发 Round86）；normalization OPEN 等 frank
四项审批。研究状态不变 NOT_DEPLOYABLE。

## 起始与整合 HEAD

- 起始主线 HEAD：a735fe950b875436616963a365df7dfe58cc0f9f
  （开工核验：主线未并发推进 Round85/86，仍为
  a735fe9，无并发冲突需适配，不 reset/force/重写）。
- 已审计链：基线 a735fe9 → 预注册 c6ef680 →
  ENG 0413f30 → REPORT efac45d → AUDIT fbb765c
  （分支 round85-audit-20270102）。
- Merge：7b62e8162c773554db37871d7312fae757916966
  （git merge --no-ff fbb765c，保留提交图，
  34 文件 +14323/-75，无冲突）。

## 整合后验证（整合 Agent 实跑）

- 生产代码与已审计版逐字节一致：git diff
  fbb765c..HEAD 为空（merge tree 与已审计 tree
  完全相同）；market_data/bars.py blob 949eb8f、
  market_data/interfaces.py blob 23af987、
  tests/test_round85.py blob 655d1a9，两侧一致。
- 定向 tests/test_round85.py：64 passed EXIT=0
  （PYTHONPATH=. .venv/bin/python -m pytest -q
  -p no:cacheprovider，0.24s）。
- 相关回归抽跑 round74-85（含
  test_round79_test_runner.py）+test_interfaces：
  1117 passed EXIT=0（8.30s）。开发/审计口径
  round74-85+interfaces 1040 passed EXIT=0
  （regression.log）引用不变；差额 77 为本轮抽跑
  额外纳入 test_round79_test_runner.py。
- 全量引用（不重跑）：开发 tests+validation
  单进程 3540 passed 912.50s EXIT=0；审计自跑
  3540 passed 921.31s EXIT=0。
- manifest55 复算：validation/FROZEN_SHA256.json
  SHA256 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  55 文件，holdout_evaluator._drift() = {}，
  与 EXPECTED_MANIFEST_SHA256 一致。
- normalization/FROZEN 零 diff：git diff
  a735fe9..HEAD -- market_data/normalization.py
  validation/FROZEN_SHA256.json 为空；
  normalization.py SHA256 c33475de…0fc7d55e
  与 manifest 登记一致。
- 脏文件 4 个开工/整合后 SHA 一致、未触碰未提交：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。
- 密钥/隔离扫描：git diff a735fe9..HEAD 新增行
  扫描 api_key/secret/password/token/private_key/
  ghp_/github_pat_/sk-/AKIA/longbridge/broker，
  命中仅隔离声明文字（未连 V2/V3.6/Longbridge/
  券商、no broker）与 perf JSON 环境快照内本机
  其他进程 cmdline（环境记录、非连接、无凭证）；
  无 .env/credential/.pem/.key 文件新增。生产代码
  新增仅 MappingProxyType import，无网络/文件/
  subprocess 新增。不连 V2/券商、不下单。

## 性能 240 汇总（开发 attempt1，审计复算确认）

240/240 <5.0s，exceed 0，EXIT=0，最差 load4
small13 2.992568s。原始 JSON：
experiments/round85/perf240_attempt1.json；
日志 experiments/round85/perf240_attempt1.log。
各条件×形状 max（秒）：

| 条件 | small13 | sine13 | modal13 | flat13 | unequal13 | truncated13 |
|---|---|---|---|---|---|---|
| idle | 0.512 | 0.559 | 0.184 | 0.235 | 0.330 | 0.271 |
| load3 | 1.708 | 2.000 | 0.802 | 1.008 | 1.214 | 1.109 |
| load4 | 2.993 | 2.117 | 1.312 | 0.932 | 2.315 | 1.688 |
| concurrent_full_pytest | 0.739 | 1.045 | 0.242 | 0.306 | 0.540 | 0.455 |

每格 10 runs，共 4 条件×6 形状×10=240，全部
PASS exceed 0。审计另抽查 load4 modal/flat/small
<5s。Round84 的 240 NOT RERUN 历史记录不改写。

## 残余表（整合口径）

| 项 | 状态 |
|---|---|
| AUD84-P3-1 敌意元类 __dict__ | CLOSED（审计确认，探针 7 模式×8 类计数 0） |
| AUD84-P3-2 引用/目标订单字段未重验 | CLOSED（审计确认，两路 fail-closed 状态不变零断言变更） |
| astuple/asdict 敌意 property | CLOSED（Round83 审计确认）不变 |
| add_fill 他单 skip | CLOSED（Round84 审计确认）不变 |
| AUD83-P3-1 敌意元类 __mro__ | CLOSED（Round84 审计确认）不变 |
| AUD85-P3-1 submit/cancel 未全簿结构校验 | OPEN 新 P3，Round86 候选（基线已有） |
| AUD85-P3-2 子类 __dict__ 异类 getset descriptor TypeError 泄漏 | OPEN 新 P3，Round86 候选（基线已有） |
| normalization.py 冻结同类残余 6 项 | OPEN，等 frank 四项审批，不解冻 |
| 外部直接访问敌意子类属性（__getattribute__/__getattr__/新增字段/monkey-patch/__class__/deepcopy 等） | ACCEPTED 不变 |
| 丢弃 tick 不校验 completed | ACCEPTED 不变 |
| 未引用非目标订单字段篡改不阻断 / filled_qty 不强制相等 / 身份字段改有效值不可区分 / Order.transition 只验状态转换 | ACCEPTED 具名（Round85 新增登记） |
| 进程内 nonce 伪造/shell -c 误拒/continue-on-collection-errors 超界/exit2+deselected 误拒 | ACCEPTED 不变 |
| AUD79M 18 项仓内无全文 | NOT VERIFIED |
| Windows 真实路径 | NOT VERIFIED |
| exit3 真实 internal error | NOT VERIFIED |
| OOM 真实 SIGKILL | NOT VERIFIED |
| timeout=86400 真实长等待 | NOT VERIFIED |
| 更大簿规模/生产负载形态性能 | NOT VERIFIED（240 主体本轮重跑 PASS 不写无条件 PASS） |
| Enum 敌意元类创建期触发 | NOT VERIFIED / ACCEPTED 具名边界 |

ACCEPTED/NOT VERIFIED 复核：整合未改写任何
ACCEPTED/NOT VERIFIED 为 CLOSED；上表与
ROUND85_RESIDUAL_REGISTER.md 及审计报告逐项
一致。

## Round86 候选登记（只登记，不开发）

- AUD85-P3-1：submit/cancel 入口复用
  _validate_book_structure 全簿结构校验
  （预注册矩阵注意 submit 新单入簿前簿校验与
  既有断言兼容性）。
- AUD85-P3-2：_instance_dict descriptor 适用性
  校验或 TypeError 转 AttributeError 统一
  fail-closed 口径。
- normalization 解冻 frank 四项审批：(1) 批准
  解冻 manifest55 中 normalization.py 一项并
  重生成 manifest；(2) 硬化口径（同
  bars/interfaces 标准或仅高风险子项）；
  (3) 同轮更新钉住 EXPECTED_MANIFEST_SHA256
  的历史测试断言逐处披露；(4) 独立审计范围
  drift 单项+其余 54 文件逐字节未变+holdout
  未读证明。无批准不解冻，OPEN 不变。
- ACCEPTED/NOT VERIFIED 逐项复核（见残余表）。

## 研究状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_
ONLY、STRATEGY_VALIDATION=NOT_VALIDATED、
DEPLOYMENT=NOT_DEPLOYABLE。工程可靠性修复不
证明策略有效。
