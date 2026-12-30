# NVDA Adaptive KDJ 第26轮开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

基线：HEAD `f520166`（第25轮独立审计 PASS），656 tests，
冻结 manifest `916af22f…`，holdout 1/13。三脏文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md` 未跟踪、
`docs/label_replacement_record.md` 未跟踪）原样未碰、未提交。
隔离：只改本项目；不碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB，不连券商、不下单、不付费。

## 本轮唯一任务

第25轮独立审计新 P3：计数面高估。非规范 7 位日期戳被
strptime 解析计入、多段文件名同日计 2、symlink 日文件虚增
DATA_MANIFEST/sigpurify 计数、`holdout_integrity.day_row`
无效 stamp 抛 ValueError。

## 修复前复现（合成数据，未看真实 holdout 表现/OHLC）

- `is_complete_day("2027112", FULL, "20271130") == True`
  （strptime 解析为 2027-11-02）；`2026129`（→2026-12-09）
  同样计完整。9 位戳修复前已拒绝（unconverted data）。
- 合成目录 1 个真实日 `nvda_20261229_1m.csv` +
  `nvda_20261229_extra_1m.csv` + symlink
  `nvda_20261230_1m.csv`→真实日：按修复前重数逻辑
  （glob + split("_")[1] + is_complete_day）计 **3**；
  evaluator `complete_days` 只计 1（闸门 fail-safe，
  当前真实 1/13 不受影响）。
- `day_row("20271340", ...)` 抛
  `ValueError: unconverted data remains: 40`；
  `day_row("2027112", ...)` 判 complete_counted=True。

## 修复（真实编码，四计数面一致）

单一来源 `validation/fetch_holdout.py` 新增：

- `parse_canonical_stamp(stamp)`：恰 8 位 ASCII 数字且为
  真实日期（strftime 往返一致），否则 None。7/9 位、非数字、
  不可能日期、非 str、Unicode 数字全拒。
- `canonical_day_stamp(filename)`：文件名恰为
  `nvda_YYYYMMDD_1m.csv` 三段且戳规范，否则 None。
- `is_regular_file_no_symlink(path)`：lstat 判定普通文件，
  symlink/FIFO/目录/设备全拒（计数面永不打开 FIFO 阻塞、
  永不跟随 symlink）。

各面应用：

1. `fetch_holdout.is_complete_day`：day/today 两戳都须规范，
   否则 False（生产 today 由 strftime 生成，行为不变）。
2. `fetch_holdout.main` DATA_MANIFEST 重数：只计规范名+
   普通非 symlink+同日去重；拒绝项入 skipped 披露
   （含 file 名），不读取被拒文件。`_migrate_legacy`
   不再跟随 symlink 入数据家（防洗白成普通文件后被计）。
3. `sigpurify_p1_fixes.holdout_status`：同上三重校验+去重，
   被拒文件入 days/incomplete_files_ignored 披露
   （bars=0、sha256=None，不读取）；新增可选注入参数
   `holdout/today_et` 供测试，生产默认不变。
4. `holdout_integrity`：`day_row`/`expected_times`/
   `build_table` 无效戳结构化拒绝
   （complete_counted=False + not_counted_reasons /
   expected [] / 空表计数 0），不抛错，生产路径
   （内部生成规范戳）行为保持 fail-safe；
   `build_table` 日文件改一次 O_NOFOLLOW+普通文件校验
   读取，分钟标签与 SHA 取自同一字节（原 check-then-read
   两次按名读）。
5. `holdout_evaluator.complete_days`（闸门）：候选先过
   `canonical_day_stamp`（多段名/7/9 位戳读前拒绝，与其他
   面一致），by-name 路径拒 symlink/非普通文件（FIFO
   不打开），today 戳不规范计 0；pinned-fd 路径规范名
   symlink 仍抛 `_SymlinkedInputError`（BLOCKED 语义不变），
   同日重复整日拒绝的既有语义不变。

残余披露：硬链接到普通文件的日文件 lstat 类型与普通文件
不可区分，仍可计数（同 uid 预置前提；evaluator 的
time_key/OHLC/退化校验仍把关）；同 uid 竞态换文件真实时序
NOT VERIFIED。未改 holdout_guard（非计数面，其内容哈希
跟随 symlink 是保护方向：多拒不虚增）。

## 测试

新增 `validation/test_security_round26.py` +9 测试：规范戳
矩阵（7/9 位/非数字/无效日期/Unicode/类型）、规范文件名
（多段/大小写/后缀）、is_complete_day 畸形戳与畸形 today、
day_row 无效戳不抛错结构化拒绝、普通文件判定
（symlink/FIFO/目录/缺失）、四计数面同目录植入
（真实日+多段名+7 位+9 位+非数字+symlink+FIFO）各计恰 1
且拒绝项披露、build_table 畸形 today 计 0、
_migrate_legacy 不洗白 symlink、规范文件四面仍计 1。

- 定向：`pytest validation/test_security_round26.py
  validation/test_security_round25.py
  validation/test_security_round24.py
  validation/test_sigpurify_p1_fixes.py -q`
  → **34 passed in 1.06s，exit 0**。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  → **665 passed in 795.50s，FULL_EXIT=0**
  （基线 656+9）。首跑被服务重启 SIGTERM 中断于约 57%
  （已见输出无失败），弃用后完整重跑得上述结果；
  不以中断跑冒充全量。

修复后探针：`2027112/2026129` → False，规范
`20261229` → True，`day_row("20271340")` →
complete_counted=False + `invalid_or_noncanonical_day_stamp`。

## 冻结 manifest

改动冻结文件（fetch_holdout / sigpurify_p1_fixes /
holdout_evaluator / freeze_manifest），按既往流程重冻结：
`freeze_round=round26_canonical_stamp_counting_p3`，
47 文件 manifest SHA256
`2cc593e89079cf3027cde8923b5f6ba94e5aec7d8ecb789786463cc4d7489e4c`
（取代 `916af22f…`）；`EXPECTED_MANIFEST_SHA256` 同步后
复跑 freeze SHA 不变，`_drift() == {}`；
experiments/REGISTRY.md 与 docs/L1_L12_ACCEPTANCE_MATRIX.md
SHA 同步。holdout_integrity 不在冻结 47 内（既往口径）。

## holdout / 滑点 / P8 / 真实环境（如实保留）

- holdout 正常积累路径实跑
  `.venv/bin/python -m validation.fetch_holdout` exit 0：
  today_et=20261230（当前 ET 日未结束），
  written_new_days=[]，skipped 仅 20261228 cutoff 与
  20261229 already accumulated，
  holdout_days_accumulated=1 → **1/13**。未看策略表现、
  未调参、未看 OHLC 统计。
- 滑点 REAL/PAPER_DEMO 双池 n=0，**INSUFFICIENT_DATA**，
  2/5/10bp 仅冻结假设，不称校准。
- P8 **BLOCKED_HUMAN 0/100**，标签全空，等 frank 盲标。
- 真实环境五项 **NOT VERIFIED**，未执行。
- 策略有效性 NOT VERIFIED，**NOT DEPLOYABLE**。

## 改动文件

- validation/fetch_holdout.py
- validation/sigpurify_p1_fixes.py
- validation/holdout_integrity.py
- validation/holdout_evaluator.py
- validation/freeze_manifest.py
- validation/FROZEN_SHA256.json
- validation/test_security_round26.py（新增）
- experiments/REGISTRY.md
- docs/L1_L12_ACCEPTANCE_MATRIX.md
- AUTONOMOUS_PIPELINE_QUEUE.md
- AUTONOMOUS_DEVELOPMENT_STATUS.md
- DAILY_REPORT_20261230.md
- NVDA_ADAPTIVE_KDJ_ROUND26_DEVELOPMENT_REPORT_20261230.md（本报告）

提交前密钥扫描 diff：无 api_key/secret/token/password/
私钥/券商标识命中。待独立审计，不自称 PASS。
