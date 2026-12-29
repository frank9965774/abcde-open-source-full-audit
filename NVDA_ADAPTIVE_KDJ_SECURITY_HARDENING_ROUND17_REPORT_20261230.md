# NVDA Adaptive KDJ 安全加固第十七轮报告（P3 残余）

日期：2026-12-30（北京时间）
范围：仅 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/ 本项目，改动限于
validation/holdout_evaluator.py 及配套测试/文档/冻结清单；与
NVDA V2 / 四版本 / formal executor / systemd / 正式 DB 完全
隔离；不连券商、不下单、不付费、不选参、不部署。
结论：**NOT DEPLOYABLE**。待独立审计，不自称 PASS。

## 背景

第十六轮独立审计 PASS（P3 四项范围，HEAD 9a4b5d6），新披露
P3 残余四项：(1) ENOTDIR 分类 lstat 竞态标签翻转；
(2) _acquire_anchor failures=None 时 fsync 失败静默；
(3) best-effort 披露文案；(4) 持锁后按名操作（换 lock /
硬链接 victim）。本轮逐项处置如下。

## 本轮完成

1. **P3-1 ENOTDIR lstat 翻转已根除（非仅披露）**：
   `_open_anchor_component` 改探针打开：相对钉住的父 fd 以
   `O_RDONLY|O_NOFOLLOW|O_NONBLOCK`（不带 O_DIRECTORY）打开
   anchor 组件。实测（本机 Linux）：symlink（指向目录/文件/
   断链）报 ELOOP → ValueError / BLOCKED_SYMLINKED_PATH，永不
   跟随；普通文件、fifo 非阻塞打开成功后由所开 inode 的
   fstat 判非目录 → NotADirectoryError /
   BLOCKED_ANCHOR_PATH；socket 打开报 ENXIO，同归
   BLOCKED_ANCHOR_PATH；目录打开成功且 fstat 为目录。分类
   全程不查事后 lstat（源码无 os.stat/os.lstat 调用，测试以
   禁 dir_fd stat/lstat + 源码断言双重证明），竞态换类型
   无法翻转 BLOCKED_SYMLINKED_PATH / BLOCKED_ANCHOR_PATH
   标签。目录探针 fd 本身即钉住的 dir fd（O_NONBLOCK 已用
   fcntl 清除），不按名重开，无重开竞态窗口，也就不需要
   dev+ino 比对；探针后名字被换成 symlink，dir_fd 操作仍
   落在真实目录（测试实证）。拒绝路径全部关 fd、无泄漏；
   零 claim 烧毁、planted 文件/fifo 不动、返回状态形状与
   round13-16 一致（socket 的 error 文本由 ENOTDIR 变为
   ENXIO，状态不变）。
   - **新残余如实披露**：植入设备节点现在是非阻塞打开后
     fstat 拒绝，旧 O_DIRECTORY 方式为未打开即拒绝；设备
     特异打开副作用 **NOT VERIFIED**（真实设备节点本轮未
     测）。普通文件探针打开为只读，不截断不写入。
   - 第十六轮 ENOTDIR lstat 用例按新语义更新（明示
     superseded：ENOTDIR 不再 lstat 重分类，禁 stat 仍拒绝
     为 BLOCKED_ANCHOR_PATH），非掩盖回归。
2. **P3-2 failures=None 静默已消除**：`_acquire_anchor` 的
   `failures` 改为必填 keyword-only list，创建任何东西之前
   校验：省略 → TypeError（签名无默认值）；传 None 或非
   list（如 tuple）→ TypeError 且不创建 anchor、不烧 claim。
   全部调用方已更新（生产调用方本就传 list；round5/round6
   三处测试调用补 failures=[]）。fsync 失败注入实证：失败
   必入 failures（stage anchor_claim_fsync_dir），claim 已
   烧、返回路径不变，one-shot 语义不破；已 claimed 返回
   None 且不追加失败。
3. **P3-3 best-effort 文案已修正（仅文案，语义不变）**：
   grep 全部 best-effort/lexists 相关文案，唯一实质处为
   locked-body 安全网。原 note 未说明 claim_burned /
   result_exists 的性质。现 note 与注释、模块头明示：两者
   是错误发生后 `os.path.lexists` 的最佳努力快照，不是已
   校验的 claim/result 文件（该路径上植入 symlink/fifo 也
   为 True），并发换路径/删除下可能已过期，状态选择亦随
   该快照；final sweep 未跑、下轮 entry sweep 补清；重跑
   由既有状态机重新校验真实文件。字段与状态选择未改。
