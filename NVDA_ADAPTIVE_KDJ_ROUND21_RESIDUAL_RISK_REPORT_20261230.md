# NVDA Adaptive KDJ 第21轮残余风险审查报告（2026-12-30）

状态：开发方完成，**待独立审计，不自称 PASS**。系统
**NOT DEPLOYABLE**。边界遵守：不连 V2/Longbridge、不下单、
不改四正式 V3.6、不部署、不购买、不删数据、不自解除安全门；
真实环境五项未执行（仅完善计划）；holdout 未看表现、未调参；
P8 未生成标签；滑点/费用假设冻结未改；三个脏文件
（M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
?? docs/label_replacement_record.md）未覆盖、未清理、未提交。

## 0. 冻结结论确认（任务1）

第十四轮严格复核独立审计结论已补记入
AUTONOMOUS_PIPELINE_QUEUE.md、AUTONOMOUS_DEVELOPMENT_STATUS.md、
DAILY_REPORT_20261230.md（及矩阵/REGISTRY）：

- 2026-12-30 独立审计 **PASS，P2-7 CLOSED**，无新 P0/P1/P2
  （审计 commit e5fe1fa，开发 commit 0b4cda8）；
- 全量连续两次 **582 passed**（开发方 869.97s + 独立审计
  808.13s，同命令 `.venv/bin/python -m pytest tests validation -q`，
  exit 0）；
- 47 文件 manifest SHA256
  `3cacc147f9d487dba20df14f2ed1aacb34c0aa2b0661bff73a63d1735a9d175f`
  独立重算 drift={}。本轮改动冻结文件，已按既有流程重冻结
  （见 §5），新 manifest 取代 3cacc147…，旧值保留为历史记录。

## 1. 残余风险逐项审查（任务2）

### (a) 同 UID 替换 0700 目录 TOCTOU 窗口 — 未根治，P3 披露

- 攻击条件：攻击者与评估器同 uid、且对 anchor 父目录有写
  权限；在两个小窗口内把评估器刚 mkdir 的空目录换成自己
  创建的 mode 0700 空目录：窗口1 mkdir→身份 stat 记录之间；
  窗口2 回滚身份 stat 复核→rmdir 之间。默认权限（0755 等）
  换入已被身份校验（uid + 无 group/other 位 + dev/ino）挡住。
- 影响范围：拒绝回滚时 rmdir 删除的是换入的**空**目录。
  rmdir 本身拒绝非空目录，故任何内容、claim、result 都
  不可能经此路径删除；one-shot 语义不受影响；claim 不烧。
- 可利用性：低。需要同 uid + 父目录写权限 + 精确时序；
  而同 uid 父目录写权限本身已允许攻击者直接删除该空目录、
  甚至删除 anchor 内的 claim——没有跨越任何权限边界，
  攻击者得不到其本来没有的能力。真实时序竞态 NOT VERIFIED
  （仅确定性注入特征化）。
- 现有缓解：身份记录（pinned 父 fd + 名称 + dev/ino +
  uid + 0700 模式校验）、回滚前 no-follow stat 复核、
  dir_fd 相对 rmdir、rmdir 拒非空、非空/换 symlink/换
  不同 inode 一律残留不删。
- 是否需要修复：POSIX 按名 mkdir 在攻击者可写的父目录中
  无法原子证明所建 inode（无 mkdir+open 原子原语；statx
  btime 等方案需 ctypes 系统调用且仍有首窗口，复杂度与
  审计面远超收益）。判定**不修复、如实定级 P3 披露**，
  并以测试特征化影响上界（两窗口各一例 + 带内容永不删
  一例）。若未来 anchor 父目录改为专用 0700 且仅评估器
  uid 可写，此残余在部署层自然消失——属真实环境计划
  隔离条件，非本轮执行项。

### (b) flock 后替换 lock 文件 — 评估器路径已修复

