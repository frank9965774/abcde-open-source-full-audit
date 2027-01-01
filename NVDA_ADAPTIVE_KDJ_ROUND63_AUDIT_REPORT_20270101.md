# Round63 独立审计报告（2027-01-01）

结论：**PASS conditional**（无 P0/P1/P2；新 P3x4 具名，见 §7）。
开发 2011a6a，预注册 3508eba，基线 a6ae928。审计只读开发
代码，仅新增本报告并追加 queue/status/daily 审计条目；
不碰 V2/券商/下单/付费，不读 holdout 内容（2/13 只计数），
脏文件 ALL.txt + 3 未跟踪未碰，未上传 GitHub（Raw 待主协调）。
holdout 2/13 count-only；P8 0/100 BLOCKED_HUMAN；真实滑点
n=0 NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。PASS conditional 不等于可部署/实盘。

## 1. 提交图与范围

- 预注册 3508eba 父=a6ae928，单文件
  experiments/round63/PREREGISTRATION.md（+113），先行属实；
  开发 2011a6a 父=3508eba。预注册墙钟 NOT VERIFIED 继承
  （提交图序可证，时间戳作者可设，P3-c 披露维持）。
- diff a6ae928..2011a6a 共 19 文件：evaluator、perf harness
  （round63/perf_formal.py 新建，round62 原件未改）、chunked、
  perf_check、research、new_data_protocol、round52 docstring、
  perf_benchmark median、test_round63、test_round62_formal
  日期修正（20270199→20270201，配合日历校验）、两份 results
  JSON、两份 perf JSON、报告+queue/status/daily。无范围外文件。
- 脏文件 sha256 审计前后一致：ALL.txt aa4d9b8d…、ROUND41
  922257c4…、BOOTSTRAP f1e42cb0…、label_replacement
  e0a81d13…（全值见审计记录），未提交。
- 密钥/隔离/占位/未来函数扫描 diff：无 token/密钥/.env/
  券商/下单/网络代码（socket 仅 docstring 字面量，token
  命中均为 argv tokens 变量）；无 TODO/NotImplemented 占位；
  无未来函数（near-dup 为事后重复检测，冻结阈值
  90%/300 根/2bp/2c/5.0s 未动）。

## 2. P2 exact-preserving 独立审查

论证逐项核实成立：
- 子集必要条件：S=overlap 内 A close 属 modal 集合的行；
  >=90% affine 拷贝全 overlap 非 inlier <= miss_budget=
  overlap-ceil(0.9*overlap)，故 S 内亦然，S 浓度
  >=|S|-miss_budget。口径与下游决策一致（ceil）。
- 4c 窗口跨 bin 上界：同 A close inlier 的 B 值在
  线值 ±2c 内，max-min<=4c；width-5 bin floor(y/5) 下
  相差 <=4c 的值至多跨 2 个相邻 bin（负值 floor 同理），
  每 close 最大相邻 bin 对计数 >= 该 close 浓度，
  求和为 S 浓度上界。_consec/非连续两分支均覆盖单 bin
  （pair 和非负 / adj 标志），无漏。
- bitset 计数恰为 overlap 行：移位 B-bin bitset 与
  A-close 位置 bitset 交集的 bit p 要求
  0<=p+offset<len_b 且 p<len_a，与 overlap 区间
  [max(0,-offset), min(len_a,len_b-offset)) 恒等，
  故 _counts 求和=_gate_n，早期退出
  _ub+_remaining<needed 的算术健全（remaining 为未处理
  close 的 overlap 行数，单 close 上界<=其行数）。
- gate 通过直达全 stride-2 样本：最终决策仍为全样本
  浓度决策，两阶段仅为预筛，跳过不改变决策；gate 失败
  continue 已证明 affine<90%，与原路径同结论。
- sine 关闭门属实：审计复算 sine13 单日 distinct close
  297、top10 累计 34<120，gate 禁用走原路径；small-step
  distinct 41、top8 累计 140>=120 启用；modal/flat 启用。
- 两指针 _conc_lists 与 bisect 形式同计数（lst 已 sort，
  滑窗 max 等价）；try/except 分组、map(sub) modal delta
  同值变换。

