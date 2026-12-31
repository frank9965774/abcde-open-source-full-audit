# 第43轮独立审计报告（2026-12-31，北京时间）

审计对象：开发 commit 7e26649，基线 dddedb0（第42轮审计
PASS b41ad56，开发 c6aca57，960 passed，manifest55
2c14d98398415e70b6d32fd434ea93c932bc66c4771a8631512d9c51531149e5）；
审计时主树 HEAD=6fd394f（第43轮开发 Raw 回填），无并发
前进。本轮同时独立复核第42轮三项 P3 确已关闭（第41轮
审计新增 P3-a/P3-b/P3-c）及 TOCTOU/__getattr__ 残余披露。
最高隔离不变：只读审计+写本报告，未改主树代码、未覆盖
历史；不接入/修改 V2、四版本、formal executor、
supervisor、systemd、正式 DB；不连券商、不下单、不付费、
不调参。四脏文件未碰、未提交、未删除，审计前后 sha256
一致：NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…、
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
922257c4…、NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
f1e42cb0…、docs/label_replacement_record.md e0a81d13…
（全长与任务单逐字相同）。

## 结论：PASS（第43轮范围）

无 P0/P1/P2。第42轮三项 P3 全部关闭并在第43轮代码上
仍成立；第42轮审计新增 P3-a/P3-c 已修复，P3-b 披露已
改准并明文接受残余（不声称已拒绝，定级恰当）。新增
P3 一项（披露级，fail-closed，见下）。NOT DEPLOYABLE
不变；本结论不超出第43轮改动范围，不证明策略盈利，
不解除任何闸门。

## 自写探针（41 项，三棵隔离 worktree 同一探针）

同一探针（/tmp/r43_audit_probe.py，期望=第43轮后行为）
在隔离 worktree 运行：修复前 @ae6c043（第42轮前）
**22/41**、@ddddedb0（第43轮前）**30/41**、修复后
@7e26649 **41/41**。失败项与三轮 P3 一一对应，无一为
放行缺陷（均为 fail-closed 结构化拒绝/非结构化崩溃/
静默读 0.0/文档失真类）。

### 第42轮 P3 复核（@ae6c043 失败 → @ddddedb0/@7e26649 通过）

- P3-a guard_rows LenStr/BoolStr 按字符判定：修复前
  LenStr cutoff 前合法日期、空串均结构化 ValueError
  「malformed day」拒绝（未按字符判定），BoolStr
  cutoff 后未带日期拒绝，__str__ 说谎子类（字符
  2026-12-29/__str__ 2026-12-20）未按字符拒绝，
  build_table today_et 回显非 exact plain str。修复后
  全部按字符判定：cutoff 前放行、后带日期拒绝、空
  敌意子类跳过、None/""/0/False 跳过不变、today_et
  回显 exact plain str、非 str（int）回显不变。关闭。
- P3-b 已定义 volume AttributeError 结构化拒绝：修复
  前 property/__slots__ 未赋值/描述符抛 AttributeError
  全部静默放行（读作 0.0 入内容哈希）；修复后全部
  结构化 ValueError「malformed volume」。真无定义/
  None/False 仍放行且 undefined 与 0.0 内容哈希摘要
  逐字相同（无哈希漂移）；volume 二次读值翻转拒绝
  （双摘要一致性）；ts_ms property AttributeError
  结构化拒绝不变（_attr_defined 泛化未回归）。关闭。
- P3-c 第40轮历史 manifest SHA 恢复：修复前
  registry/matrix 中 5e273d9e9e35ad9a1bfa9c646eb8f
  267dcdf8ca4a86361a6aaa5e3fd03371292 全长出现 0 次、
  第41轮 SHA 01684121… 各 2 次（历史被改写）；第42轮
  恢复后 5e273d9e/01684121/2c14d983 在两文件各恰好
  1 次；第43轮后 5e273d9e/01684121/2c14d983/f77b7b1c
  各恰好 1 次，历史条目未被第43轮同步改写。关闭。

### 第43轮 P3 审计（@ddddedb0 失败 → @7e26649 通过）

- P3-a __class__ 伪装 str：修复前 guard_rows 伪装 day
  （含敌意 __bool__/__repr__ 变体）、build_table 伪装
  today_et、parse_canonical_stamp/canonical_day_stamp/
  expected_times/day_row 伪装 stamp 全部 TypeError
  非结构化崩溃（guard_rows 一处为第42轮纯化引入：
  @ae6c043 时为结构化 ValueError 拒绝，探针实测；
  @ddddedb0 变 TypeError；现恢复结构化）。修复后：
  guard_rows 结构化 ValueError「malformed day」只带
  类型名不插值敌意值；build_table 畸形空表 counted 0
  且 today_et=None 不回显敌意对象；stamp 助手返回
  None/[]/不计数；guard_records 伪装 fill_ts 结构化
  拒绝；真实 LenStr 子类 stamp 仍正常解析、真实子类
  day 仍按字符判定（无误伤）。补充探针：敌意
  metaclass __mro__ 抛错时 is_real_str 读作非 str、
  parse 返回 None，不崩溃。关闭。
