# NVDA Adaptive KDJ 第28轮 P2 修复独立复审报告（2026-12-30）

审计对象：开发提交 8a920a6（ENG round28 P2 fix），基线
b06c130（round30 审计）/ 4cf766f（round30 开发），针对独立
审计 8824798 PARTIAL 的新 P2 + P3x4。审计开始时主树 HEAD
= 8a920a6，前提成立（8a920a6 为最新未审开发提交）；三脏
文件（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt modified、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md 与
docs/label_replacement_record.md untracked）原状未动未提交。
隔离：只在本项目内；未接入/修改 V2、四版本、formal
executor、supervisor、systemd、正式 DB；未连券商、未下单、
未付费。探针脚本在 /tmp，未提交。

## 结论：PASS（第28轮 P2 修复范围；新 P3x1 非阻断）

无 P0/P1/P2。8824798 新 P2 与 P3x4 全部 CLOSED（证据下）。
新发现 P3x1（fail-closed，下轮顺手修，见残余）。本 PASS
仅为代码/离线审计范围：真实环境五项 NOT VERIFIED，
NOT DEPLOYABLE，不可交易；P8 仍 BLOCKED_HUMAN 0/100，
holdout 1/13，滑点 n=0 INSUFFICIENT_DATA。

## 修复前复现（临时 worktree @8824798，真实运行）

同一构造脚本在 8824798 与 8a920a6 各跑一遍：
- 8824798：100 REJECTED → validate LABELED/100 且 quality
  READY_FOR_REVIEW/100；pack_anchor 全空 → LABELED/READY；
  垃圾 timestamp → LABELED/READY；confidence=99 +
  ambiguous=maybe → quality READY（validate BLOCKED）；
  无 ts/annotator/review → validate LABELED（quality
  BLOCKED）。P2 fail-open + 两门不一致真实存在。
- 8a920a6：以上五例双门全部 BLOCKED_HUMAN，labeled 分别
  0/100（anchor 例 labeled=100 但 errors 阻断 complete）；
  合法 100 例双门 LABELED/READY_FOR_REVIEW。

## P2 CLOSED：两门统一核心

validate_labels 与 p8_label_quality_audit.audit_labels 均
委托 p8_label_pack.audit_label_rows，status/labeled/
unlabeled/errors 逐字一致（探针每例断言一致性）。
自写探针 111 例（单行变异矩阵 + 结构 + CSV 形状）+ 16 例
畸形 CSV 补充：六规范标签全收、别名/小写拒；review 仅
PENDING_REVIEW/REVIEWED（REJECTED/空/小写拒）；confidence
0/1 边界收、1.0000001/-0.1/nan/inf/字符串拒、空收；
ambiguous yes/no（大小写不敏感）外拒；timestamp ISO/Z/
naive/偏移收，纯日期/垃圾/非法月日时/坏偏移拒；annotator
空/纯空白拒；anchor 缺失/空/错值/大写拒（首尾空白 strip
后相等收）；缺行/多行/重复 id/未知 id/乱序/缺必填列/
重复列名/未标注行带标注字段全 BLOCKED；0/100 labeled=0
unlabeled=100。探针预期错误 5 例已核实非缺陷：全角数字
confidence 与 9 位小数秒为 Python 合法解析、confidence/
reason/ambiguous 为可选列（缺列等价空值，符合设计）。

## P3x4 CLOSED

- P3-1 发布植入：真实 fetch_holdout.main()（临时目录，
  网络接缝 mock，计数/发布路径真实）9 例 + _migrate_legacy
  4 例：prev 目录 + corrupt 三名全目录植入 →
  BLOCKED_PUBLISH_REFUSED（IsADirectoryError 结构化披露，
  植入树原地不动、tmp 残留清理）；tmp 目录植入 →
  BLOCKED_PUBLISH_REFUSED 植入不动；tmp FIFO/symlink/
  硬链接、prev symlink/FIFO → 不挂死、不跟随、受害文件
  字节不变；正常发布 PUBLISHED；migrate tmp/目标目录
  植入结构化跳过 moved=[]，FIFO/symlink 不挂死受害不变。
- P3-2 CSV 双 SHA：独立实算生成 CRLF
  449abf563bdb90a31165010a972acc91b060f82dd7fd1efb17be5fe10ee57a86、
  入库 LF 73bed88d6458b49944a9558642436b9c2acd5e7c607c97edd10c5b71c76d59f6
  （落盘文件 sha256sum 一致），指南双 SHA 明示介质。
