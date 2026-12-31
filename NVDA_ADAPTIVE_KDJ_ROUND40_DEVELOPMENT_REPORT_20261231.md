# 第40轮开发报告（2026-12-31，北京时间）

开发方报告，待独立审计，不自称 PASS。基线 HEAD f245a79
（第39轮独立审计 PASS，开发 ecb526f，928 passed，
manifest55 0dc82ab1…）。本轮唯一任务：修复第39轮审计
新增 P3x2。最高隔离不变：不接入/修改 V2、四版本、
formal executor、supervisor、systemd、正式 DB；不连
券商、不下单、不付费。NOT DEPLOYABLE 不变。

## 第39轮审计新增 P3 原文（摘要）

- P3-a 敌意属性/方法非结构化崩溃残余：bar 的 ts_ms 为
  抛 RuntimeError 的 property、guard_days/guard_rows/
  guard_records 条目为 dict 子类且 get() 抛错、day_label
  或 rows 的 day 值为 __str__ 抛错对象时，仍以
  RuntimeError 传播而非结构化 ValueError。全部
  fail-closed、无放行、无误计；建议将 ts 扫描与条目
  .get/str 转换纳入结构化捕获。
- P3-b 非 dict Mapping 条目误拒：guard_days 等条目为
  MappingProxyType 时修复前（第39轮前）可通过，修复后
  因 isinstance(dict) 被结构化拒绝；仓库内无调用方传
  Mapping，fail-closed 收紧；guard_records(None) 由
  放行改为拒绝同属此收紧（真实调用方 calibrate 传
  None 原本也会在 validate_records 崩溃）。如未来调用
  方需要 Mapping，可放宽为 Mapping 校验。

## 探针复现（修复前，基线代码实跑）

自写探针 24 项（/tmp，未污染仓库；3 根 pre-cutoff ts
bars，内容哈希为唯一拒绝依据）：**10/24 符合预期**。

- P3-a 非结构化崩溃（RuntimeError 传播）：敌意 ts_ms
  property、guard_days/guard_rows/guard_records 敌意
  get()、day_label / rows day / first_et 敌意 __str__、
  day_row 敌意 __repr__ 标签、is_complete_day 敌意
  __eq__ time_et 标签。
- P3-a 不一致重读静默放行：ts_ms property 交替返回
  pre/post-cutoff 值、open property 交替返回不同值，
  守卫只看单次快照，均放行。
- P3-b 误拒：MappingProxyType 合法条目在 guard_days/
  guard_rows/guard_records 均被 "malformed entry
  (mappingproxy)" 拒绝（post-cutoff/holdout 内容亦拒，
  但理由是误拒而非内容检查）。
- 已结构化（修复前即符合）：guard_records(None)/
  guard_rows(None) ValueError、敌意 __repr__ 记录值
  ValueError（该分支只报类型名）、正序/逆序 holdout
  内容哈希拒绝、正常 bars 放行。

## 修复

validation/holdout_guard.py：

- `_label_prefix(value, what)`：标签单次 str() 读取并
  join 重物化为纯 str 前 10 字符；敌意 __str__（或 str
  子类 __str__/切片返回敌意子类）结构化 ValueError。
  _check_bars 的 day_label、guard_rows 的 day 均走此路，
  后续比较不再进入敌意代码。
- `_entry_get(entry, key, default, what)`：条目字段单次
  .get() 读取，敌意 get() 结构化拒绝；调用方只用快照，
  不再二次 .get()/__getitem__（guard_rows 原先 get 后
  再 r["day"] 两次读取已消除）。
- ts_ms 双读一致性：每根 bar 的 ts_ms 读两次须精确
  一致（等值即可，不要求同一对象），抛错或不一致
  结构化拒绝；ts 校验/min/max/ET 转换的敌意比较亦
  纳入结构化捕获。拒绝信息不再插值敌意值（原
  `min(stamps)!r` 已去掉）。
- OHLCV 摘要双算一致性：_bars_content_hash 计算两次
  须相等，敌意属性交替返回值拒绝；双算不改变摘要值，
  顺序无关多重集语义（第39轮）不变。
