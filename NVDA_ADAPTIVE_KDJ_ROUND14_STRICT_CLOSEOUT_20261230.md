# NVDA Adaptive KDJ 第十四轮严格收尾报告（定稿）

日期：2026-12-30（北京时间）
范围：仅 `~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/`；与 NVDA V2 /
四版本 / formal executor / 正式 DB 完全隔离；不连 Longbridge、
不下单、不付费、不选参、不部署；合成数据；不看 holdout 表现。
状态：**定稿**。全部占位符已以实测证据填入（grep 复核无占位符
残留，见第四节）；不声称全部完美，例外与 NOT VERIFIED 如实
披露（探针 35 例外、error 类型 nuance、设备节点 NOT VERIFIED）。
结论：**NOT DEPLOYABLE**。

证据基线：第十四轮报告
`NVDA_ADAPTIVE_KDJ_SECURITY_HARDENING_ROUND14_REPORT_20261230.md`；
开发 commit `9c3e4ed`；独立审计 commit `0415837`。严格收尾
补齐证据在当前代码基线（HEAD
`213854d0c2887b1974d303ac698e64dca2c11367`，含第十五至二十轮
后续硬化）上实测，不回填为第十四轮当时证据。

注：frank 一至六条按协调者给出的原文要点逐项核对（一 P2-7
结构化 fail-closed、二清扫前披露、三故障注入、四严格测试
连续两次 + 审计探针 + 审计全量 + manifest + 脏文件、五验证
计划、六边界），不虚构原文措辞。

## 一、frank 一至六条逐项对照表（要求 / 当时证据 / 差距 / 严格收尾补齐）

