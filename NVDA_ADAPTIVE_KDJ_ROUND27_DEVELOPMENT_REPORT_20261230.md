# NVDA Adaptive KDJ 第27轮开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

基线：HEAD `f95f22f`（第26轮独立审计 PASS），665 tests，
冻结 manifest
`2cc593e89079cf3027cde8923b5f6ba94e5aec7d8ecb789786463cc4d7489e4c`，
holdout 1/13，滑点 n=0，P8 BLOCKED_HUMAN 0/100，
NOT DEPLOYABLE。三脏文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md` 未跟踪、
`docs/label_replacement_record.md` 未跟踪）原样未碰、未提交。
隔离：只改本项目；不碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB，不连券商、不下单、不真钱、不付费。

## holdout 积累（正常路径，只落盘计数）

`.venv/bin/python -m validation.fetch_holdout` 实跑 exit 0：
today_et=20261230，written_new_days=[]，
holdout_days_accumulated=1（1/13）。20261228 cutoff 跳过、
20261229 已积累不覆盖、20261230 当前 ET 日未结束不写
（正常）。未看策略表现、未调参、未看 OHLC 统计。

## 本轮任务：第26轮审计新 P3 两项（fail-closed 结构化拒绝）

### 修复前复现（合成探针，未看真实 holdout 表现）

- `day_row([], "20261230")` / `day_row({}, ...)` 抛
  `TypeError: unhashable type`（`early = stamp in
  NYSE_EARLY_CLOSE` 未守卫）。bytes/int/None/float/tuple
  戳修复前已结构化拒绝；expected_times/parse_canonical_stamp/
  is_complete_day/canonical_day_stamp/complete_days/
  build_table/holdout_status 对不可哈希/非 str 戳修复前
  均不抛错（短路/类型守卫）。
- 无效 UTF-8 规范日文件 `nvda_20261229_1m.csv`
  （含 0xFF 0xFE）：build_table 与 sigpurify holdout_status
  抛 UnicodeDecodeError；evaluator complete_days 已是
  结构化拒绝（[]）。fetch main DATA_MANIFEST 重数同类
  `p.read_text()` 同样会抛（顺查发现）。
- 顺查同类：超大 CSV 字段（200000 字节）使 build_table 与
  evaluator complete_days 抛 csv.Error（field larger than
  field limit）；sigpurify 按行切分不抛、计 0。BOM/NUL
  日文件三面均不计数不抛错（修复前已然）。

### 修复（真实编码）

1. `validation/holdout_integrity.py`：day_row 的 early-close
   集成员守卫 `dt is not None and stamp in NYSE_EARLY_CLOSE`，
   不可哈希戳走结构化拒绝（complete_counted=False +
   invalid_or_noncanonical_day_stamp），不抛 TypeError。
   `_read_day_file_no_symlink`/`_on_disk_times` 对
   UnicodeDecodeError/csv.Error 结构化拒绝（空标签、
   SHA 仍披露、日不计数）；真实 IO 错误仍按既有语义
   返回 None，不被掩盖。
2. `validation/sigpurify_p1_fixes.py` holdout_status：
   单次 read_bytes 后 strict 解码，无效 UTF-8 列为
   incomplete（bars=0、complete=False、SHA 披露），
   不计数、不推进 >=13 门；IO 错误仍传播。SHA 改用
   同一字节计算。
3. `validation/fetch_holdout.py` main 重数：同类解码守卫，
   无效 UTF-8 入 skipped 披露（invalid UTF-8 day file,
   not counted），积累不崩溃。
4. `validation/holdout_evaluator.py` complete_days：
   csv.Error 与 UnicodeDecodeError 同等结构化拒绝
   （跳过该日）。

正常文件计数语义不变（合成真实日仍四面各计 1，
无效文件不阻挡真实日计数，测试覆盖）。

## 测试

- 新增 `validation/test_security_round27.py` +6 测试：
  不可哈希/非 str 戳全入口矩阵、无效 UTF-8 四面拒绝、
  无效文件不阻挡真实日、超大 CSV 字段、BOM/NUL。
- 定向：round27+round26 共 15 passed（0.74s）。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  **671 passed（825.08s，exit 0，基线 665+6）**。
  （任务 body 写 tests -q，沿用历轮 tests+validation
  口径，特此注明。）

## 冻结 manifest

改动触及冻结清单内文件（fetch_holdout、sigpurify_p1_fixes、
holdout_evaluator、freeze_manifest），按历轮流程重冻结：
freeze_round=`round27_unhashable_stamp_invalid_utf8_p3`，
47 文件 manifest SHA256
`3c66a8df13e226a205cd895118c911af4241d1aa06859217ad38f7c906c2f3fa`
（取代 2cc593e8），EXPECTED_MANIFEST_SHA256 同步后重跑
freeze SHA 不变，`_drift()` 复核 **drift={}**，
experiments/REGISTRY.md 与 docs/L1_L12_ACCEPTANCE_MATRIX.md
SHA 同步。holdout_integrity.py 不在冻结清单内。

## 密钥/隔离扫描

本轮 diff（不含三脏文件）扫描
api_key/secret/token/password/private key/longbridge/
formal/executor/supervisor/systemd/place_order 等关键词：
无命中。无占位/假实现、无未来函数、无 V2/formal 接线。

## 状态与残余风险

- holdout 1/13（>=13 门未达，继续积累）；滑点 n=0
  INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100。
- 真实环境五项 NOT VERIFIED，未执行。
- 策略有效性 NOT VERIFIED；单日/合成测试不证明盈利。
- NOT DEPLOYABLE。开发方不自称审计 PASS，待独立审计。
