# NVDA Adaptive KDJ 第21轮独立审计报告（2026-12-30）

审计对象：开发 commit 3d5d7a04bb1b181c02f5435c1b2015de7f60f1c5
（父 49b43bf），报告
NVDA_ADAPTIVE_KDJ_ROUND21_RESIDUAL_RISK_REPORT_20261230.md。
只读审计 + 自写探针（/tmp 合成目录），未改代码。边界：
NOT DEPLOYABLE，不连 V2/Longbridge、不下单、不改四正式
V3.6、不部署/购买/删数据，真实环境五项未执行，holdout
未看表现，P8 未伪造标签；三脏文件未覆盖未清理未提交。

## 结论：PARTIAL（新 P2-9，未关闭）

| 项 | 审计结论 |
|---|---|
| 冻结结论补记（P2-7 CLOSED、582×2、manifest 3cacc147） | PASS |
| (a) 同 UID 0700 模仿空目录 TOCTOU | PARTIAL（未根治，P3 披露与影响上界属实） |
| (b) flock 后换 lock 文件 | PARTIAL（声称路径修复属实，但新 P2-9 竞态未披露） |
| (c) lock 硬链接 victim | PASS（离线验证） |
| (d) os.dup EMFILE | PASS（注入验证） |
| manifest 重冻结 60a83956 | PASS（独立重算 47/47 drift={}） |
| holdout 0/13 / 滑点 INSUFFICIENT_DATA n=0 / P8 BLOCKED_HUMAN 0/100 | 与声称一致，未评估/未伪造 |
| 真实环境五项、真实竞态时序、真实 EMFILE/EACCES、Windows、设备节点 | NOT VERIFIED（未执行，计划未写成已验证） |
| 系统部署状态 | NOT DEPLOYABLE |

## 新缺陷 P2-9：创建者输掉目录 flock 时回滚删掉赢家尚空的 anchor

交错（均为真实代码路径，确定性注入复现，探针 P6）：
评估器甲 mkdir 创建 anchor 后、flock 目录前被调度切走；
评估器乙打开同一 anchor、目录 flock 成功、尚未创建 lock
文件；甲目录 flock 失败（BlockingIOError）走
`_rollback_created_dirs(created)`，因 anchor 尚空且身份
匹配，rmdir 删除 anchor 名称。代码注释断言“self-created
anchor here is non-empty (lock/claim inside) so rollback
leaves it”——此断言在该交错下为假。

后果按文件系统语义分叉（真实 anchor 所在卷语义
NOT VERIFIED）：
- 本机 /tmp（tmpfs）实测：乙在已删目录内经 dir_fd 创建
  lock 文件得 ENOENT，乙结构化 BLOCKED_ANCHOR_PATH、
  claim 未烧、重试可正常进行；甲得
  CONCURRENT_EVALUATOR_REFUSED。无双烧，但合法并发首跑
  出现虚假拒绝，且拒绝类型误导（非并发拒绝而是路径错）。
- 若目标卷允许在已删目录内创建文件（POSIX 未规定，
  各 FS 语义不一），乙将在无名目录内持锁评估，第三
  评估器可新建 anchor 并发持锁，双 claim/双评估
  one-shot 不破的声称不成立。此分支本机未复现，
  记 NOT VERIFIED，不得默认不存在。

定级 P2：无需攻击者，合法并发首跑即可触发；互斥/
one-shot 保证依赖未验证的 FS 语义；且错误注释掩盖了
该交错。未定 P0/P1：本机实测 fail-closed、claim 未烧、
holdout 0/13 未达门、系统 NOT DEPLOYABLE。修复方向
（开发方下轮，审计不改代码）：目录 flock 竞争失败时
不得回滚删除 anchor（或回滚前确认无持锁者——但按名
无法证明，宁留空目录）；同理审查 lock 文件竞争/重试
耗尽/硬链接拒绝等回滚路径在 lock 文件被删等交错下
是否同样删 anchor；补并发首跑交错测试与注释更正。

## 其余探针结果（自写，26/26 如预期；P6/P7 为缺陷/残余复现）

