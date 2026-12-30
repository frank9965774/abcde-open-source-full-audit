# NVDA Adaptive KDJ 第26轮独立审计报告（2026-12-30）

审计对象：开发提交 `b2d9fa4`（基线 `f520166`，第25轮独立审计
PASS），开发报告
`NVDA_ADAPTIVE_KDJ_ROUND26_DEVELOPMENT_REPORT_20261230.md`。
审计方与开发方独立，只审计不改生产代码。三脏文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md` 未跟踪、
`docs/label_replacement_record.md` 未跟踪）原样未碰、未提交。
隔离：只读本项目；不碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB，不连券商、不下单、不付费。合成数据探针，
未看真实 holdout 策略表现/OHLC 统计，未调参。

## 结论（第26轮范围）

**PASS**（第26轮范围）。无 P0/P1/P2。第25轮审计新 P3
（计数面高估四项）已关闭：规范戳 + 规范文件名 + 普通非
symlink 文件 + 同日去重在四计数面一致，`day_row` 无效戳
结构化拒绝。新发现 P3 两项（见下，均 fail-closed 方向，
不虚增计数、不推进 ≥13 门），下一轮顺手修。策略有效性
NOT VERIFIED，**NOT DEPLOYABLE** 不升级。

## 1. 修复前复现（临时 worktree @f520166，自写探针 6/6）

- `is_complete_day("2027112", FULL, "20271130") == True`、
  `is_complete_day("2026129", FULL, "20270105") == True`
  （7 位戳被 strptime 解析计完整）。
- `day_row("20271340", ...)` 抛 `ValueError`；
  `day_row("2027112", ...)` complete_counted=True。
- 合成目录 1 真实日 + 多段名文件 + symlink 多段名：
  sigpurify `holdout_status`（monkeypatch 目录）计 **3**；
  evaluator `complete_days` 同目录计 1（闸门 fail-safe，
  与开发声称一致，真实 1/13 不受影响）。

## 2. 修复后攻击探针（worktree @b2d9fa4，自写 155 项，150 如预期）

5 项不如预期即下述两项新 P3（不可哈希戳 ×3、无效 UTF-8
×2），其余全拒/全对：

- 戳矩阵：7/9 位、非数字、分隔符、前后空格、不可能日期
  （20260230/20260229 非闰年/20271340/20261232/20260001/
  20261301）、00010101/09991231（strftime 往返不一致）、
  空/None/int/bytes、阿拉伯-印度数字/全角数字/混排
  Unicode 数字——`is_complete_day`/`day_row`/
  `expected_times` 三面全拒不抛错。闰年 20280229 规范
  解析为真实日期但超日历覆盖（>2027）计数面拒绝。
- 畸形 today（7 位/垃圾/None/int/不可能日期/空）：
  is_complete_day 与 day_row 全拒；evaluator
  `complete_days(today_et="2026123") == []`；
  `build_table` 畸形 today 空表计数 0 不抛错。
- 日历语义保留：cutoff 20261228 拒、当前日拒、未来拒、
  假日 20270101 拒、周末 20270102/03 拒、提前收盘
  20271126 全日 390 拒而 210 收、普通日 210 拒而 390
  收、超日历 20280103 拒（is_complete_day 与 day_row
  双面一致）。
- 文件名矩阵：多段/大小写（NVDA_/Nvda_）/.CSV/5m/缺段/
  .bak 后缀/空戳段/7 位/9 位/不可能日期/前缀/尾随空格/
  双下划线/连字符/None/int 全拒；规范名恰返回戳。
- 植入目录四面各计恰 1：1 真实规范日 + 多段名 + 7 位 +
  9 位 + 不可能日期名 + symlink 规范名（指向真实日）+
  FIFO 规范名 + 目录规范名。evaluator=1、sigpurify=1
  （拒绝项入 incomplete_files_ignored 披露 ≥5）、
  integrity build_table=1；fetch `main()` 实跑（mock
  网络 parse、合成目录）DATA_MANIFEST
  holdout_days_accumulated=1，4 个植入文件入 skipped
  披露（含 file 名）未被读取。规范 2 日目录三面各计 2
  （去重不过度合并）。
- evaluator pinned-fd：规范名 symlink 仍抛
  `_SymlinkedInputError`（BLOCKED 语义未破）；规范名
  FIFO 抛 OSError（not a regular file，fail-closed，
  不挂起）；by-name FIFO 跳过计 1 不阻塞。
- `_migrate_legacy`：legacy 中 symlink/FIFO 不迁移
  （不洗白），普通文件正常迁移 1 个。
- `build_table` symlink 日文件不读（complete_counted=
  False、on_disk_sha256=None）；日文件 O_NOFOLLOW 单次
  读，标签与 SHA 同字节（代码审查 + 探针行为一致）。
- 硬链接残余披露属实：硬链接规范名 lstat 判普通文件，
  sigpurify 标签面计数（探针中计 2，含硬链接日）；
  evaluator 因 time_key 日期不符拒绝（仍计 1）。同 uid
  预置前提，披露准确，未声称根治。

## 3. 新发现（P3 两项，fail-closed）

- **P3-a `day_row` 不可哈希戳抛 TypeError**：
  `day_row([], ...)` / `day_row({}, ...)` 在
  `stamp in NYSE_EARLY_CLOSE` 处抛
  `TypeError: unhashable type`，未走结构化拒绝。
  `is_complete_day`/`expected_times` 同输入不抛。
  生产路径戳由内部生成（规范 str），不触发；不虚增
  计数。修法：early 判定加 dt 不为 None 守卫或
  isinstance(str) 前置。
- **P3-b 无效 UTF-8 规范日文件使两计数面抛
  UnicodeDecodeError**：`build_table`（新
  `_read_day_file_no_symlink` 的 decode strict 在 try
  外）与 sigpurify `holdout_status`（read_text）对
  植入的非 UTF-8 规范名日文件抛错而非结构化拒绝/
  披露。审计在 @f520166 复现同抛错，属**修复前已
  存在**、本轮触及路径未顺手收敛；evaluator 同文件
  结构化拒绝不抛。方向 fail-closed（崩溃不虚增），
  但植入一坏文件可使积累证据/状态面不可用。修法：
  decode/read 失败入拒绝披露（bars=0/sha=None 或
  not_counted_reasons），与 symlink 拒绝同形。

## 4. diff 审查 / 隔离 / 密钥

`git diff f520166 b2d9fa4` 13 文件与开发报告清单一致，
无三脏文件、无 .venv/密钥/ALL.txt。占位/假实现扫描
（TODO/FIXME/NotImplemented/pass/placeholder/mock）零
命中；无未来函数（无 shift 负向/lookahead 新增）；
密钥扫描仅命中报告中"无 api_key/secret/token…"自述
一句与隔离声明，无凭证值。`parse_canonical_stamp` 单一
来源在 fetch_holdout，四面 import 复用，无复制日历表。
sigpurify 新增可选注入参数 `holdout/today_et`，生产
默认不变（探针默认路径实测 holdout 1/13）。

## 5. manifest 独立重算

自写哈希（不调用开发方 `_drift` 作唯一依据）：47/47
文件 SHA 与 `validation/FROZEN_SHA256.json` 一致
（evaluator 按 EXPECTED_MANIFEST_SHA256 归零规范化），
drift={}；manifest 文件本身 SHA256 =
`2cc593e89079cf3027cde8923b5f6ba94e5aec7d8ecb789786463cc4d7489e4c`，
freeze_round=`round26_canonical_stamp_counting_p3`；
experiments/REGISTRY.md 与 docs/L1_L12_ACCEPTANCE_MATRIX.md
各含该 SHA 一处，同步属实；旧 916af22f 在两文件与
validation 代码/JSON 中无残留。

## 6. 全量独立复跑

隔离 worktree @b2d9fa4：
`.venv/bin/python -m pytest tests validation -q`
→ **665 passed in 802.78s，exit 0**
（墙钟 13m23.7s，与开发声称 665 一致，基线 656+9）。

## 7. holdout / 滑点 / P8 / 真实环境（如实保留）

- holdout 只读计数：sigpurify `holdout_status()` 默认
  路径 accumulated=1/13，唯一日 nvda_20261229_1m.csv
  390 根 complete=True，evaluation=NOT_READY，
  evaluated=False。未看策略表现/OHLC 统计，未调参。
- 滑点 REAL/PAPER_DEMO 双池 n=0，**INSUFFICIENT_DATA**，
  2/5/10bp 仅冻结假设，不称校准。
- P8 **BLOCKED_HUMAN 0/100**，标签全空，等 frank 盲标。
- 真实环境五项 **NOT VERIFIED**，未执行。
- 同 uid 竞态换文件真实时序 NOT VERIFIED；硬链接残余
  已披露（见 §2）。策略有效性 NOT VERIFIED，
  **NOT DEPLOYABLE**。

## 分级汇总

- CODE_SECURITY（第26轮范围）：PASS（新 P3 两项
  fail-closed，下一轮修）。
- STRATEGY_VALIDATION：PARTIAL（有效性 NOT VERIFIED，
  holdout 1/13 未达门）。
- REAL_ENVIRONMENT：五项 NOT VERIFIED。
- DEPLOYMENT：FAIL，NOT DEPLOYABLE。
