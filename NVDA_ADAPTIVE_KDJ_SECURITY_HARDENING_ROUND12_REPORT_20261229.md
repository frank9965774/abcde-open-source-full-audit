# NVDA Adaptive KDJ 第十二轮安全修复报告（2026-12-29）

任务：NVDA_ADAPTIVE_KDJ_SECURITY_HARDENING_ROUND12_20261229
基线：第十一轮独立审计 `d61169b`（PASS P2-1，新 P2-2）；并发
logrotate 提交 `682316e`；开发提交
`59f2f664780bfd7ad7eeba5cc106c2883b2b0a35`。
工作区既有脏文件 `M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
`?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
`?? docs/label_replacement_record.md` 未提交/未覆盖/未删除。

## 结论

**独立只读审计 PASS（P2-2 范围），无新 P0/P1；新 P2 四项
（P2-3～P2-6）列入后续轮次。** 系统仍 **NOT DEPLOYABLE**：
不接 NVDA V2/券商、不下模拟盘或实盘订单、不改四个正式
NVDA 策略、不付费；holdout 0/13 未查看任何表现；P8
BLOCKED_HUMAN 0/100；滑点 REAL/PAPER_DEMO 两池 n=0
（INSUFFICIENT_EXECUTION_DATA）。未实测项标 NOT VERIFIED。

## P2-2 修复前证据

第十一轮审计发现、开发方本轮实测复现：植入
`.holdout_evaluation_result.json.tmp2147483648.aaaaaaaa` 后
`_pid_alive(2147483648)` 抛
`OverflowError: signed integer is greater than maximum`，
`_cleanup_stale_tmps` 整体崩溃，排在其后的合法死 PID tmp
同样未被清理。根因：`_TMP_NAME_RE` 的 PID 字段为无界
`\d+`，`_pid_alive` 未做范围校验即 `os.kill(pid, 0)`，
且清扫无逐条异常隔离。

## 修复设计

1. **PID 限界**：`_TMP_NAME_RE` PID 字段改为 `-?\d{1,20}`，
   base 字符集收紧。`_pid_alive` 先校验后探测：bool、非 int、
   pid=0（进程组，永不 `os.kill(0,0)`）、pid=1、负数、
   pid>4194304（Linux `PID_MAX_LIMIT=2^22`）一律返回 False
   且不调用 `os.kill`；`OverflowError/ValueError/OSError`
   亦捕获。无效 PID 的 tmp 按失效残留删除；超 20 位或不可
   解析的前缀名记结构化失败 `unrecognized_tmp_name`，不静默
   遗留。
2. **逐条隔离与结构化状态**：`_cleanup_stale_tmps` /
   `_sweep_stale_tmps` 返回
   `{ok, removed, skipped_live, skipped_directory,
   failures:[{name,stage,error}]}`；iterdir/lstat/unlink/
   fsync_dir 每个 OSError 单独记录并继续处理后续条目；符号
   链接清扫目录拒绝跟随记失败；正式 result/claim、活
   foreign writer tmp、目录条目、符号链接目标不删（第十一
   轮语义保留）。`_atomic_write_json` 与 result tmp 的
   finally unlink 失败不再掩盖原异常或崩掉调用方。
3. **入口 fail-closed**：入口清扫有 failures 时返回
   `BLOCKED_STALE_TMP_CLEANUP` + `tmp_cleanup` 明细，在
   claim/计算之前拒绝，不烧 one-shot、不伪装清理成功；合法
   后续 tmp 仍已清。终扫失败（result 已 link、claim 已烧）
   以 `tmp_cleanup` 明示在返回结果中。

## 攻击测试（开发方，新增 33 项）

`validation/test_security_round12.py` 33 项覆盖：
PID=2147483648、超长 25 位、PID=0、PID=1、负数及非法
格式、无效 PID 永不调用 kill（monkeypatch 记录断言）、注入
OverflowError、unlink/iterdir/lstat/fsync PermissionError
隔离、单个恶意文件排在合法残留之前、多个异常文件同时存在
（huge+0+1+负数+拒绝 unlink+活 writer+目录+符号链接）、
入口阻断不烧 claim、终扫失败明示、只读目录真实 EACCES
（当前进程 root 绕过权限，故以 `setpriv` 以 nobody 对复制
树实跑，非 monkeypatch 冒充）、真实子进程 SIGKILL 中途
清扫后下一轮清完、正式 result/claim 字节不变。

开发方定向回归（round12+round11+round10+holdout_evaluator+
round9 审计修复，含第十一轮 14 项、第十轮 24 项）：
101 passed（361.87s）。开发方全量单跑 464 passed
（491.23s）；运行期间并发 logrotate 提交 `682316e` 落地
（+13 测试），HEAD 收集数变为 477，logrotate 单跑
26 passed，未把两次运行冒充单次全量。

## 独立只读审计（审计方自有证据，非引用开发数字）

审计基线 HEAD `59f2f66`，审计期间无并发新提交，工作区脏
文件集前后一致；审计未修改任何被审计文件。审计方自写探针
（临时目录/合成数据，未跑真实 evaluate、未触碰真实家）：

