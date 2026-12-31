# 第42轮独立审计报告（2026-12-31，北京时间）

审计对象：开发 commit c6aca57，基线 ae6c043（第41轮审计
PASS dfa0668，开发 f652d03，950 passed，manifest55
01684121a13e2e54b7ad8bdea3683c733df0d6000fa589b78345fb74127151e1）。
审计时真实 HEAD=c6aca57，无并发文档提交前进；未跟踪的
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
（主聊天并发复审计产物）未碰、未提交。最高隔离不变：
只读审计+写本报告，未改生产代码；不接入/修改 V2、
四版本、formal executor、supervisor、systemd、正式 DB；
不连券商、不下单、不付费。本轮范围：第41轮审计新增
P3x3（guard_rows/build_table 敌意 str 子类未按字符判定/
回显未纯化、已定义 volume AttributeError 静默 0.0、
registry/matrix 第40轮历史 manifest SHA 被改写）。

## 结论：PASS（第42轮范围）

无 P0/P1/P2。第41轮审计新增 P3-a/P3-b/P3-c 全部关闭
（自写探针修复前 25/46、修复后 46/46；补充探针发现
新增 P3 三项，均为 fail-closed/披露级残余，非放行
缺陷，见下）。NOT DEPLOYABLE 不变；本结论不超出
第42轮改动范围，不证明策略盈利，不解除任何闸门。

## 开发声称逐项核对

git diff ae6c043..c6aca57 共 12 文件（513+/33-），与
开发报告一致：validation/holdout_guard.py 新增
_attr_defined(bar, name)（原 _ts_ms_defined 判定逻辑
泛化，_ts_ms_defined 保留薄封装），_volume_or_zero 改
为已定义 volume 抛 AttributeError 时结构化拒绝
「malformed volume」、真无定义/None 仍 0.0；guard_rows
对 str 子类 day 先 str.__getitem__(day, slice(None))
纯化再判真值；validation/holdout_integrity.py
build_table 入口对 str today_et 先 plain_str 纯化；
experiments/REGISTRY.md 与 docs/L1_L12_ACCEPTANCE_MATRIX.md
第40轮条目历史 SHA 恢复 5e273d9e… 全长并各新增第42轮
条目（只带新 SHA）；freeze_round 改
round42_p3_guard_volume_history，evaluator
EXPECTED_MANIFEST_SHA256 同步新 SHA；新增
tests/test_round42_p3_fixes.py 10 个 test 函数。
SIGPURIFY 协议哈希
63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22
未动。声称与实际代码逐项吻合，未发现夸大
（__getattr__ 残余披露口径一处偏窄，见新增 P3-b）。

## 修复前复现 / 修复后关闭（自写探针 46 项）

同一探针（/tmp/r42_audit_probe.py）在隔离 worktree
修复前 @ae6c043 为 **25/46 符合预期**，修复后
@c6aca57 为 **46/46**。21 项失败全部对应三项 P3，
无一为放行缺陷（fail-closed 或静默读作 0.0/文档失真）：

- P3-a：guard_rows 对 LenStr/BoolStr day（cutoff 前
  合法日期、cutoff 后日期、空串）修复前全部结构化
  ValueError「malformed day」拒绝、未按字符判定，
  Mapping 入口同；__str__ 说谎子类（字符 cutoff 后/
  __str__ cutoff 前）修复前被误判，修复后按字符
  拒绝、反向放行；ReprBoomStr 修复后带日期拒绝且
  拒绝信息不插值敌意值。IterStr/EqStr/GetItemStr
  修复前后均按字符判定（bool 走 __len__ 未触发
  敌意 dunder），修复后纯化路径不运行任何子类
  dunder。build_table 修复前 today_et 回显调用方
  敌意子类对象（type 非 exact str，EqStr 回显甚至
  使消费方 == 比较 RuntimeError 崩溃），修复后
  LenStr/BoolStr/IterStr/EqStr/GetItemStr/__str__ 说谎
  子类回显均为 exact plain str；非 str 的 None/int
  回显不变，畸形子类 stamp 回显纯化且计数 0。
  plain/None/""/0/False/cutoff 当日语义不变；非 str
  敌意 __bool__/__repr__ day 仍结构化拒绝。
- P3-b：已定义 volume property/继承 property/描述符/
  __slots__ 未赋值（tuple 与 str 两种 slots 写法）/
  AttributeError 子类，修复前 guard_bars 全部静默
  放行（读作 0.0 入内容哈希），修复后全部结构化
  ValueError「malformed volume」；property 抛
  RuntimeError 修复前后均结构化拒绝（malformed
  OHLCV）。真无定义/None/False/正常 volume/实例
  dict 删除 volume 修复后仍放行，且 undefined/None/
  0.0 三者内容哈希摘要逐字相同（无哈希漂移）；
  volume 第二次读抛 AttributeError、两次读值翻转
  均拒绝（双摘要一致性）。__getattr__-only volume
  仍读 0.0，与开发披露一致（残余见新增 P3-b）。
- ts_ms 回归：property/slots AttributeError 结构化
  拒绝、真无定义放行、正常 bar 放行、cutoff 后 ts
  拒绝，_attr_defined 泛化未改变 ts_ms 行为。
- holdout 内容哈希仍守：合成哈希（monkeypatch
  _holdout_content_hashes 注入自算摘要，未读真实
  holdout 内容）下置换（逆序/旋转）bars 仍拒绝、
  异 volume 内容放行。
