# NVDA Adaptive KDJ 第十三轮安全修复报告（2026-12-29，开发报告）

任务：第十三轮 P2-3～P2-6 开发修复（非审计）。
基线：第十二轮独立审计 `cd91988`（PASS P2-2，新 P2-3～P2-6）。
开发提交 SHA 见提交记录（本报告随开发提交一并落盘，文件内
不自引用提交 SHA）。工作区既有脏文件
`M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
`?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
`?? docs/label_replacement_record.md` 未提交/未覆盖/未删除。

## 结论（开发方，审计 pending）

**P2-3～P2-6 开发修复完成，待独立审计，不自称审计 PASS。**
系统仍 **NOT DEPLOYABLE**：严格隔离，只本项目；不接 NVDA
V2/券商、不下模拟盘或实盘订单、不改正式策略、不付费；
holdout 0/13 未查看任何表现；P8 BLOCKED_HUMAN 0/100；滑点
REAL/PAPER_DEMO 两池 n=0（INSUFFICIENT_EXECUTION_DATA）。
未实测项标 NOT VERIFIED（见文末）。不宣称盈利/可部署。

## 修复前复现证据（基线 cd91988 实测）

合成目录探针（未触碰真实 holdout/anchor）四项全部复现：

- P2-3：`/proc/1` 存在但 `_pid_alive(1)=False`；植入
  `.holdout_evaluation_result.json.tmp1.aaaa` 被清扫删除
  （removed、文件消失）。Windows 模拟（`fcntl=None`）：
  `_pid_alive(自身 pid)=False`，活 writer tmp 会被删。
- P2-4：植入活 PID tmp + tmp 名目录后评估返回 NOT_READY 且
  无 `tmp_cleanup` 字段，两条目均留置未披露；二次运行
  ALREADY_EVALUATED_REFUSED 同样无披露。
- P2-5：注入 post-link `_fsync_dir` PermissionError 后
  evaluate 抛 OSError（result 已落盘、claim 已烧、终扫未跑）。
- P2-6：清扫目录为普通文件时返回 `ok=True` 静默无 failure；
  矩阵全量指针指第十一轮报告；`keep` 参数无任何调用方传值
  （全仓 grep 仅定义与透传）。

另：本机可真实创建 PID namespace（`unshare --pid --fork
--mount-proc` 内层 pid=1），容器形态可实测而非仅模拟。

## P2-3 pid=1 / namespace / Windows

修复（validation/holdout_evaluator.py）：

1. `_pid_alive` 合法范围 `[2,_PID_MAX]` 改为 `[1,_PID_MAX]`，
   pid=1 正常 `os.kill(1,0)` 探测（PermissionError=存活、
   ProcessLookupError=死亡）；pid=0/负数/bool/非 int/超上限
   仍永不探测。
2. 清扫删除条件收紧：命名 pid 1 的 tmp 在 pid 1 存活且
   claim token 不匹配 anchor claim 时一律保留并记
   `skipped_live` 披露——**包括评估器自身 getpid()==1 时**
   （外国 PID namespace 共享目录时其 pid 1 writer 的 tmp 名
   与 ours 碰撞，旧逻辑 `pid != getpid()` 恰好放行删除）。
   仅 token 匹配（同 anchor + flock 已持有 ⇒ writer 已消失）
   或 pid 1 探测死亡才删除。取舍：主机上植入的 tmp1 将长期
   留置并每轮披露（非阻断），换取永不误删活 writer；result
   tmp 带 token，同 claim 残留仍可清。
3. Windows/非 POSIX 明确不支持：`fcntl=None` 时
   `_evaluate_core` 在 lock/claim/清扫之前返回
   `BLOCKED_UNSUPPORTED_PLATFORM`，什么都不创建/删除；
   `_acquire_lock` 在 mkdir 前抛 RuntimeError；删除旧 msvcrt
   锁分支（它暗示了其余代码从未具备的 Windows 支持：
   目录 fsync、kill 探测语义均未实现/未验证）。防御纵深：
   `fcntl=None` 时 `_pid_alive` 对范围合法 PID 保守报存活，
   直接调用清扫也不会删可能活着的 writer tmp。注释与实现
   对齐（模块 docstring、import 注释、清扫注释块）。
