# 第41轮独立审计报告（2026-12-31，北京时间）

审计对象：开发提交 f652d03（+日报补齐 d1c94b2），基线
b342ee3（第40轮独立审计 PASS，开发 d670b20，940 passed，
manifest55 5e273d9e…）。审计员独立执行，未采信开发方
自报数字；探针全部自写（/tmp，未污染仓库），未只跑开发方
测试。本轮范围：第40轮审计新增 P3-a 敌意 __bool__/__iter__
非结构化崩溃残余 + P3-b 披露残余（双读 TOCTOU、
ts_ms AttributeError 读作无 ts_ms）+ 信号去重/持仓约束
策略复算。最高隔离不变：不接入/修改 V2、四版本、formal
executor、supervisor、systemd、正式 DB；不连券商、不下单、
不付费。只读审计，未改代码（仅本报告与队列/状态/日报条目）。

## 结论：PASS（第41轮范围）

无 P0/P1/P2。第40轮审计新增 P3-a 已关闭；P3-b 中
ts_ms AttributeError 部分已关闭，TOCTOU/__getattr__ 残余
披露属实、不冒充解决。新增 P3 三项（见下，均为
fail-closed/文档残余，非放行缺陷）。NOT DEPLOYABLE
不变；本结论不超出第41轮改动范围，不证明策略盈利，
不解除任何闸门。

## 开发报告声称逐项核对

git diff b342ee3..f652d03 共 16 文件（1299+/33-），与
报告一致：fetch_holdout.py 新增 plain_str()
（str.__getitem__(value, slice(None)) 提取 exact plain
str，不进入子类 dunder），parse_canonical_stamp /
canonical_day_stamp / is_complete_day 的 stamp 与 time_et
标签先纯化再判定；holdout_integrity.py 的
expected_times/_shape/day_row 的 "".join 纯化全部改
plain_str，build_table fetched 改 None 判断；
holdout_guard.py 的 _label_prefix 改 str.__getitem__
切片纯化并校验 __str__ 返回类型，guard_rows day 真值
判定纳入结构化捕获（None/""/0/False 跳过语义不变），
_record_et_date 纯化改 str.__getitem__，volume 改
None 判断（False 仍经 float() 记 0.0，摘要不变），
新增 _ts_ms_defined/_read_ts_ms 区分已定义 ts_ms 抛
AttributeError（结构化拒绝）与真无定义（仍读 None）；
freeze_round 改 round41_hostile_bool_iter_guard，
evaluator EXPECTED_MANIFEST_SHA256 同步；新增测试文件
10 个 test 函数；新增 validation/round41_dedup_research.py
与 experiments/round41_dedup/results.json。SIGPURIFY
协议哈希
63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22
未动。报告声称与实际代码逐项吻合，未发现夸大
（registry/matrix 一处历史 SHA 改写见新增 P3-c）。

## 修复前复现（隔离 worktree @b342ee3，自写探针 27 项）

同一探针脚本在修复前 **11/27 符合预期**，复现开发声称
缺陷且无一为放行缺陷（全部 fail-closed 或静默读作
无 ts_ms）：

- guard_rows day 为 __bool__ 抛错对象：RuntimeError
  非结构化传播（拒绝信息问题未触发，因根本未拒绝）。
- parse_canonical_stamp 对 __iter__/__len__/__eq__/
  __getitem__ 抛错 str 子类 stamp：RuntimeError 崩溃
  （合法与非法 stamp 均崩）；is_complete_day /
  expected_times / day_row 同类 stamp/标签崩溃。
- ts_ms property/描述符抛 AttributeError、__slots__
  未赋值：被 getattr 读作"无 ts_ms"静默放行（内容
  哈希仍守 holdout 本体，ts 扫描被绕过）。
- build_table fetched 为敌意 __bool__ dict 子类：
  RuntimeError 崩溃。
- guard_records __iter__ str 子类 fill_ts：结构化拒绝
  （fail-closed），但未按字符判定——cutoff 前时间戳
  也被拒。
