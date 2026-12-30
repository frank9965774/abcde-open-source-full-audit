# NVDA Adaptive KDJ 第22轮 P2-9 修复独立复审报告（2026-12-30）

审计对象：开发提交 ee092db（父 42df45c 第21轮审计 PARTIAL，
新 P2-9）。边界：NOT DEPLOYABLE，不连 V2/Longbridge、
不下单、不改四正式 V3.6、不部署/购买/删数据，真实环境
五项未执行，holdout 未看表现（0/13），P8 未伪造
（BLOCKED_HUMAN 0/100），滑点 n=0 INSUFFICIENT_DATA；
三脏文件未覆盖未清理未提交；不上传 GitHub。

## 结论：PASS（P2-9 CLOSED；新 P3 一项，不阻塞）

## 1) diff 核对

13 文件 +596/-50。核心 validation/holdout_evaluator.py：
lock 阶段三处拒绝路径（目录 flock 竞争、lock 文件竞争、
重试耗尽/lock 阶段拒绝的 except BaseException）全部由
_rollback_created_dirs 改 _release_created_dirs；全仓
grep 确认 _rollback_created_dirs 仅剩组件阶段一处调用
（_open_anchor_dir_fd 内）。模块 docstring、_rollback/
_open_anchor_dir_fd/_acquire_lock_pinned/_evaluate_core
措辞与新语义一致，probe35 lock 阶段零残留契约明确
标注被取代；_acquire_lock 包装披露补全（包装持锁+换
lock 放行 pinned 评估器）。旧测试契约同步 4 例
（round14 strict 2、round21 模仿 2）与新语义一致，
非弱化断言（改为 anchor 留存+空+claim 未烧）。
真实环境计划共享卷判据新增并发首跑交错与已删目录
建文件语义两条，仍 NOT VERIFIED 未执行。无占位/
未来函数/密钥/隔离违规（新增行密钥类 grep 仅命中
边界声明句）。

新 P3（文档）：_acquire_lock_pinned 内一处旧行内注释
（约 L1883）仍写「lock-stage refusal below rolls back
the same components」，与新语义矛盾；docstring 与行为
均正确，不影响安全性，建议下轮顺手更正并随重冻结。

## 2) 自写探针 26 项：25 如预期 + 1 P3 复现

原 P2-9 交错（深链 a/b/anchor）：创建者输目录 flock
得 CONCURRENT_EVALUATOR_REFUSED，赢家空 anchor 同
inode 保留、中间组件保留，赢家经 dir_fd 正常建 lock
推进，第三 pinned 与第三 wrapper 均被拒（无双持锁），
claim 未烧、anchor 文件未建，fd 无泄漏，干净复跑
NOT_READY 复用同一 anchor。赢家未建 lock 即释放：
空残留无 stale，下一个正常取得（lock 0600/anchor
0700）。目录 flock 注入 EIO 与 KeyboardInterrupt：
均传播、空 anchor 保留、无 fd 泄漏。组合攻击：
swap 后 lock 竞争、swap×2 后硬链接拒绝——均拒绝、
anchor 保留、victim 原样、claim 未烧、复跑 NOT_READY。
空 anchor 残留滥用：残留链 0700 本 uid（他 uid 不可
植入）；残留内植入 symlink/hardlink/fifo lock 均结构化
拒绝、victim 原样、claim 未烧。lock 阶段拒绝后等待者
立即取得同一 inode anchor，第三者被拒。50 次重复
lock 阶段拒绝无 fd 泄漏、无残留累积。

组件阶段 stranded（已披露 P3）复现属实：A 建中间
组件、B 打开并 flock 之、A 后续组件 EACCES 回滚删
空中间组件（flock 不阻止 rmdir），B 在已删目录内
mkdir 本机 ENOENT fail-closed、claim 未烧；已删目录
建文件卷语义仍 NOT VERIFIED。竞态者已在中间组件内
建好 anchor 时 A 正常采用（NOT_READY，claim 未烧）。

## 3) manifest 独立重算

47/47，drift={}；FROZEN_SHA256.json SHA256 =
26dcbbad586e3f3f6274e0b41ee14aafbc4d378dd1262cfd88c38b18076c6df6
= EXPECTED_MANIFEST_SHA256；除 evaluator（常量归一化）
外 46 文件原始 SHA 全对。freeze_round =
round22_p2_9_contention_rollback_no_delete_anchor。

## 4) 独立全量

`.venv/bin/python -m pytest tests validation -q` 主树
独立复跑：632 passed in 692.69s，exit 0；跑前跑后
HEAD 均为 ee092db 不变。开发方声称 632 passed
935.03s 属实（基线 623 +9，round22 收集 9 项核实）。

## 5) 定级

P2-9 CLOSED。第21轮 (b) 换 lock 修复的 PARTIAL
降级理由消除，(b) 可记 PASS。新 P0/P1/P2：无。
新 P3：旧行内注释一处（见上）。既有 P3 保留：
0700 模仿空目录（上界已收窄至组件阶段）、anchor
目录本身替换、包装仅文件 flock、组件阶段中间组件
stranded。真实环境五项、真实竞态时序、已删目录
建文件语义（真实 anchor 卷）、真实 EMFILE/EACCES、
Windows、设备节点均 NOT VERIFIED，未执行。
holdout 0/13、滑点 n=0 INSUFFICIENT_DATA、P8
BLOCKED_HUMAN 0/100。系统维持 NOT DEPLOYABLE。