4. 证据分平台：Linux 主机 pid 1 真实探测存活；真实 PID
   namespace 内 pid 1 进程跑清扫，父进程植入的 tmp1 被
   skipped_live 保留（子进程断言 getpid()==1）；Windows
   仅模拟（monkeypatch fcntl=None）验证拒绝路径与保守活检，
   **Windows 原生/WSL2 NOT VERIFIED**（明确不支持，非已
   支持）。未放宽清扫掩盖并发：活 writer 仍跳过、入口
   failure 仍 fail-closed。

测试（validation/test_security_round13.py）：pid1 探测
spy/Permission/ProcessLookup、真实 /proc/1、pid0 永不探测
回归、tmp1 保留+披露+合法项照删、token 匹配删/不匹配留、
getpid()==1 模拟外国 tmp 保留、真实 namespace、Windows
模拟三项（活检保守、清扫不删、评估拒绝零创建）。
旧测试语义同步：round12 两个参数化表移除 pid=1 用例
（-2 项）、多异常同时存在用例改 pid1 为 skipped_live；
round9 Windows msvcrt 锁分支测试改写为不支持语义。

## P2-4 skipped_live/skipped_directory 完整披露

修复：`_evaluate_locked` 拆为入口清扫 + body，入口全报告
（removed/skipped_live/skipped_directory/failures）附到
body 的**每一个**返回（NOT_READY、drift、拒绝、阻断等），
不再只有 failure 时才披露；result 路径返回合并报告
（顶层合并 + entry/final 子报告逐字保留，ok=False 当且仅当
有 failure）；入口报告另写入落盘 result 文件
`tmp_cleanup_entry`，披露进入审计记录而非仅返回 dict
（终扫/post-link 发生在 link 之后，文件已不可变，只入
返回合并报告，已在代码注释与本报告明示）。skipped 仍非
阻断（不烧 claim、不伪装成功、条目留置可见）。

测试：入口 skipped_live+skipped_directory+removed 同时
披露且 NOT_READY 不烧 claim；阻断路径（超长名）同时披露
skipped_live；终扫 skipped_directory + 入口 skipped_live
合并披露、entry/final 子报告、落盘文件 tmp_cleanup_entry、
二次运行 ALREADY_EVALUATED_REFUSED 带入口披露且 result
字节不变；干净运行 tmp_cleanup 存在且 ok=True。

## P2-5 post-link 目录 fsync 异常捕获

修复：result link 后 `_fsync_dir(directory)` 的 OSError
捕获入合并报告 failures（stage=`post_link_fsync_dir`、
name=result 文件名、error 含异常类型与原因），不再抛错
丢弃已落盘的 one-shot 结果；终扫照常运行；result/claim
（双 RESULT_WRITTEN）不破坏，result_sha256 与落盘字节
一致；重跑 ALREADY_EVALUATED_REFUSED 带披露、不重复评估、
result 字节不变（one-shot 防重复）。返回 dict 即审计记录
（main() 以 JSON 输出）；落盘文件在 link 前已定稿，post-link
失败无法回写文件，明示于此。目录项持久性在 fsync 失败时
未被证明，如实以 ok=False 披露，不掩盖。

测试：注入 post-link fsync PermissionError——不抛错、
status 不变、failure 明细、终扫仍删植入 dead tmp、双 claim
RESULT_WRITTEN、sha 诚实、重跑拒绝不重算；post-link fsync
与终扫 unlink 双失败同时列出。

## P2-6 文档/小瑕疵

