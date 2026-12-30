# NVDA Adaptive KDJ 第31轮独立审计报告（2026-12-30，北京时间）

审计对象：开发提交 `399bdf4`（ENG round31），基线 `ca020a8`
（round28 P2-fix 独立复审 PASS，767 passed，manifest
`ff1eed81…` drift={}）。审计员与开发方分离；本报告全部
结论来自审计员自写探针在临时隔离 worktree
（`/tmp/r31_pre`@ca020a8、`/tmp/r31_post`@399bdf4）的
实际运行，不只读开发报告。开工核实 HEAD=399bdf4、
分支 autonomous-12layer-20261229、无并发推进；三脏文件
（M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、??
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、??
docs/label_replacement_record.md）原状未修改未删除未提交。
隔离：只限本项目；不碰 NVDA V2/四版本/formal executor/
supervisor/systemd/正式 DB；不连券商、不下单、不真钱、
不付费、不改账户权限、不买 API；holdout 只读计数不看
表现不调参、fetch 未运行；P8 不伪造标签。

## 结论（分项）

- 第31轮范围：**PASS**（ca020a8 新 P3x1 CLOSED；
  round30 文件安全残余三项 CLOSED；无新 P0/P1/P2）。
- CODE_SECURITY：PASS（第31轮范围；残余披露诚实，见下）。
- STRATEGY_VALIDATION：PARTIAL，有效性 NOT VERIFIED
  （holdout 1/13、滑点 n=0、P8 0/100）。
- REAL_ENVIRONMENT：NOT VERIFIED（五项未执行）。
- DEPLOYMENT：FAIL / **NOT DEPLOYABLE**（审计 PASS
  只是第31轮范围 PASS，不宣称可部署/盈利）。
- P8_HUMAN_LABELING：BLOCKED_HUMAN 0/100。

P0/P1/P2：无。P3：ca020a8 新 P3x1 已修复并经复审
确认 CLOSED；新发现仅披露类残余（开发方已披露，审计
复核属实）：父路径钉时跟随一次、最终名 ABA 事后检出
（atomic/no_replace 无写后 entry 校验，靠 replace/link
语义不跟随植入）、umask 读取进程全局窗口、ctime 同
tick、replace 不 fsync 目录。观察（非缺陷）：标签 CSV
hardlink 读入被接受（safe_read_regular_file_or_raise
默认 require_single_link=False，docstring 明示内容面
设计，symlink/FIFO 仍拒）；字段恰 131072 接受、行间
空行 csv 跳过、label 首尾空白 strip——既有口径。

## 1. 修复前复现（worktree @ca020a8，自写探针实跑）

双门（validate_labels / quality audit）：
- oversized reason 200k 与 131073：双门均 RAISED
  csv.Error field larger than field limit (131072)。
- extra trailing field（1 行/全部 100 行/空尾字段/
  多尾字段）：双门 LABELED/READY_FOR_REVIEW labeled=100
  errors=[]（restkey 静默忽略，缺陷复现）。
- NUL 在 reason、孤代理字符：双门 LABELED/READY 100。
- 合法 100 PENDING/REVIEWED：LABELED/READY 100；
  全 REJECTED labeled=0、单 REJECTED labeled=99
  （既有口径正常）。

双 CLI（p8_label_pack validate-labels --labels /
p8_label_quality_audit）：非法 UTF-8、超大字段、缺失
文件、symlink 植入、FIFO 植入均 exit=1 + traceback
（UnicodeDecodeError/_csv.Error/ValueError）；hardlink
植入 exit=0 LABELED/READY（设计，见观察）。

文件安全（同一探针 @ca020a8）：
- 父 symlink ABA（publish 时换链）：atomic
  FileNotFoundError，tmp 残留第一目录；holdout_guard
  写 ValueError replaced during write。
- mode：umask 077/027 下 atomic/no_replace 新文件
  0o644（应 0o600/0o640）。
- append ABA 换名：OK 静默成功（无写后校验）。
- create_backup dangling symlink dest：RETURNED，
  归档在植入目标被创建（target_exists=True），dest
  仍 symlink；symlink 指向既存文件被拒、victim 不变。
- 内容哈希缓存：同 inode/同尺寸/同 mtime 原地改写后
  hash_changed=False（stale 复现）。
- hardlink 备份计数 0、真实副本恢复计数 1（恢复
  流程修复前即可执行，本轮入仓验证）。

## 2. 修复后攻击探针（worktree @399bdf4，自写探针）

双门变体 24 项全部结构化、双门 labeled/errors 逐字
一致（agree=True）、无 RAISED：
- 合法 100 PENDING_REVIEW 与 REVIEWED：
  LABELED/READY_FOR_REVIEW labeled=100；全 REJECTED
  BLOCKED labeled=0；单 REJECTED BLOCKED labeled=99。
- 超大字段 200k/131073（reason）、超大表头、超大
  sample_id：BLOCKED_HUMAN labeled=0，errors 明示
  malformed label CSV: csv.Error…structured refusal；
  字段恰 131072：LABELED/READY 100（上限内，既有口径）。
- 尾部多余字段 1 行/空尾/多尾：BLOCKED labeled=99；
  全部 100 行：BLOCKED labeled=0；重复行带尾字段：
  BLOCKED（labeled=100 但 errors 汇总阻断 complete）；
  模板未标注行带尾字段：BLOCKED labeled=0。
