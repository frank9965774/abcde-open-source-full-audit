# Round63 开发报告（2027-01-01，开发方，待独立审计，不自称 PASS）

基线 a6ae928（Round62 formal supplement merge，审计 NOT PASS
P2 load4 + 新 P3x5；主审计 PASS conditional 新 P3x3）。
预注册 3508eba 单独先行（只含
experiments/round63/PREREGISTRATION.md）。冻结不变：
90%/300 根/2bp/2c/5.0s；KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR；RF_low RETIRED/FROZEN；
rv20 RESEARCH_FEATURE_ONLY；holdout 2/13 只计数未读；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 NOT VERIFIED；
L1/L4/L5/L6/L8/L11 PARTIAL；NOT DEPLOYABLE。
脏文件 ALL.txt 及 3 个未跟踪文件未碰未提交。

## 1. P2 性能优化（exact-preserving）

热点（cProfile，small13）：每 pair 181 offsets 的 affine
stride-2 样本浓度分组（setdefault/append + _conc_lists
bisect）占主导，ratio stride-5 bins 次之。

优化（evaluator.py）：
- **modal A-close 子集 bitset bin 门**（screened mode）：
  取 A close 频次最高的 <=10 个值（全天 >=120 行才启用，
  small-step 启用、sine 类多 distinct 关闭走原路径）为
  子集 S。任意子集都是 affine 必要条件：>=90% affine
  拷贝在全 overlap 至多 miss_budget 个非 inlier，故 S 内
  至多 miss_budget 个，且同一 A close 的 inlier B 值在
  4c 窗口内（线值 ±2c），S 浓度 >= |S|-miss_budget。
  4c 窗口至多跨 2 个相邻 width-5 bin，故每 close 的最大
  相邻 bin 对计数是该 close 浓度的上界， summed 上界
  < |S|-miss_budget 证明 affine <90%。计数用 bitset：
  A-close 位置 bitset 与移位后的 B-bin bitset 做 AND +
  popcount，交集恰为对齐行。门失败跳过 affine 样本/
  anchor 扫描；门通过走原 stride-2 全样本 + anchor，
  >=90% 决策与所有报告 share 不变。
- gate 通过者直达全 stride-2 样本（一次分组一次 conc），
  不再两阶段重复 conc；gate 关闭的 pair 保留两阶段。
- _conc_lists bisect 改两指针（同计数）；分组
  setdefault 改 try/except（免每行分配空 list）；modal
  close-delta Counter 改 map(sub) C 级；ratio stride
  注释 stride-4 更正为 stride-5（P3-1）。

检测：detection 11/11 全真；散布编辑 38/39 拒、40/41 过；
prefix/suffix/mid 截断 300 拒；镜像截断 320 拒；
small-step exact/modal-shift/affine 拷贝拒、独立过
（tests/test_round63.py）。

性能尝试（全部披露，不删不挑）：
- attempt1（experiments/round63/perf_attempt1.json）：
  idle small max1.823 sine1.008 PASS；load3 small3.942
  sine3.568 PASS；**load4 small max5.982、3/10 超限
  FAIL**，sine2.990 PASS；concurrent small1.413
  sine0.992 PASS。attempt1 期间有并发租户 chunked
  pytest 在另一 worktree 运行（快照 concurrent_pytest
  非空、idle loadavg 4.08），idle 定义仅无 harness
  burner/自启 pytest，已如实记录不豁免。burner CPU
  tick 增量 load3 [1633,1717,1757]、load4
  [1656,1565,1634,988] 证明满载；concurrent 自启
  pytest pid2500 CPU 活跃证明 delta62 ticks/1s，
  条件期 delta118 ticks。
- attempt2（experiments/round63/perf_attempt2.json，
  gate 通过直达全样本微优化后，无并发租户）：
  idle small max0.624 sine0.554；load3 small2.186
  sine3.401；load4 small3.581 sine3.692；concurrent
  small0.965 sine0.805；每条件每集 10 runs 全部
  <5.0s，0 超限，overall PASS。burner CPU tick 增量
  load3 [1636,1624,1611]、load4 [2058,1751,1291,1105]；
  concurrent 自启 pytest pid6786 活跃证明 delta107
  ticks/2s，条件期 delta63 ticks（如实记录，quota
  竞争下 pytest CPU 份额低）。idle small max0.624
  显著低于优化前 ~0.85-1.09s，load4 余量 ~1.4s。
  attempt1 FAIL 不删除、不豁免，与 attempt2 并列披露。