- 矩阵（docs/L1_L12_ACCEPTANCE_MATRIX.md）标题与全量指针
  更新至第十三轮报告，计数更新 495 collected，追加第十三
  轮段落与新 manifest SHA；REGISTRY 追加 round13 amendment。
- 清扫目录存在但非目录（普通文件/fifo）记结构化 failure
  （stage=directory），入口评估 fail-closed
  BLOCKED_STALE_TMP_CLEANUP 不烧 claim；仅真正缺失为 clean
  （holdout 目录积累前不存在属正常）。符号链接目录拒绝
  语义不变。
- `keep` 参数无调用方，删除（`_cleanup_stale_tmps` 与
  `_sweep_stale_tmps` 签名均移除，测试断言 TypeError）。
- 注释/实现/测试/文档同步：模块 docstring 第十三轮段、
  清扫注释块、freeze_round 标签
  `round13_p2_3_p2_6_pid1_windows_disclosure_fsync`。

测试：普通文件/fifo/缺失三态、holdout 路径为文件时评估
阻断不烧 claim、keep 已删、矩阵指针为第十三轮报告。

## 测试与冻结（开发方数字，待审计复跑）

- 新增 validation/test_security_round13.py **20 项**全过
  （30.49s）；旧测试调整：round12 -2 参数化用例、round9
  Windows 用例改写（1 项）。
- 安全定向回归（round13+12+11+10+holdout_evaluator+round9）：
  首跑 118 passed + 1 failed（文档一致性：REGISTRY/矩阵未记
  新 manifest SHA，补齐后该项单独复跑 1 passed），即定向
  共 119 项全过口径（389.52s + 单项复跑）。
- 全量 tests+validation **连续两次真实全跑**：
  第一次 495 passed（511.99s）；第二次 495 passed
  （506.07s）。两次均为完整 tests+validation，非分段拼接。
  命令：`HOME=/home/hatch .venv/bin/python -m pytest tests
  validation -q`。
- 重冻结 47 文件，manifest SHA256
  `b7defd8b8c3fd530e1169ac4437b3530dd70670849838dfe84ff8421cc935c0b`
  （替代 9c16ee09…，仅 holdout_evaluator.py/
  freeze_manifest.py 哈希与 freeze_round 变化）；两阶段
  重跑 SHA 不变；独立重算脚本（不 import 评估器哈希函数）
  47/47 零 mismatch；`_drift()={}`。
- 提交前密钥扫描：本轮全部改动文件按 token/密钥模式
  扫描零命中（SCAN_CLEAN）。

## 状态与残余风险

- Holdout **0/13** NOT_READY，未查看表现；P8 BLOCKED_HUMAN
  0/100；滑点两池 n=0。L1-L12 不变：PASS 6 / PARTIAL 6 /
  FAIL 0。
- NOT VERIFIED：Windows 原生/WSL2（明确不支持）、真实
  VM 替换恢复、真实时间常驻、真实断电 fsync 语义、真实
  容器部署形态（namespace 清扫已实测，完整容器部署未测）。
- 残余取舍：植入 tmp1/活 PID tmp/目录条目长期留置并披露
  （非阻断披露残留，人工移除）；入口 fail-closed 的显式
  DoS 取舍不变；post-link fsync 失败时目录项持久性未证明
  （已披露，claim 意图先行保证不重算）；本地程序性封堵非
  密码学（N-3 已声明）。
- 独立审计 pending：本报告为开发报告，审计结论待独立
  只读审计后由父级补记。策略无正期望证据，NOT DEPLOYABLE。

下一轮：独立复审 P2-3～P2-6；holdout 每小时积累，≥13 完整
日且主组 n≥30 后一次性评估；P8 等 frank 集中标注。

---

## 独立只读审计结论（第十三轮，2026-12-29）

