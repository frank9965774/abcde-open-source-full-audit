# NVDA Adaptive KDJ 第31轮开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

基线关系：开工复核 HEAD `ca020a8`（round28 P2-fix 独立复审
PASS，dev `8a920a6`，767 passed，manifest 48 文件
`ff1eed81564d4c3726254513371c03f407a2eadb849fc79ea2457d446b3b8f4d`
drift={}，开工实算一致），与协调者给定基线一致；执行中无
并发流水线推进（HEAD 未变），本轮直接在 ca020a8 上接续，
命名 round31。历史关系：70f2040 round28 开发、02ef155
续作 715、8824798 审计 PARTIAL 抓 P2、round29
9aed8db/434db59 PASS 707、round30 4cf766f/b06c130 PASS
754、round28 P2 fix 8a920a6/ca020a8 PASS 767。三脏文件
（M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、??
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、??
docs/label_replacement_record.md）原状未修改未删除未提交。
隔离：只改本项目；不连券商/Longbridge、不下 Paper/真单、
不改 V3.6 四正式版/V2/supervisor/systemd/正式 DB、不部署、
不购买、不自解除安全门。真实环境五项 NOT VERIFIED。
NOT DEPLOYABLE。结论 awaiting independent audit。

## 任务1（优先）：P8 双质量门畸形 CSV 结构化拒绝

对象：ca020a8 复审新 P3x1（fail-closed，非阻断）——
(a) 单字段超 csv 默认上限 131072 字符 audit_label_rows 抛
csv.Error 未捕获，双门同崩、CLI traceback 退出；
(b) 行尾多余字段被 DictReader restkey 静默忽略，其余合法
时判 LABELED/READY_FOR_REVIEW。任务另要求：非法 UTF-8
审计 CLI 不得 traceback，结构化结果 + 结构化退出码；
双门结论逐字一致。

### 修复前独立复现（临时探针，HEAD ca020a8 真实运行）

- oversized reason/header/sample_id 各 200k：双门均
  RAISED csv.Error field larger than field limit (131072)。
- extra trailing field（1 行/全部 100 行/空尾字段）：双门
  LABELED/READY_FOR_REVIEW labeled=100 errors=[]。
- NUL 字节在 reason：双门 LABELED/READY labeled=100
  （同类结构缺陷，探针新发现）。
- CLI：非法 UTF-8 与超大字段双 CLI 均 exit=1 + traceback
  （UnicodeDecodeError / _csv.Error）；extra 尾字段 exit=0
  READY/LABELED。

### 修复（共享核心，一处修双门）

`validation/p8_label_pack.py:audit_label_rows`（validate_labels
与 p8_label_quality_audit.audit_labels 共同委托）：
- csv 解析（header + 全部行）包 try csv.Error → 结构化
  `_malformed_csv_result`：complete=False、labeled=0、
  unlabeled=0、anchor_mismatch=True、errors 明示
  "malformed label CSV: csv.Error: ...; structured refusal,
  no labels counted"，双门 BLOCKED_HUMAN 逐字一致。
- restkey 非空（行尾多余字段，含空尾字段）：该行 invalid
  不计数（labeled 相应减少），errors 汇总行数/行号 +
  逐行 invalid 明细；未标注行带尾字段同样 invalid，
  不计 unlabeled。重复行带尾字段亦由汇总 errors 阻断。
- NUL 字节、孤代理字符（不可 UTF-8 编码）同走结构化拒绝。
- 具名额外列（reviewer/review_date 等）维持既定 superset
  容忍设计（tests/test_p8_label_pack.py 既有契约，初版
  阻断被该测试抓出后撤销）；只阻断无名尾字段。
- 双 CLI（p8_label_pack validate-labels/validate、
  p8_label_quality_audit main）：非法 UTF-8、缺失/植入
  文件（safe-read 拒绝）、坏 pack JSON 一律结构化
  BLOCKED_HUMAN（validate 为 ok=false）JSON + exit 2，
  禁 traceback 代替审计结果。

