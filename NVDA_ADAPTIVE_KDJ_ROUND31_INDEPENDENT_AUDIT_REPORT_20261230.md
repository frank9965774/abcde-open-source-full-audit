# NVDA Adaptive KDJ 第31轮独立审计报告（2026-12-30，北京时间）

审计对象：开发提交 `399bdf4`（ENG round31），基线
`ca020a8`（round28 P2-fix 独立复审 PASS，767 passed，
manifest `ff1eed81…` drift={}）。审计员与开发方隔离，
只审计不改生产代码；全部结论来自审计员自写探针在
隔离 worktree（修复前 `@ca020a8`、修复后 `@399bdf4`）
的实际运行，不采信开发自报数字。

并发关系（披露）：开工时工作区有 untracked
`NVDA_ADAPTIVE_KDJ_ROUND31_AUDIT_REPORT_20261230.md`
（并发审计草稿，当时含全量占位符、未完成）；审计
进行中该并发审计已提交推进 HEAD 至 `e532924`
（AUDIT round31 independent PASS，含其报告/队列/状态/
日报条目）并已上传其报告至 GitHub。本报告为另一名
独立审计员的复核，证据为自写探针（与并发审计探针
不同），在其 HEAD 之上接续提交，不覆盖、不冒充其
结论；两份审计结论一致与否以各自证据为准。三脏
文件（M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、??
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、??
docs/label_replacement_record.md）原状未修改未删除
未提交。隔离：只限本项目；不连券商不下单不付费
不部署，不碰 V2/V3.6 四正式/supervisor/systemd/
正式 DB；holdout 只读计数不看表现不调参、fetch
未运行；P8 不伪造标签。NOT DEPLOYABLE，真实环境
五项 NOT VERIFIED。

## 结论（分项）

- 第31轮范围：**PASS**。ca020a8 新 P3（畸形 CSV）
  CLOSED；round30 文件安全残余 CLOSED；无新
  P0/P1/P2。
- CODE_SECURITY：PASS（第31轮范围；残余见下）。
- STRATEGY_VALIDATION：PARTIAL，有效性 NOT VERIFIED
  （holdout 1/13、滑点双池 n=0、P8 0/100）。
- REAL_ENVIRONMENT：NOT VERIFIED（五项未执行）。
- DEPLOYMENT：FAIL / **NOT DEPLOYABLE**（局部 PASS
  不宣称系统 PASS/盈利/可部署）。
- P8_HUMAN_LABELING：BLOCKED_HUMAN 0/100。

P0/P1/P2：无。新 P3（披露类，同 UID 前提，预存
残余类）：`write_new_file_exclusive` 与 lock 文件
无写后 entry 校验，最终名 ABA 换名时静默成功
（数据落在原 inode、目录项为植入文件），属已披露
「最终名 ABA 事后检出（有写后校验处）」残余类，
但这两处未逐项点名；同 UID 攻击者本可直接改写
目录项，不构成权限边界突破，定级 P3 恰当，建议
后续轮次补写后校验或逐项披露。观察（非缺陷）：
表头尾逗号形成空名额外列时其值被忽略（具名额外
列 superset 容忍设计的退化情形，必填字段校验
不变）；`safe_append_text` 孤代理文本在新建文件后
抛 UnicodeEncodeError 留空文件；字段恰 131072
接受、行间空行 csv 跳过、label 首尾空白 strip、
标签 CSV hardlink 读入接受（内容面设计，symlink/
FIFO/目录仍拒）——既有口径。

## 1. P8 双门畸形 CSV（自写探针 47 变体 × 双门）

修复前 @ca020a8 复现：
- 超大字段（reason 131073/200k、表头、sample_id、
  未闭合引号+200k）与 CR-only：双门 RAISED
  csv.Error（field larger than field limit /
  new-line character seen in unquoted field）。
- 尾字段（1 行/空尾/多尾/全部 100 行）：双门
  LABELED/READY_FOR_REVIEW labeled=100 errors=[]
  （restkey 静默忽略）；未标注模板行带尾字段
  unlabeled=100 无错误。
- NUL（reason/表头）、孤代理（reason/表头）：双门
  LABELED/READY labeled=100。