- 攻击条件（修复前）：同 uid 攻击者在评估器 flock lock
  文件后把 lock 名称换成新 inode，第二评估器打开新 inode
  flock 成功，双双进入临界区（并发清扫/推进；claim O_EXCL
  仍保 one-shot，但互斥被破坏）。
- 修复：`_acquire_lock_pinned` 先 flock **anchor 目录 fd**
  （LOCK_EX|LOCK_NB）再打开 lock 文件，目录 fd 由调用方
  全程持有至评估结束；第二评估器经同一 anchor 目录在
  目录 flock 处被拒（CONCURRENT_EVALUATOR_REFUSED），与
  lock 名称指向哪个 inode 无关。另加 flock 后 lock 名称
  no-follow 复核（dir_fd 相对 stat 须与已 flock 的 dev/ino
  一致），获取期被换则限界重试 3 次，仍被换则结构化
  BLOCKED_ANCHOR_PATH 拒绝、claim 不烧。锁序固定为
  目录→文件且全程非阻塞，无死锁面；旧版仅文件 flock 的
  持有者与新版相遇时新版在文件 flock 处被拒，互斥不破。
- 残余：anchor **目录本身**被 rename 替换为新目录未根治
  （P3）：同 uid 攻击者能 rename anchor 目录即已能删除
  其内 claim，无权限边界跨越。`_acquire_lock` 直调包装
  （仅测试/直调，评估器不用）关闭 anchor fd、仅保留文件
  flock 语义，换 lock 文件仍可放行第二直调者——已在
  docstring 明示。真实时序竞态 NOT VERIFIED（确定性注入）。
- 影响/可利用性（修复后）：评估器路径互斥不再依赖 lock
  文件名称稳定性；残余两项均需同 uid 且不跨权限边界。

### (c) lock 硬链接指向 victim inode — 已修复

- 攻击条件（修复前）：同 uid 攻击者预先把 lock 名称硬链接
  到 victim 文件，评估器 flock 的是 victim inode（内容
  不被触碰，但锁语义落在 victim 上，可干扰 victim 的
  flock 使用者）。
- 修复：打开 lock 后、flock 前 fstat 校验 `st_nlink == 1`，
  否则结构化 BLOCKED_ANCHOR_PATH 拒绝。victim inode 经
  lock 名 + 自身名可达时 nlink ≥ 2 必被拒；若 victim
  原名已被删（nlink 回到 1），flock 的是单名 inode，
  不触内容、不影响任何其他名称，无害。检查对象是实际
  打开的 inode（非按名预检），无检查-使用竞态面：
  检查后攻击者给 lock inode 加硬链接，flock 的仍是我们
  的 inode。
- 验证：植入硬链接 → 拒绝、victim 内容原样、claim 未烧、
  fd 无泄漏；删植入链接后正常 NOT_READY；正常 lock
  （nlink=1）首跑/复跑均正常。

### (d) os.dup EMFILE 留空目录 — 已修复（原 P3）

- 条件（修复前）：`_open_anchor_dir_fd` 在 mkdir 成功后于
  `created.append((os.dup(cur), ...))` 才 dup 父 fd；dup
  EMFILE 时刚建组件未记录、且使父组件回滚因非空失败，
  留下空目录残留链（无 claim、无删除、仅字面零创建不成立）。
- 修复：回滚父 fd dup 在 **mkdir 之前**预留；dup 失败时
  该组件零创建、已建组件干净回滚；mkdir 竞态 FileExists
  或其他失败时关闭预留 dup，不泄漏 fd。
- 验证：注入 EMFILE 于第 1 次 dup（零创建）与第 2 次 dup
  （mid 已建、anchor 未建、mid 回滚，零残留）各一例，
  claim 未烧、fd 无泄漏、复跑 NOT_READY。真实 EMFILE
  （fd 耗尽环境）NOT VERIFIED，注入式验证。

## 2. 策略验证状态（任务3）

