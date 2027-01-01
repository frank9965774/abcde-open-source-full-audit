# Round64 独立审计报告（2027-01-01）

结论：**PASS conditional**（无 P0/P1/P2；新 P3x5 具名，
见 §7）。开发 bee8e6c，预注册 097dbba，基线 93fe16c。
审计只读开发代码，仅新增本报告并追加 queue/status/daily
审计条目；不碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB，不连券商、不下单、不付费、不买 API；
不读 holdout 内容（2/13 count-only，未看表现）；脏文件
ALL.txt + 3 未跟踪未碰未提交；未上传 GitHub（Raw 待
主协调）。P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。PASS conditional 不等于可部署/实盘，
不等于策略盈利（本轮无回测、无新假设/候选/调参）。

## 1. 提交图与范围

- 预注册 097dbba 父=93fe16c，单文件
  experiments/round64/PREREGISTRATION.md（+125），先行
  属实；开发 bee8e6c 父=097dbba。预注册墙钟
  NOT VERIFIED 继承（提交图序可证，时间戳作者可设）。
- diff 93fe16c..bee8e6c 共 14 文件：perf harness
  （round63/perf_formal、round62/perf_formal、
  round58_formal/perf_benchmark）、round61/chunked_tests、
  round61/perf_check、round62/new_data_protocol、
  test_round64 新增、test_round62/63 断言更新（§5）、
  预注册、开发报告、queue/status/daily。无范围外文件，
  无 results JSON 改动，历史 perf attempt JSON 未改写
  （§2 复算）。
- 脏文件 sha256 审计前后一致：ALL.txt aa4d9b8d…、
  ROUND41_REAUDIT 922257c4…、BOOTSTRAP_EVIDENCE
  f1e42cb0…、label_replacement_record e0a81d13…
  （与 Round63 审计记录相同），未提交。
- 密钥/隔离/占位/未来函数扫描 diff：无密钥/.env/券商/
  下单/网络代码（token 命中均为 argv tokens 变量与报告
  字面量）；无 TODO/NotImplemented 占位；无未来函数
  （本轮为证据 harness/分类器/协议校验，无信号逻辑）。
  冻结不变：90pct/300 根/2bp/2c/5.0s、每集 >=10 runs
  每一 run 严格 <5.0s，KDJ/RF_low/rv20 退休口径不变。

## 2. P3-1 perf_formal median 披露：真修复

- round63 新增 `_set_summary`：median_s_disclosure =
  round(statistics.median(seconds_raw),3) + 机读
  median_definition；round62 同字段改真中位数 +
  median_definition。审计探针：合成 10 值 median
  0.982 = statistics.median 真值，上中位数 0.990，
  区分成立。