| # | 要求（协调者原文要点） | 当时证据（第十四轮） | 差距 | 严格收尾补齐证据（当前基线实测） |
|---|---|---|---|---|
| 1 | P2-7 结构化 fail-closed：清扫前路径类型异常结构化拒绝（anchor 普通文件/fifo/父文件、lock 目录/fifo/socket/device），零创建零删除、不烧 claim、植入文件原样保留 | 开发 commit 9c3e4ed：`_acquire_lock` 预检 + `BLOCKED_ANCHOR_PATH` 结构化返回；+10 回归测试全树快照断言 | 静态误配/植入场景已覆盖；预检与 mkdir/open 间 TOCTOU 竞态当时未根治（后立 P2-8 候选，第十五轮起处理，不属第十四轮当时证据）；lock 设备节点当时未实测 | 独立审计自写探针 37 项：35 通过、0 失败、2 NOT VERIFIED（lock 与 anchor 字符设备节点 mknod EPERM，无法构造，未实测）；fd 无泄漏；静态场景全树快照零创建零删除零 claim。**例外（探针 35）**：缺失中间目录后注入 EACCES，残留空中间目录（已披露设计行为，字面零创建不成立，无 claim/删除）。**error 类型 nuance**：lock 目录 error 为通用 OSError（lstat 预检拒绝），非字面 IsADirectoryError |
| 2 | 清扫前披露：全部清扫前返回统一 tmp_cleanup 披露（ok=False、not_run），不冒充清扫成功 | `_tmp_cleanup_not_run(reason)` 应用于 BLOCKED_UNSUPPORTED_PLATFORM / BLOCKED_SYMLINKED_PATH / CONCURRENT_EVALUATOR_REFUSED / BLOCKED_ANCHOR_PATH / BLOCKED_PATH_REDIRECT 五类返回；回归测试断言披露字段 | 无已知差距 | 审计探针 37 项覆盖清扫前返回披露（35 通过、0 失败，2 项设备节点 NOT VERIFIED 与披露无关）；无新增差距 |
| 3 | 故障注入：权限拒绝、平台不支持、竞态等异常路径以故障注入验证 fail-closed | 第十四轮回归测试含路径类型植入与结构化拒绝断言 | 当时注入覆盖有限；真实 EACCES/真实时序未验 | 本轮探针含故障注入：权限拒绝为注入式（root 环境，真实 EACCES NOT VERIFIED）；平台不支持为 Mock（Windows 原生 NOT VERIFIED）；竞态为确定性注入（真实时序 NOT VERIFIED）。探针 35 即注入 EACCES 后残留空中间目录的例外，见第 1 条 |
| 4 | 严格测试：全量连续两次 + 审计探针 + 审计独立全量 + manifest 一致 + 脏文件原样保留 | 当时仅单次完整全跑 `505 passed in 494.98s`（另有一次约 213s 被 SIGTERM 终止、无输出，属环境中断不计）；审计探针 28/29（lock 设备节点 mknod EPERM，NOT VERIFIED）；审计未独立复跑全量 505；manifest f5e8a4e7…、47 文件、drift={}、审计独立重算 47/47 | **差距一：未达成连续两次**（单次 505，SIGTERM 中断次不计）。**差距二：探针 28/29，设备节点 NOT VERIFIED**。**差距三：全量为开发方结果，审计未独立复跑** | 全量连续两次（同一命令 `.venv/bin/python -m pytest tests validation -q`）：独立审计 `575 passed in 804.47s` exit 0；开发方同命令 `575 passed in 814.89s` exit 0。审计探针 37 项 35 通过、0 失败、2 NOT VERIFIED（设备节点，见第 1 条）。manifest 独立重算 47/47，SHA256 `b0119a22ff83bb0b032ce3399f4e35b9467cea5459dcdfdfb2d65b0ad24b6e10`，`_drift()` = `{}`。三个脏文件原样保留、未覆盖/删除/提交：`M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、`?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、`?? docs/label_replacement_record.md`（提交前后 git status 对照核对） |
| 5 | 验证计划：真实环境验证（容器/共享卷/VM 替换/常驻/断电）有计划且 NOT VERIFIED 如实标注，不冒充已验 | 当时报告仅在「未完成 / NOT VERIFIED」中列明 Windows/WSL2、真实容器、VM 替换、断电 fsync 为 NOT VERIFIED；验证计划当时未建 | **差距：验证计划当时未建** | 已补建 `docs/REAL_ENVIRONMENT_VERIFICATION_PLAN.md`：真实容器部署、共享卷并发、VM 替换恢复、常驻运行、断电持久性五项，每项含目的、方法步骤、通过判据、证据要求、失败处置；**五项全部 NOT VERIFIED**（未实测）。计划建立不等于已验证 |
| 6 | 边界：隔离（不连 V2/Longbridge、不下单、不看 holdout、P8 BLOCKED_HUMAN）、NOT DEPLOYABLE 如实维持 | 第十四轮报告明示隔离、holdout 0/13、滑点 n=0、P8 BLOCKED_HUMAN、NOT DEPLOYABLE | 无已知差距 | 本轮维持：holdout **0/13** 未查看；滑点 **n=0**；P8 **BLOCKED_HUMAN 0/100**；系统 **NOT DEPLOYABLE**。不连 V2/Longbridge、不下单、不部署 |

## 二、差距补齐状态（实测证据）

- 全量连续两次：独立审计 `.venv/bin/python -m pytest tests
  validation -q` = **575 passed in 804.47s**，exit 0；开发方
  同命令 = **575 passed in 814.89s**，exit 0。当前状态：
  **已达成连续两次**（第十四轮当时的单次 505 差距已补齐；
  数字为当前基线 575，不回填当时）。
- 审计探针：独立审计自写探针 **37 项：35 通过、0 失败、
  2 NOT VERIFIED**（lock 与 anchor 字符设备节点 mknod EPERM
  无法构造，未实测）；fd 无泄漏；静态场景全树快照零创建
  零删除零 claim。当前状态：**通过（设备节点 NOT VERIFIED
  除外）**，且有两项如实披露的 nuance——
  - **探针 35 例外**：缺失中间目录后注入 EACCES，残留空中间
    目录（已披露设计行为，字面零创建不成立，无 claim/删除）；
  - **error 类型 nuance**：lock 目录 error 为通用 OSError
    （lstat 预检拒绝），非字面 IsADirectoryError。
  权限拒绝为注入式（root 环境）、平台不支持为 Mock、竞态为
  确定性注入；真实 EACCES / 真实时序 / Windows NOT VERIFIED。