## 2. P3-1..P3-5 处置

- P3-1：stride 文案/注释改准（stride-5）；
  perf_benchmark.timed median 硬编码 sorted[1] 改
  statistics.median（runs!=3 正确）；idle 定义明示；
  concurrent CPU 活跃证明（/proc utime+stime delta，
  自启自停，PID/cmdline/class before+after）。
- P3-2 chunked：classify_failure exit0 一律 passed、
  普通失败含 Killed/MemoryError 不误判 OOM（OOM 只认
  SIGKILL 或无普通失败汇总时的显式标记）；parse
  error/errors 只保留最后一种口径不双计；reconciliation
  collected 改独立 collect-only 计数，discrepancy 可
  非零，未执行 unit/node 命名。
- P3-3 classify：env/timeout/uv run/nice/nohup/stdbuf
  前缀剥离后判定真实 pytest；解释器 basename 精确
  python/python3/pythonX.Y，mypython 不误判；shell/
  grep/vim 提及 pytest 仍 shell/other。
- P3-4 new-data：非法日历日期拒绝；timestamp 须
  ISO8601 可解析带时区，垃圾后缀拒绝；同 SHA 多日期
  拒绝；window 关闭后 supersede 拒绝（成员不可变）；
  字段白名单 fail-closed（结果类字段拒绝），代码不可
  强制的人工偷看已明示为程序规则残余。
- P3-5：_transition/_excess 缺键不 KeyError，unknown
  行排除分母并计 unknown_n（known_n 新增字段）；
  _bin_risk 抽函数 + 空 bin 真合成测试（n=0 全 None）；
  queue/status/daily 补 formal supplement merge +
  Round63 条目。results.json / rv20_next_results.json
  重跑仅新增 known_n/unknown_n 字段，估计/CI/p 不变
  （sha f1bf4b68 / cf9fe092）。

## 3. 主审计新 P3

- P3-a 动态导入残余四式具名 out-of-scope（docstring
  明示：setattr 存 operator.call 后 getattr 取回、
  getattr(builtins,'setattr')、tuple 键
  box[0].f[('g',)]、*getattr(d,'values')()；直接式均
  已覆盖），测试锁定四式未列 + doc 具名；实际闭包
  复算 banned=[] dynamic={}。
- P3-b perf 判据机检：evaluate_criterion 重算
  median/max 并标 consistent、报告 n_runs；loadavg
  只采样不设门、非 pytest 重租户靠快照可见的残余
  明示（every-run 无环境豁免，重租户只能致 FAIL
  不能致假 PASS）。
- P3-c 预注册墙钟 NOT VERIFIED 继承（提交图序可证、
  时间戳作者可设）；p_floor 6dp 舍入约定维持披露，
  crossing/B 可恢复精确值，数值结论不受影响。

## 4. 测试与 manifest

- 定向 test_round63 28 passed；回归 round57/60/61/62/
  62formal/63 共 218 passed。
- 全量 tests+validation 单进程实跑：1760 passed in
  1080.74s exit0（期间有并发租户 chunked pytest，
  时长含竞争；无 OOM、无 failed/skipped/error 报告）。
- manifest55 f77b7b1c drift={} 复算（test_round63 内含）。
- 密钥/隔离扫描 diff：无 token/密钥/.env/券商/下单/
  网络代码（socket 仅 docstring 字面量）。

## 未验证

load4 attempt1 FAIL / attempt2 PASS 均已披露，判据
达标证据为 attempt2，独立审计复核为准；
真实环境/滑点 n=0/P8 0/100/holdout 表现未验证未读；
rv20 旧 20 日探索非 OOS 无候选。NOT DEPLOYABLE。
Raw 由主协调处理，本轮未上传 GitHub。
