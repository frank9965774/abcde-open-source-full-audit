# NVDA Adaptive KDJ 第十四轮严格收尾复核报告（开发方版）

日期：2026-12-30（北京时间）
基线：HEAD `9b2475a`（代码同 `213854d` 第二轮十审计基线）直接审查
`validation/holdout_evaluator.py` P2-7 路径；参考
`NVDA_ADAPTIVE_KDJ_ROUND14_STRICT_CLOSEOUT_20261230.md`。
范围：仅本项目；不连 V2/Longbridge、不下单、不改四正式策略、
不看 holdout 表现、P8 BLOCKED_HUMAN、不部署、不付费。
结论：**NOT DEPLOYABLE**。本报告为开发方复核，**待独立审计，
不自称 PASS**；Mock/故障注入不写成真实通过。

## 一、P2-7 逐项复核（当前代码实测，合成目录）

开发方自写探针（临时合成目录，非真实 holdout/anchor）结果：

| 场景 | 结果 | claim | tmp_cleanup |
|---|---|---|---|
| anchor 为普通文件 | BLOCKED_ANCHOR_PATH（NotADirectoryError） | 未烧 | not_run |
| anchor 为 FIFO | BLOCKED_ANCHOR_PATH（fstat 拒绝，不阻塞） | 未烧 | not_run |
| anchor 父级为 FIFO | BLOCKED_ANCHOR_PATH（父 component 非目录） | 未烧 | not_run |
| lock 为目录 | BLOCKED_ANCHOR_PATH（通用 OSError，非字面 IsADirectoryError，nuance 维持披露） | 未烧 | not_run |
| lock 为 FIFO | BLOCKED_ANCHOR_PATH（lstat 预检拒绝，未打开） | 未烧 | not_run |
| lock 为 socket | BLOCKED_ANCHOR_PATH（同上，未打开） | 未烧 | not_run |
| lock 为字符设备 | **NOT VERIFIED**（mknod EPERM errno 1，无法构造，未实测） | — | — |
| anchor 为字符设备 | **NOT VERIFIED**（同上） | — | — |

代码路径审查要点：

- anchor 逐 component 经钉住父 fd 探针打开
  （O_RDONLY|O_NOFOLLOW|O_NONBLOCK，无 O_DIRECTORY）：
  symlink 按构造 ELOOP → BLOCKED_SYMLINKED_PATH 不跟随；
  普通文件/FIFO/设备由所开 inode 的 fstat 拒绝；socket
  open 时 ENXIO 拒绝。分类不查事后 lstat，竞态换型不翻转标签。
- lock：钉住 anchor fd 相对 lstat 快速拒绝（静态植入
  FIFO/socket/设备不打开）+ O_NOFOLLOW|O_NONBLOCK open +
  fstat 普通文件复核后才 flock；预检与 open 间 TOCTOU 换入
  symlink → ELOOP 拒绝，换入 FIFO/目录 → fstat/EISDIR 拒绝。
  残余（披露未根治）：flock 后换 lock 文件可让第二获取者锁
  新 inode；lock 硬链接 victim 会 flock victim inode（内容
  不动）。同 uid 写权限为前提。
- 异常结构化：`_evaluate_core` 将 ValueError →
  BLOCKED_SYMLINKED_PATH、OSError → BLOCKED_ANCHOR_PATH，
  均带 `tmp_cleanup={ok:False, not_run:True, ...}`，不抛
  traceback，不烧 claim，不清扫植入 tmp。
- claim/result/tmp/victim 副作用：静态植入场景全树快照零
  创建零删除（round14 回归 + 本轮探针）；拒绝后修复路径可
  继续 NOT_READY，claim 未烧。唯一已知例外为探针35，见下。

## 二、探针35 处置：已安全修复（注入式验证）

原例外：缺失中间目录被创建后注入 EACCES，残留自建空中间
目录，字面零创建不成立（无 claim/删除）。

修复（`validation/holdout_evaluator.py`）：

- `_open_anchor_dir_fd` 记录每个**本次实际创建**的 component：
  钉住父 fd 的 dup + 名称 + mkdir 后立即 no-follow stat 的
  dev/ino。竞态他人创建（mkdir FileExistsError）永不记录；
  身份无法记录（stat 失败/已被换为非目录/权限位含 group/other
  或 uid 非 euid，即不像 mkdir(0700) 刚建的目录）记 ino=None，
  回滚跳过——换入的默认权限外国目录因此不被删（回归 6 实测
  曾暴露此洞并已加固）。