- 修复前已符合预期的 11 项含：正常 pre/post/skip
  语义、IterStr day 按字符判定、canonical_day_stamp
  敌意子类文件名（C 层 split 不迭代子类）、真无
  ts_ms 放行、__getattr__-only 读 None、volume 敌意
  __bool__ 结构化拒绝（float 转换在既有 try 内）、
  合成 holdout 内容哈希置换拒绝。开发声称"探针 20 项
  修复前 10/20"与本审计 11/27 口径不同（探针集不同），
  方向一致，未发现声称造假。

## 修复后验证（隔离 worktree @f652d03，同一探针 27/27）

- P3-a：guard_rows 敌意 __bool__ day 结构化 ValueError，
  拒绝信息不插值敌意值（探针 SECRET 标记未出现在
  拒绝信息中，ts_ms/records 同验）；IterStr day 按字符
  判定（cutoff 前放行、后拒绝）；parse_canonical_stamp
  对 __iter__/__len__/__eq__/__hash__/__getitem__ 抛错
  子类合法 stamp 正常解析、非法 stamp 返回 None；
  canonical_day_stamp 敌意子类文件名正常；
  is_complete_day 敌意子类 stamp+time_et 标签完整日
  True、空行 False，LenStr 全套亦 True；
  expected_times 敌意子类 390 根、周末 []；day_row
  敌意 stamp/标签完整日 complete_counted True、单标签
  False；plain_str 返回 exact str 且不运行子类 dunder
  （五类敌意子类全验）。
- P3-b：已定义 ts_ms 抛 AttributeError 全部结构化
  ValueError——property、类描述符 __get__、__slots__
  元组与字符串两种声明未赋值；真无 ts_ms 定义
  （普通类/SimpleNamespace）仍放行不变；__getattr__-only
  定义仍读 None（披露残余，探针确认与披露一致）；
  敌意 __dict__.__contains__ 抛错时经 _check_bars
  既有捕获收敛为结构化 ValueError，未非结构化崩溃。
- 正常放行不回归：正常 ts cutoff 前放行、后拒绝；
  volume None/False 放行、敌意 __bool__ 拒绝；
  build_table fetched 敌意 __bool__ dict 子类正常
  返回 0/13；guard_records IterStr/LenStr fill_ts 按
  字符判定；_label_prefix 的 __str__ 返回敌意 IterStr
  时 cutoff 后拒绝、前放行；guard_day_bars 敌意子类
  标签按字符判定。
- holdout 内容哈希仍守：合成哈希（monkeypatch
  _holdout_content_hashes 注入自算摘要，未读真实
  holdout 内容）下置换顺序 bars 仍拒绝、异内容放行。
- 补充探针（修复后）：day_row fetched_times 为敌意
  __bool__ list 子类正常计数；is_complete_day 全
  BoolStr stamp/标签 True；guard_records BoolStr
  fill_ts 按字符判定。

## 全量回归（独立重跑）

隔离 worktree @f652d03，用主仓 .venv python 运行
`.venv/bin/python -m pytest tests validation -q`
（BODY 写 tests -q，沿用历轮 tests+validation 口径
并在此注明）：**950 passed in 667.02s，exit 0**。
与开发声称 950 passed（基线 940 + 新增 10）一致；
新增测试文件确为 10 个 test 函数，定向口径
10+12（第40轮守卫测试）=22 与声称一致。

## Manifest 独立重算

在 worktree @f652d03 独立调用 build_manifest() 重算：
55 文件，freeze_round=round41_hostile_bool_iter_guard，
重算 SHA256
01684121a13e2e54b7ad8bdea3683c733df0d6000fa589b78345fb74127151e1，
与 validation/FROZEN_SHA256.json 落盘字节逐字节一致，
drift={}，文件集无差异；evaluator
EXPECTED_MANIFEST_SHA256 与 experiments/REGISTRY.md、
docs/L1_L12_ACCEPTANCE_MATRIX.md 均同步新 SHA；旧 SHA
5e273d9e 全长在 .py/.json 中 grep 零残留（exit 1）。
FROZEN 变更仅 fetch_holdout/freeze_manifest/
holdout_guard 三文件哈希 + freeze_round，
holdout_evaluator 哈希为常量规范化不变，协议哈希未动。

## 信号去重研究数字复算