- (b) P1/P2：flock 后换 lock 第二 pinned/wrapper 均被拒、
  释放后可重取；获取期每尝试皆换 3 次限界
  BLOCKED_ANCHOR_PATH、claim 未烧、fd 无泄漏、复跑
  NOT_READY；换 symlink 重试结构化拒绝且 symlink 原样；
  获取期删 lock 重试重建 NOT_READY。目录 flock 语义：
  dup 关闭不释放、独立 open 冲突（P8）。
- (c) P3：硬链接 lock 拒绝、全树快照逐字节不变、victim
  内容原样且拒绝后 victim inode 可 flock（证明未 flock
  victim）、claim 未烧、fd 无泄漏、删链接复跑 NOT_READY。
  观察（P3）：fstat 检查后、flock 前给 lock inode 加
  硬链接可使 flock 落在 nlink=2 的自身 inode 上——flock
  的仍是评估器自己的 lock inode，不触 victim 内容，
  与披露逻辑一致，不升级。
- (d) P4：EMFILE 注入于第 1/2/3 次 dup，三层组件均
  零残留（全树快照不变）、claim 未烧、fd 无泄漏、复跑
  NOT_READY。
- (a) P5：mkdir→stat 与 stat→rmdir 两窗口 0700 模仿
  空目录替换均复现“仅删空目录”，带内容模仿永不删，
  victim/claim 原样。P3 定级与影响上界披露属实，
  未掩盖。
- 已披露残余复现（P7）：anchor 目录本身 rename 替换后
  第二评估器可持锁（P3 披露属实）；_acquire_lock 包装
  持锁后换 lock 文件，第二评估器（pinned）亦可进入
  ——docstring 只写“second wrapper caller”，实际
  wrapper 持有者 + 换 lock 同样放行评估器路径，
  披露范围略窄，记 P3 措辞观察（评估器自身不用包装，
  需同 uid 换文件，不跨权限边界）。

## diff / 隔离 / 密钥核查

git show HEAD：12 文件，与声称一致——代码仅
validation/holdout_evaluator.py（目录 flock + inode 复核
限界重试 + st_nlink 拒绝 + dup 预留）、
validation/freeze_manifest.py（freeze_round 字面量）、
新增 validation/test_security_round21.py（+11 测试），
其余为文档/manifest/P8 清单。无占位/假实现/未来函数；
密钥扫描无命中（仅文档中“不连 Longbridge”字样）；
无 V2/券商/下单路径触碰。文档小瑕疵（P3 措辞）：
队列/日报“定向定向/全量全量”重复字。

## manifest 独立重算

自写重算（47 文件，evaluator 常量归一化）：drift={}，
FROZEN_SHA256.json SHA256 =
60a83956378efadeaac4713917ed3dfb005d3132ad943778e53321b27a27df3f，
与声称及 EXPECTED_MANIFEST_SHA256 一致。

## 全量测试（独立重跑）

主树直接跑 `.venv/bin/python -m pytest tests validation -q`
（跑前 HEAD 3d5d7a04bb1b181c02f5435c1b2015de7f60f1c5，
仅三脏文件；跑后 HEAD 与工作树状态不变，无并发提交
混入）：**623 passed in 922.39s，exit 0**。
与开发方声称 593 的差异已核清：593 为隔离副本排除
logrotate 轮次的计数；HEAD 树含父链已提交的 logrotate
+30 测试，582+30+11=623，审计计数为 HEAD 实际全量，
开发方 593 口径在报告中已披露隔离副本排除项，但不得
再引为 HEAD 全量数字。

## 残余定级与计划审查

(a) P3、anchor 目录替换 P3、包装仅文件 flock P3 定级
可接受且披露基本属实（包装披露范围一处略窄，见上）；
但 (b) 的“已修复/PASS”声称掩盖了 P2-9 交错与错误
注释，故 (b) 降 PARTIAL。真实环境计划新增锁语义判据/
审批模板/证据包/停止条件均以计划口径书写，五项
NOT VERIFIED 未写成已验证；建议下轮把“已删目录内
创建文件语义 + 并发首跑交错”补入共享卷判据。
holdout 0/13、滑点 n=0 INSUFFICIENT_DATA、P8
BLOCKED_HUMAN 0/100 与声称一致。系统维持
NOT DEPLOYABLE，P2-9 关闭并经独立复审前 (b) 不得
记 PASS。
