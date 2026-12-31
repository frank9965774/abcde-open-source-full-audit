# 第40轮独立审计报告（2026-12-31，北京时间）

审计对象：开发提交 d670b20（hostile attribute/get/__str__
structured refusal + Mapping entries accepted），基线
f245a79（第39轮独立审计 PASS，开发 ecb526f，928 passed，
manifest55 0dc82ab1…）。审计员独立执行，未采信开发方
自报数字；探针全部自写（/tmp，未污染仓库），未只跑开发方
测试。本轮范围：第39轮审计新增 P3-a 敌意属性/方法结构化
拒绝 + P3-b 非 dict Mapping 条目放宽。最高隔离不变：
不接入/修改 V2、四版本、formal executor、supervisor、
systemd、正式 DB；不连券商、不下单、不付费。

## 结论：PASS（第40轮范围）

无 P0/P1/P2。第39轮审计新增 P3x2 均已关闭。新增 P3
两项（见下，均为 fail-closed 残余，非放行缺陷）。NOT
DEPLOYABLE 不变；本结论不超出第40轮改动范围，不证明
策略盈利，不解除任何闸门。

## 开发报告声称逐项核对

git diff f245a79..d670b20 共 13 文件（690+/42-），与报告
一致：holdout_guard.py 新增 _label_prefix（标签单次
str() 读取、join 重物化纯 str）与 _entry_get（条目字段
单次 .get() 快照），ts_ms 双读精确一致、OHLCV 摘要
双算一致，拒绝信息去掉敌意值插值（min(stamps)!r、
{v!r} 已删），guard_days/guard_rows/guard_records 条目
校验放宽为 collections.abc.Mapping，Mapping 作外层/
bars/day_bars 容器仍拒绝；fetch_holdout.is_complete_day
敌意 __eq__ 纳入结构化 False、stamp 纯 str 化；
holdout_integrity._shape 安全 repr + stamp 纯化、
_as_label_list 拒绝 Mapping 容器；freeze_round 改
round40_hostile_mapping_guard，evaluator
EXPECTED_MANIFEST_SHA256 同步；新增测试文件 12 个 test
函数。SIGPURIFY 协议哈希
63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22
未动。报告声称与实际代码逐项吻合，未发现夸大。

## 修复前复现（隔离 worktree @f245a79，自写探针 59 项）

**31/59 符合预期**，28 项复现缺陷（探针以修复后行为为
预期；其中 2 项预期经分析修正，见修复后一节）：

- P3-a 非结构化崩溃：敌意 ts_ms property（_check_bars/
  guard_bars）、dict 子类敌意 get()（guard_days/
  guard_rows/guard_records）、敌意 __str__（day_label/
  rows day/first_et/str 子类 __str__）、敌意 replace 的
  str 子类 fill_ts、敌意 __repr__ 的无效 ts_ms
  （min(stamps)!r 插值触发）、day_row 敌意 __repr__
  标签、is_complete_day 敌意 __eq__ time_et 标签、
  敌意 __hash__ str 子类 stamp/labels，均 RuntimeError
  传播。全部 fail-closed、无放行、无误计。
- P3-a 不一致重读静默放行：ts_ms property 交替返回
  pre/post-cutoff 值、open property 交替返回不同值，
  守卫只看单次快照，均放行。
- P3-b 误拒：MappingProxyType/自定义 Mapping 合法条目
  在 guard_days/guard_rows/guard_records（含空 Mapping）
  均被结构化拒绝；另发现 day_row on_disk_times 传
  Mapping 时修复前以键冒充分钟标签误计 complete
  （complete_counted=True），修复后不计数。
- 已结构化（修复前即符合）：guard_records(None)/
  guard_rows(None) ValueError、敌意 __repr__ 记录值
  ValueError、Mapping 作容器拒绝、逆序/generator/
  tuple holdout 内容哈希拒绝、正常 bars 放行。

## 修复后探针（隔离 worktree @d670b20，同探针 59 项 + 补充 13 项）

**59/59 符合预期**（首跑 57/59，2 项为审计探针预期
错误、经核实非缺陷：① __str__ 返回敌意 __iter__ 的
str 子类时，切片结果为纯 str，pre-cutoff 值放行、
post-cutoff 值仍拒绝，敌意代码不存活；② 敌意 __eq__
的 int 子类 ts_ms 经 int.__ne__ 做数值比较，值本身
pre-cutoff 放行属实，交替返回不同数值仍不一致拒绝。
修正预期后修复前为 31/59、修复后 59/59，重启后复跑
结果一致。）