- PID 表格探针：0/1/-1/-2147483648/2147483648/4194305/
  10^30/True/False/"123"/12.5/None 全部 False 且 spy 证明
  从未调用 `os.kill`；死子进程 False、活 sleeper 与自身
  True；注入 PermissionError→True，
  Overflow/Value/OSError/ProcessLookup→False。本机
  `/proc/sys/kernel/pid_max=4194304`，>4194304 在 Linux
  不可能是活 writer。
- 真实 mkstemp 三类 tmp 名（claim/result 带 token/anchor）
  全部正确匹配解析，正则收紧不漏真实名。
- 批量清扫：huge/25 位/0/1/负数/字母 PID/合法死 PID/活
  PID/目录/指向正式 result 的符号链接/指向正式 claim 的
  硬链接同目录——huge 与合法项被删不再阻断，25 位与字母
  名记 failure 留置，活 PID 跳过保留，目录保留，链接本身
  删除而正式 result/claim 字节不变。
- 逐条隔离：unlink/lstat/iterdir PermissionError、fsync
  失败、多异常同时、双目录 sweep 一侧失败另一侧照清，均
  结构化记录不崩溃。
- 真实只读目录：`git archive HEAD` 导出后以 nobody 运行
  0555 目录清扫，两 tmp 记 unlink/PermissionError、
  ok=False、正式 result 不变、退出码 0。
- SIGKILL 中途清扫 60 个 tmp 剩 53 个，重跑清完，
  正式 result 字节不变。
- 入口阻断：植入 25 位名返回 BLOCKED_STALE_TMP_CLEANUP，
  合法名已清，三处无 claim 落盘；移除植入后重跑
  NOT_READY 可继续，one-shot 未烧。终扫失败在返回 dict
  明示，二次运行 ALREADY_EVALUATED_REFUSED 且入口清扫
  收尾。one-shot 不可重复评估复现。
- 独立复跑：round12+11+10 定向 71 passed（210.69s）；
  当前 HEAD 全量 tests+validation **单跑 477 passed
  （481.13s）**，取代开发方拆分口径。
- 冻结清单独立重算：47/47 文件哈希零 mismatch，manifest
  SHA 与 `EXPECTED_MANIFEST_SHA256` 相等，覆盖集无缺无多，
  `_drift()={}`，篡改模拟双向锁成立。

**审计结论：P2-2 范围 PASS，无新 P0/P1。**

## 新发现 P2（后续轮次处理，不阻断本轮）

- **P2-3**：pid=1 / PID namespace / Windows 活 writer tmp
  可被删。`_pid_alive(1)=False` 而本机 pid 1 存活；评估器
  若在容器内以 PID 1 运行且 foreign anchor 同目录并发，
  活 writer result tmp 可能被清。Windows 下 fcntl=None 时
  `_pid_alive` 恒 False 且 flock 实际跳过，注释与实现不符。
  修复要求：pid=1 正常探测或确认非容器 init 才豁免；
  Windows 明确标注不支持或补锁/活检；注释对齐。
- **P2-4**：skipped_live/skipped_directory 入口不披露。
  植入活 PID tmp 或 tmp 名目录时评估照常推进且返回无
  `tmp_cleanup` 字段；终扫仅 failures 时披露，落盘 result
  文件永不含披露。修复要求：skipped_* 非阻断附入返回。
- **P2-5**：清扫外 fsync 未隔离。result link 后
  `_fsync_dir` 失败使 evaluate 抛 OSError、终扫不执行
  （claim 已烧、result 已落盘，二次运行可收尾，非 P1）。
  修复要求：post-link fsync 失败捕获并入披露返回。
- **P2-6**：文档/小瑕疵。矩阵全量指针仍指第十一轮报告；
  清扫目录为普通文件时静默 ok；`keep` 参数无调用方。

## 冻结、Git 与状态

- 冻结清单 **47 文件**，manifest SHA256
  `9c16ee092dd3453ab012c2edfa30fb65c6e143ec8f6e056170130f6f8fb92bca`，
  `_drift()={}`；相对父级仅 evaluator/freeze_manifest 两
  哈希与 freeze_round 变化。两阶段重冻结复跑 SHA 不变。
- Git：开发提交 `59f2f664780bfd7ad7eeba5cc106c2883b2b0a35`
  （父级并发 `682316e`，其上第十一轮审计 `d61169b`）。
  本报告提交 SHA 见提交记录。提交前密钥扫描干净。
- Holdout **0/13** NOT_READY，未查看表现；P8 BLOCKED_HUMAN
  0/100；滑点两池 n=0。L1-L12 不变：PASS 6
  （L2/L3/L7/L9/L10/L12）/ PARTIAL 6（L1/L4/L5/L6/L8/L11）
  / FAIL 0。
- NOT VERIFIED：Windows 原生/WSL2、真实 VM 替换恢复、
  真实时间常驻、真实断电 fsync 语义、容器 PID 1 部署
  形态。只读目录 EACCES 已以 nobody 真实验证。
- 残余取舍：入口 fail-closed 意味着不可删/超长名植入可
  阻断评估直至人工移除（显式 DoS 换取不烧 claim、不留
  披露残留）；本地程序性封堵非密码学（N-3 已声明）。

下一轮：处理 P2-3～P2-6 并独立复审；holdout 每小时积累，
≥13 完整日且主组 n≥30 后一次性评估；P8 等 frank 集中
标注。策略无正期望证据，NOT DEPLOYABLE。
