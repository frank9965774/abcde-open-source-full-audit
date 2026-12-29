# NVDA Adaptive KDJ 第十轮安全整改报告（开发方，2026-12-29）

任务：NVDA_ADAPTIVE_KDJ_SECURITY_REMEDIATION_ROUND10_20261229
基线：HEAD `114c58b`（第九轮独立审计 NOT PASS）；工作区既有脏文件
`M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
`?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
`?? docs/label_replacement_record.md` 未提交/未覆盖/未删除。

## 结论（开发方口径，非独立审计结论）

第九轮 N-0..N-8 已逐项整改并有真实执行的攻击测试证据（见下）。
**本报告不自称审计通过/PASS**；独立复审结论留待复审方。
系统仍 **NOT DEPLOYABLE**：不接 V2/券商、不下单、不改正式策略、
不付费；holdout 0/13 未查看任何表现；P8 BLOCKED_HUMAN 0/100；
滑点两池（REAL/PAPER_DEMO）n=0。未实测项标 NOT VERIFIED。

## N-0 单一权威 HOME（P0）

- 权威选择依据（实测）：现有 holdout 积累
  `/home/hatch/.local/share/adaptive-kdj/data/holdout/DATA_MANIFEST.json`
  （holdout_days_accumulated=0，NOT_EVALUATED_ACCUMULATION_ONLY）与
  workspace 部署均在 `/home/hatch` 下；passwd 家 `/root` 下无
  adaptive-kdj 数据家、无锚（只读核查）。故唯一权威 HOME=
  `/home/hatch`，`/root` 为拒绝候选，不是第二 canonical。
- 可信配置 `config/authoritative_home.json` 固定权威家/数据家/
  holdout/锚路径并校验派生一致性，SHA256
  `eb27c24472257d58864871ce76ccc0bd50eedbedfd039d5a12c7bd9ab1ffec1e`，
  已纳入冻结清单；配置被改而未重冻结即 drift 阻断。
- 统一解析 `deployment/authoritative_home.py`：评估器
  `evaluate()`、积累 `fetch_holdout.holdout_dir()/main`、备份/恢复
  默认锚、部署 CLI check/init/backup/restore 全部走同一解析。
  HOME 未设置/为空、HOME=/root、HOME 指向其它目录、
  ADAPTIVE_KDJ_HOLDOUT_DIR/ADAPTIVE_KDJ_HOME/XDG_DATA_HOME 重定向
  一律阻断（BLOCKED_PATH_REDIRECT / AuthoritativeHomeError /
  CLI exit 78），不创建、不静默迁移、不覆盖、不删除任何数据。
  fetch 的 env override 已删除（无第二环境入口）。
- 三处一致证据：终端 HOME=/home/hatch（evaluate 返回 NOT_READY
  0/13）；仓库 systemd 单元已钉死
  `Environment=HOME=/home/hatch` + 绝对路径（删除 %h，%h 对 root
  服务展开为 /root 正是分叉源），单元文件纳入冻结清单；
  本机只读检查无已安装的 adaptive cron/systemd 条目
  （crontab 命令不存在、/etc/cron.d 与 timers 无 adaptive 项），
  无外部排程可分叉——此为只读检查结果，未改外部排程。
  重启路径：timer Persistent=true 不变，服务环境钉死 HOME，
  重启后仍同一权威家；真实 VM 替换恢复 NOT VERIFIED。
- 双 HOME 复制攻击：合成 holdout 评估后复制数据+锚到第二
  “家”，公开 evaluate/fetch 在该 HOME 下均阻断；复制日改标
  预截止日期仍被 content-hash 护栏拒绝。迁移恢复攻击：
  HOME=/root 下默认锚恢复拒绝且目标未写；library 恢复到 staging
  后公开 API 仍不可评估。

## N-1 claim/result 崩溃窗口（P1）

状态机修复：result 内容写 tmp 并 fsync 后，先把
RESULT_WRITTEN 意图（含 result SHA）同步到锚+目录内 claim，
再 os.link 结果。崩溃点全覆盖：意图同步前崩溃=结果从未链接、
同 claim 可续跑（未披露）；意图同步后/链接时/链接后崩溃=
锚已 RESULT_WRITTEN，删 result 仍永久拒绝、不可重算。
result 不可覆盖（planted result 原样保留、ALREADY 拒绝）、
不可重复披露。真实子进程 kill 测试：claim 后 kill 续跑一次
成功；intent 点 kill（结果未链接）后拒绝且不重算；link 后
kill+删 result 后拒绝。双进程并发恰一结果。

