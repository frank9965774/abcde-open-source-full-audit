# NVDA Adaptive KDJ 第27轮开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

基线：HEAD `f95f22f`（第26轮独立审计 PASS），665 tests，
冻结 manifest
`2cc593e89079cf3027cde8923b5f6ba94e5aec7d8ecb789786463cc4d7489e4c`，
holdout 1/13，滑点 n=0，P8 BLOCKED_HUMAN 0/100，
NOT DEPLOYABLE。三脏文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md` 未跟踪、
`docs/label_replacement_record.md` 未跟踪）原样未碰、未提交。
隔离：只改本项目；不碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB，不连券商、不下单、不真钱、不付费。

## holdout 积累（正常路径，只落盘计数）

`.venv/bin/python -m validation.fetch_holdout` 实跑 exit 0：
today_et=20261230，written_new_days=[]，
holdout_days_accumulated=1（1/13）。20261228 cutoff 跳过、
20261229 已积累不覆盖、20261230 当前 ET 日未结束不写
（正常）。未看策略表现、未调参、未看 OHLC 统计。

## 本轮任务：第26轮审计新 P3 两项（fail-closed 结构化拒绝）

### 修复前复现（合成探针，未看真实 holdout 表现）

- `day_row([], "20261230")` / `day_row({}, ...)` 抛
  `TypeError: unhashable type`（`early = stamp in
  NYSE_EARLY_CLOSE` 未守卫）。bytes/int/None/float/tuple
  戳修复前已结构化拒绝；expected_times/parse_canonical_stamp/
  is_complete_day/canonical_day_stamp/complete_days/
  build_table/holdout_status 对不可哈希/非 str 戳修复前
  均不抛错（短路/类型守卫）。
- 无效 UTF-8 规范日文件 `nvda_20261229_1m.csv`
  （含 0xFF 0xFE）：build_table 与 sigpurify holdout_status
  抛 UnicodeDecodeError；evaluator complete_days 已是
  结构化拒绝（[]）。fetch main DATA_MANIFEST 重数同类
  `p.read_text()` 同样会抛（顺查发现）。
- 顺查同类：超大 CSV 字段（200000 字节）使 build_table 与
  evaluator complete_days 抛 csv.Error（field larger than
  field limit）；sigpurify 按行切分不抛、计 0。BOM/NUL
  日文件三面均不计数不抛错（修复前已然）。

### 修复（真实编码）

1. `validation/holdout_integrity.py`：day_row 的 early-close
   集成员守卫 `dt is not None and stamp in NYSE_EARLY_CLOSE`，
   不可哈希戳走结构化拒绝（complete_counted=False +
   invalid_or_noncanonical_day_stamp），不抛 TypeError。
   `_read_day_file_no_symlink`/`_on_disk_times` 对
   UnicodeDecodeError/csv.Error 结构化拒绝（空标签、
   SHA 仍披露、日不计数）；真实 IO 错误仍按既有语义
   返回 None，不被掩盖。
2. `validation/sigpurify_p1_fixes.py` holdout_status：
   单次 read_bytes 后 strict 解码，无效 UTF-8 列为
   incomplete（bars=0、complete=False、SHA 披露），
   不计数、不推进 >=13 门；IO 错误仍传播。SHA 改用
   同一字节计算。
3. `validation/fetch_holdout.py` main 重数：同类解码守卫，
   无效 UTF-8 入 skipped 披露（invalid UTF-8 day file,
   not counted），积累不崩溃。
4. `validation/holdout_evaluator.py` complete_days：
   csv.Error 与 UnicodeDecodeError 同等结构化拒绝
   （跳过该日）。

正常文件计数语义不变（合成真实日仍四面各计 1，
无效文件不阻挡真实日计数，测试覆盖）。

## 测试

- 新增 `validation/test_security_round27.py` +6 测试：
  不可哈希/非 str 戳全入口矩阵、无效 UTF-8 四面拒绝、
  无效文件不阻挡真实日、超大 CSV 字段、BOM/NUL。
- 定向：round27+round26 共 15 passed（0.74s）。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  **671 passed（825.08s，exit 0，基线 665+6）**。
  （任务 body 写 tests -q，沿用历轮 tests+validation
  口径，特此注明。）

## 冻结 manifest

改动触及冻结清单内文件（fetch_holdout、sigpurify_p1_fixes、
holdout_evaluator、freeze_manifest），按历轮流程重冻结：
freeze_round=`round27_unhashable_stamp_invalid_utf8_p3`，
47 文件 manifest SHA256
`3c66a8df13e226a205cd895118c911af4241d1aa06859217ad38f7c906c2f3fa`
（取代 2cc593e8），EXPECTED_MANIFEST_SHA256 同步后重跑
freeze SHA 不变，`_drift()` 复核 **drift={}**，
experiments/REGISTRY.md 与 docs/L1_L12_ACCEPTANCE_MATRIX.md
SHA 同步。holdout_integrity.py 不在冻结清单内。

## 密钥/隔离扫描

本轮 diff（不含三脏文件）扫描
api_key/secret/token/password/private key/longbridge/
formal/executor/supervisor/systemd/place_order 等关键词：
无命中。无占位/假实现、无未来函数、无 V2/formal 接线。

## 状态与残余风险

- holdout 1/13（>=13 门未达，继续积累）；滑点 n=0
  INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100。
- 真实环境五项 NOT VERIFIED，未执行。
- 策略有效性 NOT VERIFIED；单日/合成测试不证明盈利。
- NOT DEPLOYABLE。开发方不自称审计 PASS，待独立审计。

## 硬链接续作（同日，叠加于开发提交 0248fa1，待独立审计）

任务补充范围：硬链接残余研究与安全实现。修复前复现
（合成数据，HEAD 0248fa1）：完整日 inode 硬链接到第二个
规范日名 `nvda_20261230_1m.csv` 后，build_table 计
`['20261229','20261230']`、sigpurify 计 2（evaluator 因
time_key 不一致计 1，闸门 fail-safe）；外部文件硬链接为
规范日名时 sigpurify 与 evaluator 均计 1。

修复（真实编码）：

1. `validation/fetch_holdout.py` 新增单一安全读取
   `read_day_file_no_symlink(path)`：lstat 拒 symlink/
   非普通/硬链接（st_nlink!=1）；O_NOFOLLOW|O_NONBLOCK
   打开；fstat 打开 inode 须普通文件、st_nlink==1 且
   (st_dev, st_ino) 与目录项 lstat 一致（check/open 间
   替换拒绝）；读后目录项仍须命名同一 inode 且
   st_nlink==1（读中替换/加链接拒绝）。拒绝返回
   (None, None, reason)，调用方披露文件名+原因、不计数。
   `is_regular_file_no_symlink` 同步要求 st_nlink==1。
2. 四计数面统一走安全读取 + 同一 inode 一次扫描不以两个
   日名重复计数：fetch DATA_MANIFEST 重数（quality/SHA
   改用同一字节计算，原 quality(p)+read_bytes 两次按名
   重读消除；time_key 畸形结构化拒绝不崩积累）、
   sigpurify holdout_status（拒绝项带 reason）、
   holdout_integrity build_table（行带 file +
   file_refusal_reason；删无调用的按名读死代码
   _on_disk_times；_shape 非 str/不可哈希标签不抛
   TypeError）、holdout_evaluator complete_days（按名
   路径改安全读取；pinned-fd 路径 _read_bytes_at_id
   fstat 拒 st_nlink!=1 并校验读后目录项 identity，
   claim/result/E23/日线重读同享；pinned symlink 仍
   _SymlinkedInputError BLOCKED 语义不变）。
3. `_migrate_legacy` 改安全读取：硬链接 legacy 不洗白
   入数据家。

前提与残余（明确披露，不声称根治）：真实积累日文件由
fetch 一次写入（tmp+原子 replace），st_nlink==1；运维
备份若硬链接日文件（如 rsync --link-dest）将被
fail-closed 拒绝，须换真实副本恢复——披露不静默计数。
同 UID 攻击者读窗口内换名再换回（ABA）、或直接原地
改写真实文件，任何按名检查都拦不住，属既有同 UID
信任前提独立风险，真实环境时序 NOT VERIFIED。复制
（不同 inode 同内容）不在本项范围，evaluator
time_key/OHLC/退化校验仍把关。

测试：新增 `validation/test_security_round27_hardlink.py`
+9（正常单链接四面计 1、双日名硬链接四面计 0+原因、
外部硬链接含 pinned-fd 计 0、symlink/FIFO/目录拒绝
不阻塞且 pinned symlink 仍抛、lstat/open 间替换拒绝、
读中替换拒绝、同 inode 扫描去重、legacy 不洗白、
time_key 畸形拒绝）。定向 round27+round26+hardlink
24 passed；evaluator/audit9/round7/round8/sigpurify/
hardlink 70 passed（419.83s，与审计全量并发争 CPU）。
真实 holdout 只读计数仍 1/13（真实日未误伤）。

重冻结：freeze_round=
`round27_unhashable_stamp_invalid_utf8_hardlink_p3`，
47 文件 manifest SHA256
`55440453a540216f2d2b1d8afc308b09f2f750c48093a68d53e8ba5433fb6a64`
（取代 3c66a8df），EXPECTED 同步后重跑 freeze SHA
不变，`_drift()` drift={}，registry/matrix 同步。
续作全量 `.venv/bin/python -m pytest tests validation -q`**681 passed（820.04s，exit 0，基线 671+9 硬链接+1 BOM/NUL/超大字段）**。

续作期间第27轮独立审计 781ca1d 对 0248fa1 范围 PASS，
并提出新 P3（full-shape BOM/超大字段 sigpurify 多计 1、
fetch quality() 未捕获 KeyError/csv.Error、NUL 计入
integrity/sigpurify/fetch；evaluator 闸门全拒 fail-safe）。
本续作同类一并修复：fetch 重数改 csv 单次解析（quality
同字节、畸形拒绝），sigpurify 改 csv 解析标签，安全
读取层统一拒绝 BOM/NUL 日文件；full-shape BOM/NUL/
超大字段四面计 0（新增测试）。续作整体仍待独立审计，
不自称 PASS。
