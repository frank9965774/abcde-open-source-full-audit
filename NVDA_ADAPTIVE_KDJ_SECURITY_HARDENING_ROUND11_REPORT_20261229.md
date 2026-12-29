# NVDA Adaptive KDJ 第十一轮安全加固报告（开发方，2026-12-29）

任务：NVDA_ADAPTIVE_KDJ_SECURITY_HARDENING_ROUND11_20261229
基线：HEAD `a5be594`（第十轮独立审计 PASS N-0..N-8，新 P2-1
result tmp 残留）；开发提交 `bdb59fadf23e4afdb037c2201118532309b8260b`。
工作区既有脏文件 `M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
`?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
`?? docs/label_replacement_record.md` 未提交/未覆盖/未删除。

## 结论（开发方口径，非独立审计结论）

第十轮新问题 P2-1（result tmp 残留）已修复并有真实子进程 kill
测试证据（见下）。**本报告不自称审计通过/PASS**；独立审计一节
留待审计方。系统仍 **NOT DEPLOYABLE**：不接 NVDA V2/券商、不
下单、不改正式策略、不付费；holdout 0/13 未查看任何表现；
P8 BLOCKED_HUMAN 0/100；滑点两池（REAL/PAPER_DEMO 分池）n=0；
费用 4.20、滑点 2/5/10bp 口径不变；E21-E25 未调参。未实测项
标 NOT VERIFIED。

## P2-1 修复前证据（本轮实测复现）

合成 30 日、真实子进程 kill（第十轮 kill 脚本模式）：

- intent 点 kill（意图已同步、result 未 link）：holdout 目录残留
  1 个 `.holdout_evaluation_result.json.tmp<pid>.<rand>`，权限
  `0660`（umask 继承，组可读）；续跑返回
  ALREADY_EVALUATED_REFUSED 后 tmp 仍在。
- after_link kill（result 已 link、tmp 未删）：同样残留 1 个
  `0660` tmp，续跑拒绝后仍不清理。
- 该 tmp 含完整 result 内容，故第十轮审计口径成立：对能读本地
  文件系统者 tmp 即披露通道（未跨新权限边界，P2）。

根因定位（validation/holdout_evaluator.py 原代码）：result tmp
在 RESULT_WRITTEN 意图同步前以普通 `open("w")` 创建（权限随
umask），仅在 link 成功或 link FileExistsError 两条路径 unlink；
COMPUTING 续跑、RESULT_WRITTEN 拒绝、ALREADY_EVALUATED 等路径
均无清理；claim 原子写 tmp 同理。

## 修复设计

1. **创建即 0600**：result tmp 改 `tempfile.mkstemp`
   （O_EXCL 不可预测名、模式 0600 与 umask 无关），文件名带
   pid + claim_id 前 16 位 token：
   `.holdout_evaluation_result.json.tmp<pid>.<claim16>.<rand>`。
   claim 原子写（`_atomic_write_json`）同样 mkstemp 0600。
   claim/锚/result 文件 0600（result 经 tmp link 继承 0600）；
   新建 holdout/锚目录 0700（fetch_holdout 建目录同步 0700）。
   既有目录不 chmod（真实 holdout/锚目录现为 2770、组 nogroup，
   只读核查；文件级 0600 为披露控制，避免改动既有部署权限）。
2. **非 kill 退出 finally 删除**：result 写入段（写 tmp → 意图
   同步锚+目录 claim → os.link）整体 try/finally，写失败/意图
   同步异常/link 异常/已存在拒绝/成功 link 后均删 tmp。link
   成功后 tmp 是 result 的第二硬链接，删 tmp 不删正式 result。
3. **kill 后入口清扫**：`_evaluate_locked` 入口（持 flock 后、
   任何状态判定前）清扫 holdout 目录 result+claim 陈旧 tmp 与
   锚目录 claim tmp；link 成功后终扫一次（清 compute 期间被
   植入的 tmp）。因此正常恢复（COMPUTING 续跑）、评估拒绝
   （ALREADY_EVALUATED/ALREADY_CLAIMED/锚损坏/数据 mismatch/
   drift/NOT_READY 等全部拒绝路径）都先清扫。
