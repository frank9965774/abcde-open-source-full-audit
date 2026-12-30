# 安全发现与整改报告 Round31（2026-12-30，开发方，待独立审计）

基线 HEAD ca020a8（round28 P2-fix 复审 PASS 767，
manifest ff1eed81… drift={}）。隔离：只改本项目，不连
券商、不下单、不部署、不解除安全门。NOT DEPLOYABLE，
真实环境五项 NOT VERIFIED。

## 发现与分级

- P0/P1/P2：无新增。
- P3（ca020a8 复审新发现，本轮修复，待复审确认）：
  P8 双质量门畸形 CSV 非结构化——超大字段 csv.Error
  双门同崩 CLI traceback；行尾多余字段 restkey 静默
  忽略判 LABELED/READY。fail-closed 但不结构化。
- P3（round30 审计残余，本轮处理）：create_backup dest
  resolve dangling symlink 在植入目标创建归档；atomic
  新文件 mode 固定 0o644 覆盖严格 umask；parent-symlink
  ABA 可使 atomic publish 失败/残留 tmp（植入 tmp 名时
  理论可发布植入项）。
- P3（本轮探针同类发现并修复）：NUL 字节在标签 CSV
  计 LABELED；非法 UTF-8 双 CLI traceback；append 无
  写后目录项校验（ABA 换名静默成功）；holdout 内容
  哈希缓存同 inode/同尺寸/同 mtime 原地改写 stale。

## 整改（证据：修复前/后探针 + 入仓回归 12 测试）

1. 共享核心 audit_label_rows：csv.Error 捕获转结构化
   BLOCKED_HUMAN（labeled=0、errors 明示、双门逐字
   一致）；restkey 尾字段行 invalid 不计数；NUL/孤代理
   结构化拒绝。具名额外列维持 superset 容忍（既有契约）。
2. 双审计 CLI：非法 UTF-8/缺失/植入/坏 pack JSON 结构化
   BLOCKED_HUMAN JSON + exit 2，无 traceback。
3. 父目录 dir_fd 钉住（safe_io 全部原语 + holdout_guard
   safe_read/safe_write）：钉后父 symlink 换链不能重定向
   tmp/publish/检查；父路径钉时跟随一次为操作者选择，
   symlink 父目录正常操作保留。
4. atomic 新文件 mode 0o644 & ~umask；既有文件 mode 保持。
5. append 写后 entry identity 校验，ABA 换名结构化拒绝。
6. create_backup symlink dest（含 dangling）resolve 前
   拒绝，目标不创建、植入不动；正常备份不变。
7. 内容哈希缓存键加 st_ctime_ns，同 inode 改写重读。

## hardlink 备份被拒后的恢复流程（文档化 + 可执行验证）

前提：genuine holdout 日文件必须 st_nlink==1；hardlink
"备份"使日文件 st_nlink=2，全计数面（fetch recount/
sigpurify/integrity/evaluator）fail-closed 拒绝计数
（防一 inode 两日名冒充两天）。恢复步骤：
1. 记录日文件字节 SHA256（操作者只读核对，不计数）。
2. 以 exclusive create 写真实副本到临时名（新 inode、
   st_nlink=1），核对副本 SHA256 与记录一致。
3. os.replace 临时名覆盖日名（日名变单链真实副本）。
4. hardlink 备份名同样以真实副本 replace（或删除备份
   链接）；确认双名 st_nlink=1、SHA 不变。
5. 复跑计数面确认恢复计数（本轮测试：0 → 1，
   build_table/holdout_status/complete_days 全恢复）。
禁止：直接删日名留备份名改名冒充（绕过 SHA 核对）、
用 hardlink 再建"副本"（仍双链仍被拒，属预期）。

## 残余风险（披露，不根治不声称修复）

- 父路径钉时跟随一次：调用前已换的父 symlink 与操作者
  意图不可区分（同 UID 前提）。
- 钉住目录内最终名 ABA：有写后校验处事后检出拒绝，
  非预防；原地改写不阻止。
- umask 读取 os.umask(0)+恢复的进程全局短窗口（模块锁
  串行化本模块；他线程同窗创建文件 mode 可能更宽）。
- ctime 缓存：改写落在同一 ctime_ns tick 或扫描竞态
  仍可能 stale（同 UID、时序 NOT VERIFIED）。
- atomic replace 不 fsync 目录（既有取舍）：断电可丢
  目录项更新，内容本身 fsync 可选参数不变。
- 标签 CSV 行间空行被 csv 跳过、字段恰 131072 接受、
  首尾空白 strip：既有口径观察，非越界。
- 真实环境五项 NOT VERIFIED；同 UID 攻击者本可直接改
  代码/数据，本轮防的是植入/竞态/误操作面，不构成
  对同 UID 恶意进程的安全边界。

## 冻结

48 文件 manifest 重冻结 SHA256
2cd1cd63aa869cafe995859ed08a52dc3cbcf7e5222bba5d7c7275c0476328ec
drift={}（独立重算），取代 ff1eed81…，registry/matrix/
evaluator 同步。全量 `.venv/bin/python -m pytest tests validation -q`：
779 passed in 665.21s (0:11:05)，exit 0
（baseline 767 + 本轮新增 12）。定向：round31 12 +
round28 P2 fix 13 + round30 39 + p8_label_pack +
round27 hardlink + round28/29 安全定向合计 109 passed。
