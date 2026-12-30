# NVDA Adaptive KDJ 第27轮独立审计报告（2026-12-30）

结论：**PASS（第27轮范围）**。无 P0/P1/P2。第26轮审计新
P3 两项均 CLOSED。发现新 P3 一项（fail-closed，下轮顺手修，
见下）。NOT DEPLOYABLE。

审计对象：开发 commit
`0248fa12febb3b452c7df1829d4bfcbac02dde92`，基线 `f95f22f`
（第26轮审计 PASS）。隔离：只读本项目；不碰 V2/四版/formal/
systemd/正式 DB；不连券商、不下单、不付费。三脏文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
`docs/label_replacement_record.md`）未碰、未提交、不在
`f95f22f..0248fa1` diff 内（18 文件，含 5a055ac 第26轮
交付文件）。审计期间主树另有并行未提交改动（非本审计所为，
未触碰）；本审计的代码探针与全量复跑均在隔离 worktree
@0248fa1 执行，结论只对该 commit 成立。

## diff 全审

改动：holdout_integrity（day_row early 集成员守卫
`dt is not None and stamp in NYSE_EARLY_CLOSE`；
`_read_day_file_no_symlink`/`_on_disk_times` 捕获
UnicodeDecodeError/csv.Error 结构化拒绝、SHA 仍披露）、
sigpurify holdout_status（单次 read_bytes + strict 解码
守卫，SHA 同字节）、fetch main 重数（解码守卫入 skipped）、
evaluator complete_days（csv.Error 同等拒绝）、
freeze_manifest freeze_round、新增 test_security_round27
+6 测试、队列/状态/日报/REGISTRY/矩阵/FROZEN_SHA256 同步。
无占位/假实现、无未来函数、无 V2/formal 接线；密钥扫描
（api_key/secret/password/token=/private key/gh* 模式）
无命中（仅报告正文提及关键词本身）。

## 修复前复现（临时 worktree @f95f22f）

- `day_row([], "20261230")`、`day_row({}, ...)`、
  `day_row(["20261229"], ...)` 均抛 TypeError unhashable。
- 无效 UTF-8 规范日文件：build_table、sigpurify
  holdout_status 抛 UnicodeDecodeError；evaluator 结构化
  拒绝 []。
- 超大 CSV 字段（200000 字节）：build_table、evaluator
  抛 csv.Error field larger than field limit。

与开发方披露一致。

## 修复后自写探针（隔离 worktree @0248fa1）

四计数面 = integrity build_table / sigpurify holdout_status /
evaluator complete_days / fetch main（mock 网络）重数。

- 畸形戳矩阵 11 种（[]/{} /["20261229"]/{...}/bytes/int/
  None/float/tuple/set/bytearray）× day_row(戳)/day_row(today)/
  expected_times = 33/33 结构化拒绝不抛错；正常戳计数不变。
- 完整日文件变体 17 种 × 四面：normal/no_final_newline/
  crlf/blank_lines_mid 四面各计 1；invalid_utf8（额外列/
  表头/close 列内）、invalid surrogate 字节、truncated_midrow、
  empty、header_only、quoted_newline_extra、nul_time、
  oversized_time 四面均计 0 不抛错。无效 UTF-8 不阻挡
  真实日（开发测试覆盖，审计探针 invalid 变体均 0）。
- 真实 IO 错误不被吞：`_on_disk_times` 缺失文件仍抛
  FileNotFoundError；解码/解析守卫只作用于已读字节。
  （chmod 000 探针因审计进程 uid=0 仍可读，未构成验证，
  如实标注。）

## 新 P3（fail-closed，下轮顺手修）

开发方「BOM/NUL 不计数不抛错、sigpurify 超大字段计 0」
的测试夹具为不完整日（1 行），掩盖了完整日形状下的分歧。
审计完整日（390 根）探针实测：

- BOM 前缀完整日：sigpurify 计 1（高估），fetch main 经
  `quality()` 抛 KeyError 'time_et' 未捕获（积累崩溃），
  integrity/evaluator 计 0。
- 超大字段在非 time 列完整日：sigpurify 计 1（高估），
  fetch main 经 `quality()` 抛 csv.Error 未捕获，
  integrity/evaluator 计 0（本轮修复面正确）。
- NUL 在 close 列完整日：integrity/sigpurify/fetch 计 1，
  evaluator 计 0。
- 末行截断（time_key 截短）：integrity/sigpurify/fetch
  计 1，evaluator 计 0（标签面已知披露口径）。

定级 P3 理由：evaluator 是 >=13 闸门权威且全部拒绝，
不推进评估门（fail-safe）；fetch 崩溃为 fail-closed
（不计数、积累停滞至问题文件移除）；生产文件由 fetch
自身写出不会带 BOM/超大字段/NUL，触发需手工植入；
sigpurify 高估只影响状态展示。建议下轮：sigpurify/fetch
行切分面与 csv 解析面对齐（BOM 头、NUL、超大字段结构化
拒绝），fetch `quality()` 调用加同等守卫，测试夹具改
完整日形状。

## manifest / 状态核对

- 独立重算：47 文件，frozen_manifest_sha256 =
  `3c66a8df13e226a205cd895118c911af4241d1aa06859217ad38f7c906c2f3fa`
  与 EXPECTED_MANIFEST_SHA256 一致，`_drift()` = {}，
  freeze_round = round27_unhashable_stamp_invalid_utf8_p3。
  REGISTRY/矩阵新 SHA 已同步，旧 2cc593e8 仅作历史
  supersedes 记录保留，无当前值残留。
- holdout 只读核对：权威目录仅 nvda_20261229_1m.csv，
  DATA_MANIFEST today_et=20261230、accumulated=1（1/13）、
  written=[]、NOT_EVALUATED_ACCUMULATION_ONLY；未看 OHLC
  表现统计。
- 滑点 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100
  标签全空；真实环境五项 NOT VERIFIED 未执行。
- GitHub Raw 只读核查（无 token）：开发报告与日报两链接
  均 HTTP 200。开发方关于 upload.py 为旧一次性 Release
  脚本、改用 dynamic_credentials surrogate Contents API
  上传的披露与仓库现状（两文件已在 main、Raw 200）一致；
  本审计未运行 upload.py、未再上传开发文件。

## 全量独立复跑

隔离 worktree @0248fa1：
`.venv/bin/python -m pytest tests validation -q`
**671 passed（1126.89s，exit 0）**，与开发方 671 passed
一致（耗时较长因并行负载）。基线 665+6 吻合。

## 分级

- P0：无。P1：无。P2：无。
- P3（新）：完整日 BOM/超大字段/NUL 四面分歧 +
  fetch quality() 未捕获 KeyError/csv.Error（fail-closed，
  evaluator 闸门拒绝，下轮修）。
- 第26轮新 P3 x2：CLOSED。

策略有效性 NOT VERIFIED；单日/合成测试不证明盈利；
滑点/手续费口径不变。NOT DEPLOYABLE。