- P3-3/P3-4 HTML：Node 无头自写探针 42 例全过——
  localStorage 畸形形状（{}/labels null/数组/顶层数组/
  字符串/数字/坏 JSON/非法标签/REJECTED/垃圾 ts/空
  annotator/未知 id/__proto__）全丢弃不计数不崩 render，
  非法 confidence/ambiguous 清空保留标签；导入保真
  confidence/reason/ambiguous（引号换行 reason 再导出
  无损）、重复首行保留披露、任一字段不同（含仅 reason）
  需 confirm 且拒绝不应用、相同导入不弹 confirm、垃圾行
  （anchor 大写错/ts 垃圾/annotator 空/conf nan·inf·超界/
  REJECTED）跳过不计进度、BOM+CRLF 导入正常、改标保留
  三字段。HTML 重生成 SHA
  05c1da6a35bd92cd9fb28795c3491c7f54ae447eb16b3ae86bd6c63021ee695c
  与落盘一致；原包 SHA
  789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
  未改，100 样本标签全 null（0/100）。

## 新 P3x1（非阻断，fail-closed，下轮顺手修）

P8 标签 CSV 结构严格性两子情形：(a) 单字段超 csv 默认
上限 131072 字符（reason/sample_id/header 200k 实测）
audit_label_rows 抛 csv.Error 未捕获——双门同崩、无
READY 误放行（fail-closed），但非结构化 BLOCKED_HUMAN，
CLI 以 traceback 退出而非状态码 2；(b) 行尾多余字段
（表头 9 列、行 10 字段）被 DictReader restkey 静默忽略，
其余合法时判 LABELED/READY——多余字段不伪造标签，但与
"结构缺陷一律 BLOCKED"表述不完全一致。建议下轮：
csv.Error 捕获转结构化 errors + restkey 非空即结构错误。
另观察（非缺陷）：confidence "0_1" 按 Python float 下划线
字面量 =1.0 收、未来时间戳（如 9999 年）可解析即收、
localStorage confidence 数组 [0.5] 被 String 化为 "0.5"
保留——均不越过 0..1/可解析口径，下游人工复核仍在。

## 全量回归与冻结

隔离 worktree @8a920a6 独立复跑
.venv/bin/python -m pytest tests validation -q：
767 passed in 968.72s exit 0（墙钟 16m09s，含并发全量
争用；开发方自报 767 passed/665.41s 分开记录）。审计跑
前后主树 HEAD 均为 8a920a6 未变。
开发方定向 test_round28_p2_fix 13 passed 另行复跑一致。
冻结 manifest 独立重算：48 条目，文件 SHA
ff1eed81564d4c3726254513371c03f407a2eadb849fc79ea2457d446b3b8f4d
= 期望值 = evaluator EXPECTED_MANIFEST_SHA256 =
frozen_manifest_sha256()，build_manifest 重建与落盘逐字
一致，逐文件哈希 drift={}（holdout_evaluator.py 原始字节
与条目不同为既有 constant-normalized 设计，归一化哈希与
条目相等已核实）；REGISTRY/矩阵/evaluator 三处 SHA 同步。
diff 19 文件扫描：无占位/假实现/未来函数/密钥/隔离外
改动（唯一新增 pass 为发布失败 tmp 清理的 except OSError
吞错，植入物不动语义正确）。

## 只读状态核对

holdout 1/13（主 Agent 本轮 fetch today_et=20261230
written=[] accumulated=1；本审计未再跑 fetch、未看 OHLC
表现、未调参）；滑点 REAL/PAPER_DEMO 双池 n=0
INSUFFICIENT_DATA（结果文件实读）；P8 BLOCKED_HUMAN
0/100 原包 SHA 789ef2f5 未改；真实环境五项 NOT VERIFIED
未执行。同 UID ABA、父目录 symlink 等既有残余披露保留。

## 判定

PASS（第28轮 P2 修复范围）：P2 + P3x4 CLOSED，无
P0/P1/P2，新 P3x1 fail-closed 下轮修。NOT DEPLOYABLE，
真实环境五项 NOT VERIFIED，安全门未解除，禁止实盘。
