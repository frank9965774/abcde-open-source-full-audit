# NVDA Adaptive KDJ 第30轮开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

基线：任务下达时 HEAD `434db59`（第29轮独立审计 PASS，707
tests，冻结 manifest `dd782cb9...`）。本轮执行中并发
round28-continuation 进程提交 `02ef155`（715 tests，重冻结
47 文件 manifest
`637e8cb59af1299aff0769e2af5b7cc8369f2cf1b260b348775e81f6ece0b6d8`
drift={}），其改动未触碰本轮任何文件（逐文件 diff 核对
为空），本轮在其上继续；其后独立审计提交 `8824798`
（round28-continuation PARTIAL NOT PASS，新 P2 为 P8
quality gate fail-open，fix-first 属下一轮优先项，不在
本轮范围）为 report-only 单文件提交，同样未触碰本轮
文件，本轮提交在其上。并发未提交文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
`docs/label_replacement_record.md` 未跟踪）原样未碰、未
暂存、未提交。隔离：只改本项目；不碰 V2/四版本/formal
executor/supervisor/systemd/正式 DB，不连券商、不下单、
不真钱、不付费、不买 API。

## 本轮任务：第29轮残留逐项披露项真实修复

第29轮报告残留清单：状态/配置 tmp+replace 写入
（engine PersistentState、deployment/identity、
monitoring/soak、run_autonomous legacy copyfile、engine
scheduler lock、coding_agent 日志 append、deployment/
reliability lock）、backup staging write_bytes/move、
operational_e2e 操作者 --out。本轮逐处核实并真实修复，
而非只披露。

### 修复前复现（临时目录合成探针，timeout 限时）

- PersistentState.save：可预测 tmp `state.tmp` 植入 symlink
  指向 victim，save 后 victim 被覆写为 state JSON，且
  os.replace 把 symlink 本身移到 `state.json`（state 变成
  指向 victim 的 symlink）。
- coding_agent._record：日志名植入 symlink，append 跟随
  写入 victim。
- deployment/reliability SingleInstanceLock：lock 名植入
  symlink，acquire 的 heartbeat truncate 覆写 victim 全文。
- run_autonomous copyfile 式迁移：可预测 migrate tmp 植入
  symlink，copyfile 跟随覆写 victim。
- monitoring/soak _save：tmp 名植入 FIFO，`timeout 5`
  调用 exit 124 挂死复现。

### 修复（真实编码）

新增共享原语 `deployment/safe_io.py`（拒绝均为结构化
ValueError，不挂死、不跟随、受害字节不变）：

- `atomic_write_bytes`：mkstemp 在目标目录建 tmp
  （O_CREAT|O_EXCL、不可预测名，植入的猜名 symlink/FIFO/
  硬链接永不打开），写后 os.replace；replace 换的是目录
  项本身，既存 symlink/硬链接/FIFO 目标被替换、其指向/
  链接的受害文件永不打开。既存单链接普通文件 mode 保留，
  否则 0o644。可选 fsync（soak 保持原 fsync 语义）。
- `atomic_write_bytes_no_replace`：mkstemp tmp + os.link
  发布，目标已存在（含植入 symlink/FIFO）返回 False，
  永不覆写。
- `safe_write_bytes_in_place`：与 holdout_guard
  safe_write_regular_file 同语义的保 inode 写入（既存名
  必须 lstat 单链接普通文件，新名 O_CREAT|O_EXCL，
  O_NOFOLLOW|O_NONBLOCK 打开，ftruncate 前 fstat 身份
  校验，写后目录项身份校验）。
- `safe_append_text`：O_APPEND|O_WRONLY|O_NOFOLLOW|
  O_NONBLOCK，打开前 lstat 单链接普通文件校验 + fstat
  身份校验；新名 O_CREAT|O_EXCL（竞态 EEXIST 重查）。
- `open_lock_file_no_follow`：同校验的 O_RDWR lock fd。
- `safe_read_bytes_no_follow`：单链接普通文件安全读
  （lstat + O_NOFOLLOW|O_NONBLOCK + fstat 身份读前/读后）。
- `write_new_file_exclusive`：O_CREAT|O_EXCL|O_NOFOLLOW|
  O_NONBLOCK create-only 写，任何既存项拒绝。

逐处接入：

1. engine PersistentState.save → atomic_write_bytes
   （UTF-8 显式编码；原 write_text 在 UTF-8 locale 下字节
   一致）。
2. engine scheduler lock `open(...,"a+")` →
   open_lock_file_no_follow（植入 FIFO/symlink/硬链接
   结构化拒绝，不挂死不 flock 受害文件）。
3. coding_agent._record 日志 append → safe_append_text。
4. deployment/identity ensure_identity tmp+replace →
   atomic_write_bytes。
5. deployment/reliability SingleInstanceLock.acquire →
   open_lock_file_no_follow；heartbeat 改 bytes 写（fd 为
   二进制 r+b，payload 字节不变）。植入 lock 名拒绝为
   ValueError（非 AlreadyRunning），run_autonomous 只捕获
   AlreadyRunning，拒绝响亮上抛。
6. monitoring/soak _save → atomic_write_bytes(fsync=True)，
   字节为 json.dumps(s)，与原 json.dump(s, f) 一致。
7. run_autonomous state_path 迁移：legacy 源改
   safe_read_bytes_no_follow（植入 symlink/FIFO/硬链接
   拒绝），发布改 atomic_write_bytes_no_replace（lexists
   语义，目标既存任何项都不覆写）；删除 shutil 依赖。
