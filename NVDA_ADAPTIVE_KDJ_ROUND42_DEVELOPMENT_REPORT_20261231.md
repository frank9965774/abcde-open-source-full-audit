# 第42轮开发报告（2026-12-31，北京时间）

开发方报告，待独立审计，不自称 PASS。基线 HEAD ae6c043
（第41轮独立审计 PASS dfa0668，开发 f652d03，950 passed，
manifest55
01684121a13e2e54b7ad8bdea3683c733df0d6000fa589b78345fb74127151e1）。
本轮任务一项：修复第41轮审计新增 P3x3（原文见
NVDA_ADAPTIVE_KDJ_ROUND41_AUDIT_REPORT_20261231.md「新增
P3」节）。最高隔离不变：只改本项目；不接入/修改 V2、
四版本、formal executor、supervisor、systemd、正式 DB；
不连券商、不下单、不付费、不改账户权限。未改策略参数/
信号逻辑，未选参。

并发核查：动手前 HEAD=ae6c043 与任务基线一致，主工作区
代码无另一 agent 的 round42 改动；并发的 round41 复审计
在隔离 worktree ~/workspace/.r41_post_wt @f652d03 跑全量
测试，未碰主区代码。其未跟踪产物
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
未碰、未提交、未删除。三脏文件
（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
docs/label_replacement_record.md）未碰、未提交，sha256
前后比对见下。

## 探针（/tmp/r42_probe.py，未污染仓库，21 项）

修复前 **6/21 符合预期**，三项 P3 全部复现：

- P3-a：guard_rows 对 LenStr/BoolStr day（cutoff 前合法
  日期、cutoff 后日期、空串）全部结构化 ValueError
  「malformed day」拒绝，未按字符判定（fail-closed）；
  build_table 返回 today_et 为调用方传入的 LenStr/BoolStr
  子类对象未纯化（type 非 exact str）。IterStr day 与
  plain/None/""/0/False 语义修复前已正常。
- P3-b：volume property/描述符/__slots__ 未赋值抛
  AttributeError 时 guard_bars 静默放行（读作 0.0 入内容
  哈希），未披露；volume None/真无定义读 0.0 正常。
- P3-c：registry/matrix 中第40轮历史 manifest SHA
  5e273d9e… 全长出现 0 次，第41轮 SHA 01684121… 各
  出现 2 次（第40轮条目被改写 + 第41轮条目本身）。

修复后同一探针 **21/21**：LenStr/BoolStr/IterStr day
cutoff 前放行、cutoff 后带日期拒绝、空敌意子类跳过；
build_table today_et 回显 exact plain str（非 str 的
None/int 回显不变）；已定义 volume 抛 AttributeError
结构化拒绝「malformed volume」，None/真无定义/False
仍 0.0；registry/matrix 第40轮与第41轮历史 SHA 各
恰好出现 1 次（各自条目）。

## 修复（范围最小）

- P3-a（validation/holdout_guard.py guard_rows +
  validation/holdout_integrity.py build_table）：guard_rows
  对 str 子类 day 先经 str.__getitem__(day, slice(None))
  纯化为 exact plain str 再判真值（与既有 plain_str
  纯化路径同机制，不运行子类 dunder），按字符判定；
  非 str day 的真值结构化拒绝与 None/""/0/False 跳过
  语义不变。build_table 对 str today_et 入口即 plain_str
  纯化，返回 dict 回显 exact plain str；非 str today
  （None/int 等畸形值）回显与空表/计数 0 语义不变。
- P3-b（validation/holdout_guard.py _volume_or_zero）：
  与第41轮 ts_ms 口径一致——已定义 volume（实例 dict/
  类属性/property/描述符/__slots__）抛 AttributeError
  结构化 ValueError 拒绝，不再静默 0.0；真无定义仍
  0.0、None 仍 0.0、False 仍经 float() 记 0.0，内容
  哈希摘要对正常 bar 不变。原 _ts_ms_defined 的判定
  逻辑泛化为 _attr_defined(bar, name) 共用，
  _ts_ms_defined 保留为薄封装，ts_ms 行为不变。