- P3-b Mapping 条目：guard_days/guard_rows/guard_records
  条目校验由 isinstance(dict) 放宽为
  isinstance(collections.abc.Mapping)，MappingProxyType
  与自定义 Mapping 正常接受；接受不放宽检查——
  first_et/bars/day/fill_ts 等经 _entry_get 单次读取后
  走与 dict 完全相同的标签/ts/内容哈希检查，Mapping
  内置换 holdout 内容、post-cutoff 标签/日期仍拒绝
  （探针+测试证明）。Mapping 作外层容器、bars 容器、
  day_bars 条目仍结构化拒绝（键列表不得冒充条目/标签
  列表）；holdout_integrity._as_label_list 同步拒绝
  Mapping 容器。
- guard_records(None)：保持第39轮结构化拒绝并补测试
  锁定。理由：真实调用方均传 list；唯一可能传 None
  的 calibrate 原本也会在 validate_records 崩溃，
  在守卫层结构化拒绝是 fail-closed 且无真实回归，
  放宽为放行反而会让畸形输入静默穿过守卫。
- _record_et_date 拒绝信息去掉 `{v!r}` 插值（只报
  类型名），str 子类先 join 纯化再 replace/fromisoformat；
  guard_records 包裹敌意转换（replace/abs/除法/
  astimezone 抛错）为结构化拒绝。

validation/fetch_holdout.py / validation/holdout_integrity.py：

- is_complete_day：敌意 time_et __eq__ 纳入既有结构化
  False 捕获；canonical 校验后两 stamp join 纯化为
  纯 str，敌意 str 子类 __hash__/__le__ 不再崩溃
  比较/集合成员判定。
- day_row / expected_times：同上 stamp 纯化；_shape
  标签安全 repr（敌意 __repr__ 披露为
  `<unrepresentable 类型>`、不计数不崩溃），str 子类
  标签 join 纯化。

残余（披露，不冒充已解决）：敌意对象在守卫双读期间
保持一致、之后才改变返回值（同进程 TOCTOU），或
ts_ms property 抛 AttributeError 被 getattr 读作
"无 ts_ms"（与无该属性的 bar 同语义，内容哈希仍守
holdout 内容），仍属既有同进程程序性残余；仓库内
真实调用方不产生此类对象。

## 测试

新增 tests/test_round40_hostile_mapping_guard.py（12 个
test 函数）：敌意 ts_ms property/get/__str__/__repr__/
__eq__/__hash__ 结构化拒绝且 fail-closed、不一致
ts_ms/OHLCV 重读拒绝、MappingProxyType 与自定义
Mapping 条目正常接受且 Mapping 内 holdout 内容/
post-cutoff 仍拒绝、Mapping 容器仍拒绝、
guard_records(None) 结构化拒绝锁定、容器等价
（list/tuple/generator/逆序）与多重集哈希不回归。

- 探针修复后：24/24 符合预期。
- 定向：新测试 + 第39/38轮守卫测试 36 passed。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  （BODY 写 tests -q，沿用历轮 tests+validation 口径并
  在此注明）**940 passed in 657.11s，exit 0**
  （基线 928 + 新增 12）。首轮全量 939 passed +
  1 failed（registry/matrix 未同步新 manifest 的文档
  一致性测试），同步后定向复测通过并完整重跑全量
  exit 0，非跳过/改测试。

## Manifest

改动涉及 manifest55 内文件（validation/holdout_guard.py、
validation/fetch_holdout.py、validation/freeze_manifest.py、
validation/holdout_evaluator.py；holdout_integrity.py 不在
manifest 内），按既有流程重冻结：freeze_round 改
round40_hostile_mapping_guard，55 文件 manifest SHA256
5e273d9e9e35ad9a1bfa9c646eb8f267dcdf8ca4a86361a6aaa5e3fd03371292
drift={}，evaluator EXPECTED_MANIFEST_SHA256 与
experiments/REGISTRY.md、docs/L1_L12_ACCEPTANCE_MATRIX.md
同步；旧 SHA 0dc82ab1 在 .py/.json 中零残留（grep 无
命中）。SIGPURIFY 协议哈希未动。

## 状态口径

holdout 1/13 只计数、未 fetch、未看表现、不调参；
滑点双池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN
0/100；真实环境五项 NOT VERIFIED；十二层状态不变
PASS 6 / PARTIAL 6 / FAIL 0；NOT DEPLOYABLE。本报告
不上传 GitHub（主 Agent 做）。