- 失败时 `_rollback_created_dirs` 逆序回滚：相对钉住父 fd，
  no-follow stat 复核仍为目录且 dev/ino 未换才 rmdir；
  rmdir 本身拒绝非空目录，故他人/植入内容永不被删；换入
  symlink（no-follow stat 非目录）或不同 inode 目录一律
  跳过残留。回滚永不抛错、不掩盖原拒绝。
- lock 阶段失败（`_acquire_lock_pinned`，如 lock open 注入
  EACCES）同样回滚同一批自建组件；成功则
  `_release_created_dirs` 只关 dup fd；flock 竞争返回时亦
  尝试回滚（lock 文件在内则非空、自然残留）。
- 宁可残留：非空、被换、身份未记录、rmdir 本身失败 →
  残留并在 docstring/note 披露，不强删。

回归测试（`validation/test_security_round14_strict_review.py`，
+7，全部合成目录+故障注入）：

1. mkdir 阶段注入 EACCES（中间目录已建）：全树快照与事前
   完全一致（字面零残留）、BLOCKED_ANCHOR_PATH、victim tmp
   原样、claim 未烧（去注入后 NOT_READY）、fd 无泄漏。
2. lock open 注入 EACCES（中间+anchor 已建）：同上零残留。
3. 他人预建中间目录（含 keep.txt）：不删，内容原样；自建
   anchor 回滚。
4. 自建中间目录被植入文件（非空）：不删，victim 内容原样，
   残留披露。
5. 自建 anchor 被换 symlink 指向 victim：BLOCKED_SYMLINKED_PATH，
   symlink 不跟随不删除，victim 零变化，claim 未烧。
6. 自建 anchor 被换不同 inode 空目录 + lock EACCES：不删。
7. 成功路径：自建目录保留、lock 文件在、dup fd 全释放
   （fd 计数不变）。

残余竞态（如实披露，不宣称根治）：身份在 mkdir 后 stat
记录、rmdir 前 stat 复核，两个小窗口内同 uid 换入**模仿 0700 权限**的空目录
无法完全排除（最坏删一个空目录；内容不可删，rmdir 拒
非空；默认权限换入已被身份校验挡住）。真实 EACCES（root 环境，注入式）、真实竞态时序
**NOT VERIFIED**。lock 文件已创建后 flock 阶段失败会残留
anchor+空 lock 文件（与成功运行后状态相同，非空故不回滚，
披露）。

## 三、真实环境验证计划更新

`docs/REAL_ENVIRONMENT_VERIFICATION_PLAN.md` 五项（真实容器
部署、共享卷并发、VM 替换恢复、常驻运行、断电持久性）逐项
补齐：资源需求、风险、隔离条件、执行步骤（原有）、通过
判据（原有）、证据要求（原有）、失败处置（原有），并加
共通人工批准门：每项须 frank 人工逐项批准（范围/环境/
时间窗/费用上限）后才执行，批准一项不含其余、不等于部署
授权。**本轮不执行，五项全部 NOT VERIFIED。**

## 四、P0 / P1 / P2 清单

- P0：本轮复核未发现新增 P0（开发方结论，待独立审计确认）。
  既有边界不变：正式安全门 BLOCKED、holdout 0/13、P8
  BLOCKED_HUMAN、NOT DEPLOYABLE。
- P1：本轮未发现新增 P1（同上，待审计）。
- P2：P2-7 静态路径结构化拒绝维持；探针35 例外已修复
  （注入式验证，真实 EACCES/时序 NOT VERIFIED，残余竞态
  窗口披露见第二节）。既有披露残余不变：flock 后换 lock
  文件、lock 硬链接 victim、设备节点探针打开副作用、
  仓库代码/配置按名读取、best-effort 快照——均未根治，
  不因本轮修复而宣称解决。

## 五、NOT VERIFIED 清单

- lock 与 anchor 字符设备节点（mknod EPERM）：NOT VERIFIED。
- 真实 EACCES（注入式）、真实竞态时序（确定性注入）、
  Windows 原生/WSL2（Mock 拒绝路径）：NOT VERIFIED。