- P3-c：修复前 registry/matrix 第40轮 SHA 全长出现
  0 次、第41轮 SHA 各 2 次；修复后第40/41/42轮
  SHA 在两文件各恰好 1 次，历史 SHA 不等于当前
  EXPECTED_MANIFEST_SHA256，测试锁定属实。

补充探针（/tmp/r42_supp.py，修复后）：敌意 __dict__
__contains__、敌意 metaclass __mro__、敌意 float
子类 volume 均结构化 ValueError 拒绝（修复前前两项
静默放行）；新增残余见下。

## 全量回归（独立重跑）

隔离 worktree @c6aca57，用主仓 .venv python 运行
`.venv/bin/python -m pytest tests validation -q`
（BODY 写 tests -q，沿用历轮 tests+validation 口径
并在此注明）：**960 passed in 653.39s，exit 0**。
与开发声称 960 passed（基线 950 + 新增 10）一致；
新增测试文件确为 10 个 test 函数，定向
round42+round41+round40 三文件独立复跑 32 passed，
与声称一致。

## Manifest 独立重算

在 worktree @c6aca57 独立调用 build_manifest() 重算：
55 文件，freeze_round=round42_p3_guard_volume_history，
重算 SHA256
2c14d98398415e70b6d32fd434ea93c932bc66c4771a8631512d9c51531149e5，
与 validation/FROZEN_SHA256.json 落盘字节逐字节一致，
drift={}（逐文件 _normalized_sha256 复算无差异）；
evaluator EXPECTED_MANIFEST_SHA256 与 registry/matrix
当前条目均同步新 SHA（各出现 1 次）；协议哈希未动。
旧 SHA（01684121…/5e273d9e…）全长在 .py/.json 中
残留仅 tests/test_round42_p3_fixes.py 第45/47行两行
历史锁定常量，与开发披露一致，非当前 SHA 引用处。
历史 SHA 真实性对照 git 历史：d670b20（第40轮开发）
FROZEN_SHA256.json 的 sha256 即
5e273d9e9e35ad9a1bfa9c646eb8f267dcdf8ca4a86361a6aaa5e3fd03371292，
当时 registry 中该 SHA 出现 1 次；f652d03（第41轮）
将其改写为 01684121…（出现 2 次）；c6aca57 恢复
原值。恢复值真实，非新造。FROZEN 变更仅
holdout_guard/freeze_manifest 两文件哈希 +
freeze_round，holdout_evaluator 哈希常量规范化不变；
validation/holdout_integrity.py 不在 55 文件内，
与开发报告一致。

## diff 扫描（占位/未来函数/密钥/隔离）

- 占位/假实现：新增代码无 TODO/FIXME/NotImplemented/
  占位返回；唯一新增 pass 为 _attr_defined slots
  探查 except 分支，属正常防御（且 slots 成员描述符
  本就在类命名空间中，slots 探查为冗余保险）。
- 未来函数：本轮无信号/指标/参数逻辑变更，仅守卫
  入口纯化与畸形属性拒绝口径，不引入未来数据。
- 密钥：diff 无 api_key/secret/password 新增（唯一
  命中为开发报告自述扫描句），无网络/子进程/
  eval/exec 新增；token 字样为 guard_rows 既有参数名
  上下文行。
- 隔离：12 个变更文件全部在本项目 validation/tests/
  experiments/docs 与状态/报告文件内，无 V2/formal
  executor/supervisor/systemd/正式 DB 相关文件。
- 三脏文件未动（审计前后 sha256 一致，未提交）：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。
  与开发报告所记一致。

## 新增 P3（不阻断本轮 PASS）

- P3-a（fail-closed，本轮新引入一处）：__class__ 伪装
  str 的非 str 对象（class Fake: __class__ = str，
  isinstance 为 True）作 guard_rows day 时，
  str.__getitem__ 抛 TypeError 非结构化传播（修复前
  为结构化拒绝）；作 build_table today_et 同样
  TypeError 崩溃（修复前亦然，plain_str 路径既有）。
  无放行风险，真实调用方传 plain str；建议下轮
  纯化前以 type() 精确判定或捕获 TypeError 转
  结构化拒绝/空表。
- P3-b（披露口径偏窄）：已定义 volume property/
  slots 抛 AttributeError 但类同时定义 __getattr__
  时，Python 回退调用 __getattr__ 供给值（如 777），
  不触发结构化拒绝，供给值入内容哈希；ts_ms 同
  机制（property AttributeError + __getattr__ 供给
  cutoff 前 ts 则 ts 扫描按供给值判定）。开发披露
  只写「__getattr__-only 定义仍读 0.0」，实际残余
  更宽：凡 __getattr__ 兜底供给即不拒绝。直接改
  volume/ts_ms 值本可达到同样效果，内容哈希仍守
  holdout 本体，不构成新绕过；建议下轮披露改准
  或明文接受。
- P3-c（fail-closed，既有）：build_table 的 fetched
  为敌意 dict 子类（get 抛 RuntimeError）或含敌意
  __eq__ 键时，fetched.get(stamp) 非结构化崩溃
  （修复前后均然；第41轮只修了 fetched 真值判定）。
  无放行风险，建议下轮同等结构化处理或披露。

## 状态口径（诚实）

holdout 1/13 只计数、未看表现、未 fetch、未调参
（本审计未读 holdout 内容，内容哈希验证用合成
摘要）；滑点双池 n=0 INSUFFICIENT_DATA；P8
BLOCKED_HUMAN 0/100（AI 标签非人工真值）；真实环境
五项 NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 /
FAIL 0 不变（matrix 第42轮条目同口径）；策略负结果
不变，不宣称盈利；NOT DEPLOYABLE。本报告未上传
GitHub（主 Agent 负责）。
