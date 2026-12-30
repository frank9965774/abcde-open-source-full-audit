# NVDA Adaptive KDJ 第28轮开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

基线：HEAD `2b3a7c8`（第27轮续作独立审计 PASS，681 tests，
冻结 manifest
`55440453a540216f2d2b1d8afc308b09f2f750c48093a68d53e8ba5433fb6a64`），
holdout 1/13，滑点 n=0，P8 BLOCKED_HUMAN 0/100，
NOT DEPLOYABLE。三脏文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md` 未跟踪、
`docs/label_replacement_record.md` 未跟踪）原样未碰、未提交。
隔离：只改本项目；不碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB，不连券商、不下单、不真钱、不付费。

## 本轮任务：第27轮续作审计新 P3（holdout_guard FIFO 挂死）

`validation/holdout_guard.py` 的 `_holdout_content_hashes`
（防未来泄漏的内容哈希面）此前按名 `p.read_text()` 扫描
候选 holdout 目录：规范日名植入 FIFO 时无限阻塞，guarded
计算入口随之挂死。fail-closed（不泄漏、不计数、不推进
>=13 门），触发需同 UID 植入。

### 修复前复现（临时目录合成探针，带 timeout，未看真实 holdout 表现）

- 临时 holdout 目录植入 `nvda_20261229_1m.csv` FIFO，
  `timeout 5` 调用 `_holdout_content_hashes()`：exit 124
  超时挂死复现（与审计探针 3 秒未返回一致）。
- 同探针其余植入修复前：normal 计入哈希集 1、symlink
  跟随计入 1、硬链接计入 1、目录跳过 0、BOM 计入 1。

### 修复（真实编码）

1. `validation/holdout_guard.py` 新增
   `safe_read_regular_file(path, require_single_link=True)`
   与 `safe_read_regular_file_or_raise`：参照既有
   `read_day_file_no_symlink` 安全读模式——lstat 普通文件
   检查（symlink/FIFO/目录/设备不打开即拒绝，不挂死）、
   `O_RDONLY|O_NOFOLLOW|O_NONBLOCK` 打开、fstat 打开 inode
   普通文件 + `st_nlink==1`（可关）+ 目录项 (dev, ino)
   身份一致、读后目录项仍指向同一 inode；结构化返回
   `(raw, identity, None)` 或 `(None, None, reason)`。
2. `_holdout_content_hashes` 改走安全单次读取（单链接
   要求）：FIFO/目录/symlink/硬链接结构化拒绝（不入哈希
   集、guarded 入口正常推进；日期/时间戳检查仍按标签
   拒绝 post-cutoff 数据），不再按名 `read_text`、不跟随
   链接。正常单链接日文件哈希与修复前逐字节一致；BOM
   日文件仍入哈希集（guard 刻意严于计数面：计数面拒绝
   的 BOM 日，其 bars 仍不能换标签绕过）。缓存键加入
   (st_dev, st_ino)：同尺寸同 mtime 换 inode 替换强制
   重读（修复前旧哈希残留）；同 inode 原地改写且恢复
   尺寸/mtime_ns 仍可残留旧哈希（同 UID 前提，披露）。
   缓存超 4096 条清空，防植入膨胀。
3. 修复后探针：FIFO 立即返回空集（0.0s，exit 0）、
   normal 1、symlink 0、硬链接 0、目录 0、BOM 1。

### 同类扫描（by-name read_text/open 读可植入路径）

已同类修复（扫描/glob/积累/守卫相邻面，植入不挂死、
不跟随、结构化拒绝或 fail-loud）：

- `validation/fetch_holdout.py`：先前 `DATA_MANIFEST.json`
  按名 `read_text`（FIFO 挂死积累、symlink 跟随）改安全
  单次读取，拒绝/损坏仍改名保留 `DATA_MANIFEST.corrupt.json`
  并披露；三处 tmp 写入（日文件 tmp、manifest tmp、
  `_migrate_legacy` tmp）改 `_write_tmp_no_follow`——
  FIFO/symlink/硬链接 tmp 名只删名重建（不碰目标/另一
  链接名）、陈旧单链接普通 tmp 经 fstat 证明后才截断、
  `O_NOFOLLOW|O_NONBLOCK` 打开不挂死（修复前 symlink
  tmp 覆写目标、硬链接 tmp 截断 victim、FIFO tmp 挂死）。
- `validation/multiday.py` `load_day`（glob 喂入的研究
  入口，guard 前读取）：安全单次读取（硬链接允许，字节
  即内容），FIFO/symlink/目录抛 ValueError 不挂死。
- 实验 provenance glob 哈希五处（signal_quality /
  low_reversal / kdj_macd_momentum / signal_purification /
  unified_signal_groups 的 validation/data{,_extra} 扫描）：
  安全读取， 非普通文件 fail-loud，不静默跳过改哈希。
- `validation/p4_p10.py` p10 隔离扫描 rglob `*.py`：
  安全读取，非普通文件记 loud hit（verdict FAIL），
  不挂死、不跟随、不静默跳过。
- `validation/fetch_yahoo_1m.py`：`quality`/`cross_source`
  安全读取；`write_days` 改 lexists 跳过 + `O_EXCL|
  O_NOFOLLOW` 创建（修复前悬空 symlink 读作不存在、
  write_text 跟随创建目标，绕过 never-overwrite）。
- `validation/slippage_calibration.py` `load_jsonl` 与
  main 输入哈希：安全单次读取、哈希取自同一字节。
- `validation/holdout_evaluator.py` by-name E23 分支：
  安全单次读取（单链接，与 pinned 分支对齐）+ 哈希取自
  解析的同一字节（修复前 load_jsonl+read_bytes 两次按名
  读、symlink 预检竞态、FIFO 挂死、哈希可与解析字节
  不一致）。
- `validation/p8_label_pack.py` / `p8_label_html.py`：
  源 CSV、源 SHA 核对、pack/labels 读取改安全读取
  （源文件非普通记校验错误，不挂死）。

如实披露残留（本轮未改，理由与前提）：

- 操作者显式命名路径：`market_data/bars.py`
  `load_history_csv(path)`、`deployment/fingerprint.py`
  csv 路径、`autonomous_engine/coding_agent.py`
  failure_file——显式传 FIFO 挂死属普通 Unix 语义，
  路径由操作者本人指定，非扫描植入面。
- 状态/配置固定路径：`monitoring/soak.py` state、
  `autonomous_engine/engine.py` PersistentState、
  `deployment/identity.py` identity、
  `deployment/authoritative_home.py` 仓库 config——
  植入需写状态/配置目录（同 UID 已可直接改状态本身），
  FIFO 植入可挂死启动；属既有同 UID 信任前提。
- 扫描后按名读竞态：`deployment/backup.py` `_collect`
  （symlink 拒绝、FIFO 经 is_file 跳过不挂死；分类与
  read_bytes 间换 FIFO 的竞态残留）、
  `deployment/logrotate.py`（lstat 分类普通文件后按名
  open；同类换名竞态残留）——真实时序 NOT VERIFIED。
- evaluator 未钉住分支 claim/result 按名读
  （`_read_claim` dir_fd=None、`_sync_result_written`
  result read_bytes）：既有披露的 best-effort/未钉住
  类，FIFO 植入可挂死该分支；pinned 主路径不受影响。
- 仓库代码/配置自读（`__file__`、FROZEN manifest、
  protocol/criteria/drift）：仓库写权限前提，既有披露。
- 同 UID ABA 换名再换回、原地改写：任何按名检查拦不
  住，既有披露，真实环境 NOT VERIFIED。

## 测试

- 新增 `validation/test_security_round28.py` 10 项：
  guard FIFO 不挂死结构化拒绝 + guarded 入口推进、正常
  日哈希不变 + 换标签内容哈希拒绝、symlink/硬链接/目录
  拒绝而 BOM 保留、缓存键 inode（同尺寸同 mtime 换
  inode 重读）、safe_read 各拒绝与单链接开关、fetch
  manifest FIFO + tmp symlink（victim 不变、FIFO 改名
  保留）、`_write_tmp_no_follow` 四种植入、load_day/
  load_jsonl FIFO 拒绝、evaluator by-name E23 FIFO 拒绝、
  fetch_yahoo 悬空 symlink 不跟随 + quality FIFO 拒绝。
  FIFO 用例带线程 timeout 探针，回归时失败而非挂死套件。
- 定向：round28 10 passed（0.34s）；round27+hardlink+
  round26+multiday+p4_p10 31 passed（10.17s）。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  691 passed（654.07s，exit 0，基线 681+10）。

## 冻结 manifest

重冻结 47 文件 manifest SHA256
`71e36ad4e333aacd0a17f8dc7776a1d97f8020b70934c3d35610dce38ba21dc2`
drift={}（取代 55440453；freeze_round
round28_guard_fifo_safe_read_p3；evaluator
EXPECTED_MANIFEST_SHA256 同步后复跑 SHA 不变；
REGISTRY/验收矩阵 SHA 同步）。本轮改动的冻结文件：
holdout_guard、fetch_holdout、fetch_yahoo_1m、multiday、
p4_p10、slippage_calibration、holdout_evaluator、
signal_quality/low_reversal/kdj_macd/signal_purification/
unified_signal_groups、freeze_manifest（freeze_round）。

## 密钥/隔离扫描

diff 扫描无密钥/Token/密码（唯一命中 p4_p10 隔离扫描的
forbidden 关键词表本身）；只改本项目文件；三脏文件未碰。

## holdout 积累（正常路径，只落盘计数）

`.venv/bin/python -m validation.fetch_holdout` 实跑 exit 0：
today_et=20261230，written_new_days=[]，
holdout_days_accumulated=1（1/13）。20261228 cutoff 跳过、
20261229 已积累不覆盖、20261230 当前 ET 日未结束不写。
未看策略表现、未调参、未看 OHLC 统计。

## 状态与残余风险

holdout 1/13（只读计数，未看表现、未调参）；滑点 n=0
INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；真实环境
五项 NOT VERIFIED 未执行；NOT DEPLOYABLE。开发方不自称
审计 PASS，待独立审计。残余：同 UID ABA/原地改写、
缓存同 inode 原地改写恢复 mtime 残留、上述披露的
状态/配置/显式路径/扫描竞态/未钉住分支 FIFO 面、
真实竞态时序/Windows/VM/断电 NOT VERIFIED。