- 真实容器部署 / 共享卷并发 / VM 替换恢复 / 常驻运行 /
  断电持久性：NOT VERIFIED（计划已更新，未执行，待 frank
  人工批准）。
- 滑点校准 n=0（INSUFFICIENT_DATA）；手续费/滑点为冻结假设。
- 策略无正期望证据；holdout 0/13 未查看；P8 BLOCKED_HUMAN
  0/100。

## 六、测试与 manifest（实测数字）

- 定向（新回归+round14+round16）：`32 passed in 115.22s` exit 0。
  此前一轮定向（新回归+round14-17）为 86 passed / 1 failed
  （216.80s）：失败即回归 6 暴露的换入默认权限目录被删洞，
  已加固身份校验后重跑通过，如实记录不掩盖。
- 全量开发方一次：`.venv/bin/python -m pytest tests validation -q`
  = **582 passed in 869.97s**（real 14m31.151s），exit 0
  （575 基线 +7 新回归）。审计方独立再跑一次构成连续两次；
  本报告不预称审计结果。
- manifest 重冻结（改冻结文件 holdout_evaluator.py +
  freeze_manifest.py freeze_round）：47 文件，SHA256
  `3cacc147f9d487dba20df14f2ed1aacb34c0aa2b0661bff73a63d1735a9d175f`
  （取代 b0119a22…），`_drift()` = `{}`，二次重跑 freeze
  SHA 不变。REGISTRY 与验收矩阵已同步记录新 SHA。

## 七、边界与结论

holdout **0/13**、滑点 **n=0**、P8 **BLOCKED_HUMAN 0/100**、
系统 **NOT DEPLOYABLE**。三个脏文件原样保留未覆盖/删除/
提交。待独立审计复跑（定向+全量）与探针复核后由审计方
定级；本报告不自称 PASS，部署须另经独立审计与 frank
明确批准。

---

## 独立审计结论（2026-12-30，审计子Agent，只读+自写探针）

审计对象：commit `0b4cda8`（基线 `9b2475a`）diff 与本报告开发方版。
隔离遵守：未连 V2/Longbridge、未下单、未改四正式策略、未看 holdout
表现、P8 BLOCKED_HUMAN、未部署/付费、未执行容器/共享卷/VM/常驻/
断电真实验证；三个脏文件原样保留未提交。Mock/注入如实标注，
不写成真实通过。

### 1. diff 代码审查（validation/holdout_evaluator.py 回滚逻辑）

- 记录面：仅 mkdir 成功分支记录（竞态 FileExistsError 不记录），
  身份 = 钉住父 fd dup + 名称 + mkdir 后立即 no-follow stat 的
  dev/ino，且须目录+uid==euid+无 group/other 权限位才采信，
  否则 ino=None 回滚跳过。回滚逆序、相对钉住父 fd、no-follow
  stat 复核 dev/ino/uid/权限位后才 rmdir；rmdir 本身拒非空。
  结论：他人预建、非空、换 symlink、换默认权限 inode 目录
  按构造不删；symlink 不跟随（no-follow stat 非目录即跳过）。
- fd：rollback/release 均逐个 close dup 并 clear；成功、拒绝、
  flock 竞争三路径恰好一次释放（竞争路径 return 不进外层
  except，无双关）；探针 fd 计数全程不变，无泄漏。
- 异常吞没：rollback 只吞 OSError（残留披露），不掩盖原拒绝
  （注入 rmdir EACCES 实测原 error 保留）；claim/result/tmp/
  victim 在拒绝路径零副作用（全树快照比对），tmp_cleanup
  not_run 披露与实际一致（植入 tmp 未清扫）。
- 残余（已披露、审计复现）：mkdir→stat 与 stat→rmdir 两窗口内
  同 uid 换入模仿 0700 的空目录可被删（审计注入复现：
  foreign_anchor_exists=False）；仅空目录、内容不可删。
  真实 EACCES/真实时序 NOT VERIFIED。
- 新增观察（非阻断 P3）：os.dup 注入 EMFILE 时刚建组件未记录、
  残留空目录（fail-safe、claim 未烧），docstring 以「身份无法
  记录残留」概括，未逐字点名 dup 失败；flock 通用 OSError
  （注入 EIO）残留 anchor+空 lock 文件，与开发方披露一致。

