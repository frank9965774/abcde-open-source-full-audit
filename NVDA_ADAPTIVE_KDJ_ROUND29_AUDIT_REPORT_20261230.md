# NVDA Adaptive KDJ Round29 独立审计报告（2026-12-30）

结论：PASS（round29 范围），无 P0/P1/P2，NOT DEPLOYABLE 维持。
开发 commit 9aed8db，前置审计 dd82568。

## 审计对象
round28 审计新 P3：固定路径 by-name 写入（p8 write_outputs、fetch_yahoo
manifest、experiment result write_text）未列入残余披露。开发声称新增
safe_write_regular_file/safe_write_text_file，三处具名 + 同类站点全修，
validation 非测试 write_text/write_bytes 清零，+15 测试，全量 707 passed，
manifest dd782cb96567d885f33012342ff7cc0b973fe63eb9fd11bd403e5edc02eea089。

## 独立证据
- 隔离 worktree @9aed8db 全量复跑 tests+validation：707 passed，exit 0，
  pytest 927.06s（墙钟 15m27.844s），与开发声称一致。
- 修复前探针（临时 worktree @dd82568，p8 write_outputs 植入
  symlink p8_label_pack.json -> victim）：无拒绝，victim 被覆写为 pack JSON。
- 修复后探针（@9aed8db，同站点 symlink/hardlink/FIFO 三植入）：
  均结构化 ValueError 拒绝、不挂死，victim 字节不变（ORIGINAL）。
- round29 定向测试 @9aed8db：16 passed；同测试文件放入修复前
  worktree 因 safe_write_regular_file 不存在 collection 失败，
  证明修复为新增实现而非改名。
- Manifest 文件 SHA256 独立重算 =
  dd782cb96567d885f33012342ff7cc0b973fe63eb9fd11bd403e5edc02eea089，
  与开发声称一致；47 条目逐文件哈希核对，仅
  validation/holdout_evaluator.py 原始哈希不同，系其
  EXPECTED_MANIFEST_SHA256 常量归零规范化（_normalized_sha256）
  的既有设计，非 drift。
- diff 与开发报告逐项一致；全仓写入 grep 残余披露与实际站点对得上。

## 残余（披露充分，不升级）
状态/配置 tmp+replace 写入、backup staging、operational_e2e 操作者
--out、同 UID ABA 换单链接普通文件、父目录 symlink、既有读面残留；
database/store.py sqlite operator 路径为 operator-named 类，同类披露口径。
均为 same-uid 前提、无泄漏/计数/闸门推进，不记新 P3 以上。

## 状态（只读核对，未看 holdout 表现未调参）
holdout 1/13；滑点 REAL/PAPER_DEMO n=0 INSUFFICIENT_DATA；
P8 BLOCKED_HUMAN 0/100；real-env five NOT VERIFIED；NOT DEPLOYABLE。

## 并发披露
审计期间主仓工作区被另一并发进程（round28 相关）改动多文件。
为避免覆盖/误提交，本审计仅提交本报告文件；队列/状态/日报的
round29 审计条目待并发进程收尾后由下一轮补记，不冒充已更新。
三个既有 dirty 文件未触碰未提交。
