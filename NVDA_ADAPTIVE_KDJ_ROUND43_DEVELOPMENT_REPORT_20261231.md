# NVDA Adaptive KDJ 第43轮开发报告（2026-12-31，北京时间）

开发方报告，待独立审计，不自称 PASS。NOT DEPLOYABLE。

## 基线

HEAD dddedb0（第42轮审计 PASS b41ad56，开发 c6aca57，
960 passed，manifest55
2c14d98398415e70b6d32fd434ea93c932bc66c4771a8631512d9c51531149e5）。
本轮唯一任务：处理第42轮独立审计新增 P3 三项。
四脏文件不碰、不提交、不删除，开始/结束 sha256 核对一致：
ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
BOOTSTRAP_EVIDENCE_AUDIT f1e42cb0…、
docs/label_replacement_record.md e0a81d13…（全长见任务单，
核对结果与任务单逐字相同）。

## 探针（修复前/后）

自写探针 18 项（/tmp 临时脚本，不提交）：
修复前 **11/18** 符合预期，修复后 **18/18**。
失败项修复前全部为非结构化崩溃（fail-closed）：
a1 guard_rows 伪装 day TypeError、a5 build_table 伪装
today_et TypeError、a7 parse_canonical_stamp 伪装
TypeError、a8 canonical_day_stamp 伪装 TypeError、
c1 fetched 敌意 get RuntimeError、c2 fetched 敌意
__eq__ 键 RuntimeError、c4 fetched 非 Mapping
AttributeError。补充边缘探针：伪装对象带敌意
__bool__/__repr__ 仍结构化拒绝且拒绝信息不插值敌意值；
敌意 metaclass __mro__ 读作非 str 不崩溃；
guard_records 伪装 fill_ts 结构化拒绝；day_row/
expected_times 伪装 stamp 结构化空结果；供给值 777.0
入哈希与显式 volume=777.0 摘要逐字相同、与 0.0 不同。

## P3-a：__class__ 伪装 str（已修复）

新增 is_real_str（validation/fetch_holdout.py，holdout_guard
内同名 _is_real_str 复制以保持模块轻量）：以
type(value).__mro__ 身份扫描（`cls is str`，不跑敌意
metaclass __eq__）判定真实类型是否为 str/其子类；
敌意 __mro__ 读作非 str（fail-closed）。
- guard_rows：isinstance 为 str 但非真实 str 子类 →
  结构化 ValueError「malformed day」（只带类型名）；
  真实子类 LenStr/BoolStr 仍先纯化按字符判定
  （cutoff 前放行、后带日期拒绝），None/""/0/False
  跳过不变。
- build_table today_et：真实子类纯化回显 exact plain
  str；伪装对象按畸形处理（空表、counted 0）且不回显
  敌意对象（today_et=None）；非 str（None/int）回显不变。
- 同根入口一并结构化：parse_canonical_stamp /
  canonical_day_stamp 伪装 → None；day_row /
  expected_times 伪装 → 结构化空结果；_shape 伪装标签
  走 repr 分支；guard_records 伪装 fill_ts → 结构化拒绝。

## P3-b：__getattr__ 兜底供给（披露改准 + 明文接受，未拒绝）

先探针评估能否安全真实拒绝：简单启发式（类定义
__getattr__ 且属性已定义即拒绝）会误拒正常对象——
工作正常的 volume property + 为其他名字定义的
__getattr__（探针 b4）将被误拒，违反不误伤正常路径。
descriptor 直调需重实现属性查找协议（data/non-data
descriptor 优先级、instance dict、slots、__getattribute__
覆盖），双调用敌意描述符并可能误判正常覆盖对象，
不可靠区分。故按审计建议走披露改准 + 明文接受：

**明文接受的残余（不声称已拒绝）**：凡 __getattr__
兜底供给 volume/ts_ms——包括 __getattr__-only 定义，
以及已定义 property/描述符/slots 抛 AttributeError
且类同时定义 __getattr__ 时 Python 回退调用
__getattr__——供给值入内容哈希 / ts 扫描，不触发
结构化拒绝。第42轮「__getattr__-only 仍读 0.0」披露
偏窄，现已改准：holdout_guard._volume_or_zero 与
_read_ts_ms docstring、experiments/REGISTRY.md 与
docs/L1_L12_ACCEPTANCE_MATRIX.md 第43轮条目、队列/
状态/日报第43轮条目均按上口径；历史条目（第42轮及
以前）不改写，其偏窄披露由本报告与第43轮条目 supersede。
不构成新绕过：直接改 volume/ts_ms 值可达同样效果，
内容哈希仍守 holdout 本体；供给的 post-cutoff ts_ms
仍被 ts 扫描按日期拒绝（测试锁定）。无 __getattr__
时已定义 volume/ts_ms 抛 AttributeError 仍结构化拒绝
（第41/42轮行为不变）。残余行为由
tests/test_round43_p3_fixes.py 锁定。

## P3-c：build_table 敌意 fetched（已修复）

fetched 为敌意 dict 子类（get 抛 RuntimeError）、含敌意
__eq__ 键、或非 Mapping（list/int）时不再非结构化崩溃：
fetched 仅作披露、永不计日，畸形时披露
fetched_malformed=True、该日 fetched_not_accumulated
为 None，on-disk 计数与 fetched=None 完全一致，不推进
任何门（fail-closed，非静默当缺失放行）。正常 fetched
摘要不变（不新增 fetched_malformed 键，计数/status/
rows 与修复前一致，测试锁定）。

## 测试与冻结

- 新增 tests/test_round43_p3_fixes.py 10 项；
  定向（round43+42+41）30 passed。
- 全量回归 `.venv/bin/python -m pytest tests validation -q`
  （BODY 写 tests -q，历轮实际 tests+validation 口径，
  在此如实注明）：**970 passed in 658.43s，exit 0**
  （基线 960 + 新增 10）。注：首跑因服务重启中断
  （/tmp 日志丢失、进程不在），重跑完整一遍得上结果；
  中断前进度不计入。
- 触及冻结文件（holdout_guard/fetch_holdout 等）按既有
  freeze 流程重冻结：55 文件 manifest
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  drift={}（build_manifest 重算与落盘逐字节一致，
  复跑 freeze SHA 不变），freeze_round
  round43_p3_spoof_getattr_fetched；registry/matrix/
  evaluator 当前条目同步新 SHA，历史条目（尤其第40/41/42轮
  历史 SHA）未改写；旧 SHA 全长在 .py/.json 零残留。
  holdout_integrity 不在 55 文件内（与历轮一致）。
- 本轮 diff 密钥扫描：无 token/密钥/.env（仅既有函数
  签名中的参数名 token 出现在 diff 上下文）。

## 诚实状态口径

holdout 1/13 只计数、未看内容、未 fetch、未调参；
滑点双池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN
0/100（AI 标签非人工真值）；真实环境五项 NOT VERIFIED；
十二层 PASS 6 / PARTIAL 6 / FAIL 0 不变；策略负结果
不变，不宣称盈利；Mock 不冒充真实验证；
**NOT DEPLOYABLE**。待独立审计（开发方不自称 PASS）。
本报告未上传 GitHub（主 Agent 负责上传与 Raw 核实），
未打 tag。