### 2. 自写探针（/tmp 合成目录，全树快照，27/27 + 2 边缘）

- 静态型 9/9：anchor 普通文件/FIFO、父级 FIFO/普通文件、
  lock 目录/FIFO/socket/symlink、anchor symlink → 结构化
  BLOCKED_ANCHOR_PATH/BLOCKED_SYMLINKED_PATH、tmp_cleanup
  not_run、全树快照零变化、claim 未烧、fd 无泄漏。
- 探针35 两阶段注入 EACCES（mkdir 阶段/lock open 阶段，注入式）：
  字面零残留（快照与事前完全一致），去注入后 NOT_READY，
  claim 未烧。PASS（注入式）。
- 不误删 5/5：他人预建中间目录（含内容）保留且自建 anchor
  回滚；自建目录被植入文件（非空）保留；自建 anchor 换
  symlink 拒绝且 victim 零变化；换默认权限（0755）不同 inode
  目录保留；换 0700 模仿目录被删 = 已披露残余（见上）。
- TOCTOU 确定性注入 4/4（注入式，非真实时序）：lock open 时刻
  换入 FIFO/symlink/目录、anchor probe-open 时刻换入 FIFO，
  均结构化拒绝、victim 不变、claim 未烧、fd 无泄漏。
- 并发 flock：外部持锁 → CONCURRENT_EVALUATOR_REFUSED +
  not_run + 快照零变化；释放后 NOT_READY，claim 未烧。
- 回滚 rmdir 注入失败：残留保留、原拒绝不被掩盖。
- 设备节点：mknod 字符设备 errno=1 EPERM，无法构造，
  lock/anchor 设备节点维持 **NOT VERIFIED**。

### 3. manifest 独立重算

47 文件逐项独立重算 SHA256（evaluator 常量归一化同法独立实现）：
mismatch={}；manifest SHA256 =
`3cacc147f9d487dba20df14f2ed1aacb34c0aa2b0661bff73a63d1735a9d175f`
与代码常量一致；`_drift()` = `{}`。PASS。

### 4. 全量测试独立重跑

`.venv/bin/python -m pytest tests validation -q` 审计方独立一次：
**582 passed in 808.13s，exit 0**（real 13m29.403s）。与开发方
582 passed 869.97s 构成连续两次一致。（注：首次审计运行因
runtime 重启中断、无结果，作废后完整重跑得上数，不计入。）

### 5. 真实环境验证计划核对

`docs/REAL_ENVIRONMENT_VERIFICATION_PLAN.md` 五项（真实容器部署/
共享卷并发/VM 替换恢复/常驻运行/断电持久性）逐项核对：资源
需求、风险、隔离条件、方法步骤、通过判据、证据要求、失败处置、
人工批准（frank 逐项批准）齐全，共通人工批准门在位；五项全部
**NOT VERIFIED**，未执行。PASS（文档完备性）。

### 6. 审计定级

- **P2-7：CLOSED**（静态路径结构化拒绝 + 探针35 回滚修复经
  独立探针与全量重跑验证；设备节点与真实 EACCES/时序为
  NOT VERIFIED 残余，不阻断关闭，与既有披露口径一致）。
- P0：无新增。P1：无新增。P2：无新增（既有披露残余维持：
  0700 模仿换入窗口、flock 后换 lock、lock 硬链接 victim、
  设备探针副作用、仓库按名读取、best-effort 快照）。
  P3 观察 1 项：dup 失败残留未逐字点名（非阻断）。
- 分项：回滚逻辑 PASS；探针35 修复 PASS（注入式）；P2-7 静态
  路径 PASS；manifest/drift PASS；全量测试 PASS（连续两次
  582）；验证计划文档 PASS；设备节点 NOT VERIFIED；真实
  EACCES/竞态时序/Windows NOT VERIFIED；真实环境五项
  NOT VERIFIED。无 FAIL/PARTIAL 项。
- holdout 0/13、滑点 n=0、P8 BLOCKED_HUMAN 0/100、
  **NOT DEPLOYABLE 维持**。本审计通过不构成部署授权。