## N-2 count_only 纯聚合（P1）

`run_days/run_day(count_only=True)` 只返回聚合计数
（trades/exit_counts/score_lt60/score_ge60 与逐日 buys/trades），
逐笔 exit_reason/signal_idx/score 行不再出模块；E2/E9 精确 join
改为 `count_join_scores()` 只回计数，E3/E4 用聚合。递归字段
扫描+直调测试通过。底层入口逐一核查见 N-3。

## N-3 私有令牌/底层入口（P1，已声明残余）

清单与处置：`_TOKEN/_one_shot_claim_context`（私有令牌）、
`_evaluate_for_test`、`_count_e1_e15_ns_full/_count_census`
（私有计数）——本地代码可导入，程序性边界非密码学保证，
测试明确钉死“导入私有令牌确实可授权”这一残余，不夸大。
True/任意值仍不授权。已加护栏的通用入口：`run_grid`、
`run_pipeline/run`（backtesting）、`pool_stats`、`barrier`、
`cell`、`score_decomposition/_trade_stats`；原有
collect/group/candidates/enrich/run_days/calibrate/compute/run/
warmup/k50 护栏不变。post-cutoff 直调全部拒绝（攻击测试实跑）。

## N-4 逐根时间戳（P2）

护栏检查每一根 bar 时间戳（min/max 快路径等价全检）：中间根
post-cutoff、ts=0/负/非有限/bool 一律拒绝。E23 记录时间戳
接受 ISO 字符串/epoch 秒·毫秒/datetime，其它类型或不可解析
一律拒绝（不再 str-only 绕过）。

## N-5 零量/恒定价/合成日（P2）

complete_days 拒绝退化日：恒定/近恒定收盘（distinct close<10）、
全日零振幅（high==low）。全零 volume 单独不拒绝——真实 Yahoo
源对真实日也置零 volume 并已披露，拒绝会误杀真实积累；
零量 sine 合成日（模拟真实形态）仍计数，探索数据不受影响。
此为退化启发式，非数据源真实性认证；多变合成序列仍为已声明
残余。异常 OHLCV 原有校验（有限/正/一致/volume 非空）不变。

## N-6 矩阵/REGISTRY/冻结范围（P2）

矩阵更新至第十轮（408 tests collected，L1-L12 PASS 6 /
PARTIAL 6 / FAIL 0 不变，P8 BLOCKED_HUMAN，滑点 n=0）；
REGISTRY 新增第十轮 amendment。冻结清单 42→47 文件，新增
config/authoritative_home.json、database/store.py、systemd
两单元（authoritative_home.py 经传递闭包入清单），清单 SHA256
`0198552e4d06bae336e03b63f86b8e6364948e7f5d65fc47b8cce144cc240939`，
与评估器常量双向锁、_drift()={}。REGISTRY/矩阵记录清单 SHA，
入清单会哈希循环，故不入清单，改由一致性测试钉死其记录的
清单/配置 SHA（改文档不阻断评估，但过期 SHA 被测试抓）；
drift 范围在矩阵/注册表明示。

## N-7 Store 护栏与 checkout 位置无关（P2）

兄弟目录路径在任何 checkout 位置都拒绝（含 /tmp 下）；
/root 永远拒绝；HOME/XDG/LOCALAPPDATA 不再扩宽允许集；
允许集=项目内/权威数据家/显式非宽 ADAPTIVE_KDJ_HOME/pytest
tmp（pytest-* 组件识别）。原 /tmp 副本失败场景已由攻击测试
覆盖（/tmp 兄弟路径拒绝、pytest tmp 放行）。

## N-8 E4 全局 TP/SL 线程隔离（P2）

E4 网格（计数与绩效两处）及 signal_quality 网格改显式
tp_pct/sl_pct 传参，不再改写 oa.TP/SL 全局；多线程并发跑
不同 TP/SL cell 与串行结果逐格一致、全局未被触碰（实跑）。

## 攻击测试证据（真实执行）