独立重算（自写接受逻辑，非跑开发脚本）：输入
experiments/round32_regime/signals.json SHA256
987985f41755f51de10f88f48aa6e559e824bc631171c216c4011dcc9f2dd5d3
与 results.json 记录一致；603 信号/20 开发日，Regime
计数 UNKNOWN 193、RANGE 136、DIP_REBOUND 91、
RALLY_FADE 72、UPTREND 72、DOWNTREND 39 与报告一致。
五格×三口径（重叠/单仓/冷却30）15 组 n/均值/合计
按 net_pct_unrounded 精确复算 **15/15 与 results.json
一致**，报告四舍五入数字（四格全负、最宽 TP0.6/SL0.4
重叠 +0.0035、单仓 277 笔 +0.0072、冷却30 195 笔
-0.0187）与复算吻合；逐 Regime n 合计与单仓总 n
对齐；confidence 逐 Regime 均值/max 复算一致
（UNKNOWN 均值 0.270534、max 0.493）。结论负结果
属实：去重不产生正期望，样本内、非样本外，不证明
盈利。净值扣 0.0454% 往返假设成本，滑点双池 n=0
INSUFFICIENT_DATA，假设非实测，报告已披露。

## diff 扫描（占位/未来函数/密钥/隔离）

- 占位/假实现：新增代码无 TODO/FIXME/NotImplemented/
  占位返回；唯一新增 pass 为 _ts_ms_defined slots
  探查的 except 分支，属正常防御。
- 未来函数：本轮无信号/指标逻辑变更；去重研究只读
  round32 开发信号，规则预注册于脚本 docstring，
  全格报告未挑选。
- 密钥：diff 无 api_key/secret/token/password 字样
  新增，无网络/子进程/eval/exec 新增。
- 隔离：16 个变更文件全部在本项目 validation/tests/
  experiments/docs 与报告内，无 V2/formal executor/
  supervisor/systemd/正式 DB/ALL.txt 相关文件。
- 三脏文件未动：NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  sha256 aa4d9b8d…、NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb0…、docs/label_replacement_record.md
  e0a81d13…，审计前后一致，未提交。

## 新增 P3（不阻断本轮 PASS）

- P3-a（fail-closed 不一致）：guard_rows 的 day 若为
  __len__/__bool__ 抛错的 str 子类，bool(day) 先于
  纯化触发，现为结构化 ValueError 拒绝（cutoff 前
  合法日期也拒），未像其他入口按字符判定；
  build_table 返回 dict 的 today_et 仍回显调用方传入
  的敌意子类对象未纯化。真实调用方传 plain str，
  无放行风险，属一致性残余。
- P3-b（披露级残余）：volume 已定义 property 抛
  AttributeError 时 _volume_or_zero 仍静默读作 0.0
  入内容哈希，与 ts_ms 本轮修复不对称。volume 仅为
  精确内容哈希输入，直接改 volume 值同样可改变
  摘要，ts 扫描不受影响，不构成新的 holdout 绕过；
  但未在开发报告披露，建议下轮要么同等结构化拒绝、
  要么明文披露。
- P3-c（文档完整性）：experiments/REGISTRY.md 与
  docs/L1_L12_ACCEPTANCE_MATRIX.md 中第40轮条目的
  历史 manifest SHA 被改写为第41轮新 SHA
  01684121…（原文 5e273d9e…，且条目内仍写
  freeze_round round40、取代 0dc82ab1），历史记录
  失真；第41轮条目本身正确。疑为满足文档一致性
  检查而覆盖历史，建议下轮恢复第40轮条目原 SHA，
  一致性检查应只要求当前 SHA 存在、不要求抹除
  历史全长 SHA。

## 状态口径（诚实）

holdout 1/13 只计数、未看表现、未 fetch、未调参
（本审计未读 holdout 内容，内容哈希验证用合成
摘要）；滑点双池 n=0 INSUFFICIENT_DATA；P8
BLOCKED_HUMAN 0/100（AI 标签非人工真值）；真实环境
五项 NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 /
FAIL 0 不变；策略负结果不变；NOT DEPLOYABLE。
本报告未上传 GitHub（主 Agent 负责）。