审计对象：开发提交 `0c2f150f3977d599fa677cb67f2f00f6861b418c`。
审计方式：只读（除本报告外未修改被审计代码）；自写攻击探针
（合成目录，未触碰真实 holdout/anchor，未查看 holdout 表现，
未接 V2/券商/下单），不只复用开发测试。

### 结论：PASS（P2-3～P2-6 范围）

未发现 P0/P1。系统仍 **NOT DEPLOYABLE**；holdout 0/13；
P8 BLOCKED_HUMAN 0/100；滑点两池 n=0。PASS 仅指本轮
P2-3～P2-6 修复范围，不等于策略/部署验收。

### 逐项判定

- **P2-3 pid=1/namespace/Windows：PASS。**
  自写探针：os.kill spy 证 pid 1/2/4194304 正常探测、
  0/负数/bool/非 int/>4194304/2147483648 永不探测；
  pid=1 PermissionError=存活、ProcessLookupError=死亡、
  其他 OSError=死亡；真实 `/proc/1` 存活。批量清扫混合
  植入：tmp1 无 token 保留+`skipped_live`、token 匹配删除、
  token 不匹配保留、活 sleeper pid 保留、死 pid 与自身
  pid 残留删除、tmp 名目录 `skipped_directory`、符号链接
  tmp 只删链接目标完好、fifo tmp 删除、正式 result/claim
  内容不变。模拟 getpid()==1 时外国 tmp1 保留、token
  匹配才删。**真实 PID namespace**（`unshare --pid --fork
  --mount-proc`）：子进程确为 pid 1 且 `_pid_alive(1)=True`，
  以评估器入口跑 NOT_READY，父进程植入的外国 tmp1 保留并
  披露、死 pid tmp 删除。Windows 模拟（`fcntl=None`）：
  评估返回 `BLOCKED_UNSUPPORTED_PLATFORM`，植入
  dead/live/dir/formal result 的整树快照（文件名+SHA256+
  mtime）前后逐项相同——零创建零删除；hold/anchor 不存在
  时亦不创建；`_acquire_lock` 在 mkdir 前抛 RuntimeError；
  `_pid_alive` 对合法 PID 保守报存活、非法仍 False；
  直接调用清扫不删合法 PID tmp。旧 msvcrt 分支已删
  （仅注释/历史 amendment 提及，REGISTRY round13 amendment
  已声明 supersede）。
- **P2-4 skipped 披露：PASS。** 入口活 pid+目录+死 pid
  同时植入：NOT_READY 返回三类全披露且不烧 claim；
  `BLOCKED_STALE_TMP_CLEANUP`（超长名）同时披露
  skipped_live 与 failure；注入 drift、损坏 anchor 两条
  阻断路径均带 `tmp_cleanup`。终扫（COMPUTING 期间植入
  dead/live/dir）：合并报告顶层+entry/final 子报告齐全，
  落盘 result 含 `tmp_cleanup_entry`；二次运行
  `ALREADY_EVALUATED_REFUSED` 带入口披露、result 字节与
  mtime 不变。注：合并顶层同一 skipped 名在 entry/final
  两扫均出现时会出现两次（子报告可区分），属逐扫披露
  非丢失。清扫前返回（`CONCURRENT_EVALUATOR_REFUSED`、
  符号链接路径、平台不支持）无 `tmp_cleanup`——彼时未
  持 flock/未清扫，tmp 原样保留，属设计边界（见残余）。
- **P2-5 post-link fsync：PASS。** 注入 post-link 目录
  fsync `OSError(ENOSPC)`：不抛错、status 不变、
  `tmp_cleanup.ok=False`、failure stage=
  `post_link_fsync_dir` 含异常类型与原因；终扫照跑
  （dead 删除、live/dir skipped 披露；终扫自身 fsync
  同因失败亦以 stage=`fsync_dir` 并列披露，不掩盖）；
  result_sha256 与落盘字节一致，双 claim 均
  RESULT_WRITTEN 且 claim_id/result_sha256 与落盘一致；
  重跑拒绝不重算。post-link fsync 与终扫 unlink 双失败
  （EIO 注入）两条 failure 同时列出，result 已落盘。
  干净运行正式 result/claim 完整：entry+final 均 ok、
  无 tmp 残留、one-shot 完好。
