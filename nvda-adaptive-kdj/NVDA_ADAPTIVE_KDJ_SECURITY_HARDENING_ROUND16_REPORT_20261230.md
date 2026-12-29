# NVDA Adaptive KDJ 安全加固第十六轮报告（P3 残余）

日期：2026-12-30（北京时间）
范围：仅 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/ 本项目，改动限于
validation/holdout_evaluator.py 及配套测试/文档/冻结清单；与
NVDA V2 / 四版本 / formal executor / systemd / 正式 DB 完全
隔离；不连券商、不下单、不付费、不选参、不部署。
结论：**NOT DEPLOYABLE**。待独立审计，不自称 PASS。

## 背景

第十五轮独立审计 PASS（P2-8 范围，HEAD a3ec14b），新残余
P3 四项：(1) mkdir 竞态分类不准；(2) 错误分类 lstat 本身
竞态可翻转；(3) 持锁后按名操作（其中 claim 写入后目录换
symlink 时 `_fsync_dir` 未捕获抛 ENOTDIR、结构化返回丢失为
真实缺陷）；(4) 文案小瑕。本轮逐项处置如下。

## 本轮完成

1. **P3-3（重点，真实缺陷）已修复**：
   - 新增 `_fsync_dir_captured`（沿用 round13
     post_link_fsync_dir 捕获模式）。claim 路径四处目录 fsync
     全部捕获：anchor claim（`_acquire_anchor` 新增 failures
     出参）、in-dir claim、COMPUTING 状态写、RESULT_WRITTEN
     意图写（后两处经 `_atomic_write_json` 返回 failure dict，
     replace 已落盘才捕获，replace 前失败仍抛 OSError 由安全
     网收敛）。任一失败即以 `BLOCKED_CLAIM_DURABILITY` +
     `durability_failures` 结构化停机，不再继续按名写入可能
     已被换成 symlink 的目录；claim 已烧，重跑走既有
     crash-window 语义（CLAIMED/COMPUTING 匹配可 resume、
     RESULT_WRITTEN 拒绝、symlink 路径
     BLOCKED_SYMLINKED_PATH），one-shot 不破。
   - 同类未捕获 OSError 核查范围：locked body 全部按名操作
     （directory.mkdir、claim open/write/file-fsync、result
     tmp mkstemp/write、os.link 非 FileExists、complete_days/
     load_day 读、_sync_result_written 读/mkdir/replace）。
     处置：`_evaluate_locked` 安全网捕获逃逸的 OSError，收敛
     为结构化 `BLOCKED_IO_ERROR`（result 已存在时
     `ALREADY_EVALUATED_REFUSED`），披露 claim_burned /
     result_exists（lexists 最佳努力）与 entry sweep 报告，
     明示 final sweep 未跑、下轮 entry sweep 补清；
     result 已存在路径的 sync fsync/read 失败单独披露入
     durability_failures。清扫内 fsync/unlink/lstat/iterdir
     原已逐条捕获（round12），post-link fsync 原已捕获
     （round13，本轮改走同一 helper，stage/name/error 形状
     不变）。未发现其他会丢失结构化返回的未捕获路径。
   - **保留披露未根治**：持锁后换 lock 文件可使第二获取者
     成功、lock 硬链接 victim 会 flock victim inode（内容不
     动），同 uid 写权限前提；根治需全程 dir_fd 化，属重大
     改动。代码 docstring（模块头 + `_acquire_lock`）、矩阵、
     REGISTRY、本报告均保持披露，未声称已修复。
2. **P3-1 已修复**：`_open_anchor_dir_fd` 的 mkdir 竞态
   retry-open 与 mkdir 后 open 改走同一分类包装
   `_open_anchor_component`：竞态植 symlink 或 mkdir 后换
   symlink → ValueError / BLOCKED_SYMLINKED_PATH；文件/fifo
   → BLOCKED_ANCHOR_PATH。fail-closed、零 claim 性质不变。
3. **P3-2 已改（errno 优先）**：ELOOP 直接判 symlink，
   不查 lstat，竞态无法翻转（lock open 原已如此，anchor
   组件本轮对齐）。Linux 上 O_DIRECTORY|O_NOFOLLOW 对
   symlink 报 ENOTDIR，与文件/fifo 同码，仍需 dir_fd lstat
   区分；该 lstat 自身竞态仍可双向翻转标签，但两种都拒绝、
   无穿越，fail-closed 未为分类准确让步。此残余如实保留。
4. **P3-4 文案已修正**：grep 全部相关文案——
   BLOCKED_ANCHOR_PATH note 与 `_acquire_lock` /
   `_evaluate_core` 注释由「nothing created」改为缺失 anchor
   组件可能已创建（planted 文件/tmp 不动、claim 不烧）；
   `_open_anchor_dir_fd` docstring「fails with ELOOP」改
   ENOTDIR（not ELOOP）并删除「zero-creation property kept」
   不实表述；模块头 round14 段同步修正。剩余两处
   「nothing created」为平台不支持与路径重定向拒绝，均为
   任何创建之前，表述准确，保留。
