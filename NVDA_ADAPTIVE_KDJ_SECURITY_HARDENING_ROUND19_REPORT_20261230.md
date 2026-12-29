# NVDA Adaptive KDJ 安全加固第十九轮报告（P3 缺失目录分支）

日期：2026-12-30（北京时间）
范围：仅 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/ 本项目，改动限于
validation/holdout_evaluator.py 及配套测试/文档/冻结清单；与
NVDA V2 / 四版本 / formal executor / systemd / 正式 DB 完全
隔离；不连券商、不下单、不付费、不选参、不部署。
结论：**NOT DEPLOYABLE**。待独立审计，不自称 PASS。

## 背景

第十八轮独立审计 PARTIAL（P3 范围，HEAD cbf663c）：核心声称
实证（已存在双目录换 symlink victim 零写入零删除、one-shot、
fd 不泄漏），新披露未覆盖残余：holdout 目录入口缺失
（hold_fd=None）时 result-exists 同步 _sync_result_written 仍
按名写 in-dir claim，清扫后植入 symlink 指向预置 result/claim
的 victim 目录可覆写 victim 的 claim 名文件（同 uid + 预置
前提，不破 one-shot）；报告"全部钉住/零写入"表述需加缺失目录
分支限定。本轮只修这一项。

## 本轮完成

1. **缺失 holdout 目录持锁后立即钉住创建**（_evaluate_core）：
   _pin_existing_dir 返回 None 时，立即以
   _open_anchor_dir_fd 逐级钉住 component fd 创建并钉住
   （mkdir dir_fd 相对、mode 0700、探针打开 O_NOFOLLOW），
   在入口清扫之前完成，不再等到 claim 时。竞态植入 symlink
   拒绝 BLOCKED_SYMLINKED_PATH，永不遍历；竞态植入真实目录
   则钉住该 inode，清扫/result 状态机按既存目录语义作用于
   该 inode。hold_fd 仍为 None 的唯一情形是路径 component
   已存在且非目录（NotADirectoryError 回退）：入口清扫按名
   报告失败并 fail-closed（holdout 本身为普通文件时状态
   BLOCKED_STALE_TMP_CLEANUP 不变，测试覆盖），或非目录父
   component 下 result/claim 不可能存在。
   - 副作用如实披露：任何持锁运行（含 NOT_READY/拒绝）后
     空 holdout 目录（及缺失父目录）已存在，第十八轮是
     claim 时才创建；创建不烧 claim。
2. **_sync_result_written 永不按名写 claim**（纵深防御）：
   未钉住一侧（dir_fd=None）整侧跳过（连按名读该 claim 也
   不做），以结构化条目披露
   stage=result_written_sync_skipped_unpinned（经
   durability_failures 出现在 ALREADY_EVALUATED_REFUSED
   返回中）；anchor 缺失重建只经钉住的 anchor fd，原按名
   mkdir 回退已删除。result 字节在 hold_fd=None 时仍按名
   读取（只读，仅 SHA 入钉住 anchor/返回，属已披露的按名
   输入读取类）。
   - one-shot/crash-window 论证：result-exists 分支本就返回
     ALREADY_EVALUATED_REFUSED；钉住的 anchor 同步仍落
     RESULT_WRITTEN（或重建缺失 anchor 为 RESULT_WRITTEN），
     此后删 result 命中 anchor RESULT_WRITTEN/损坏 anchor
     拒绝分支，先于 in-dir claim 检查，in-dir claim 停在
     CLAIMED/COMPUTING 也无法 resume。跳过 in-dir 同步不
     削弱 one-shot。
3. **措辞限定**：模块 docstring 新增 Scope qualifier 段，
   明示第十八轮"全部钉住"未覆盖缺失目录分支及本轮修复覆盖
   范围；_PinnedDirs/_cleanup_stale_tmps/_sweep_stale_tmps/
   _sync_result_written docstring 与 body 注释同步加分支
   限定。残余保留披露未根治：持锁后换 lock 文件、lock 硬
   链接 victim、输入读取按名、安全网 best-effort 快照、
   设备节点探针打开副作用 NOT VERIFIED、真实竞态时序
   NOT VERIFIED（确定性注入只证明注入点交错下行为）；
   Windows/原生、真实 VM/断电 NOT VERIFIED。
4. **新增测试** validation/test_security_round19.py 9 项：
   缺失目录+清扫后植入 symlink（victim 预置 result/claim，
   零覆写零删除、NOT_READY、不烧 claim、fd 不泄漏、恢复后
   重跑仍拒绝/不重算）、缺失目录+create-pin 前竞态植入
   symlink 结构化拒绝、_sync_result_written 未钉住 in-dir
   跳过+anchor 同步落 RESULT_WRITTEN、未钉住+anchor 缺失
   钉住重建、正常缺失目录（含缺失父目录）创建 0700 后
   NOT_READY→13 日 INCONCLUSIVE_FINAL→重跑拒绝、竞态植入
   真实目录同步语义保留+删 result 后 anchor 拒绝、holdout
   为普通文件状态不变、措辞限定断言、矩阵指针。
5. **重冻结**：47 文件，manifest SHA256
   ad570a1909fc245db2aea4a3eab3fd11861811fc82106014446226ca0256ea8e
   （替代 1e7ffb27…；freeze_round 改
   round19_p3_missing_holdout_dir_pinning_sync_never_by_name），
   复跑 freeze SHA 不变，drift={} 实测。

## 测试结果（开发方实跑）

- 定向 round19+18+17：首跑 28 passed、1 failed（新测试措辞
  断言跨行匹配错误，修正断言）；复跑 **32 passed
  （71.79s）**。
- 全量 tests+validation（.venv/bin/python -m pytest tests
  validation -q）：**562 passed（755.74s）**，最终代码单跑；
  此前一版（仅 docstring 措辞归因修正前）亦 562 passed
  （751.45s），修正后重冻结并完整复跑，不以旧结果冒充。

## 状态

holdout 0/13 未查看表现（本轮未实跑 fetch，未查看任何
holdout 表现），滑点 n=0，P8 BLOCKED_HUMAN 0/100，
NOT DEPLOYABLE，不选参不部署无订单。待独立审计，不自称
PASS；不打最终冻结 tag。