- **P2-6 文档/小瑕疵：PASS。** 清扫路径为普通文件/fifo/
  断链/socket 均结构化 failure（stage=directory），仅
  真正缺失为 clean；hold 路径为普通文件时评估
  `BLOCKED_STALE_TMP_CLEANUP` 不烧 claim、文件未动。
  `keep` 参数两签名均已删、传值 TypeError。矩阵指针、
  计数 495、manifest SHA 与 REGISTRY round13 amendment
  一致（历史 amendment 中 msvcrt 旧述已被 round13
  amendment 明确取代）。

### 审计方实测数字

- 自写攻击探针 **37/37 通过**（含真实 namespace 评估器
  入口、Windows 模拟整树快照零变更、post-link ENOSPC/EIO
  注入、披露矩阵、清扫路径四态）。
- 全量 tests+validation 审计方单跑一次：
  **495 passed（516.10s）**，命令
  `HOME=/home/hatch .venv/bin/python -m pytest tests
  validation -q`。
- 冻结清单独立重算（不 import 评估器哈希函数，正则取
  代码常量做归一化）：**47/47 零 mismatch**，manifest
  SHA256
  `b7defd8b8c3fd530e1169ac4437b3530dd70670849838dfe84ff8421cc935c0b`
  与代码常量一致，freeze_round=
  `round13_p2_3_p2_6_pid1_windows_disclosure_fsync`，
  `_drift()={}`，传递闭包+extra 覆盖无缺项。
- Git 工作区受保护脏文件未动：`M
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`（SHA256 aa4d9b8d…）、
  `?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`
  （f1e42cb0…）、`?? docs/label_replacement_record.md`
  （e0a81d13…），审计前后哈希一致；本审计提交仅含
  本报告文件。

### 新残余（P2，非阻断，列入后续轮次）

- **P2-7（新）清扫前路径类型异常未结构化**：anchor 目录
  路径为普通文件/fifo 时 `_acquire_lock` mkdir 抛
  `FileExistsError`、lock 路径为目录时抛
  `IsADirectoryError`，均未捕获直达调用方（无结构化
  BLOCKED 返回、无 tmp_cleanup 披露）。实测副作用剖面
  fail-closed：不烧 claim、不建 result/claim、植入 tmp
  与植入文件原样保留，故非 P0/P1；但与 P2-6 的结构化
  失败口径不一致，操作员误配/植入只会得到 traceback。
  修复要求：`_evaluate_core`/`_acquire_lock` 将此类
  OSError 收敛为结构化 BLOCKED 返回（仍零创建零删除）。
  同类清扫前返回无 tmp_cleanup 披露（并发拒绝/符号
  链接/平台不支持）建议一并明示为设计边界或补字段。

### NOT VERIFIED（不因本轮 PASS 改变）

- Windows 原生 / WSL2：**NOT VERIFIED**（明确不支持，
  仅模拟拒绝路径已验；原生语义未测）。
- 真实容器部署形态：**PARTIAL**（真实 PID namespace
  清扫+评估器入口已验；完整容器部署/共享卷并发未测）。
- 真实 VM 替换恢复、真实时间常驻、真实断电 fsync
  语义（post-link fsync 失败时目录项持久性未证明，
  已披露）：**NOT VERIFIED**。
- L1-L12 不变：PASS 6 / PARTIAL 6 / FAIL 0；策略无
  正期望证据，NOT DEPLOYABLE。

下一轮：处理 P2-7 并独立复审；holdout 积累至 ≥13 完整
日且主组 n≥30 后一次性评估；P8 等 frank 集中标注。