- NUL、孤代理：BLOCKED labeled=0 结构化拒绝。
- 具名额外列 reviewer superset：LABELED/READY 100
  （容忍设计保留）。
- 未闭合引号 BLOCKED labeled=1；空文本/仅换行/仅表头
  BLOCKED labeled=0；模板 BLOCKED 0/100 errors=[]。

双 CLI 6 输入 x 2 = 12 项：非法 UTF-8/超大/缺失/
symlink/FIFO 均结构化 BLOCKED_HUMAN JSON exit=2
无 traceback；hardlink exit=0 LABELED/READY（设计）；
victim 字节不变。

## 3. 文件安全残余验证（@399bdf4，victim byte-unchanged）

- 父目录 dir_fd 钉住：atomic publish 窗口换父 symlink，
  文件落在钉住的第一目录内容 b'PINNED'、第二目录空、
  无 tmp 残留；holdout_guard safe_write 同样落第一
  目录。父路径钉时跟随一次为操作者选择（披露属实）。
- atomic 新文件 mode：umask 077→0o600、022→0o644、
  027→0o640，atomic 与 no_replace 一致（0o644&~umask）；
  既有文件 mode 0o640 保持、内容更新。
- atomic symlink 植入：victim b'VICTIM-BYTES' 不变，
  植入名被 replace 为普通文件 b'NEW'（不跟随）。
- append 写后 entry 校验：ABA 换名 ValueError
  replaced during operation，植入文件 'planted\n' 不变，
  已写数据在原 inode（'first\nsecond\n'）；append
  symlink/hardlink/FIFO 植入均 ValueError、victim 不变。
- create_backup：dangling symlink dest FileExistsError、
  目标未创建、植入原样；symlink 指向既存 victim
  FileExistsError、victim 不变；正常备份成功 1269B。
- 内容哈希缓存键 st_ctime_ns：同 inode/同尺寸/同
  mtime 原地改写（111.11→222.22）+utime 恢复后
  ctime_changed=True、hash_changed=True（重读）。
- hardlink 备份恢复：完整日+hardlink 备份时三计数面
  （build_table/holdout_status/complete_days）计数 0；
  SHA 核对→exclusive 真实副本→replace 双名后
  st_nlink 双 1、SHA 不变、三面恢复计数 1（20261229）。
- 残余披露核对：父钉时跟随/最终名 ABA 事后检出/
  umask 窗口/ctime 同 tick/replace 不 fsync 目录，
  开发/安全报告均明示，未夸大；同 UID 前提明示。

## 4. 占位/假实现/未来函数/隔离/密钥扫描

diff ca020a8..399bdf4（18 文件，+1489/-271）扫描：
无 TODO/FIXME/placeholder/NotImplemented 新增；无未来
函数（本轮无信号逻辑改动）；V2/formal/systemd/
Longbridge 引用仅隔离声明与 manifest 清单项
（deploy/systemd 两文件哈希行）；密钥扫描无
ghp_/github_pat_/sk-/AKIA/私钥/api_key=/password=
命中（secrets.token_hex 为 tmp 名随机源，非密钥）；
Mock 仅测试夹具，未冒充真实验证。新增测试 12 个
（test_round31_malformed_csv_safe_io）真实执行。

## 5. Manifest 独立重算

独立脚本逐文件重算（evaluator 用 _normalized_sha256
constant-normalized，其余 plain SHA256）：48 条
drift={}；FROZEN_SHA256.json 自身 SHA256 =
2cd1cd63aa869cafe995859ed08a52dc3cbcf7e5222bba5d7c7275c0476328ec，
与 EXPECTED_MANIFEST_SHA256、frozen_manifest_sha256()、
ROUND31_MANIFEST 文件一致；freeze_round=
round31_malformed_csv_safe_io，protocol
63c2c25d…；experiments/REGISTRY.md 与
docs/L1_L12_ACCEPTANCE_MATRIX.md 均含新 manifest
与 round31（同步核对通过）。

## 6. 全量回归（隔离 worktree @399bdf4）

命令 `.venv/bin/python -m pytest tests validation -q`
（项目惯例 tests+validation）：779 passed in 683.13s (0:11:23)，exit 0
（开发方报 779 passed 665.21s，审计独立复跑一致；
baseline 767 + 本轮新增 12）。

## 7. P8 包 / Holdout / 滑点只读核对

- P8 pack SHA256
  789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
  未改；pack_anchor
  f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631
  未改；100 样本 human_label 全 null，0/100。
- Holdout 只读计数 1/13（权威目录
  ~/.local/share/adaptive-kdj/data/holdout 仅
  nvda_20261229_1m.csv + DATA_MANIFEST.json，
  holdout_days_accumulated=1、NOT_EVALUATED_
  ACCUMULATION_ONLY）；未打开 CSV 看表现、未调参、
  fetch 未运行。
- 滑点 REAL n=0、PAPER_DEMO n=0，INSUFFICIENT_DATA
  （本轮无新增样本，口径未改）。

## 未验证项（NOT VERIFIED）

真实环境五项 NOT VERIFIED（未执行）；策略有效性
NOT VERIFIED；同 UID 竞态时序（ctime 同 tick、最终名
ABA 窗口、umask 窗口）NOT VERIFIED；holdout >=13 门
未达；P8 人工盲标未完成。系统 NOT DEPLOYABLE。
下一轮：P8 等 frank 人工盲标；holdout 只读积累至
13 天；滑点等真实/Paper 样本；披露类 P3 残余按
同 UID 前提接受或后续轮次再议。
