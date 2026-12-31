# 第41轮开发报告（2026-12-31，北京时间）

开发方报告，待独立审计，不自称 PASS。基线 HEAD b342ee3
（第40轮独立审计 PASS，开发 d670b20，940 passed，
manifest55 5e273d9e…）。任务原定 Round33 复核+Round34
开发，核实真实 HEAD 时流水线已推进至第40轮审计 PASS
（Round33 开发 597b486/审计 58ec5f2、Round34 开发
c462210 均已完成并经后续轮次审计），故不重复不回退，
本轮按现行基线做 Round41：修复第40轮审计新增 P3x2 +
信号去重/持仓约束策略复算。最高隔离不变：不接入/修改
V2、四版本、formal executor、supervisor、systemd、正式
DB；不连券商、不下单、不付费。NOT DEPLOYABLE 不变。

## 第40轮审计新增 P3 原文（摘要）

- P3-a 敌意 __bool__/__iter__ 非结构化崩溃残余：
  guard_rows day 值为 __bool__ 抛错对象时 RuntimeError
  传播；is_complete_day/day_row stamp 为 __iter__ 抛错
  str 子类时在 parse_canonical_stamp 迭代处崩溃；
  day_row on_disk_times 含 __iter__ 抛错 str 子类标签时
  _shape 的 join 纯化引入崩溃。全部 fail-closed。
- P3-b（披露残余定级确认）：双读 TOCTOU（双读期间一致、
  之后改变返回值）；ts_ms property 抛 AttributeError 被
  getattr 读作"无 ts_ms"（内容哈希仍守 holdout 本体）。

## 探针复现（修复前，基线代码实跑）

自写探针 20 项（/tmp，未污染仓库）：**10/20 符合预期**。
复现：guard_rows __bool__ 崩溃；parse_canonical_stamp /
is_complete_day / day_row / expected_times 对 __iter__/
__len__/__eq__ 抛错 str 子类 stamp 崩溃；ts_ms property
抛 AttributeError 被读作无 ts_ms 静默放行；guard_records
__iter__ str 子类 fill_ts 结构化拒绝（fail-closed，
但未按字符判定）。

## 修复

- validation/fetch_holdout.py 新增 plain_str()：用
  str.__getitem__(value, slice(None)) 提取 exact plain
  str，不进入子类任何 dunder（__iter__/__len__/__eq__/
  __hash__ 均不运行）。parse_canonical_stamp 先纯化再
  校验；canonical_day_stamp、is_complete_day 的 stamp
  与 time_et 标签同步纯化（敌意子类标签按字符判定，
  完整日仍 True）。
- validation/holdout_integrity.py：expected_times/_shape/
  day_row 的 "".join 纯化全部改 plain_str（修复第40轮
  join 引入的 day_row 崩溃）；build_table fetched 改
  None 判断，不咨询敌意 __bool__。
- validation/holdout_guard.py：_label_prefix 改
  str.__getitem__ 切片纯化（__str__ 返回敌意 __iter__
  子类不再崩溃）；guard_rows day 真值判定纳入结构化
  捕获（__bool__ 抛错→ValueError，None/""/0/False 跳过
  语义不变）；_record_et_date 纯化改 str.__getitem__；
  volume 改 None 判断不再咨询 __bool__（False 仍经
  float() 记 0.0，摘要不变）。
- P3-b AttributeError 部分关闭：_read_ts_ms 区分"已定义
  ts_ms 抛 AttributeError"（实例 dict/类属性/property/
  __slots__ 有定义→结构化拒绝）与"真正无 ts_ms 定义"
  （仍读 None，真实无 ts bar 不变）。残余披露不冒充
  解决：__getattr__-only 定义、双读后才改变返回值的
  同进程 TOCTOU 仍在，内容哈希仍守 holdout 内容本体，
  仓库内真实调用方不产生此类对象。

## 策略复算（开发数据，预注册口径）

validation/round41_dedup_research.py：规则在脚本
docstring 预注册后运行，不调参、全格报告不挑选。
输入 round32 signals.json（603 信号/20 开发日，输入
SHA 987985f41755…），holdout 未读。单仓约束（同日
持仓未平不接新信号）后接受 277-538 笔（视格），
30 根固定冷却后 195 笔。净期望（扣 0.0454% 往返
假设成本）：除最宽 TP0.6/SL0.4 格样本内微正
（重叠 +0.0035%/笔、单仓 +0.0072%/笔）外其余四格
全负；30 根冷却后最宽格亦转负（-0.0187%/笔）。
结论负结果如实：去重不产生正期望，宽格正值是样本内
尾部选择。详见策略验证报告。结果
experiments/round41_dedup/results.json。

## 测试

新增 tests/test_round41_hostile_bool_iter_guard.py
（10 个 test 函数）：plain_str 绕子类 dunder、
guard_rows 敌意 __bool__ 结构化、parse/is_complete/
day_row/expected_times 敌意子类 stamp 与标签按字符
判定、已定义 ts_ms AttributeError 拒绝（含 slots
未赋值）、无 ts_ms 不变、volume 敌意 __bool__、
guard_records 敌意子类 fill_ts、_label_prefix 敌意
__str__ 返回值。

- 探针修复后：20/20 符合预期。
- 定向：新测试+第40轮守卫测试 22 passed。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  （BODY 写 tests -q，沿用历轮 tests+validation 口径
  并在此注明）**950 passed in 682.11s，exit 0**（基线 940 + 新增 10）。

## Manifest

改动涉及 manifest55 内文件（validation/holdout_guard.py、
validation/fetch_holdout.py、validation/freeze_manifest.py、
validation/holdout_evaluator.py；holdout_integrity.py 不在
manifest 内），按既有流程重冻结：freeze_round 改
round41_hostile_bool_iter_guard，55 文件 manifest SHA256
01684121a13e2e54b7ad8bdea3683c733df0d6000fa589b78345fb74127151e1
drift={}，evaluator EXPECTED_MANIFEST_SHA256 与
experiments/REGISTRY.md、docs/L1_L12_ACCEPTANCE_MATRIX.md
同步；旧 SHA 5e273d9e 在 .py/.json 中零残留（grep 无
命中）。SIGPURIFY 协议哈希未动。

## 状态口径（五状态分开）

开发：本轮完成待独立审计，不自称 PASS。策略：负结果，
样本内去重无正期望，不宣称盈利。安全：P3-a 关闭、
P3-b 部分关闭（TOCTOU/__getattr__ 残余披露）。
holdout 1/13 只计数、未 fetch、未看表现、不调参；
滑点双池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN
0/100（AI 标签非人工真值，ChatGPT 五批 PENDING 未
伪造）；真实环境五项 NOT VERIFIED；十二层状态不变
PASS 6 / PARTIAL 6 / FAIL 0；NOT DEPLOYABLE。
