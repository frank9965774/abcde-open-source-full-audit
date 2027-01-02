# Round84 开发报告（2027-01-02 北京时间，开发侧）

frank 2027-01-02 16:26 北京时间下令启动。基线主线
4c36ddd，独立 worktree NVDA_ADAPTIVE_KDJ_R84、分支
round84-aud83-addfill-normalization-20270102。
提交链 PREREG 967da18 -> ENG 81c443c -> REPORT
（本提交）。开发侧不自评独立 PASS、不整合主线、
不上传 GitHub、不 merge，待独立审计。隔离不变：
只操作本项目，未连 V2/券商/formal executor 等，
holdout 3/13 count-only 未读，P8 0/100，滑点 n=0，
NOT_VALIDATED、NOT_DEPLOYABLE。

## 任务一 AUD83-P3-1 敌意元类 __mro__（开发侧关闭，待审计）

复现（基线）：bars.py:67/interfaces.py:61 两份
_instance_dict 均 type(obj).__mro__；敌意元类
__mro__ property 探针计数=1，Tick 字段访问/astuple/
validate/repr 抛 RuntimeError。
修复：两处模块级钉住
_MRO_GET = type.__dict__["__mro__"].__get__，
迭代 _MRO_GET(type(obj))，禁 type(obj).__mro__。
证据（tests/test_round84.py）：抛错型与返回错误
MRO 型敌意元类计数均为 0；Tick/OHLCV/Bar/Order/
Fill 构造+字段+astuple/asdict+eq/repr（+Tick
hash/validate、Bar confirmable、Order transition）、
SimExecution 子类 submit/add_fill/fills、
BarBuilder1m/ReconnectPolicy 子类、EvilDict
__dict__ 叠加均返回真实值；缺失字段 AttributeError
fail-closed（hasattr False/getattr 默认生效）；
正常实例逐值不变。语义变更披露：敌意元类实例此前
抛 RuntimeError，现返回真实字段值（敌意面收紧）。

## 任务二 add_fill/fills 一致性（开发侧关闭，待审计）

梳理：add_fill 他单 fill 只验 id/key/order_id，
price/qty/fee/slippage/ts 与不存在 order_id 跳过；
fills() Round81 起全量 fail-closed。基线探针：他单
price=-9 时 add_fill 成功目标单 FILLED，fills()
ValueError——同簿两口径、带病成交。重复 id 更早
返回、他单损坏不检。调用方 corecap fills()、
execution/durable fills() 不改口径。
修复：抽 SimExecution._validate_all_fills 共用
全量校验（真实 Fill、key==id、全字段、引用订单
存在、双簿一致，订单级去重）+ _write_back_fills
提交点 pinned 写回；add_fill 在重复/目标判定前
全量校验，fills() 改用同一函数（行为不变）。
行为矩阵见预注册：11 种篡改（price -9/NaN、qty
0/-1、fee -1、slippage -9、ts -1/str、order_id
不存在/非 str、id 篡改）x 目标单/他单，add_fill
与 fills()/fills(id) 均 ValueError、状态不变
（filled_qty/status 不变、新 fill 不入簿、损坏值
不被静默修复）、修复重试成功；重复 id 全簿有效
才幂等返回 prev（收紧披露）；校验顺序提前披露
（多重损坏先报账簿损坏）；正常添加/顺序/费用分摊
（2.10）/未知过滤 [] 不变；敌意他单 property
计数 0。断言变更 2 处（收紧非删）：
test_round77 other-order slippage skipped、
test_round78 other-order bad price characterization，
均改 fail-closed+状态不变+修复重试，函数名保留
并注释 Round84 口径取代。注：_check_consistent
对订单 id/client_order_id exact 化写回为既有行为，
校验中途失败时该规范化可能已发生（与 fills()
旧口径一致，非本轮新增）。

## 任务三 normalization 冻结（OPEN，本轮不解冻）

零修改、不重冻结。决策文档
ROUND84_NORMALIZATION_UNFREEZE_DECISION.md：
调用链（L3/L4/回测/validation 依赖 end-label
语义）、同类敌意残余审查具名 6 项（NOT VERIFIED，
未实测探针）、解冻影响（破 manifest55、历史断言
连锁、证据链）、替代方案、验证成本（约一整轮）、
回滚、人工审批点 4 项。normalization.py SHA256
c33475de… 与 manifest 登记一致。

## 任务四 Round83 残余重核

见 ROUND84_RESIDUAL_REGISTER.md：__getattr__ 伪造
999.0、__getattribute__ 覆盖 777.0、子类新增字段
astuple 敌意计数>0、monkey-patch __getattribute__
555.0、__class__ 赋值、敌意 __deepcopy__ 计数>0
逐项实测钉住，均为 ACCEPTED 非关闭；其余
ACCEPTED/NOT VERIFIED 不改写。性能门未改代码，
240 NOT RERUN + 影响分析（pinned descriptor 一次
调用、add_fill 全量校验增量），不写 PASS。

## 测试证据

- 定向 tests/test_round84.py：基线 41 failed /
  22 passed（experiments/round84/baseline_directed.log，
  EXIT=1）-> 修复后 63 passed（directed.log，EXIT=0）。
- 相关回归 round74-83 + test_interfaces：
  913 passed（regression.log，EXIT=0）。
- 完整单进程 tests+validation：3476 passed in 923.62s，EXIT=0，2027-01-02 08:29:14-08:44:39 UTC（16:29-16:44 北京时间）
  （命令 PYTHONPATH=worktree 主仓 .venv/bin/python
  -m pytest tests validation -q，日志
  experiments/round84/full.log，含起止时间与
  真实 EXIT）。
- manifest55 独立复算：55 files，manifest SHA
  f77b7b1c71c0… == EXPECTED，drift={}（既有
  validation.holdout_evaluator._drift，
  manifest_check.log）。
- Raw 核实：Round82/83 开发/残余/审计共 6 文件
  HTTP 200 且与本地逐字节 SHA256 一致
  （raw_check.log；dev fb3ea952/residual b54766b6/
  audit 20280697、dev f3341492/residual 8c5db7bc/
  audit ba4e520f）。
- diff 密钥/隔离扫描：无密钥/凭证；命中仅预注册
  隔离声明文字（supervisor/systemd 字样）。
- 主仓 4 脏文件 SHA256 前后一致（aa4d9b8d…/
  922257c4…/f1e42cb0…/e0a81d13…），未触碰；
  worktree 20 个 validation CSV CRLF 检出 M
  未提交未触碰。

## 未完成 / 风险

独立审计未做（开发侧不自评 PASS）；normalization
OPEN 待人工审批；AUD79M 18 项/Windows/exit3/OOM/
86400/性能 NOT VERIFIED；240 性能门 NOT RERUN。
研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT
3/13 COUNT_ONLY、P8 0/100 BLOCKED_HUMAN、
REAL_SLIPPAGE_N=0、KDJ RETIRED、RF_LOW 冻结、
RV20 RESEARCH_FEATURE_ONLY、NOT_VALIDATED、
NOT_DEPLOYABLE。工程修复不证明策略有效。