新增 `validation/test_security_round10.py` 24 项，覆盖：
HOME 切换/缺失/重定向参数化、fetch/backup/restore/CLI 拒绝、
systemd 钉死、双 HOME 复制、迁移恢复、claim 后子进程 kill
续跑、result intent 点 kill、link 后 kill+删 result、result
不可覆盖、双进程恰一、count_only 直调递归扫描、True 令牌与
底层入口直调、私有令牌残余钉死、中间根时间戳/E23 类型、
退化日、Store 兄弟目录、E4 多线程、冻结范围/文档一致。
定向运行：23 passed + 文档一致 1 passed。
全量 tests+validation 连跑两次均 408 passed（见“测试”节）。

## 测试

- 收集：408 tests（第九轮 384 + 第十轮新增 24）。
- 全量连跑两次：408 passed（362.68s），408 passed（357.91s），
  HOME=/home/hatch，零失败。定向攻击测试 24 项全过。
- 密钥扫描：本轮 diff+新文件模式扫描干净（无 token/secret/
  password/api_key/私钥头）。

## 残余风险与 NOT VERIFIED

- 本地代码层程序性封堵非密码学：私有令牌/_evaluate_for_test/
  私有计数可导入；删数据家+锚两者仍可 defeating 本地锚，
  git+已发布 SHA 为外部锚（原声明不变）。
- 多变合成日无数据源真实性认证（N-5 启发式边界）。
- Windows 原生/WSL2/真实 VM 替换恢复/真实时间常驻：
  NOT VERIFIED。Linux 干净安装本轮未重跑 pip，引用第六轮证据。
- 通用 library Layout/backup 显式路径（测试/staging）仍可建
  非权威目录，但公开评估/积累/CLI 永不读它；第二环境不可评估。
- 策略仍无正期望证据，NOT DEPLOYABLE；holdout 0/13，
  P8 BLOCKED_HUMAN，滑点两池 n=0。

---

## 独立只读复审（第十轮，2026-12-29，审计员追加）

### 结论

**审计通过（第十轮 N-0..N-8 整改范围），系统仍 NOT DEPLOYABLE。**
第九轮 P0（双 canonical home）已关闭，未发现新的 P0/P1。
本结论不解除任何安全门、不授权接入 V2/券商、不授权下单；
holdout 0/13 未查看任何表现，P8 BLOCKED_HUMAN 0/100，
滑点两池 n=0，策略无正期望证据。已声明残余与 NOT VERIFIED
项见下，不因本结论而消失。

### 基线与纪律

- 被审计提交：`d0f659946a62df383a1fab5329d5324d6819e504`。
- 既有脏文件三件（`M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
  `?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
  `?? docs/label_replacement_record.md`）未触碰、未提交。
- 只读被审计代码；全部探针在 `/tmp/audit_r10/` 以合成日执行
  （`PYTHONDONTWRITEBYTECODE=1`，固定时钟 2027-03-01），
  未动真实 holdout/锚，未接 V2/券商，未下单。
  唯一仓库写入为本章节追加。
- 全量测试：**引用**上一审计员独立复跑结果（/tmp 副本
  408 passed / 374s / EXIT 0），本审计员未亲自复跑全量；
  下列探针均为本审计员亲自执行。

### 亲自探针证据

1. **权威 HOME / 冻结 SHA 独立重算**：
   `config/authoritative_home.json` SHA256 =
   `eb27c24472257d58864871ce76ccc0bd50eedbedfd039d5a12c7bd9ab1ffec1e`
   （与任务值、清单 `authoritative_config_sha256` 字段一致）；
   `validation/FROZEN_SHA256.json` 文件 SHA256 =
   `0198552e4d06bae336e03b63f86b8e6364948e7f5d65fc47b8cce144cc240939`
   （与评估器 `EXPECTED_MANIFEST_SHA256` 常量一致）；
   清单 47 文件逐一重算（含 evaluator 常量归一化）**47/47 匹配、
   0 mismatch**，`_drift()` = `{}`。矩阵与 REGISTRY 均记录
   上述两 SHA（各 grep 命中 1 处），矩阵记 408 tests。