### 修复后探针 + 攻击探针

同探针重跑：超大三例双门 BLOCKED labeled=0 errors 逐字
一致；extra 1 行 labeled=99、全部 labeled=0、空尾字段
labeled=99；NUL BLOCKED labeled=0；双 CLI 三例 exit=2
无 traceback、stdout 结构化 JSON。攻击探针 15 变体
（未闭合引号、未闭合引号+200k、CR-only、行间空行、短行、
仅表头、BOM+extra、引号内逗号 reason、字段恰 131072、
多尾字段、重复行带尾字段、label 前 tab、空文本、仅换行、
表头空格）全部结构化、双门 agree=True、无 RAISED。
观察（非缺陷，披露）：行间空行被 csv 跳过仍 READY；
字段恰 131072 字符在上限内接受；label 首尾空白 strip
后接受——均为既有口径，未越界。

回归测试入仓 `validation/test_round31_malformed_csv_safe_io.py`
（12 测试，含任务2）：超大字段三位置+131073、尾字段
1/全部/空/未标注行、NUL/孤代理、具名额外列容忍、合法
100 与模板 0/100 不变、双 CLI 非法 UTF-8/超大/尾字段/
缺失文件结构化 exit2 无 traceback，全部真实执行。

## 任务2：文件安全残余（round29/30 safe_io 基础上）

修复前探针（HEAD ca020a8）：
- create_backup dest dangling symlink：RETURNED，归档在
  植入目标路径被创建（resolve 跟随），dest 仍是 symlink。
- atomic 新文件 umask 077 下 mode 0o644（write_text 应
  0o600），atomic 与 no_replace 均然。
- 父目录 symlink ABA（atomic 写窗口内换链）：publish
  rename FileNotFoundError，tmp 残留在第一目录。
- holdout 内容哈希缓存：同 inode/同尺寸/mtime 恢复的
  原地改写后 hash 不变（stale）。

修复：
- 父目录 dir_fd 钉住：`deployment/safe_io.py` 全部原语
  （atomic/no_replace/in-place/append/lock/read/exclusive）
  与 `validation/holdout_guard.py` safe_read/safe_write
  先打开父目录一次，后续 lstat/open/tmp 创建/replace/
  link/unlink 全部相对 dir_fd。父路径钉时跟随一次
  （操作者选择，symlink 父目录正常操作保留，测试覆盖）；
  钉后换链不能重定向。修复后探针：写窗口内换链，文件
  落在钉住的第一目录、内容正确、无 tmp 残留、第二目录
  无文件。
- atomic 新文件 mode = 0o644 & ~umask（umask 077→0o600、
  022→0o644 实测）；既有单链普通文件 mode 保持不变。
  umask 读取需 os.umask(0)+恢复，模块锁串行化，进程全局
  窗口披露（同进程前提）。
- append 写后目录项身份校验（与 in-place/read 一致）：
  append 窗口内 ABA 换名 → 结构化 ValueError，植入文件
  内容不变、已写数据在原 inode。
- create_backup：dest 为 symlink（含 dangling）或任何
  既存目录项，resolve 前 FileExistsError 拒绝；只 resolve
  父目录。修复后探针：拒绝、目标未创建、植入原样、正常
  备份仍成功。O_EXCL 创建仍兜底竞态植入。
- holdout 内容哈希缓存键加 st_ctime_ns：原地改写+utime
  恢复均推进 ctime（用户态不可回拨），同 inode/同尺寸/
  同 mtime 改写重读、hash 变化（探针+测试实测）。残余：
  改写落在同一 ctime_ns tick 内、扫描本身被同 UID 竞态，
  披露不根治。
- hardlink 备份被拒后恢复流程：文档化（安全报告）+
  可执行验证入仓——完整日 + hardlink 备份副本时全计数面
  （build_table/holdout_status/complete_days）计数 0；
  SHA256 核对字节 → exclusive 真实副本（新单链 inode）→
  replace 日名与备份名 → 双名 st_nlink=1、SHA 不变、
  全计数面恢复计数 1。