- P3-a 关闭：敌意 ts_ms property/get/__str__/__repr__/
  __eq__/__hash__/replace/abs 全部结构化 ValueError
  或结构化 False/不计数，拒绝信息不含敌意值（探针
  检查信息无 "boom" 插值）；不一致 ts_ms/OHLCV 重读
  结构化拒绝；敌意 str 子类 stamp/labels 纯化后正常
  判定（完整日 True 不崩溃）；flip-get 条目单次快照
  生效，不再二次读取。
- P3-b 关闭：MappingProxyType 与自定义 Mapping 合法
  条目在 guard_days/guard_rows/guard_records 正常
  接受（含空 Mapping）；Mapping 内逆序置换 holdout
  内容仍内容哈希拒绝、post-cutoff 标签/ts/日期仍
  拒绝；Mapping 作外层容器/bars 容器/day_bars 条目/
  on_disk_times 仍拒绝/不计数；guard_records(None)
  结构化拒绝保留。
- 不回归：正常 bars 放行、逆序/generator/tuple
  holdout 内容拒绝（第38/39轮容器等价与多重集哈希
  不变）、guard_bars(None) 放行。

## 全量测试（隔离 worktree @d670b20 独立重跑）

主仓库 .venv 的 python 在 worktree 目录运行
`pytest tests validation -q`（BODY 口径写 tests -q，
沿用历轮 tests+validation 口径并在此注明）：
**940 passed in 654.84s，exit 0**。与开发方自报 940
一致（928+12 新增）。首跑因运行时重启中断无结果，
完整重跑 exit 0。

## Manifest 与同步（独立重算）

build_manifest() 独立重算：55 文件，manifest SHA256
5e273d9e9e35ad9a1bfa9c646eb8f267dcdf8ca4a86361a6aaa5e3fd03371292，
与落盘 FROZEN_SHA256.json 逐字节一致，与 evaluator
EXPECTED_MANIFEST_SHA256 一致，_drift()={}，
freeze_round=round40_hostile_mapping_guard，
protocol_sha256 与 EXPECTED_PROTOCOL_SHA256 一致。
experiments/REGISTRY.md、docs/L1_L12_ACCEPTANCE_MATRIX.md
已同步新 manifest；旧 SHA 0dc82ab1 在 .py/.json 中
零残留（grep 无命中）。

## 扫描

- 占位/假实现：diff 扫描 TODO/FIXME/NotImplemented/
  placeholder 代码零命中。
- 未来函数：不涉及信号/窗口逻辑，守卫只加强拒绝
  方向；diff 无 shift(-/lookahead 类模式。
- 密钥：diff 凭证模式扫描（api_key/secret/password/
  token 赋值、ghp_/sk-/AKIA/私钥头）仅命中既有守卫
  函数签名 token 参数（非凭证），无真实密钥。
- 隔离：diff 中 V2/formal executor/supervisor/systemd/
  broker 零命中（.py）；新增 import 仅标准库
  collections.abc.Mapping 与测试文件标准库/本项目
  validation 模块；无券商/下单/付费接线。
- 三脏文件未碰未提交，sha256 审计前后一致：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

## 新增问题

- P3（新）敌意 __bool__/__iter__ 非结构化崩溃残余：
  guard_rows 的 day 值为 __bool__ 抛错对象时
  RuntimeError 传播（修复前同行为）；is_complete_day/
  day_row 的 stamp 为 __iter__ 抛错的 str 子类时在
  parse_canonical_stamp 迭代处崩溃（修复前同行为）；
  day_row on_disk_times 含 __iter__ 抛错的 str 子类
  标签时，本轮 _shape 的 join 纯化引入崩溃（修复前
  返回 False 不计数）。全部 fail-closed、无放行、
  无误计；仓库内真实调用方不产生此类对象。建议后续
  轮次将真值判定与 join/迭代纳入结构化捕获。
- P3（披露残余，开发已披露，定级确认）：双读 TOCTOU
  ——敌意对象在守卫双读期间保持一致、之后才改变
  返回值（探针复现放行）；ts_ms property 抛
  AttributeError 被 getattr 读作"无 ts_ms"（探针证明
  holdout 内容仍被内容哈希拒绝，无哈希时放行）。
  同进程敌意对象本可绕过守卫，内容哈希仍守 holdout
  内容本体，无真实调用方产生此类对象，定 P3 恰当，
  不阻塞 PASS。

无 P0/P1/P2。上述 P3 不阻塞本轮 PASS。

## 状态口径核对（未看表现）

holdout 1/13 只计数、未 fetch、未看表现；滑点双池
n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；
真实环境五项 NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 /
FAIL 0 与历轮一致；NOT DEPLOYABLE。本审计不上传
GitHub（主 Agent 做）。
