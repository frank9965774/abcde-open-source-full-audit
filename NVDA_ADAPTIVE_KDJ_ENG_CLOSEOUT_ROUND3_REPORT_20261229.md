# ENG-CLOSEOUT-20261229 第三轮报告（并发竞态 / 双实例隔离 / 证据隔离 / 偶发失败 / 本地交付）

结论：工程第三轮完成，策略仍 **NOT DEPLOYABLE**；未连券商、未发单、未接 V2、
未实际迁移。Holdout 0/13（实跑积累器 today_et=20261229，written=[]，
NOT_EVALUATED_ACCUMULATION_ONLY，未查看表现）；真实滑点两池 n=0；
P8 人工标注 0/100 BLOCKED_HUMAN；Windows 原生 NOT VERIFIED；
真实 VM 替换恢复 NOT VERIFIED（模拟与真实分开）。

## 1. 双真实入口并发（屏障同步）

- `tests/test_eng_closeout_round3.py::test_dual_real_entry_barrier_race_exactly_one_wins`：
  wrapper 在文件屏障后 `os.execv` 真实入口 `run_autonomous.py`，两进程同
  数据家同时释放竞争 OS flock；预置 2 秒 slow 任务保证胜者持锁重叠。
- 5 轮压力：每轮 exit codes 恰 `[0,75]`，loser 输出 ALREADY_RUNNING 且无
  INSTANCE 行（未初始化引擎），state 中 slow 任务 attempts==1、CLAIM 事件
  恰 1 条（失败进程不领取、不写状态）。
- 审计注：无 ready 握手、靠 sleep(0.5) 猜测停靠，极端延迟只会假阴性
  flake 不会假 PASS；loser 在 flock 失败前会 mkdir 数据家并创建锁文件，
  state.json 未触但文件系统非零触碰，如实披露。

## 2. 不同数据家隔离与单主身份

- 设计决定：不同数据家**允许同时运行**（各自锁/state/holdout/db/logs
  路径隔离，测试双家并发均 exit 0、marker 不串、instance_id 不同）；
  风险是数据分叉而非损坏，故不做跨家全局锁，改单主切换纪律。
- 新增 `deployment/identity.py`：每家持久 `config/instance_identity.json`
  （instance_id + home 指纹），引擎在锁内创建/读取并打印；裸调用自动
  取锁（契约强制，非仅注释）。
- 审计 P1 修复：数据家被复制/迁移到新路径（path_changed）时入口
  **拒绝运行 exit 76**，须操作者核对单主切换后设
  `ADAPTIVE_KDJ_CONFIRM_MOVED_HOME=1` 才继续；测试验证拒绝时 attempts=0
  未领取、确认后 exit 0。单主切换流程写入
  `docs/LOCAL_DEPLOYMENT_MIGRATION.md`。

## 3. 自动化证据隔离

- `scripts/operational_e2e.py` 默认输出改为临时文件（mkstemp），不再覆写
  仓库冻结证据 `autonomous_state/operational_evidence.json`；显式
  `--out`/环境变量仍可指定（审计 P2 残留：继承环境变量可重定向）。
- 回归测试真实子进程运行 e2e，比对证据文件前后 SHA256 不变、输出不在
  仓库内、all_pass=true。

## 4. 组合测试偶发失败

- 定位到已知嫌疑：perf 测试 wall-clock 阈值。实测 3900 bars 空载
  wall=0.382s/cpu=0.381s；8 路 CPU 负载 wall=1.927s/cpu=0.380s——
  wall 膨胀 5 倍纯属调度争抢，CPU 时间稳定。改用 `time.process_time()`
  并把阈值从 3.0s **收紧到 1.5s CPU**（当前约 0.4s，O(n²) 版本仍会被抓），
  不是放宽制造通过。
- 全量组合本轮共跑 7 次：6 次全过（310/311 passed），1 次 1 failed
  未捕获用例名、随后 4 连跑全过——**偶发失败复现过但未定位，风险保留**，
  不宣称已根治。

## 5. 本地部署交付（Linux 实测）

- 临时数据家实测：`deployment init/check/fingerprint/backup` 全过，
  指纹 5000f05a… pinned_match=true；备份 zip SHA256 校验 verified；
  异目录 restore 后 holdout marker 完整（部署不覆盖 holdout/状态）；
  `deploy/install.sh`/`start.sh` shell 语法校验通过（未实跑 pip 安装，
  避免网络依赖冒充；venv+钉版流程为既有脚本）。
- Windows 原生未实测，继续 NOT VERIFIED；WSL2 为推荐路径（手册）。
- 提交卫生（审计 P1）：`.gitignore` 新增 `autonomous_state/` 与
  `NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`（后者已跟踪、且自递归膨胀至
  22.9MB，本轮明确不提交该文件）。

## 审计

独立只读审计 PARTIAL，无 P0，P1×5（path_changed 不阻止、identity 锁
契约、perf 阈值余量、ALL.txt 膨胀、gitignore 缺口）已同日全部修复
（见上）；P2 残留：屏障无握手、e2e 显式 out 可重定向、身份指纹迁移后
不重-baseline、备份 zip 不加密（config 勿放凭证）。

## 测试与 Git

- 新增 tests/test_eng_closeout_round3.py 5 项；全量 tests+validation
  **311 passed**（最后一跑）。
- Git 提交见报告尾（本文件随提交）。
