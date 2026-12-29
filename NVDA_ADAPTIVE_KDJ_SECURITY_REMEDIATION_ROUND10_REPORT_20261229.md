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