- 审计独立复跑全量：独立审计亲自执行全量 **575 passed in
  804.47s** exit 0（第十四轮当时审计未独立复跑的差距已补齐）。
  当前状态：**已独立复跑通过**。
- manifest：独立重算 **47/47**，SHA256
  `b0119a22ff83bb0b032ce3399f4e35b9467cea5459dcdfdfb2d65b0ad24b6e10`，
  `_drift()` = `{}`。当前状态：**一致，无漂移**。
- 脏文件：`M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
  `?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
  `?? docs/label_replacement_record.md` 三件原样保留，未覆盖/
  删除/提交；提交前后 git status 对照核对。
- 验证计划：已建 `docs/REAL_ENVIRONMENT_VERIFICATION_PLAN.md`，
  五项全部 NOT VERIFIED（未实测），见第三节。

## 三、验证计划引用

`docs/REAL_ENVIRONMENT_VERIFICATION_PLAN.md`：真实容器部署、
共享卷并发、VM 替换恢复、常驻运行、断电持久性五项，每项含
目的、方法步骤、通过判据、证据要求（日志/SHA/快照）、失败
处置；全部明确标 NOT VERIFIED（未实测）；与 V2/formal 隔离、
合成数据、不下单。任一项 PASS 不单独构成部署授权。

## 四、占位符清零证据

定稿后对本文件 grep 占位符模式（双花括号占位符），结果无
残留（命令与输出随提交证据一并核对：grep 无匹配、exit 1）。
原骨架占位符（FULL_RUN_1_RESULT / FULL_RUN_2_RESULT /
FULL_RUN_STATUS / PROBE_RESULT / PROBE_STATUS /
AUDIT_FULL_RERUN_RESULT / AUDIT_FULL_RERUN_STATUS /
MANIFEST_SHA256 / MANIFEST_STATUS）已全部填为第二节实测证据。

## 五、NOT VERIFIED 清单

- lock 与 anchor 字符设备节点探针（mknod EPERM）：**NOT
  VERIFIED**（2 项，未实测；与 fifo/socket 同走拒绝路径的
  推断不冒充实测）。
- 探针 35 例外：缺失中间目录后注入 EACCES 残留空中间目录，
  字面零创建不成立（已披露设计行为，无 claim/删除）。
- 真实容器部署 / 共享卷并发 / VM 替换恢复 / 常驻运行 /
  断电持久性：**NOT VERIFIED**（计划已建，未实测）。
- Windows 原生 / WSL2：NOT VERIFIED（明确不支持，平台不
  支持路径仅 Mock 验证）。
- 真实 EACCES（root 环境，权限拒绝为注入式）、真实竞态
  时序（竞态为确定性注入）：NOT VERIFIED。
- 滑点校准 n=0（INSUFFICIENT_DATA）；手续费 $4.20/往返与
  滑点假设为冻结假设，非实测。

## 六、holdout / P8 / 部署结论

- holdout **0/13**：未查看任何表现；未达 ≥13 完整日 +
  主组 n≥30 前不做一次性评估，不在 holdout 调参。
- P8 人工标注 **BLOCKED_HUMAN 0/100**，regime 准确率未验证。
- 策略无正期望证据，单日/历史回测不证明盈利。
- 系统 **NOT DEPLOYABLE**。第十四轮严格收尾的测试/探针/
  manifest/验证计划差距已按上表补齐并如实披露例外与
  NOT VERIFIED；这不构成部署授权，部署须另经独立审计与
  frank 明确批准。