- 历史 attempt1/2 JSON 16 个 set 逐个复算：stored 全部
  = 上中位数 sorted[n//2]（如 attempt1 idle small
  stored 1.003 = upper，真 median 0.937），与开发报告
  披露一致，文件未改写。非绑定字段，不影响既有
  verdict 复算；历史值口径以本报告/开发报告为准。

## 3. P3-2 chunked collect-only timeout：真修复（异常路径）

- `_collect` 捕获 TimeoutExpired -> collect_timeout、
  OSError -> collect_error:<类名>，main 记
  collected_independent=None + collect_status 具名
  （进入 units_without_independent_count_named），
  subchunk 记 failure_class=timeout unit 行不静默跳过。
  审计探针注入 fake runner 复现三态 + None streams
  不崩。真实 collect 超时未实测，NOT VERIFIED（Mock
  只证异常路径，开发报告已如实披露）。
- 残留见新 P3-3（非 Timeout/OSError 异常仍崩、
  collect_error 在 subchunk 误标 timeout）。

## 4. P3-3 evaluate_criterion 与 perf 边界：真修复

审计探针基线 worktree@93fe16c 对照（54 探针）vs 修复后
（66 探针，含新增路径），核心缺陷修复前复现、修复后
消失：

- stored median/max 缺失：基线 consistent=True（冒充
  已校验）-> 修复后 None + stored_present=False；
  stored 不一致：基线 verdict PASS -> 修复后 FAIL；
  缺失本身不单独 FAIL（10 runs 全 <5.0 仍 PASS），
  与预注册一致。
- n_runs<10：基线 9 runs PASS -> 修复后默认
  min_runs=10 自动 FAIL，n_runs/min_runs/n_runs_ok
  机读；显式 min_runs=3 时 3 runs PASS 且输出明示
  口径（预注册允许调用方自担）。
- 未舍入边界：_set_summary 4.9997（显示 5.000）PASS
  无 exceedance、恰 5.0 FAIL（10 exceedances）、
  5.0004 FAIL 具名，verdict/exceedances/exceeds_limit
  同以 seconds_raw 判定；perf_benchmark.timed runs_s
  改未舍入存储（median_s 仍 round 3dp 披露）；
  evaluate_criterion boundary_rule 明示未舍入比较。
- concurrent CPU 份额：_cpu_share/_proof_level 探针
  63 ticks/12s@CLK100 = 0.0525 ->
  active_not_full_core（attempt2 口径只是活跃证明，
  非满核）；share 0.900 -> full_core_proven、0.899 ->
  active；delta/wall 未知 -> None/unproven。condition
  记录 condition_wall_s 与 share/proof_level/proof_note，
  verdict 仍 every-run，share 低不豁免。本轮未实跑
  perf 四条件，新字段真实运行值 NOT VERIFIED（开发
  报告已披露），待下次 perf 实跑复核。

## 5. P3-4 classify 与 new-data：真修复

- classify 基线对照：xargs 各形（-n/-P/--max-args=/
  --max-args 2/--/-0t/-I {}/-E EOF/嵌套 xargs/
  env+xargs/timeout+xargs）基线全 other -> 修复后
  pytest；pythonw/python3.11w/pythonw3.11 基线 other
  -> pytest，mypythonw 仍 other；grep supervisor、
  vim monitor_notes、xargs grep supervisor 基线
  monitor（假阳性）-> other；既有
  python /x/supervisor/supervisor.py、python -m
  supervisor、python -u 脚本、supervisord、watchdog
  本名仍 monitor；python -m pytest test_monitor.py
  仍 pytest（pytest 优先不变）。
- new-data 基线对照：supersedes 未知 SHA、异 date
  SHA 基线 problems=[]（静默接受）-> 修复后
  supersedes_unknown_sha / supersedes_date_mismatch
  拒绝；引用被拒条目 SHA -> unknown 拒绝；链式
  supersede 引用已过时 A（当前 B）->
  duplicate_date_without_supersedes 拒绝，引用当前
  B 正常；自引用拒绝；大写 SHA 仍 bad format。
  小写 z：基线 bad_collected_at_timestamp -> 修复后
  接受（含小数秒），垃圾 z、+00:00z 仍拒绝，
  date-only z 拒绝（missing_timezone，fail-closed）。
- 既有测试断言修改属预注册内合理更正、非放宽：
  test_round62 显式 min_runs=2 只为保留"环境无豁免"
  断言点，默认 min_runs 短 runs FAIL 已在
  test_round64 锁定；夹具 median 1.0 -> 1.05 是
  [1.0,1.1] 真中位数更正（旧值与重算不一致，新口径
  本应 FAIL）；test_round63 不一致 median 期望
  PASS -> FAIL 为收紧。预注册 §3 明文授权此三处。

## 6. 独立重跑与 manifest

- 定向 tests/test_round64.py：40 passed in 0.46s。
- 相关回归（round57/57formal/60/61/62/62formal/63/64，
  开发口径 258 的超集）：263 passed in 69.45s，exit 0。
- 全量单进程 `.venv/bin/python -m pytest tests
  validation -q`：**1800 passed in 888.47s，exit 0**
  单进程审计独立复跑（与开发 1800 passed/881.06s
  一致，1760+40）。
- manifest 独立重算（审计自写脚本逐文件 sha256，
  evaluator 常量归一化，不调用 _drift）：files=55，
  manifest sha256 =
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  drift={}。本轮未改 manifest 内文件。

## 7. 新 P3（具名，留待下轮处置或明示接受）

- P3-1 evaluate_criterion 畸形 runs 未校验：NaN runs
  且 stored 缺失 -> verdict PASS（stored 为 NaN 时
  consistent=False -> FAIL）；负数/bool runs PASS；
  str/None runs 抛 TypeError；min_runs=0/负数/True
  可使 1 run PASS（输出明示口径但无下限校验），
  min_runs=None 抛 TypeError。harness 产出为
  perf_counter float 不产生此类值，但 JSON 证据可
  携带 NaN，证据校验器不应假 PASS。
- P3-2 classify monitor 假阴性（修复引入/残留）：
  python -W ignore /x/supervisor.py、python -X dev
  /x/supervisor.py -> other（带值解释器选项的下一
  token 被当脚本候选；基线 joined 口径为 monitor）；
  xargs --process-slot-var X python -m pytest ->
  other（未知带值长选项未剥离，fail-closed）；
  python3w.11 -> other、pythonw.11 -> pytest（w 位置
  模式不规整）。方向均为漏判非误判，不产生假
  pytest/monitor。
- P3-3 chunked _collect 只捕获 TimeoutExpired/OSError：
  UnicodeDecodeError（text 解码）/ValueError 仍崩
  main；subchunk collect_error（OSError）行
  failure_class 误标 timeout（collect_status 字段
  本身具名准确）。
- P3-4 round62 perf_formal 仍以 round 3dp seconds
  判定 verdict/exceedances、无 seconds_raw 与
  concurrent share 字段（median 已改真值但基于舍入
  值）：4.9997 会假 FAIL（保守方向，永不假 PASS：
  dt>=5.0 必 round>=5.0）。预注册本轮只要求
  round62 改 median，属已知残留口径不一致。
  round63 _set_summary 缺 seconds_raw 时回退舍入
  seconds 但 median_definition 仍称 unrounded；
  seconds_raw=None 抛 TypeError。
- P3-5 _cpu_share 负 tick delta -> share 负数判
  active_not_full_core（应 unproven；PID 复用时
  可能）；share>1 判 full_core_proven（多线程
  pytest 可 >1，口径未明示）。

## 8. 未验证（NOT VERIFIED）

真实 collect 超时路径（仅 fake runner）；perf 四条件
本轮未实跑，concurrent share/proof_level 真实值与
跨环境性能 NOT VERIFIED，attempt2 PASS 仍为记录环境
内证据；预注册墙钟 NOT VERIFIED；真实环境/真实滑点
n=0/P8 0/100/holdout 表现未读未验证；rv20 旧 20 日
探索非 OOS 无候选。NOT DEPLOYABLE，Raw 待主协调。
