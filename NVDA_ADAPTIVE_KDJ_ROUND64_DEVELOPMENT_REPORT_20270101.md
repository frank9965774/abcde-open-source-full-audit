# Round64 开发报告（2027-01-01）

处置 Round63 独立审计 PASS conditional 新 P3x4
（NVDA_ADAPTIVE_KDJ_ROUND63_AUDIT_REPORT_20270101.md §7）。
基线 93fe16c（与预期一致，无并发差异）；预注册 097dbba
单独先行提交（experiments/round64/PREREGISTRATION.md）；
本报告与代码为开发提交，待独立审计，**不自称 PASS**。
隔离：只改本项目，不碰 V2/四版本/formal executor/
supervisor/systemd/正式 DB，不连券商、不下单、不付费、
不买 API；脏文件 ALL.txt + 3 未跟踪未碰未提交；不上传
GitHub（Raw 待主协调）。holdout 2/13 count-only 未读
内容/未看表现；P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。冻结不变：90pct/300 根/2bp/2c/5.0s，
KDJ 金叉/RF_low/rv20 退休口径不变，无新假设/候选/调参。

## 1. P3-1 perf_formal median 披露（上中位数命名）

- round63/perf_formal.py 新增 `_set_summary(records)`：
  `median_s_disclosure` 改为真 `statistics.median`
  （未舍入 seconds_raw，round 3dp），新增机读
  `median_definition` 字段明示定义；condition() 改用
  该汇总。round62/perf_formal.py 同缺陷一并改准
  （同字段名真中位数 + median_definition）。