- P3-c（experiments/REGISTRY.md +
  docs/L1_L12_ACCEPTANCE_MATRIX.md）：两文件第40轮条目
  历史 manifest SHA 恢复为其当时全长
  5e273d9e9e35ad9a1bfa9c646eb8f267dcdf8ca4a86361a6aaa5e3fd03371292
  （条目内 freeze_round round40、取代 0dc82ab1 与之
  自洽）；第41轮条目保留 01684121…；本轮第42轮条目
  只带新 SHA，不重复历史全长 SHA。新增测试锁定两
  历史 SHA 在两文件中各恰好出现 1 次且不等于当前
  EXPECTED_MANIFEST_SHA256，后续轮次同步若再改写历史
  条目将使测试失败。文档一致性检查（当前 SHA 存在于
  registry/matrix）本就只要求存在，未改检查逻辑。

残余披露（不冒充解决）：__getattr__-only 定义的 volume
抛 AttributeError 仍读 0.0（与 ts_ms 同一已声明残余，
测试锁定披露行为）；同进程 TOCTOU 残余不变。

## 测试

新增 tests/test_round42_p3_fixes.py 10 个 test 函数
（敌意子类 day 按字符判定/空串跳过/plain 语义不变/
非 str 敌意 __bool__ 仍结构化拒绝、build_table 回显
纯化/非 str 不变、volume property/slots/描述符
AttributeError 拒绝、undefined/None/False 仍 0.0、
__getattr__ 残余锁定、历史 SHA 不被改写锁定）。
定向（round42+round41+round40 三文件）**32 passed**
（重冻结前历史 SHA 测试 1 项如预期失败：当时当前 SHA
仍为第41轮 SHA；重冻结+第42轮条目同步后全过）。

全量 `.venv/bin/python -m pytest tests validation -q`
（BODY 写 tests -q，沿用历轮 tests+validation 口径并
在此注明；并发复审计同机跑全量，CPU 竞争变慢）：
**960 passed in 660.99s，exit 0**（基线 950 + 新增 10，
一次通过，无失败轮次）。

## Manifest 重冻结

改动涉及 manifest 55 文件内 validation/holdout_guard.py
与 validation/freeze_manifest.py（freeze_round 改
round42_p3_guard_volume_history），按既有流程重冻结：
55 文件，新 SHA256
2c14d98398415e70b6d32fd434ea93c932bc66c4771a8631512d9c51531149e5，
drift={}；evaluator EXPECTED_MANIFEST_SHA256 同步新
SHA 后复跑 freeze SHA 不变（常量规范化）；registry/
matrix 当前轮条目同步新 SHA 各 1 次，历史条目未动。
FROZEN 变更仅 holdout_guard/freeze_manifest 两文件
哈希 + freeze_round，协议哈希未动；
validation/holdout_integrity.py 不在 55 文件内。
旧 SHA（01684121…/5e273d9e…）在 .py/.json 中的残留
仅 tests/test_round42_p3_fixes.py 两行历史锁定常量
（故意保留以锁定历史不被改写，非当前 SHA 引用处）；
当前 SHA 引用处（evaluator/FROZEN/registry/matrix
当前条目）已全部同步新 SHA。零残留口径按此披露，
不声称 .py 中历史全长 SHA 绝对零出现。

## 密钥/隔离扫描

本轮 diff 无 api_key/secret/password 新增（唯一
token 字样为 guard_rows 既有参数名上下文行）；无网络/
子进程/eval/exec 新增；无 TODO/FIXME/NotImplemented
新增。变更文件全部在本项目内。

三脏文件 sha256（修复前后一致，未提交）：
- NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950

## 状态口径（诚实）

holdout 1/13 只计数、未看表现、未 fetch、未调参；
滑点双池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN
0/100（AI 标签非人工真值）；真实环境五项
NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 / FAIL 0
不变；策略负结果不变，不宣称盈利；NOT DEPLOYABLE。
待独立审计，不自称 PASS。本报告未上传 GitHub
（主 Agent 负责）。
