# 安全发现与整改报告（2026-12-30 第26轮）

范围：第25轮独立审计新 P3（计数面高估）整改与独立复审。
开发提交 b2d9fa4，独立审计 f95f22f **PASS**（第26轮范围），
无 P0/P1/P2。隔离全量 665 passed（开发 795.50s exit 0；
审计隔离 worktree 复跑 802.78s exit 0，基线 656+9）。
NOT DEPLOYABLE；真实环境五项 NOT VERIFIED 未执行；
不连券商、不下单、不部署、不购买、不删数据。

## 第25轮新 P3：CLOSED 证据

修复前复现（审计临时 worktree @f520166，自写探针 6/6）：
`is_complete_day("2027112",…)==True`、`2026129` 同样计完整
（7 位戳被 strptime 解析）；合成目录 1 真实日+多段名+symlink
sigpurify 计 3、evaluator 计 1（闸门 fail-safe，真实 1/13
不受影响）；`day_row("20271340")` 抛 ValueError、
`day_row("2027112")` complete_counted=True。

修复后审计自写探针 155 项，150 如预期（5 项不如预期即下述
新 P3 两项）。四计数面（fetch DATA_MANIFEST 重数 /
sigpurify holdout_status / holdout_integrity /
holdout_evaluator 闸门）植入目录各计恰 1，拒绝项披露，
规范 2 日各计 2（去重不过度合并）。

## 14 项逐项处理结果

| # | 项目 | 处理结果 |
|---|---|---|
| 1 | 7 位日期戳（2027112/2026129）被 strptime 解析计完整 | 已修复：parse_canonical_stamp 恰 8 位 ASCII 数字，四面全拒，审计探针确认 |
| 2 | 9 位/非数字/分隔符/空格/Unicode 数字戳 | 已修复：全拒不抛错（含阿拉伯-印度/全角/混排） |
| 3 | 不可能日期（20260230/20260229 非闰年/20271340 等） | 已修复：真实日期+strftime 往返一致才接受；闰年 20280229 规范但超日历计数拒绝 |
| 4 | 多段文件名同日计 2（nvda_YYYYMMDD_extra_1m.csv） | 已修复：canonical_day_stamp 恰三段 nvda_YYYYMMDD_1m.csv |
| 5 | 文件名大小写/后缀变体（NVDA_/.CSV/5m/.bak 等） | 已修复：全拒，规范名恰返回戳 |
| 6 | symlink 日文件虚增计数 | 已修复：lstat 普通非 symlink 才计，拒绝项披露不读取 |
| 7 | FIFO/目录/设备规范名植入 | 已修复：全拒，计数面永不打开 FIFO 阻塞 |
| 8 | 同日重复计数 | 已修复：四面同日去重；规范 2 日各计 2 |
| 9 | day_row 无效戳抛 ValueError | 已修复：结构化拒绝 complete_counted=False+not_counted_reasons |
| 10 | expected_times/build_table 畸形戳/today | 已修复：expected [] / 空表计数 0，不抛错；畸形 today 四面计 0 |
| 11 | _migrate_legacy 跟随 symlink 洗白入数据家 | 已修复：symlink/FIFO 不迁移，普通文件正常迁移 |
| 12 | build_table check-then-read 两次按名读 | 已修复：O_NOFOLLOW 单次读，分钟标签与 SHA 同一字节 |
| 13 | evaluator pinned-fd 规范名 symlink BLOCKED 语义 | 保持：仍抛 _SymlinkedInputError；FIFO 抛 OSError fail-closed 不挂起 |
| 14 | 硬链接日文件残余 | 披露未根治：lstat 与普通文件不可区分，sigpurify 标签面可计，evaluator 因 time_key 日期不符拒绝；同 uid 预置前提，披露属实 |

日历语义保留：cutoff 20261228/当前日/未来/假日/周末拒，
提前收盘 20271126 全日 390 拒而 210 收，普通日 210 拒而
390 收，超日历拒（双面一致）。diff 13 文件与开发报告清单
一致，无脏文件/密钥/占位实现；parse_canonical_stamp 单一
来源在 fetch_holdout，四面 import 复用。

## 新发现 P3 两项（fail-closed，下轮修）

- **P3-a** `day_row` 不可哈希戳（[]/{}）在
  `stamp in NYSE_EARLY_CLOSE` 处抛 TypeError，未走结构化
  拒绝。生产路径戳内部生成不触发，不虚增计数。修法：early
  判定加 dt 不为 None 守卫或 isinstance(str) 前置。
- **P3-b** 无效 UTF-8 规范日文件使 build_table 与 sigpurify
  holdout_status 抛 UnicodeDecodeError 而非结构化拒绝/披露
  （修复前已存在，本轮触及路径未收敛；evaluator 结构化
  拒绝）。fail-closed 不虚增，但植入坏文件可使证据/状态面
  不可用。修法：decode/read 失败入拒绝披露。

## 分级汇总

- CODE_SECURITY（第26轮范围）：PASS（新 P3 两项 fail-closed，
  下一轮修）。
- STRATEGY_VALIDATION：PARTIAL（有效性 NOT VERIFIED，
  holdout 1/13 未达门，滑点 n=0 INSUFFICIENT_DATA，
  P8 BLOCKED_HUMAN 0/100）。
- REAL_ENVIRONMENT：五项 NOT VERIFIED。
- DEPLOYMENT：FAIL，**NOT DEPLOYABLE**。
- 冻结 manifest `2cc593e89079cf3027cde8923b5f6ba94e5aec7d8ecb789786463cc4d7489e4c`，
  47 文件 drift={}（审计独立重算 47/47）。