4. **并发安全**：清扫只在持实例 flock 时执行；并发评估器输家
   返回 CONCURRENT_EVALUATOR_REFUSED 且不做任何清理，不可能
   删掉赢家正在写的 tmp。额外防线（异锚同目录病理情形）：tmp
   名中 pid 存活且非本进程、且 claim token 不匹配锚 claim 时
   跳过删除（fail-safe，pid 复用至多延迟到下一轮清理）；token
   匹配锚 claim 时 flock 已证明写者不在，可删。旧版无 token
   的 legacy tmp 名同样识别清理。
5. **不破坏 one-shot**：只删精确匹配 `.{RESULT|CLAIM}.tmp*`
   前缀的普通文件/符号链接本身（不跟随链接、不删目标）；
   目录条目跳过；正式 result 与 claim 文件永不触碰，清扫不
   改 claim 状态。BLOCKED_PATH_REDIRECT（HOME 不符）与
   BLOCKED_SYMLINKED_PATH 路径不做清理（不触碰权威目录/不
   穿越符号链接删除），下一轮正确 HOME 入口清扫。

## 各阶段崩溃恢复测试（真实子进程 kill）

新增 `validation/test_security_round11.py` 14 项。合成日；
CAP_DAYS 在子进程与父进程同 patch 为 13（=MIN_DAYS）使 13 日
达 cap 走 INCONCLUSIVE_FINAL 同一 claim/tmp/意图/link 路径
（未 patch 的 30 日路径由第十轮测试覆盖）。kill =
子进程 `os._exit(137)`，无 finally/atexit，等同 SIGKILL。

| kill 阶段 | kill 后 tmp | 续跑/拒绝 | 清理后 |
|---|---|---|---|
| COMPUTING 同步后 | 0 | 续跑成功 INCONCLUSIVE_FINAL | tmp 0 |
| tmp 写完、意图同步前 | 1（0600） | 同 claim 续跑成功 | tmp 0，绩效仅在正式 result |
| 锚意图同步后、目录 claim 同步前 | 1（0600） | ALREADY_EVALUATED_REFUSED | tmp 0，无 result，标记串全目录扫描 0 命中 |
| 意图同步后、link 时 | 1（0600） | ALREADY_EVALUATED_REFUSED | tmp 0，无 result，标记串 0 命中 |
| link 后、tmp 未删 | 1（0600） | ALREADY_EVALUATED_REFUSED | tmp 0，正式 result 逐字节不变 |
| tmp 已删、fsync 时 | 0 | ALREADY_EVALUATED_REFUSED | tmp 0，result 不变 |
| 清理清扫中途 kill | 剩 1 | 下一轮拒绝并清完 | tmp 0，result 不变 |

另：意图同步异常（非 kill）两点注入——锚同步前异常 tmp 立即
删除且可续跑；锚同步后异常 tmp 立即删除且永久拒绝、标记串
0 命中。植入 legacy tmp 在 NOT_READY 拒绝路径被清；植入
result+tmp 时 tmp 清、result 原样；tmp 符号链接只删链接不删
目标、tmp 目录条目保留；活 pid 外来 tmp 保留、进程死后清除；
持锁并发输家不清扫、释放后清扫；权限断言 result/claim/锚
0600、锚目录 0700。标记串为 result 独有字段 `primary_gate`，
清理后除正式 result 外任何文件不含之，证明无法经残留文件
读取完整绩效。定向运行：14 passed（100.98s）。

## N-0..N-8 回归

N-0..N-8 逻辑未改（仅 tmp/权限/清扫与建目录模式）。第十轮
24 项攻击测试在全量内全过：唯一 HOME=/home/hatch（配置
eb27c244… 不变）、双 HOME 复制攻击阻断、claim/result 不可
重复评估、count_only 纯聚合、底层入口护栏、逐根时间戳、
退化日拒绝、Store 护栏、E4 线程隔离均无回归。真实
evaluate() 实测 NOT_READY、holdout_days=0（0/13，只积累
不查看表现；DATA_MANIFEST 计数 0，未跑积累器取数）。