8. deployment/backup _restore_data_swap staging：
   resolve()+write_bytes 改词法目标（arc 已校验无
   ""/"."/".." 段）+ 父目录逐级建并 lstat 验真实目录
   （植入 symlink 父目录拒绝不穿越）+ write_new_file_
   exclusive。swap 的 shutil.move 改 os.rename（move 到
   竞态植入的 symlink-to-dir 会把 staging 树移进受害
   目录，rename 只替换 symlink 目录项本身、非空植入
   目录响亮失败走回滚）；dest 既存判定补 is_symlink
   （悬空 symlink 也先改名 aside）。同文件 create_backup
   归档 dest 同类竞态一并修：exists 检查后 ZipFile 按名
   打开改 O_CREAT|O_EXCL|O_NOFOLLOW|O_NONBLOCK fd。
9. scripts/operational_e2e --out/env：改
   safe_write_bytes_in_place。操作者显式路径语义变化
   如实披露：既存单链接普通文件保 inode 覆写字节不变、
   新名 O_EXCL 创建；操作者若故意用 symlink 指向目标，
   现在被拒绝、须直接命名真实路径（默认 mkstemp 路径
   不受影响）。

### 残余披露（逐项，未修类及理由）

- 父目录 symlink 重定向属操作者路径选择（数据 home
  本身）；同 UID 能在目录内改名的进程仍可 ABA 换名/
  原地改写，任何按名检查都防不住。atomic replace 不
  fsync 目录（与原 tmp+replace 各处一致，未改变）。
- 读侧既有残留不变：state/identity 既存文件按名
  read_text（植入 symlink 指向合法 JSON 会被读入，但
  下一次 save 只替换 symlink 目录项、受害字节不变）、
  backup/logrotate 扫描后按名读竞态、evaluator 未钉住
  claim/result 按名读、仓库自读、操作者显式读路径。
- database/store.py sqlite operator 路径仍为
  operator-named 类（第29轮审计同口径），未改。
- 真实环境时序 NOT VERIFIED。

### 测试

新增 `validation/test_security_round30.py` 39 测试：
原语层 symlink/硬链接/FIFO/正常四类（atomic 替换植入
受害不变、no_replace 不覆写、append/lock/in-place/
exclusive/safe_read 拒绝受害不变，FIFO 带线程超时断言
不挂死，正常字节/mode/inode 保持），集成层逐具名点
（PersistentState 植入 tmp symlink/FIFO、engine lock
FIFO、identity 植入 tmp、soak FIFO tmp、coding log
symlink、reliability lock symlink+正常 heartbeat、
run_autonomous 迁移植入 tmp/legacy symlink、backup swap
dest symlink 受害目录不动、create_backup dest FIFO、
operational_e2e --out symlink 子进程拒绝且正常 --out
exit 0 all_pass）。
定向：round30 39 passed（0.93s）；既有
autonomous_engine/coding_agent/reliability/
eng_closeout_round2/round3 30 passed，soak_round7
4 passed，deployment 22 passed。
全量：主树有并发未提交文件（ALL.txt 等），按隔离口径在
隔离 worktree（HEAD 02ef155 + 本轮改动文件拷入）跑
`.venv/bin/python -m pytest tests validation -q`：
754 passed（821.24s，exit 0，基线 715+39）。首跑
753 passed + 1 failed：既有
test_restore_anchor_before_data_swap_and_mkstemp spy 的是
shutil.move，本轮 swap 改 os.rename 后 spy 不触发；该
测试断言的不变量（anchor 先于 data swap 落盘）未变，
spy 改为 os.rename 后定向 40 passed 并全量复跑通过
（上为复跑结果）。8824798 审计提交为 report-only，
在全量复跑后落盘，未影响代码/测试文件。

### 冻结 manifest

任务下达时 freeze_manifest.py/FROZEN_SHA256.json 正被
并发改动、原计划报告重冻结阻塞；执行中并发提交
02ef155 后二者恢复干净，本轮改动含冻结文件
（deployment/backup.py、deployment/reliability.py）且
新增 deployment/safe_io.py 进入传递闭包（未重冻结时
_drift() 实测三项：unfrozen_dependency safe_io +
backup/reliability 哈希），故按历轮流程重冻结：
48 文件，freeze_round `round30_state_config_safe_write`，
manifest SHA256
`6c7f08f699b9c3a55cef99d12c5241473e6c4b2cac80fb4d3bdc124ee40ba96f`
（取代 637e8cb5；evaluator EXPECTED_MANIFEST_SHA256
常量与 REGISTRY/matrix SHA 同步，复跑 freeze SHA 不变，
_drift() = {}，文件 SHA/常量/manifest 三方一致）。
ROUND28_MANIFEST_SHA256.txt 为该轮历史记录，未改。

### 只读状态核对

- holdout：fetch_holdout.py 本轮未运行（任务下达时正被
  并发改动，且本轮任务不需取数）；authoritative 数据
  home DATA_MANIFEST 只读计数 holdout_days_accumulated=1
  （1/13），today_et=20261230，written_new_days=[]，
  evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY，
  日文件仅 nvda_20261229_1m.csv。未看表现、未调参。
- 滑点：REAL n=0、PAPER_DEMO n=0，INSUFFICIENT_DATA，
  不称校准。
- P8：BLOCKED_HUMAN 0/100，未伪造标签。
- 真实环境五项：NOT VERIFIED，未执行。
- 密钥/隔离扫描：staged diff 无 token/secret/password/
  api_key/longbridge/broker 命中（提交前复扫）；只改本
  项目。

结论：NOT DEPLOYABLE。awaiting independent audit，
不自称 PASS。