修复后 @399bdf4：47 变体全部结构化、无 RAISED、
双门 labeled/errors 逐字一致（agree 全 True）：
- 合法 100 PENDING_REVIEW/REVIEWED：
  LABELED/READY labeled=100；模板 BLOCKED 0/100
  unlabeled=100 errors=[]；全 REJECTED labeled=0、
  单 REJECTED labeled=99（正常路径不回归）。
- 超大字段四位置+未闭合引号超大+CR-only：
  BLOCKED_HUMAN labeled=0，errors 明示 malformed
  label CSV structured refusal；恰 131072 接受
  LABELED 100（上限内既有口径）。
- 尾字段 1 行/空尾/多尾：BLOCKED labeled=99；
  全部 100 行 labeled=0；未标注行带尾字段
  unlabeled=99 不计数；重复行/未知行带尾字段
  errors 汇总阻断（labeled=100 但不 complete）。
- NUL/孤代理（reason/表头）：BLOCKED labeled=0。
- 具名额外列 reviewer、reviewer+review_date：
  LABELED/READY 100（superset 容忍不误伤）。
- 未闭合引号 BLOCKED labeled=1；短行（缺 anchor/
  仅 sid+label）、空文本/仅换行/仅表头、分号分隔、
  anchor 错、confidence nan 均 BLOCKED；CRLF/BOM/
  双 BOM/引号内逗号换行/表头空格/空白行正常。

双 CLI（自写探针 14 输入 × 2 = 28 项，子进程实跑）：
修复前非法 UTF-8/超大/symlink/dangling/FIFO/目录/
缺失双 CLI 均 exit=1 + traceback，尾字段/NUL
exit=0 LABELED/READY。修复后上述畸形/植入/缺失
一律结构化 BLOCKED_HUMAN JSON exit=2 无 traceback；
尾字段 exit=2 labeled=99；合法 exit=0
LABELED/READY；模板 exit=2 0/100；hardlink exit=0
（设计）；victim 字节不变。

## 2. 文件安全（自写探针 41 项，victim byte-unchanged）

修复前复现：父 symlink ABA（publish 窗口换链）
atomic/no_replace FileNotFoundError 且 tmp 残留
第一目录；holdout_guard 写/读父 ABA 事后拒绝
（replaced during write/read）；atomic/no_replace
umask 077/027/777 下新文件 mode 恒 0o644 覆盖
严格 umask；append 最终名 ABA 静默成功；
create_backup dangling symlink dest 返回成功且
归档在植入目标被创建、竞态植入 symlink 同样
跟随创建目标；内容哈希缓存同 inode/同尺寸/
同 mtime 原地改写 hash 不变（stale）。

修复后验证：
- 父目录 dir_fd 钉住：atomic/no_replace publish
  窗口换父 symlink，文件落在钉住的第一目录
  （内容 PINNED）、第二目录空、无 tmp 残留；
  holdout_guard safe_write/safe_read 同样落/读
  第一目录；父 symlink 正常操作（不换链）保留。
- atomic/no_replace 新文件 mode = 0o644 & ~umask：
  umask 077→0o600、027→0o640、022→0o644、
  777→0o000，与 append/exclusive 内核口径一致；
  既有文件 mode 0o640 保持、内容更新；既有
  setuid 位不保留（0o4755→0o755，更安全）。
- append 写后 entry 身份校验：ABA 换名
  ValueError replaced during operation，植入
  文件不变、已写数据在原 inode；in-place 同样
  拒绝。append/in-place/read 的 symlink/FIFO/
  hardlink 植入均 ValueError 拒绝、victim 不变；
  atomic 对 symlink/dangling/FIFO/hardlink 植入
  替换目录项本身、不跟随、victim 不变、目标
  不创建。
- create_backup：dangling/symlink 指向 victim/
  FIFO/目录/hardlink dest 全部 FileExistsError
  拒绝、目标不创建、植入原样、victim 不变；
  检查后竞态植入 symlink 亦被 O_EXCL 拒绝、
  目标不创建；正常备份成功（1270B）。