- holdout：本轮实跑 `.venv/bin/python -m validation.fetch_holdout`
  只读计数积累（未看表现、未调参）：today_et=20261229，
  written_new_days=[]，holdout_days_accumulated=**0/13**，
  evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY。
  20261229 美股日尚未满足「ET 日期 < 当日」完整日门，
  未计入；达 ≥13 完整日 + 主组 n≥30 前不做一次性评估。
- 滑点：REAL / PAPER_DEMO 两池 n=0（n_buy=0、n_sell=0），
  calibration_status=**INSUFFICIENT_DATA**（门：n≥100 且
  每侧 ≥30）；假设冻结未改，不虚构校准值。
- P8：材料清单已核对补入 validation/P8_PENDING_HUMAN_CHECKLIST.md
  （样本包/标注页/指南/模板/校验命令/人工流程/禁止项）；
  validate-labels 实测 BLOCKED_HUMAN 0/100、invalid/
  duplicates 全空、anchor 未漂移。未生成任何标签。

## 3. 真实环境计划（任务4）

docs/REAL_ENVIRONMENT_VERIFICATION_PLAN.md 已完善：
第21轮锁语义衔接（目录 flock 与 st_nlink 语义须在目标卷
实测、真实时序换 lock/换 anchor 判据、fd 上限采样、
残余 (a) 影响上界判据）、审批材料包逐项模板（环境/隔离
证明/数据/基线/费用/时间窗/风险回滚/证据/批准记录）、
证据包结构（00_approval 至 05_index，证据不全自动降级
NOT VERIFIED）、停止条件。五项（容器/共享卷/VM 替换/
常驻/断电）全部 **NOT VERIFIED，未执行**；计划完善不写成
已验证。

## 4. 测试（任务5）

- 新增 validation/test_security_round21.py +11 测试
  （b 三例：flock 后换 lock 第二评估器被拒、获取期换 lock
  重试成功、每尝试皆换限界拒绝不烧 claim；c 两例；d 两例；
  a 三例特征化；文档/矩阵指针一例）。
- 定向：94 passed（289.05s，exit 0；round21 + round14 strict-review +
  round15-20 + holdout_evaluator）
- 全量：593 passed（888.67s，exit 0；隔离副本运行，副本为本轮
  精确内容，并发 logrotate 轮次的未提交改动未纳入、其文件
  为 HEAD 版，避免并发污染计数）（`.venv/bin/python -m pytest tests validation -q`
  一次）。

## 5. Manifest 重冻结

改动冻结文件 validation/holdout_evaluator.py +
validation/freeze_manifest.py（freeze_round 更新），按既有
流程重冻结：47 文件，manifest SHA256
`60a83956378efadeaac4713917ed3dfb005d3132ad943778e53321b27a27df3f`，
EXPECTED_MANIFEST_SHA256 同步更新后复跑 freeze SHA 不变，
`_drift()`={}。协议 SHA 63c2c25d 未变；holdout 门、one-shot、
成本假设未变。

## 6. 结论分级

| 项 | 结论 |
|---|---|
| (a) 0700 模仿目录替换 TOCTOU | PARTIAL（未根治，P3 披露，影响上界已特征化） |
| (b) flock 后换 lock 文件 | PASS（离线注入验证；anchor 目录替换残余 P3 披露） |
| (c) lock 硬链接 victim | PASS（离线验证） |
| (d) os.dup EMFILE 残留 | PASS（注入验证） |
| 冻结结论补记（582×2 / 3cacc147 / P2-7 CLOSED） | PASS |
| holdout 积累 | 0/13，未评估（NOT_READY 口径） |
| 滑点校准 | INSUFFICIENT_DATA（n=0） |
| P8 人工盲标 | BLOCKED_HUMAN 0/100，材料齐备 |
| 真实环境五项 | NOT VERIFIED（未执行，仅计划完善） |
| 真实竞态时序 / 真实 EMFILE / 真实 EACCES / Windows / 设备节点 | NOT VERIFIED |
| 系统部署状态 | NOT DEPLOYABLE，待独立审计 |
