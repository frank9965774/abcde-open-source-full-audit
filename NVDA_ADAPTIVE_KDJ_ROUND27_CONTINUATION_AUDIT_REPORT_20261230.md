# NVDA Adaptive KDJ 第27轮续作独立审计报告（2026-12-30）

结论：**PASS（第27轮续作范围）**。无 P0/P1/P2。第26轮审计
新 P3 两项、硬链接残余、第27轮审计（781ca1d）新 P3
（full-shape BOM/NUL/超大字段四面分歧 + fetch quality()
未捕获）均 **CLOSED**。发现新 P3 一项（fail-closed、
预存、非本续作引入，下轮顺手修，见下）。NOT DEPLOYABLE。

审计对象：开发续作 commit `0ec938a`（含开发 `0248fa1`
修第26轮 P3 两项、审计 `781ca1d` 对该范围 PASS），
基线 `b2d9fa4`（manifest 2cc593e8…665）。隔离：只读
审计 + 本报告；不改生产代码；不碰 V2/四版/formal/
systemd/正式 DB；不连券商、不下单、不部署、不付费。
三脏文件（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md` 未跟踪、
`docs/label_replacement_record.md` 未跟踪）未碰、未提交、
不在 `781ca1d..0ec938a` diff 内（16 文件）。探针与全量
复跑均在隔离 worktree（@0ec938a / @0248fa1 / @f95f22f）
执行，合成数据，未看真实 holdout 表现。

## diff 全审

改动：fetch_holdout 新增单一安全读取
`read_day_file_no_symlink`（lstat 拒 symlink/非普通/
st_nlink!=1；O_NOFOLLOW|O_NONBLOCK 打开；fstat 打开
inode 普通文件 + st_nlink==1 + (dev,ino) 与目录项一致；
读后目录项仍命名同一 inode 且 st_nlink==1；BOM/NUL
读层拒绝），`is_regular_file_no_symlink` 同步 st_nlink==1，
`_migrate_legacy` 改安全读取不洗白硬链接，fetch main
重数改 csv 单次解析（标签/quality/SHA 同字节，畸形
time_key/time_et 结构化拒绝）；sigpurify holdout_status
改安全读取 + csv 标签 + 拒绝原因披露；holdout_integrity
build_table 改安全读取（行带 file/file_refusal_reason，
删按名读死代码，_shape 非 str/不可哈希标签不抛）；
holdout_evaluator complete_days 按名改安全读取、pinned-fd
`_read_bytes_at_id` fstat 拒 st_nlink!=1 + 读后目录项
identity（claim/result/E23/日线重读同享，pinned symlink
仍 _SymlinkedInputError BLOCKED）；四面同一 inode 一次
扫描不以两个日名重复计数；freeze_round 更新；新增
hardlink 测试 +9、BOM/NUL/超大字段测试 +1；报告/
REGISTRY/矩阵/FROZEN_SHA256 同步。无占位/假实现、
无未来函数、无 V2/formal 接线；diff 密钥扫描
（api_key/secret/password/token=/private key/place_order/
longbridge/broker）无命中（仅报告正文提及关键词本身）。

## 修复前复现（临时 worktree，同一探针三版对照）

@f95f22f（第26轮审计版）：`day_row([],…)`/`day_row({},…)`
抛 TypeError unhashable；无效 UTF-8 完整日 build_table/
sigpurify 抛 UnicodeDecodeError（evaluator 计 0）；
超大字段 build/evaluator/fetch 抛 csv.Error；一 inode
两规范日名 build 计 ['20261229','20261230']、sigpurify
计 2（evaluator 计 1）；外部文件硬链接为规范日名
evaluator 按名与 pinned 均计 1（闸门可虚增）；full-shape
BOM sigpurify 计 1、fetch main 抛 KeyError 'time_et'；
NUL build/sigpurify/fetch 计 1（evaluator 0）；超大字段
sigpurify 计 1。

@0248fa1（开发版，硬链接/BOM 修复前）：day_row 与无效
UTF-8 已结构化拒绝计 0；硬链接、BOM/NUL/超大字段
分歧与上同（与开发方及 781ca1d 披露一致）。

@0ec938a：以上全部四面（integrity/sigpurify/evaluator
按名/evaluator pinned）+ fetch main 重数计 0、结构化
拒绝带文件名+原因、不抛错。

## 修复后自写探针（隔离 worktree @0ec938a，78 项）

77/78 如预期，1 项为新 P3（guard FIFO，见下）。

- 完整日变体 14 种 × 五面（四计数面 + fetch mock 网络
  重数）：normal/CRLF/无末尾换行各计 1；BOM、NUL
  （close/time/尾部）、无效 UTF-8（close/表头）、超大
  字段（close/额外列）、empty、header-only、截断
  均计 0 不抛错。
- fetch 畸形行 4 种（time_key 缺列/空/文本、time_et
  缺列）结构化拒绝计 0 不崩积累。
- 植入 8 种：双日名硬链接、外部硬链接、真实日硬链接
  备份均四面计 0（备份链接移除后真实日恢复计 1，
  前提可恢复）；symlink/悬空 symlink 按名三面计 0、
  pinned 抛 _SymlinkedInputError（BLOCKED 语义不变）；
  FIFO/目录按名三面计 0 不阻塞、pinned 抛 OSError
  （上层 evaluator 转 BLOCKED_INPUT_READ、claim 前
  拒绝，fail-closed；开发报告「FIFO/目录拒绝不阻塞」
  对 pinned 面不完全准确，属披露口径问题，见残余）；
  复制他日内容（不同 inode）标签面计 2、evaluator
  因 time_key 不一致计 1（已披露口径，闸门 fail-safe）。
  真实日不被 BOM+FIFO 植入阻挡（按名三面计 1）。
- >=13 闸门虚增 9 例（2027-03 工作日合成日）：13 真实
  日达 13；12 真实 + 硬链接外部/BOM/NUL/无效 UTF-8/
  超大字段/FIFO/复制 day1 均停在 12（按名与 pinned
  一致，FIFO pinned 为 BLOCKED）；12+symlink 按名 12、
  pinned BLOCKED。虚增不能推进评估门。
- 替换竞态 12 例（monkeypatch os.open/os.read）：
  lstat-open 间换 symlink/普通文件/FIFO/目录、加硬
  链接、删除，均拒绝；读中替换/删除/加硬链接/换
  symlink 均拒绝；ABA 换名再换回、原地改写读中
  不拒绝——即已披露同 UID 残余，实测与披露一致。
- pinned-fd 12 例：正常可读；硬链接/symlink/FIFO/
  目录拒绝；读中替换/加硬链接/删除拒绝；ABA 不
  拒绝（同残余）；BOM/NUL/超大字段 complete_days
  pinned 计 0（读层不拒 BOM/NUL、csv 解析面拒绝，
  结果一致）。
- 畸形戳 10 种 × day_row(戳)/day_row(today) 结构化
  拒绝不抛；_shape 不可哈希标签不抛 TypeError。
- _migrate_legacy：仅真实单链接日迁入；硬链接/
  symlink/FIFO/目录/BOM 均不洗白。
- guard 内容哈希面：真实/硬链接/symlink 外部/BOM 日
  均入哈希集（更严，不泄漏）；FIFO 例外见新 P3。

## 新 P3（fail-closed，预存，下轮顺手修）

`validation/holdout_guard.py` 的 `_holdout_content_hashes`
（未来泄漏防护的内容哈希面，本续作未改、基线以来
diff 为空）仍按名 `p.read_text()` 扫描候选 holdout
目录：规范日名植入 FIFO 时无限阻塞（审计探针线程
3 秒未返回），guarded 计算入口随之挂死。定级 P3：
fail-closed（不泄漏、不计数、不推进闸门），触发需
同 UID 在 holdout 目录植入 FIFO（该 UID 本可直接
删改真实日文件）；四计数面本身已拒 FIFO 不阻塞。
同面附带：跟随 symlink/硬链接读（哈希更严、无害）、
缓存键 (path, mtime_ns, size) 同尺寸同 mtime 替换
会留旧哈希（同 UID 前提内）。建议下轮 guard 改走
`read_day_file_no_symlink` 同等安全读取（O_NOFOLLOW
+ fstat 普通文件 + st_nlink 前提或至少非普通拒绝），
与四计数面对齐。

## 前提与残余披露核查

- st_nlink==1 前提披露充分：代码 docstring
  （is_regular_file_no_symlink / read_day_file_no_symlink
  写明 fetch 一次写入 tmp+原子 replace、rsync
  --link-dest 类硬链接备份将被 fail-closed 拒绝、
  须换真实副本）、开发报告、REGISTRY、验收矩阵
  四处一致；审计实测备份硬链接四面计 0、移除后
  恢复计 1、真实 holdout 日 st_nlink==1 未误伤。
  claim/result/E23 同享 st_nlink 拒绝（硬链接备份
  整个数据家时 evaluator BLOCKED、fail-closed，
  开发报告已述同享，未单独写备份前提，口径可接受）。
- 同 UID 残余披露充分且实测属实：ABA 换名再换回、
  原地改写、复制改 time_key 的伪造日，任何按名
  检查拦不住，属既有同 UID 信任前提，真实环境
  时序 NOT VERIFIED；报告/REGISTRY/矩阵均明示，
  未声称根治。evaluator 同一 inode 身份在校验前
  登记（中途换链时偏向少计，fail-closed，与其他
  三面校验后登记的口径差异无虚增风险）。
- pinned FIFO/目录抛 OSError 转 BLOCKED_INPUT_READ
  为预存 fail-closed 行为；开发报告「不阻塞」表述
  仅对按名面成立，建议下轮报告口径修正（不单独
  定级）。

## manifest / 状态核对

- 独立重算：47 文件，frozen_manifest_sha256 =
  `55440453a540216f2d2b1d8afc308b09f2f750c48093a68d53e8ba5433fb6a64`
  与 EXPECTED_MANIFEST_SHA256、FROZEN_SHA256.json
  文件 SHA 一致，`_drift()` = {}，freeze_round =
  round27_unhashable_stamp_invalid_utf8_hardlink_p3。
  REGISTRY/矩阵新 SHA 已同步，旧 3c66a8df 仅作
  supersedes 历史记录。
- holdout 只读核对：sigpurify 默认路径 accumulated
  1/13、evaluation NOT_READY，唯一日
  nvda_20261229_1m.csv 390 根 complete、st_nlink==1；
  未看 OHLC 表现统计、未调参。cutoff/current 规则
  未变（探针与测试覆盖）。
- 滑点双池 n=0 INSUFFICIENT_DATA（结果 JSON 实测）；
  P8 BLOCKED_HUMAN 0/100（模板 100 行标签全空实测，
  无盲标泄漏）；真实环境五项 NOT VERIFIED 未执行。
- 未来泄漏：本续作 diff 只动计数/读取面，无信号/
  特征/评估逻辑改动；guard 哈希面除新 P3 外更严。

## 全量独立复跑

隔离 worktree @0ec938a：
`.venv/bin/python -m pytest tests validation -q`
**681 passed（825.80s，exit 0）**，与开发方 681 passed
一致（基线 671+9 硬链接+1 BOM/NUL/超大字段吻合）。

## 分级

- P0：无。P1：无。P2：无。
- P3（新）：holdout_guard 内容哈希面按名 read_text，
  FIFO 植入无限阻塞 guarded 入口（fail-closed、
  预存、同 UID 植入前提，下轮改安全读取）。
- 第26轮新 P3 x2（day_row 不可哈希戳、无效 UTF-8
  日文件）：CLOSED。
- 硬链接残余（双日名计 2、外部硬链接进闸门）：
  CLOSED（四面 + pinned + migrate，前提与同 UID
  残余披露充分）。
- 第27轮审计新 P3（full-shape BOM/NUL/超大字段
  分歧、fetch quality 未捕获）：CLOSED。

## 分项判定

- CODE_SECURITY（本轮范围）：PASS
- STRATEGY_VALIDATION：PARTIAL（有效性 NOT VERIFIED，
  holdout 1/13 未达门，滑点 n=0，P8 0/100）
- REAL_ENVIRONMENT（五项）：NOT VERIFIED（未执行）
- DEPLOYMENT：FAIL / NOT DEPLOYABLE

策略有效性 NOT VERIFIED；合成测试不证明盈利；
滑点/手续费口径不变。NOT DEPLOYABLE。
