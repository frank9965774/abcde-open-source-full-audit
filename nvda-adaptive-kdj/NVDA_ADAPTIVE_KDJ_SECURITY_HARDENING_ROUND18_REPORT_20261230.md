# NVDA Adaptive KDJ 安全加固第十八轮报告（P3 残余(1)）

日期：2026-12-30（北京时间）
范围：仅 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/ 本项目，改动限于
validation/holdout_evaluator.py 及配套测试/文档/冻结清单；与
NVDA V2 / 四版本 / formal executor / systemd / 正式 DB 完全
隔离；不连券商、不下单、不付费、不选参、不部署。
结论：**NOT DEPLOYABLE**。待独立审计，不自称 PASS。

## 背景

第十七轮独立审计 PASS（P3 范围，HEAD ce9fc00），新披露 P3
残余：(1) 持锁后按名操作未钉住目录 fd；(2) 设备节点探针打开
副作用 NOT VERIFIED；(3) 安全网快照状态可被植入 fifo 影响
（已披露）。本轮根治/实质缩小残余(1)：holdout 布局为两个
目录——holdout 目录（result/claim/result tmp/day CSV）与
anchor 目录（lock/anchor claim），两者均在持锁后钉住。

## 本轮完成

1. **持锁后 claim/anchor/result/tmp 操作全改 dir_fd 相对**：
   - anchor 目录 fd 随锁获取返回并持有整个 locked 评估
     （`_acquire_lock_pinned`；`_acquire_lock` 保留旧签名供
     直接调用方）；holdout 目录在持 flock 后、入口清扫前以
     逐级探针打开钉住（`_pin_existing_dir`，不创建；缺失/
     非目录钉为 None，入口清扫按名报告并 fail-closed，状态
     不变；竞态换入 symlink 结构化 BLOCKED_SYMLINKED_PATH）。
     holdout 目录入口缺失时，claim 前以钉住方式创建
     （`_open_anchor_dir_fd`），不再 mkdir 按名。
   - 以下操作全部相对已钉住 fd（dir_fd + O_NOFOLLOW）：
     anchor claim O_EXCL 创建、in-dir claim O_EXCL 创建、
     claim 状态原子写（tmp 创建/rename/unlink）、result tmp
     创建（自研 `_create_tmp_excl`：O_CREAT|O_EXCL|O_NOFOLLOW
     0600，替代无 dir_fd 形式的 tempfile.mkstemp）、result
     link（src/dst dir_fd）、result tmp unlink、入口/终扫
     清扫（listdir/lstat/unlink）、全部目录 fsync、claim/result
     存在性与读取（O_NOFOLLOW + fstat 普通文件校验，植入
     fifo/symlink 拒绝不阻塞不跟随）、安全网快照（钉住 fd
     相对 stat）。
   - 持锁后把 holdout/anchor 目录改名换 symlink 指向 victim
     目录、或换另一真实目录，写入/删除只落钉住 inode 或
     结构化拒绝，victim 零写入零删除（确定性竞态注入实证，
     见下）。one-shot/claim/resume 语义、结构化 BLOCKED
     返回、tmp_cleanup 披露不变；fd 不泄漏（测试断言）。
   - 旧测试注入点随机制更新（hook 签名加 dir_fd、unlink
     注入改 os.unlink、result tmp 注入改 os.open），断言
     不变；第十六轮 anchor-swap 用例预期按新语义更新并明示
     superseded：fsync 钉住后成功、评估在真实目录完成
     一次，victim 不动（旧预期 BLOCKED_CLAIM_DURABILITY）。
2. **残余如实披露，未根治部分不声称已根治**：
   - 持锁后换 lock 文件仍可使第二获取者锁新 inode；lock
     硬链接 victim 仍 flock victim inode（内容不动）。同
     uid 前提。lock 文件身份持锁后未再校验。
   - 输入读取仍按名：complete_days 的 day CSV、load_day、
     E23 记录、drift manifest 在 claim 前按名读取；目录在
     钉住前/输入读取期间被换，读到的是换入内容（其 SHA
     写入 claim 记录），但钉住后写入无法被重定向。
   - 安全网 claim_burned/result_exists 仍 best-effort 快照
     （改钉住 fd 相对 stat，仍非已校验文件、可能过期）。
   - 设备节点探针打开副作用仍 NOT VERIFIED（残余(2)未动）。
   - 真实竞态时序 NOT VERIFIED（确定性注入只证明注入点
     交错下行为）；Windows/原生、真实 VM/断电 NOT VERIFIED。
3. **新增测试** validation/test_security_round18.py 10 项：
   COMPUTING 后双目录换 symlink、claim 前双目录换 symlink、
   换真实目录、入口清扫只删钉住目录、claim 名换 symlink
   不跟随、result 名植入 symlink 结构化拒绝、清扫/tmp
   单元级钉住、正常路径回归+one-shot、残余披露断言、矩阵
   指针。victim 内预置 sentinel + 同名 stale tmp，断言零
   写入零删除；fd 计数不变。
4. **重冻结**：47 文件，manifest SHA256
   1e7ffb279a88c1f4a557ed62b2b263987104f0fd679c2b635eb3c152523d9d05
   （替代 2b7784f0…；freeze_round 改
   round18_p3_post_lock_dir_fd_pinning），复跑 freeze SHA
   不变，drift={} 实测。

## 测试结果（开发方实跑）

- 定向 round18+17+16+evaluator：首跑 41 passed、3 failed
  （均为本轮新测试注入点/预期错误：claim 前注入点过早致
  输入按名读失败、入口清扫注入点在钉住前、result symlink
  重跑状态预期）；修正注入点/预期后 round18 单跑
  10 passed（55.54s）。定向合计 44 项。
- 全量 tests+validation：首跑 550 passed、3 failed
  （757.10s；link_then_kill 注入签名未跟随 dir_fd kwargs、
  REGISTRY 未含新 manifest SHA）；修正后失败 3 项定向复跑
  8 passed（93.89s，含参数化展开），全量复跑
  **553 passed（757.02s）**。

## 状态

holdout 0/13 未查看表现（本轮未实跑 fetch，未查看任何
holdout 表现），滑点 n=0，P8 BLOCKED_HUMAN 0/100，
NOT DEPLOYABLE，不选参不部署无订单。待独立审计，不自称
PASS；不打最终冻结 tag。