- 状态/配置文件原子写入：即上述 atomic 原语（engine
  PersistentState、identity、soak、run_autonomous 迁移
  等既有调用点不变，round30 定向 39 测试全过）。

残余披露（不为 PASS 降标准）：父路径钉时跟随一次
（调用前已被换的父 symlink 与操作者意图不可区分）；
同 UID 能在钉住目录内 rename 者仍可 ABA 换最终名
（有写后校验处事后检出、非预防）或原地改写；atomic
replace 不 fsync 目录（既有取舍不变）；umask 读取窗口；
ctime 同 tick。真实环境时序 NOT VERIFIED。

## 任务3/4/5：P8 / Holdout / 滑点只读状态

- P8：原 100 样本 pack SHA256
  789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
  未变，pack_anchor
  f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631
  未变；双门 CLI 实跑 BLOCKED_HUMAN 0/100 unlabeled=100
  errors=[] anchor_mismatch=false，exit 2。禁 AI 生成/
  代填标签，人工记录未动。模板落盘 CRLF SHA 449abf56…、
  入库 LF 73bed88d…（.gitattributes eol=lf，指南双 SHA
  一致）。
- Holdout：只读积累 1/13（权威目录仅
  nvda_20261229_1m.csv st_nlink=1 + DATA_MANIFEST；
  integrity evidence status 1/13
  NOT_EVALUATED_ACCUMULATION_ONLY）。本轮 fetch 未运行，
  未看表现、未调参、未降 13 天门、未插值合成补造。
- 滑点：REAL n=0、PAPER_DEMO n=0，均 INSUFFICIENT_DATA，
  双池不混；2/5/10bps 仅压力假设，未冒充实测。

## 全量测试与冻结

全量 `.venv/bin/python -m pytest tests validation -q`：
779 passed in 665.21s (0:11:05)，exit 0
（baseline 767 + 本轮新增 12）。定向：round31 12 +
round28 P2 fix 13 + round30 39 + p8_label_pack +
round27 hardlink + round28/29 安全定向合计 109 passed。

重冻结 48 文件 manifest（freeze_round
round31_malformed_csv_safe_io）SHA256
2cd1cd63aa869cafe995859ed08a52dc3cbcf7e5222bba5d7c7275c0476328ec，
取代 ff1eed81…；独立重算（逐文件 SHA、evaluator
constant-normalized）drift={}，evaluator
EXPECTED_MANIFEST_SHA256、experiments/REGISTRY.md、
docs/L1_L12_ACCEPTANCE_MATRIX.md 同步。清单文件
ROUND31_MANIFEST_SHA256_20261230.txt。

## 五状态

- CODE_SECURITY：本轮 P3 + round30 残余已修复并有探针/
  回归证据，awaiting independent audit（开发方不自称
  PASS）；残余见上披露。
- STRATEGY_VALIDATION：PARTIAL，有效性 NOT VERIFIED
  （holdout 1/13、滑点 n=0、P8 0/100）。
- REAL_ENVIRONMENT：NOT VERIFIED（五项未执行）。
- DEPLOYMENT：FAIL / NOT DEPLOYABLE。
- P8_HUMAN_LABELING：BLOCKED_HUMAN 0/100。

P0/P1/P2：本轮未发现新增。P3：ca020a8 新 P3x1 已修复
（待独立复审确认 CLOSED）；round30 残余三项
（create_backup dangling、mode umask、parent-symlink
ABA）已处理；新残余均为披露类 P3（父路径钉时跟随、
最终名 ABA 事后检出、umask 窗口、ctime 同 tick、
replace 不 fsync 目录）。

下一轮任务：独立审计本轮（复现探针+全量复跑+manifest
重算）；P8 等 frank 人工盲标；holdout 继续只读积累至
13 天；滑点等真实/Paper 样本积累。局部修复不宣称系统
PASS，代码通过不宣称盈利可部署。