审计自写探针（当前 vs 基线 a6ae928 evaluator 对照）：
54 对构造（small/sine/modal/flat/half-flat/RW 独立 x6、
散布编辑 38/39/40/41、截断 300/320 prefix/suffix/mid、
镜像及镜像截断 320、modal 集中 exact/独立/散布、
shift 2c/4c/5c、bin 边界 300.04/300.05 +2c/+3c、
modal 行集中编辑 39/40、不等长 390/500、反转、偏移
截断）决策与 screened share 字典**逐字一致 54/54**，
无误拒、无漏检。探针合计 92 项 0 fail（§4-5 含在内）。

## 3. Perf 证据复算

逐次重算两 attempt JSON（每条件每集 10 runs，flags 与
seconds 一致，near_dup_found 全 False）：

| attempt | 条件 | small max | sine max | 超限 | verdict |
|---|---|---|---|---|---|
| 1 | idle | 1.823 | 1.008 | 0 | PASS |
| 1 | load3 | 3.942 | 3.568 | 0 | PASS |
| 1 | load4 | 5.982 | 2.990 | small 3/10（5.982/5.194/5.525） | FAIL |
| 1 | concurrent | 1.413 | 0.992 | 0 | PASS |
| 2 | idle | 0.624 | 0.554 | 0 | PASS |
| 2 | load3 | 2.186 | 3.401 | 0 | PASS |
| 2 | load4 | 3.581 | 3.692 | 0 | PASS |
| 2 | concurrent | 0.965 | 0.805 | 0 | PASS |

overall attempt1=FAIL、attempt2=PASS 复算一致，无删 run/
挑 run 迹象（run 序号 1-10 完整，失败尝试保留披露）。
- attempt1 并发租户属实：四条件 before/after 快照均有
  非 harness pytest（test_round58/58_formal/60/62 轮换，
  chunked 子进程形态），idle loadavg 4.08；开发未豁免、
  attempt1 判 FAIL，口径正确。attempt2 四条件快照
  concurrent_pytest 为空（concurrent 条件仅自启 pid6786）。
- burner CPU tick 增量复算与报告一致：attempt2 load3
  [1636,1624,1611]、load4 [2058,1751,1291,1105]；
  attempt1 load3 [1633,1717,1757]、load4
  [1656,1565,1634,988]。clk_tck=100，条件期墙钟约
  60s 量级、聚合增量约 62 CPU-s，与 ~1.5 CPU quota
  饱和一致（单 burner 非满核系 quota 分摊，已披露，
  非豁免）。PID/cmdline/class before+after 齐全，
  burner class=other 属实（perf_formal 自身 cmdline）。
- concurrent 自启 pytest：attempt1 pid2500 活跃证明
  delta62 ticks/1s、条件期 delta118；attempt2 pid6786
  delta107/2s、条件期 delta63（如实记录，条件期 CPU
  份额低，见新 P3-3）。
- 审计自测 idle（loadavg 0.52，无 burner）：small13
  0.555/0.549/0.549，sine13 0.512/0.509/0.526，与
  attempt2 idle 量级一致。**未做 load4 复测**：attempt2
  JSON 逐次复算 + burner tick 证明 + idle 复现已构成
  证据链，审计期再启 4 burner 只增租户竞争且 3 次
  复测不构成 every-run 判据证明；load4 余量约 1.3s
  以 attempt2 记录为准，环境相关性 NOT VERIFIED
  超出记录范围。

## 4. P3-1..P3-5 探针复核