4. **P3-4 持锁后按名操作本轮不根治**：持锁后换 lock 文件
   可使第二获取者成功、lock 硬链接 victim 会 flock victim
   inode（内容不动），同 uid 写权限前提；根治需全程
   dir_fd 化重大改动。模块头、`_acquire_lock` docstring、
   矩阵、REGISTRY、本报告均保持披露，**未声称已修复**，
   仍为残余。
5. 新增回归测试 `validation/test_security_round17.py`
   （+13）：全类型探针分类（目录/文件/fifo/symlink 三种/
   socket/缺失，禁 dir_fd lstat、fd 泄漏、planted 不动、
   O_NONBLOCK 清除）、探针打开时刻换 symlink/文件/fifo
   分类、mkdir 竞态植 symlink/文件/fifo 禁 lstat 分类、
   探针 fd 钉住后换名不穿越、failures 必填/None/非 list
   零创建、fsync 失败必捕获、best-effort 文案断言、残余
   披露断言、矩阵指针。竞态为确定性 monkeypatch 注入，
   不冒充真实竞态时序。
6. 重冻结：47 文件（freeze_round=
   round17_p3_probe_open_failures_required_wording），
   EXPECTED_MANIFEST_SHA256 =
   2b7784f099015b31827922a888e166ed7050830f7a3467153a8cd72f02728016
   （替代 7e897a8b…），复跑 freeze 工具 SHA 不变，
   `_drift()` 实测 `{}`。矩阵/REGISTRY 不在冻结清单内，
   更新后 drift 仍 `{}`。
7. 文档：矩阵指针更新至第十七轮（543 collected、+13 测试、
   新 manifest SHA，第十六轮段保留）；REGISTRY 新增 round17
   amendment（E1-E25/阈值/手续费 $4.20/滑点 2/5/10bp
   不变）；队列/状态/日报已追加本轮条目。

## 测试结果（原始摘要）

- 定向 round17+16+15+14+13：`68 passed in 112.38s`。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  `543 passed in 583.74s (0:09:43)`（单次完整运行，exit=0）。
- 密钥扫描：本轮 diff（8 个已改文件）+ 新测试文件 grep
  token/secret/password/api-key/私钥模式，无凭证命中。

## 未完成 / NOT VERIFIED

- holdout **0/13**，未查看任何表现；本轮未跑 fetch_holdout。
  未达 ≥13 完整日 + 主组 n≥30 前不做一次性评估。
- 滑点校准两池 **n=0**（INSUFFICIENT_DATA）；手续费
  $4.20/往返、滑点 2/5/10bp 为冻结假设，非实测。
- P8 人工标注 **BLOCKED_HUMAN 0/100**，regime 准确率未验证。
- 持锁后按名操作（换 lock / 硬链接 victim）为已披露残余，
  未根治；植入设备节点探针打开的设备特异副作用
  NOT VERIFIED。
- 真实设备节点、非 root 权限语义、真实竞态时序（注入为
  确定性模拟）、Windows 原生/WSL2、真实 VM 替换恢复、断电
  fsync 语义：**NOT VERIFIED**。
- L1-L12 不变：PASS 6 / PARTIAL 6 / FAIL 0；策略无正期望
  证据；单日回测不证明盈利。

## 结论

P3 四项中三项已处置（ENOTDIR 翻转根除、failures 静默消除、
best-effort 文案修正），一项（持锁后按名操作）保留披露未
根治，理由如上。holdout 0/13、滑点 n=0、P8 BLOCKED_HUMAN
0/100，系统 **NOT DEPLOYABLE**，待独立审计（不自称 PASS）。
本轮未 git commit，等主 Agent 独立审计后提交。

## 独立审计结果（主 Agent 追加）

独立审计 PASS（P3 四项范围），无 P0/P1/P2：审计探针 51/52
（1 项为探针预期错误，实际行为与披露一致、fail-closed），
manifest 独立重算 47/47 = 2b7784f0… drift={}，定向
round17+16 独立复跑 28 passed，全量 543 未独立复跑（如实
标注）。新 P3 残余：持锁后按名操作、设备节点探针打开副作用
NOT VERIFIED、安全网快照状态可被植入 fifo 影响（已披露）。
holdout 0/13、滑点 n=0、P8 BLOCKED_HUMAN 0/100，
NOT DEPLOYABLE 仍成立。