2. **HOME 未设置/=/root/env 重定向阻断**（子进程逐例）：
   HOME 未设置、空、`/root`、`/tmp` 假家，以及 HOME 正确但
   `ADAPTIVE_KDJ_HOME` / `ADAPTIVE_KDJ_HOLDOUT_DIR` /
   `XDG_DATA_HOME` 重定向共 7 例，公开 `evaluate()` 全部
   `BLOCKED_PATH_REDIRECT`，`fetch_holdout.holdout_dir()` 全部
   抛 `AuthoritativeHomeError`，部署 CLI check/init/backup
   全部 exit 78；`/root` 下数据家/锚探针前后均不存在，
   假家目录未被创建。systemd 两单元均钉死
   `Environment=HOME=/home/hatch` + 绝对 WorkingDirectory/
   ExecStart（`%h`/`/root` 仅出现在注释中）。
3. **N-1 各崩溃点 kill 探针**（真实子进程 `os._exit(137)`，
   每点独立合成 30 日）：
   - COMPUTING 锚同步后 kill、COMPUTING 双 claim 同步后 kill：
     result 不存在，续跑一次成功（`INCONCLUSIVE_FINAL`，
     `resumed_after_crash=True`），第三次
     `ALREADY_EVALUATED_REFUSED`。
   - RESULT_WRITTEN 意图同步前 kill：锚/claim 仍 COMPUTING，
     result 未链接，续跑一次成功，第三次拒绝。
   - 意图锚同步后 kill（claim 仍 COMPUTING）、意图双同步后
     link 点 kill：锚已 `RESULT_WRITTEN`，result 不存在，
     重试 `ALREADY_EVALUATED_REFUSED` 且不重算、不生成 result。
   - link 后 kill + 探针删除 result：重试仍
     `ALREADY_EVALUATED_REFUSED`，result 不再生。
   - 预置 planted result：`ALREADY_EVALUATED_REFUSED`，
     planted 内容原样保留、未被覆盖。
   即重算窗口已关闭（残余 tmp 问题见新问题）。
4. **双 HOME 复制 / 迁移恢复探针**：合成 holdout 评估一次后
   复制数据+锚到第二“家”，该 HOME 下公开 `evaluate()` =
   `BLOCKED_PATH_REDIRECT`、`fetch_holdout.holdout_dir()` 抛
   `AuthoritativeHomeError`；复制日改标预截止日期直调
   `compute_e1_e15` 被 content-hash 护栏拒绝。library 恢复到
   staging 后，公开 API 在该 HOME 下仍
   `BLOCKED_PATH_REDIRECT`，第二环境不可评估。
5. **backup/restore 默认锚探针**：HOME=/root、HOME 未设置、
   env 重定向三例下，默认锚 `create_backup` 与
   `restore_backup` 全部抛 `AuthoritativeHomeError`，
   备份文件未创建、恢复目标未写入（x.txt 不存在）；
   显式锚 staging 备份/恢复正常（锚 claim 入档、文件落地）。
   正确 HOME 下默认锚路径未实跑（避免触碰真实锚），以代码
   审查为准：`_default_anchor_dir()` 经
   `require_authoritative_env()` + 冻结配置解析。
6. **count_only 直调**：`run_days/run_day(count_only=True)`
   聚合键仅 `trades/exit_counts/score_lt60/score_ge60`，
   递归扫描 `exit_reason/signal_idx/score/entry_*/net_pnl/
   gross_pnl/*_fill/_count_join` **0 命中**，单日 trades=[]。
7. **底层护栏直调**：`compute_e1_e15(True)`、sigpurify
   `run(True)`、`calibrate(True)`、`pool_stats`、`run_grid`、
   `run_pipeline`、backtesting `run`、`barrier`、`cell`、
   `_trade_stats`、`score_decomposition` 共 11 入口对
   post-cutoff 合成数据全部 `ValueError` one-shot 拒绝。
8. **逐根时间戳**：整日改标预截止后，中间根（第 200 根）
   post-cutoff / ts=0 / 负 / bool / NaN / inf 全部拒绝，
   干净预截止日放行；E23 记录 epoch-ms / datetime /
   不可解析字符串 / list / bool 时间戳全部拒绝。
9. **Store 兄弟目录**：checkout 兄弟目录、`/tmp` 兄弟目录、
   `/tmp` 普通路径、`/root` 数据家路径全部拒绝；
   HOME=/root+XDG 重定向、ADAPTIVE_KDJ_HOME 指向 /root
   均不能扩宽；权威数据家路径与 pytest tmp 路径放行
   （仅护栏判定，未在权威路径建库）。