5. 新增回归测试 `validation/test_security_round16.py`
   （+15）：mkdir 竞态植 symlink/文件/fifo 分类、mkdir 后换
   symlink、ELOOP 不查 lstat（lstat 被禁仍分类）、ENOTDIR
   双向 lstat 分类、claim 后 anchor 目录换 symlink 结构化
   返回 + evil 零写入 + 重跑拒绝 + 恢复后 resume 一次性、
   in-dir/COMPUTING/RESULT_WRITTEN 三处 fsync 失败停机与
   重跑语义、非 fsync 按名 OSError 安全网、result 已存在
   sync fsync 披露、_atomic_write_json 返回值、文案/残余
   披露断言、矩阵指针。竞态为确定性 monkeypatch 注入，
   不冒充真实竞态时序。
6. 重冻结：47 文件（freeze_round=
   round16_p3_residuals_claim_fsync_classification），
   EXPECTED_MANIFEST_SHA256 =
   7e897a8bcde3b51727169ae4674d9e88ce680907c60580b5a1c9ab1c6bbdd60b
   （替代 8bec07b7…），复跑 freeze 工具 SHA 不变，
   `_drift()` 实测 `{}`。矩阵/REGISTRY 不在冻结清单内，
   更新后 drift 仍 `{}`。
7. 文档：矩阵指针更新至第十六轮（530 collected、+15 测试、
   新 manifest SHA，第十五轮段保留）；REGISTRY 新增 round16
   amendment（E1-E25/阈值/手续费 $4.20/滑点 2/5/10bp
   不变）；队列/状态/日报已追加本轮条目。

## 测试结果（原始摘要）

- 定向 round16+15+14+13：矩阵指针更新前
  `51 passed, 4 deselected in 104.00s`（deselected 为四轮
  矩阵指针测试），文档更新后矩阵指针
  `4 passed, 51 deselected in 0.27s`，合计 55 项全过。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  `530 passed in 573.32s (0:09:33)`（单次完整运行；此前一次
  全量运行因服务重启中断、结果未知，已如实弃用并完整重跑，
  上为重跑结果）。
- 密钥扫描：本轮 diff + 新测试文件 grep
  token/secret/password/api-key/私钥，无凭证命中（唯一
  token 字样为既有队列行对 tmp 命名 token 的描述，非凭证）。

## 未完成 / NOT VERIFIED

- holdout **0/13**（主 Agent 本轮实跑），未查看任何表现；
  本轮未跑 fetch_holdout。未达 ≥13 完整日 + 主组 n≥30 前
  不做一次性评估。
- 滑点校准两池 **n=0**（INSUFFICIENT_DATA）；手续费
  $4.20/往返、滑点 2/5/10bp 为冻结假设，非实测。
- P8 人工标注 **BLOCKED_HUMAN 0/100**，regime 准确率未验证。
- ENOTDIR 分类 lstat 竞态翻转、持锁后按名操作（换 lock /
  硬链接 victim）为已披露残余，未根治。
- 真实设备节点、非 root 权限语义、真实竞态时序（注入为
  确定性模拟）、Windows 原生/WSL2、真实 VM 替换恢复、断电
  fsync 语义：**NOT VERIFIED**。
- L1-L12 不变：PASS 6 / PARTIAL 6 / FAIL 0；策略无正期望
  证据；单日回测不证明盈利。

## 结论

P3 四项中三项已修复、一项（P3-2 的 ENOTDIR lstat 翻转与
P3-3 的持锁后按名操作类）保留披露未根治，理由如上。
holdout 0/13、滑点 n=0、P8 BLOCKED_HUMAN 0/100，系统
**NOT DEPLOYABLE**，待独立审计（不自称 PASS）。

## 独立审计（2026-12-30，只读子 Agent）

结论 **PASS（P3 四项范围）**，无 P0/P1/P2。审计方自写探针 32/32 有效通过（claim 后换 symlink 结构化停机+resume/one-shot 不破、四处 fsync 停机两侧、mkdir 竞态分类、ELOOP 不查 lstat、安全网 claim_burned/result_exists 披露真实）；manifest 独立重算 47/47 = 7e897a8b，drift={}；定向 round16+15 复跑 25 passed；全量 530 未独立复跑（如实标注）。新 P3 残余（已披露）：ENOTDIR 标签翻转、持锁后按名操作、best-effort 披露文案、_acquire_anchor failures=None 静默。holdout 0/13、滑点 n=0、P8 BLOCKED_HUMAN 0/100，**NOT DEPLOYABLE**。