冻结清单：改动冻结内文件（holdout_evaluator.py、
fetch_holdout.py、freeze_manifest.py）按既有流程重冻结，
47 文件不变，清单 SHA256
`e42353ed2a580a6a4522db21dd0b2894e9c3db0325dfe1fa1c221f4f6097b84b`
（取代第十轮 0198552e…），freeze_round 更新为
round11_p2_1_result_tmp_cleanup；评估器常量双向锁同步，
重跑 freeze SHA 不变，`_drift()`={}。REGISTRY/矩阵已更新
新 SHA 与 422 tests，一致性测试在全量内通过。
注：并发任务随后提交 `42f90a5`（Store 线程安全）并再次
重冻结，当前 HEAD 清单 SHA 为
`0b8e493dd4f41cfc524aed381332a869fc64c56a51e17a7bb16f92f906ed3fd7`
（47 文件，`_drift()`={} 实测）；e42353ed… 为本轮开发提交
bdb59fa 的清单 SHA，P2-1 代码未被该提交改动（仅评估器
清单常量随重冻结更新）。

## 全量测试连续记录

收集 422 tests（第十轮 408 + 本轮 14）。共享工作区在本轮
期间有并发任务改动冻结内文件 database/store.py（非本轮
改动、未触碰/未提交），工作区全量因此出现 drift 失败
（23 failed/399 passed，均为 BLOCKED_PROTOCOL_DRIFT 连锁）；
故全量连跑在开发提交 bdb59fa 的干净归档树（git archive）
执行，HOME=/home/hatch：

- 第 1 次：422 passed（633.09s），EXIT 0。
- 第 2 次：422 passed（509.47s），EXIT 0。

密钥扫描：本轮 diff+新测试文件 738 行，私钥头/GitHub token/
AWS key/通用 api_key·secret·password·token 赋值/Bearer/
Longbridge 凭证模式扫描全部 0 命中。提交只含本轮 7 文件，
未提交 ALL.txt/.venv/密钥/并发任务文件。

## 环境验证状态

- Linux 干净安装：实测。/tmp 干净副本（排除 .venv/.git/
  ALL.txt）新 venv（系统 Python 3.12.3）+ pip 重装
  requirements-base.txt（pytest 9.2.0）成功；drift={}、
  清单 SHA 一致、evaluate NOT_READY 0/13、deployment
  fingerprint pinned_match=true。deployment init 未对真实
  权威家执行（避免触碰真实状态），此点如实声明。
- Windows 原生：NOT VERIFIED。WSL2：NOT VERIFIED。
  真实 VM 替换恢复：NOT VERIFIED。真实时间常驻：
  NOT VERIFIED。均无环境，不用模拟冒充。

## L1-L12 / Holdout / 残余风险

L1-L12 状态不变：PASS 6 / PARTIAL 6 / FAIL 0，P8
BLOCKED_HUMAN 0/100，矩阵已更新至第十一轮。Holdout 0/13
NOT_READY，未查看表现；滑点 REAL/PAPER_DEMO 两池 n=0。
残余：本地代码程序性封堵非密码学（私有令牌可导入，N-3
已声明）；删数据家+锚可 defeating 本地锚（git+已发布 SHA
为外部锚）；kill 后若永不再运行评估器，0600 tmp 仍留在
磁盘（下一次入口清扫才删）；活 pid 复用可延迟清理一轮；
既有目录权限未收紧（2770，靠文件 0600）；并发任务已
提交并重冻结（见上注），当前 drift 为空。策略无正期望证据，NOT DEPLOYABLE。

## 独立审计

待审计（本节留待独立审计方填写；开发方不自称审计通过）。
GitHub 同名文件上传与 Raw 逐字节核实结果见交付记录
（文件自引用限制，不写入本文件）。