10. **退化日抽查**：flat / zero_range / near_flat 合成日
    `complete_days` 计数 0，零 volume sine 日计数 1，
    与 N-5 声明一致。
11. **密钥扫描**：`d0f6599^..d0f6599` diff（2275 行）以
    私钥头 / GitHub token / AWS key / 通用
    api_key·secret·password·token 赋值 / Bearer /
    Longbridge 凭证模式扫描，**全部 0 命中**（含仅新增行）。

### N-0..N-8 逐项判定

- **N-0 单一权威 HOME（P0）：PASS。** 配置/清单 SHA 独立
  重算一致，7 例 env 攻击全阻断且零创建，双 HOME 复制与
  迁移恢复不可评估，systemd 钉死。P0 关闭。
- **N-1 claim/result 崩溃窗口（P1）：PASS**（附新 P2-1）。
  六个 kill 点 + planted 全部符合预期，重算不可达。
- **N-2 count_only 纯聚合（P1）：PASS。** 直调递归扫描
  0 逐笔字段。
- **N-3 私有令牌/底层入口（P1）：PASS（已声明残余）。**
  11 个通用/底层入口直调全拒绝、True 不授权；私有令牌/
  `_evaluate_for_test`/私有计数可导入为程序性边界，
  非密码学保证，维持声明，不夸大。
- **N-4 逐根时间戳（P2）：PASS。** 中间根与记录类型
  攻击全拒绝。
- **N-5 退化合成日（P2）：PASS（启发式边界）。** 退化日
  不计数；多变合成序列无数据源真实性认证，维持声明。
- **N-6 矩阵/REGISTRY/冻结范围（P2）：PASS。** 47 文件
  清单与双 SHA 在矩阵/REGISTRY 一致，drift 为空；
  REGISTRY/矩阵不入清单的哈希循环理由与一致性测试
  口径成立（全量引用）。
- **N-7 Store 护栏（P2）：PASS。** 兄弟目录在真实
  checkout 与 /tmp 位置均拒绝，HOME/XDG 不扩宽。
- **N-8 E4 TP/SL 线程隔离（P2）：PASS（引用）。** 本
  审计员未亲自多线程复跑；以引用全量 408 passed 中
  线程隔离测试 + 代码审查（显式 tp_pct/sl_pct 传参）
  为据，明示非亲自执行。

### 新问题

- **P2-1（新，非阻断）result tmp 残留**：意图同步前、
  意图同步后、link 后三类 kill 均在 holdout 目录留下
  1 个 `.RESULT.tmp*` 文件，续跑成功或拒绝后亦不清理。
  该 tmp 含完整 result 内容（本探针未读取其内容，仅计数），
  故开发报告“意图同步前崩溃=未披露”表述不准确——对能读
  本地文件系统者，tmp 即披露通道。但同一主体本可读
  holdout 数据并导入私有令牌（N-3 已声明残余），未跨越
  新的权限边界，故定 P2 而非 P1。建议下一轮：续跑/拒绝
  路径清理陈旧 result tmp，或 tmp 写至锚目录并在
  RESULT_WRITTEN 同步后清理；在此之前报告口径应改为
  “未链接、不可重算，tmp 残留为本地披露面”。
- 无新的 P0/P1。已声明残余不变：本地代码程序性封堵非
  密码学；删数据家+锚两者可 defeating 本地锚（git+已
  发布 SHA 为外部锚）；通用 library 显式路径可建非权威
  staging 但公开 API 永不读它。
- **NOT VERIFIED**：Windows 原生/WSL2、真实 VM 替换
  恢复、真实时间常驻、Linux 干净安装 pip 重跑（引用
  第六轮）、正确 HOME 下默认锚备份实跑（避免触真实锚）、
  E4 多线程亲自复跑（引用全量）。

### 最终结论重申

第十轮 N-0..N-8 整改**审计通过**，第九轮 P0 已关闭；
新问题仅 P2-1（tmp 清理/口径）。系统仍 **NOT DEPLOYABLE**：
不接 V2/券商、不下单、不解除安全门，holdout 0/13、
P8 0/100、滑点 n=0 不变。GitHub 同名文件上传与 Raw
逐字节核实结果见交付记录（文件自引用限制，不写入本文件）。