- 历史 attempt1/2 JSON 不改写：其 median_s_disclosure
  为上中位数 sorted[n//2]（如 attempt1 idle small
  1.003 vs 真 median 0.937），以审计报告为准明示，
  非绑定字段不影响既有 verdict 复算。

## 2. P3-2 chunked collect-only timeout 未捕获

- chunked_tests.py 新增 `_collect(f, timeout=300,
  runner=None)`：捕获 TimeoutExpired -> status
  `collect_timeout`，OSError -> `collect_error:<类名>`，
  正常 `ok`；不再崩 main。
- main：collect 失败时 collected_independent=None +
  行内 `collect_status` 具名，unit 进入
  units_without_independent_count_named；run 本身仍按
  既有 timeout/retry 执行如实记录。
- subchunk：collect 失败记一条 failure_class=timeout、
  exit_code=COLLECT_TIMEOUT/COLLECT_ERROR、nodes=[]、
  collected_independent=None 的 unit 行（未执行具名），
  不静默跳过。
- 定向测试以注入 fake runner 复现超时/OSError 路径；
  真实 collect 超时未实测，NOT VERIFIED（Mock 只证
  异常路径）。

## 3. P3-3 evaluate_criterion 与 perf 边界

- stored median/max 为 None/缺失：consistent 改为
  None（未校验），绝不 True；新增
  median/max_stored_present 机读字段。stored 与重算
  不一致（consistent=False）-> verdict FAIL（证据自相
  矛盾不得 PASS）；缺失本身不单独 FAIL（runs 可机检）。
- n_runs<10 自动 FAIL：`min_runs=10` 默认（形式规则
  >=10 runs），输出 n_runs/min_runs/n_runs_ok 机读；
  调用方显式传更小 min_runs 须自担口径并在输出明示。
  既有 test_round62/63 中 <10 runs 期望 PASS 的断言按
  预注册更新（round62 显式 min_runs=2 且夹具 median
  1.0 更正为真值 1.05；round63 不一致 median 断言改
  FAIL）。perf_check.condition() 默认 runs=3 的
  criterion 现如实 FAIL（不足 10），不再冒充形式条件。
- rounded 边界统一未舍入：perf_formal 记录
  seconds_raw，verdict/exceedances/exceeds_limit 全以
  未舍入 dt 判定（4.9997 显示 5.000 仍 PASS、恰 5.0
  FAIL、5.0004 FAIL 并具名 exceedance）；
  perf_benchmark.timed 的 runs_s 改未舍入存储
  （median_s 仍 round 3dp 披露）；evaluate_criterion
  新增 boundary_rule 字段明示按所供 runs_s 未舍入
  比较、恰 5.0 FAIL。
- concurrent CPU 份额：perf_formal condition 记录
  condition_wall_s；concurrent 条件新增
  concurrent_cpu_share_of_one_core
  （cpu_tick_delta/CLK_TCK/墙钟）、
  concurrent_proof_level（share>=0.9 才
  full_core_proven，否则 active_not_full_core，share
  未知 unproven）与 proof_note。attempt2 的
  63 ticks/约12s（share 约 0.05）按此口径只是活跃
  证明非满核证明；"concurrent-full" 名称保留兼容
  历史，满载程度以 share/proof_level 为准。perf
  verdict 仍 every-run，share 低不豁免不改判。
  本轮未实跑 perf 四条件（无代码路径性能变化声明），
  新字段真实运行值 NOT VERIFIED，待下次 perf 实跑/
  审计复核。

## 4. P3-4 classify 与 new-data

classify_process（round61/perf_check.py）：
- xargs 剥离实现：剥离 xargs 及选项（带值选项
  -n/-P/-I/-L/-s/-d/-a/-E 与 --max-args= 等等号形式、
  -I{} / -n1 粘连形式）后按内层 argv 判定；
  `xargs python -m pytest` -> pytest，裸 xargs /
  xargs grep -> other，未知形状 fail-closed。
- pythonw 判解释器：basename 模式扩为
  python[w][3[.Y]][w]（pythonw/pythonw3/python3.11w
  均可）；mypython/mypythonw/pythonista 仍 other。
- monitor 假阳性修复：hint 只认 argv0 本名或解释器
  脚本/-m 模块 token；grep supervisor、vim
  monitor_notes、echo watchdog -> other；既有
  /x/supervisor/supervisor.py、market_collector.py、
  python -m supervisor、watchdog 本名仍 monitor；
  pytest 判定优先（test_monitor.py 文件仍 pytest）。

new_data_protocol（round62）：
- supersedes 校验：必须引用此前已接受条目 sha256
  且同 date；不存在（含自引用）->
  supersedes_unknown_sha 拒绝，异 date ->
  supersedes_date_mismatch 拒绝；既有 duplicate/
  stale/window-closed 后 supersede 口径不变，同 date
  正常 supersede 仍可用。
- 小写 z：接受为 UTC 后缀（与大写 Z 同口径，含小数
  秒），docstring 明示；垃圾 timestamp/无时区仍拒绝。

## 5. 测试

- 先复现：新增 tests/test_round64.py（40 项）在修复前
  29 failed / 11 passed，逐项对应四组 P3。
- 定向 test_round64：40 passed（0.42s）。
- 相关回归 round57/60/61/62/62formal/63/64：
  258 passed in 49.66s（首跑 1 failed 为 round62 夹具
  median 1.0 与真值 1.05 不一致，按新口径更正夹具后
  复跑全过，如实记录）。
- 全量单进程 `.venv/bin/python -m pytest tests
  validation -q`：**1800 passed in 881.06s，exit 0**
  （Round63 全量 1760 + 本轮新增 40）。
- manifest55 独立口径复算（test_round64 内）：
  files=55，sha256 f77b7b1c… = EXPECTED，drift={}；
  本轮未改 manifest 内文件，无需重冻结；results
  JSON 未改（无 added-fields 需求）。
- diff 密钥/隔离/占位扫描：无 token/密钥/.env/券商/
  下单/网络代码（token 命中均为 argv tokens 变量）；
  无 TODO/NotImplemented 占位；无未来函数。

## 6. 未验证（NOT VERIFIED）

真实 collect 超时路径（仅 fake runner 证异常处理）；
perf 四条件本轮未实跑，concurrent share/proof_level
真实值与跨环境性能 NOT VERIFIED，attempt2 PASS 仍为
记录环境内证据；预注册墙钟 NOT VERIFIED（提交图序
可证）；真实环境/真实滑点 n=0/P8 0/100/holdout 表现
未读未验证；rv20 旧 20 日探索非 OOS 无候选。
NOT DEPLOYABLE，Raw 待主协调，待独立审计。
