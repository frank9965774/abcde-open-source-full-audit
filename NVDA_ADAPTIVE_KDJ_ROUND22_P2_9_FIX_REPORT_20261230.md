# NVDA Adaptive KDJ 第22轮 P2-9 修复报告（2026-12-30，开发方）

基线：审计提交 42df45cec15a82660425cda3867ed95b561419b0
（第21轮独立审计 PARTIAL，新 P2-9）。边界：NOT DEPLOYABLE，
不连 V2/Longbridge、不下单、不改四正式 V3.6、不部署/购买/
删数据，真实环境五项未执行，holdout 未看表现（0/13），
P8 未伪造（BLOCKED_HUMAN 0/100），滑点 n=0
INSUFFICIENT_DATA；三脏文件未覆盖未清理未提交；不上传
GitHub；不自称审计 PASS，待独立复审。

## P2-9 修复

缺陷：创建者 mkdir anchor 后、flock 目录前被切走；第二
评估器打开同一 anchor、目录 flock 成功、尚未建 lock 文件
（anchor 尚空）；创建者目录 flock 失败走回滚，rmdir 删掉
赢家的空 anchor。原注释断言 self-created anchor non-empty
在此交错为假，已删除更正。

修复原则（validation/holdout_evaluator.py）：anchor 目录
一旦打开（进入 lock 阶段），任何拒绝路径都不删除自建
组件，一律 _release_created_dirs 释放回滚记录、留下可能
为空的 anchor（宁留空目录，下次运行复用，无害）：

1. 目录 flock 竞争失败（P2-9 本体）：竞争即证明他人合法
   持锁，anchor 可能尚空，绝不回滚删除。
2. lock 文件 flock 竞争：持锁者已被证明；其 lock 名称若
   被 unlink，anchor 可为空；且我们关闭 dir_fd 瞬间等待者
   可取得目录 flock——同类问题，绝不删除。
3. 换 lock 重试耗尽（3 次）：同上，最终 lock 名称可被删至
   anchor 为空，绝不删除。
4. lock 阶段拒绝（硬链接/ symlink / 非普通文件 / EACCES）：
   我们释放目录 flock 后等待者可立即取得并推进，rmdir
   窗口同类，绝不删除。此条取代 probe35 的 lock 阶段
   零残留契约：lock 阶段拒绝可留下空 anchor 链（披露
   残余，claim 未烧，复跑复用）。

保留：组件阶段回滚（_open_anchor_dir_fd 内、anchor 打开前
后续组件拒绝）不变，probe35 mkdir 阶段零残留与 EMFILE
零残留仍成立。披露残余（P3）：竞态者若已打开自建中间
组件，组件阶段回滚删除仍可能使其 stranded——本机
fail-closed（ENOENT），已删目录内建文件的卷语义
NOT VERIFIED。0700 模仿空目录删除上界随之收窄：lock 阶段
不再删除模仿目录，仅组件阶段回滚仍可能删空模仿（内容/
claim/result 永不可删，rmdir 拒非空）。

附带：_acquire_lock 包装 docstring 披露补全——包装持锁 +
换 lock 文件同样放行 pinned 评估器（不只第二包装调用者，
因包装已释放目录 flock），并有特征化测试；队列/日报
“定向定向/全量全量”重复字修正；真实环境计划共享卷判据
新增并发首跑交错与已删目录建文件语义两条（仍
NOT VERIFIED，未执行）。

## 测试

新增 validation/test_security_round22.py +9 测试：并发首跑
交错（创建者输目录 flock 不删赢家空 anchor、赢家正常建
lock 推进、第三评估器被拒无双持锁、claim 未烧复跑
NOT_READY）、直调竞争、lock 竞争+unlink、重试耗尽删至
空、硬链接/symlink 拒绝自建 anchor 保留、组件阶段回滚
保留+模仿上界、包装+换 lock 放行 pinned 评估器特征化、
披露措辞。旧测试契约同步：round14 strict lock 阶段两例、
round21 模仿两例改为新契约（anchor 留存）。

定向（round22+21+14strict+14-20+holdout_evaluator）：
113 passed in 299.29s，exit 0。
全量 `.venv/bin/python -m pytest tests validation -q`：
632 passed in 935.03s，exit 0（基线 623，+9）。

## manifest 重冻结

47 文件，freeze_round=
round22_p2_9_contention_rollback_no_delete_anchor，
FROZEN_SHA256.json SHA256 =
26dcbbad586e3f3f6274e0b41ee14aafbc4d378dd1262cfd88c38b18076c6df6
（取代 60a83956…），EXPECTED_MANIFEST_SHA256 已同步，
重跑 freeze SHA 不变，独立重算 drift={}。

## 残余 NOT VERIFIED

真实环境五项、真实竞态时序、已删目录建文件语义（真实
anchor 卷）、真实 EMFILE/EACCES、Windows、设备节点均
NOT VERIFIED，未执行。(a) 0700 模仿 P3、anchor 目录本身
替换 P3、包装仅文件 flock P3 披露保留。holdout 0/13、
滑点 n=0 INSUFFICIENT_DATA、P8 BLOCKED_HUMAN 0/100。
系统维持 NOT DEPLOYABLE，P2-9 待独立复审，不自称 PASS。