- P3-b __getattr__ 兜底披露改准+明文接受：探针实测
  残余行为与新披露逐字一致——已定义 volume property
  抛 AttributeError 且类定义 __getattr__ 供给 777.0
  时不拒绝，供给值入内容哈希（摘要与显式
  volume=777.0 逐字相同、与 0.0 不同）；__getattr__-
  only 同；ts_ms 兜底供给 post-cutoff 值仍被 ts 扫描
  按日期拒绝、pre-cutoff 放行；正常 property+
  __getattr__（为其他名字）对象不被误拒（简单
  refuse-if-__getattr__ 启发式确会误伤，开发方拒绝
  该启发式的理由成立）；无 __getattr__ 时已定义
  volume/ts_ms AttributeError 仍结构化拒绝（第41/42
  轮行为不变）。披露核对：holdout_guard._volume_or_zero
  与 _read_ts_ms docstring、experiments/REGISTRY.md
  与 docs/L1_L12_ACCEPTANCE_MATRIX.md 第43轮条目均
  按「凡 __getattr__ 兜底供给即不拒绝、明文接受、
  非新绕过」口径，历史条目未改写。定级恰当：直接改
  volume/ts_ms 值可达同样状态，内容哈希仍守 holdout
  本体，不构成新绕过。关闭（披露类）。
- P3-c 敌意 fetched：修复前敌意 get 抛 RuntimeError、
  敌意 __eq__ 键、fetched 为 list/int 全部非结构化
  崩溃；修复后披露 fetched_malformed=True、该日
  fetched_not_accumulated=None、on-disk 计数与
  fetched=None 完全一致、不推进任何门；正常 fetched
  （{}）不新增 fetched_malformed 键，摘要不变。
  补充探针：__class__ 伪装 dict 的 fetched 同样
  fetched_malformed=True、counted 0。关闭。
- TOCTOU 残余：ts_ms 双读值翻转、volume 双读值翻转
  均结构化拒绝（探针实测）；双读一致后同进程再
  变更的残余在 _check_bars/_read_ts_ms 注释中明文
  披露、未声称解决，内容哈希仍守 holdout 本体。
  披露属实，定级 P3 残余恰当。
- 正常路径不回归：plain pre-cutoff rows 放行、
  post-cutoff 拒绝、正常 bar 放行；合成 holdout
  内容哈希（monkeypatch 注入自算摘要，未读真实
  holdout 内容）下逆序置换 bars 仍拒绝。

## 全量回归（独立重跑，原始日志退出码）

隔离 worktree @7e26649，主仓 .venv python 运行
`.venv/bin/python -m pytest tests validation -q`
（BODY 写 tests -q，沿用历轮 tests+validation 口径
并在此注明）：**970 passed in 669.51s，exit 0**
（原始日志 /tmp/r43_full.log 尾行 EXIT=0）。与开发
声称 970 passed（基线 960 + 新增 10）一致；新增
tests/test_round43_p3_fixes.py 确为 10 个 test 函数，
定向 round43+42+41 三文件独立复跑 30 passed exit 0。

## Manifest 独立重算

隔离 worktree @7e26649 独立调用 build_manifest()
重算：55 文件，freeze_round=
round43_p3_spoof_getattr_fetched，重建文本与
validation/FROZEN_SHA256.json 落盘逐字节一致，
SHA256
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
逐文件 drift={}；evaluator EXPECTED_MANIFEST_SHA256
与 registry/matrix 当前条目均同步新 SHA（各 1 次）；
旧 SHA 2c14d983… 全长在 .py/.json 中零残留（grep
exit 1）。git diff dddedb0..7e26649 共 13 文件
580+/21-，与开发报告一致；diff 扫描无
TODO/FIXME/NotImplemented/占位、无 api_key/secret/
password 新增（唯一命中为开发报告自述扫描句）、无
网络/子进程/eval/exec 新增；变更文件全部在本项目
validation/tests/experiments/docs 与状态/报告内，
无 V2/formal executor/supervisor/systemd/正式 DB
相关文件，无信号/指标/参数逻辑变更，不引入未来
函数，未调参。

## 新增 P3（不阻断本轮 PASS）

- P3-a（披露级，fail-closed）：build_table 在 rows
  为空时（today_et 早于 cutoff，如 20261220）敌意
  get 的 fetched 因 get 从未被调用而不标
  fetched_malformed（探针实测：20261220 rows 0
  malformed 缺失 counted 0；20261231 rows 4
  malformed=True）。无放行风险、计数不变，仅披露
  不完整；建议下轮非 Mapping 与 get 敌意同等在
  入口预检或披露口径注明零行不检。

残余（已披露、明文接受，非新增）：__getattr__ 兜底
供给 volume/ts_ms 不拒绝（见 P3-b）；同进程双读后
变更 TOCTOU（见上）。is_real_str 在 fetch_holdout 与
holdout_guard 两处复制实现（为保持模块轻量，开发已
注明），两处逻辑逐字一致，未来改一处须同步另一处，
属维护观察非缺陷。

## 状态口径（诚实，五状态）

holdout 1/13 只计数（权威目录日文件计数 1，未读
内容、未 fetch、未调参；内容哈希验证用合成摘要）；
滑点双池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN
0/100（AI 标签非人工真值）；真实环境五项
NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 / FAIL 0
不变；策略负结果不变，不宣称盈利；Mock 不冒充
真实验证；**NOT DEPLOYABLE**。