- 内容哈希缓存键 st_ctime_ns：同 inode/同尺寸/
  同 mtime_ns 原地改写（111.11→222.22）+utime
  恢复后 ctime_changed=True、hash_changed=True
  （重读）；修复前 hash_changed=False。
- hardlink 备份拒绝→真实副本恢复：完整日
  （390 根 09:31-16:00）三计数面
  （build_table/holdout_status/complete_days）
  计数 1，hardlink 备份后三面计数 0，SHA 核对
  →exclusive 真实副本→replace 双名后 st_nlink
  双 1、SHA 不变、三面恢复计数 1（20261229）。
- 正常文件操作不误伤：append 新建/续写、read、
  exclusive 既存拒绝、no_replace 既存返回 False
  内容不变；父目录缺失/为文件结构化 OSError。

残余披露核对：父钉时跟随一次（操作者选择）、
最终名 ABA 事后检出、umask 读取进程全局窗口、
ctime 同 tick、replace 不 fsync 目录，开发/安全
报告与 safe_io docstring 均明示，未夸大；同 UID
前提明示。定级 P3 恰当：均需同 UID 写权限，
不泄漏 holdout、不推进计数门、不改变标签门
结论。补充新 P3/观察见结论节（exclusive/lock
无写后校验、空名额外列、append 孤代理留空文件）。

## 3. P8 包 / Holdout / 滑点只读核对

- P8 pack SHA256
  789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
  未变；pack_anchor
  f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631
  重算未变；100 样本唯一 id、每样本 30 bars、
  human_label 全 null，0/100 BLOCKED_HUMAN，
  无 AI 代填。
- Holdout 只读计数 1/13：权威目录仅
  nvda_20261229_1m.csv（st_nlink=1）+
  DATA_MANIFEST.json（holdout_days_accumulated=1、
  NOT_EVALUATED_ACCUMULATION_ONLY）；未打开 CSV
  看表现、未调参、fetch 未运行。
- 滑点 REAL n=0（buy 0/sell 0）、PAPER_DEMO n=0，
  双池 INSUFFICIENT_DATA（结果文件实读）。

## 4. Manifest 独立重算与 diff 扫描

独立脚本逐文件重算（evaluator 用 constant-
normalized，其余 plain SHA256）：48 条 drift={}；
FROZEN_SHA256.json 自身 SHA256 =
2cd1cd63aa869cafe995859ed08a52dc3cbcf7e5222bba5d7c7275c0476328ec，
与 evaluator EXPECTED_MANIFEST_SHA256、
ROUND31_MANIFEST 文件一致；freeze_round=
round31_malformed_csv_safe_io，protocol
63c2c25d…；experiments/REGISTRY.md 与
docs/L1_L12_ACCEPTANCE_MATRIX.md 均含新 manifest
与 round31（同步核对通过）。diff ca020a8..399bdf4
（18 文件 +1489/-271）扫描：无 TODO/FIXME/
placeholder/NotImplemented 新增；无未来函数
（本轮无信号逻辑改动）；V2/formal/systemd/
Longbridge 引用仅隔离声明与 manifest 清单哈希行；
密钥扫描无 ghp_/github_pat_/sk-/AKIA/私钥/
api_key=/password= 命中。

## 5. 全量回归（隔离 worktree @399bdf4，审计复跑）

命令 `.venv/bin/python -m pytest tests validation -q`
（项目惯例 tests+validation；开发自报 779 passed
665.21s exit0、并发审计复跑 779 passed 683.13s
exit0，均单独报告不采信）：审计复跑 **779 passed in 683.57s，exit 0**。

## 未验证项（NOT VERIFIED）

真实环境五项 NOT VERIFIED（未执行）；策略有效性
NOT VERIFIED；同 UID 竞态时序（ctime 同 tick、
最终名 ABA 窗口、umask 窗口）NOT VERIFIED；
holdout >=13 门未达（1/13）；P8 人工盲标未完成
（0/100）；滑点校准门未达（双池 n=0）。系统
NOT DEPLOYABLE。下一轮：P8 等 frank 人工盲标；
holdout 只读积累至 13 天；滑点等真实/Paper 样本；
披露类 P3 残余（含 exclusive/lock 写后校验）按
同 UID 前提接受或后续轮次再议。