- P3-1：ratio stride-5 注释已改准（残留 stride-4 两处
  为 lag 候选步长与历史说明，语境正确）；perf_benchmark
  timed median 改 statistics.median（runs=5 测试锁定）；
  idle 定义明示且快照如实；concurrent CPU 证明见 §3。
  残余：perf_formal 的 median_s_disclosure 为上中位数
  sorted[n//2] 非 statistics.median（attempt1 idle
  small 存 1.003 vs 真 median 0.937），非绑定披露字段
  命名误导，记新 P3-1。
- P3-2 chunked：exit0+Killed→passed、普通失败+Killed→
  ordinary、137+普通汇总→oom（SIGKILL 优先，合预注册
  口径）、error/errors 只保留最后一种不双计、独立
  collected（collect-only 节点计数）discrepancy 可非零
  且无独立计数 unit 具名、unexecuted nodes 具名，探针
  全过。残余：collect-only subprocess timeout=300
  未捕获，超时将崩 main 而非记 unit 失败，记新 P3-2。
- P3-3 classify：env/timeout/uv/nice/nohup/stdbuf 前缀
  剥离后判定真实 pytest（审计加测 env --、env -i、
  timeout --foreground/-s、uv --python/--no-project、
  stdbuf -oL/-o L 全对）；mypython/mypython3/pythonista
  不误判；bash/grep/vim 仍 shell/other；monitor 优先
  语义保留。残余：_WRAPPERS 含 xargs 但未实现剥离
  （xargs python -m pytest→other）、pythonw→other、
  grep supervisor→monitor 假阳性（既有），记新 P3-4。
- P3-4 new-data：非法日历日（20270230/20270229）拒、
  垃圾 timestamp/无时区/+99:99 偏移拒、ISO 带时区
  （含小数秒）过、字段白名单 fail-closed（ret 等结果
  字段拒）、bool/float count 拒、同 SHA 多日期拒、
  window 关闭后 supersede 拒且 window_dates 不变、
  stale supersede 链拒，探针全过。残余：新日期
  supersedes 指向不存在 SHA 不校验即接受；小写 z
  时区后缀被拒（fromisoformat 口径）；人工偷看不可
  代码强制已明示。记新 P3-4（合并）。
- P3-5：_transition/_excess 缺键/unknown 排除分母并计
  known_n/unknown_n（合成 known=1/unknown=1
  p_future_high=1.0 验证）；_bin_risk 空 bin n=0 全
  None、unknown 行不入 bin；queue/status/daily 已补
  formal merge + Round63 条目。results 两份重跑字段级
  diff：仅新增 known_n/unknown_n（unknown_n 全 0，
  p_high_to_high 仅逗号变化值不变），估计/CI/p 不变；
  sha f1bf4b68…/cf9fe092… 与报告一致。

## 5. 主审计新 P3 与闭包

- 动态残余四式具名 out-of-scope 属实：docstring 明示
  四式且审计探针复核四式均未列明、直接式已覆盖；
  实际闭包复算 banned=[]、dynamic={}。
- perf 判据机检：evaluate_criterion 重算 median/max 并
  标 consistent、报 n_runs、恰 5.0 FAIL、空 runs FAIL。
  残余：stored median/max 为 None 时 consistent=True
  （未校验冒充已校验）、n_runs<10 不自动 FAIL（靠
  caller 检查，已披露）、perf_formal verdict 用四舍
  五入后 seconds 判定（4.9997→5.000 的边界未出现于
  两 attempt，flags 与 rounded 一致），记新 P3-3。
- p_floor 6dp 舍入披露维持，crossing/B 可恢复精确值，
  数值结论不受影响（继承，未改）。

## 6. 测试复跑与 manifest

- 定向 test_round63：28 passed（审计复跑 9.37s）。
- 回归 round57/60/61/62/62formal/63：218 passed
  （审计复跑 50.66s），与开发声称一致。
- 全量 tests+validation 单进程独立复跑：1760 passed in 864.70s (0:14:24)，exit0（审计独立复跑，单进程；启动时无其他 pytest 在跑）。
- manifest55 独立重算：files=55，sha256
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED，drift={}。

## 7. 新 P3（具名，留待下轮处置或明示接受）

- P3-1 perf_formal median_s_disclosure 为上中位数
  sorted[n//2]，与 statistics.median 不一致（非绑定
  字段，attempt1 idle small 1.003 vs 0.937），命名/
  口径应改准或改名 upper_median。
- P3-2 chunked collect-only subprocess timeout=300
  未捕获异常，collect 超时崩 main 而非记 unit
  timeout/无独立计数具名。
- P3-3 evaluate_criterion stored median/max=None 时
  consistent=True；n_runs<10 不自动 FAIL；perf_formal
  verdict/exceedances 以 rounded seconds 判定而
  exceeds_limit 以未舍入 dt 判定，5.0 边界口径不一；
  concurrent 条件期 CPU delta 63 ticks/约12s 份额低，
  "concurrent-full" 满载程度仅活跃证明非满核证明。
- P3-4 classify xargs 前缀未剥离（_WRAPPERS 含 xargs
  未实现）、pythonw 不判 pytest、grep 含 monitor hint
  假阳性；new-data supersedes 指向不存在 SHA 不校验、
  小写 z timestamp 拒绝口径未明示。

## 8. 未验证

load4 审计未复测（§3 说明）；attempt2 PASS 为记录
环境内证据，跨环境/跨时段性能 NOT VERIFIED；真实
环境、真实滑点 n=0、P8 0/100、holdout 表现未读未
验证；rv20 旧 20 日探索非 OOS 无候选；预注册墙钟
NOT VERIFIED。NOT DEPLOYABLE，Raw 待主协调。
