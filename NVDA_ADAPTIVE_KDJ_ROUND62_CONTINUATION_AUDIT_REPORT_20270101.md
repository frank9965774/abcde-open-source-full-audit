# Round62 continuation 独立审计报告（2027-01-01）

基线 a6ae928（merge；主审计 d0727b5 PASS conditional 原范围；
formal supplement 审计 e022db5 **NOT PASS**，唯一 P2：load4
every-run <5.0s FAIL small 3/10 超限 max5.584s，新 P3x5）。
续作预注册 00117d0、开发 c5e887c。审计在独立 worktree
`NVDA_ADAPTIVE_KDJ_R62C_AUDIT`、分支
`round62-continuation-audit-20270101` 进行，未改开发代码，
未碰主区 dirty（ALL.txt+3 untracked）与开发 worktree 的
CRLF validation CSV（22 个 M，审计前后未动）。未上传 GitHub。

## 结论

**PASS conditional**（frank 正式判据：每 run <5.0s，
idle/load3/load4/concurrent small+sine 各 10 次，冻结
90%/300 根/2bp/2 分钱）。无 P0/P1/P2；formal 唯一 P2
（load4 超限）已关闭，审计 P3x5 处置属实。不是完全 PASS：
新/ sharpened P3x6 见 §7，继承项未清。策略始终
**NOT DEPLOYABLE**；holdout 2/13 只计数未读；P8 0/100
BLOCKED_HUMAN；真实滑点 n=0 NOT VERIFIED；RF_low
RETIRED/FROZEN、KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR、
rv20 RESEARCH_FEATURE_ONLY（F1 失败不变）均未动；
L1/L4/L5/L6/L8/L11 PARTIAL。隔离：diff 无 V2/券商/下单/
密钥（扫描仅命中 tokens 变量名与隔离声明文本）。

## 1. 提交图 / 预注册 / diff 范围 / manifest / holdout

- 图：a6ae928 → 00117d0（仅新增
  `experiments/round62/CONTINUATION_PREREGISTRATION.md`
  1 文件 140 行，代码/测量之前，拓扑属实；提交时间戳
  author 可设，墙钟先后 NOT VERIFIED，继承项）→ c5e887c
  （19 文件：evaluator/perf/chunked/classify/newdata/
  research+results.json、性能/全量证据 JSON、定向测试、
  报告与 queue/status/daily 各 +1 行）。无 validation
  CSV、无 ALL.txt、无 CLAIM/results 文件；顶层 CLAIM/
  results 不存在，`experiments/round51_oos/` 仅
  README+evaluator。
- 优化轮次 2/3（上限 3），attempt1 FAIL 如实保留。
- manifest55：定向内 `test_manifest55_no_drift_round62`
  通过（55 文件、f77b7b1c、drift={}）。
- holdout：diff 不含 holdout 文件，HOLDOUT_CUTOFF 守卫在；
  2/13 只计数口径不变，未读。

## 2. 性能证据逐次重算 + 审计复测

开发 attempt1（`perf_continuation_attempt1.json`，label
明示 harness 修复前）：idle small max1.205 sine0.496；
**load4 small 7/10 超限 max5.304**（5.209/5.001/5.294/
5.179/5.213/5.294/5.304）、sine max1.904，verdict FAIL，
报告/commit 如实披露未删改。逐 run 无 pid/burner_pids
（修复前证据，P3-2 注记）；seconds/loadavg/mem/env
before+after 齐全，epoch 差与 run 时长和一致
（load4 66.1s vs 66.07s）。

开发 attempt2（`perf_continuation_results.json`）逐次
重算与报告逐项一致，0 超限：

| 条件 | small max | sine max | 超限 |
|---|---|---|---|
| idle | 0.717 | 0.543 | 0/10+0/10 |
| load3 | 4.295 | 1.900 | 0 |
| load4 | 4.414 | 3.204 | 0 |
| concurrent | 1.181 | 0.545 | 0 |

- 每 run pid=14070（harness）、loadavg/mem before+after；
  burner PIDs（load3 14090-92、load4 14150-53，ppid=
  harness）在 env before+after 快照中均存在；epoch 差
  与 run 和一致（idle 11.6/11.56、load3 39.9/39.91、
  load4 67.7/67.41、concurrent 13.0/12.96）。
- detection 11/11 全 True；frozen 字段 0.9/300/0.0002/
  2/5.0 与代码常量一致；exceeds_limit 标志逐 run 复算
  无误。load3 后两 run 跳至 4.096/4.295、load4 裕量
  (5-4.414)/5≈11.7%，报告已披露。
- concurrent：自启 full pytest pid14283，env before+after
  均 class=pytest 存活，CPU 时间 3.60→4.13s delta0.53s。
  真实性成立但强度弱（13.0s 墙钟仅 0.53s CPU，约单核
  4%，pytest 多半被 quota/内存阻塞；无逐 run CPU）。
  其 max1.181 远低于 load4，非绑定条件——P3-2。
- median_s_disclosure 为上中位数 sorted[n//2] 而非真
  中位数（n=10 时最大差 concurrent small 0.765 vs 真
  0.710）；仅披露、非绑定，且 perf_benchmark.timed
  已修真中位数——口径不一致 P3-2。

审计自测（同 harness，c5e887c 代码；主区 Round63 正式
性能运行期间未加负载避污染，待其结束后测）：

- 复测1：idle small max0.673 sine0.505；load4 small
  max4.298 sine2.033，0 超限（harness --out 只接受
  basename，JSON 未落盘，逐 run 打印留存审计记录）。
- 复测2：idle small max0.646 sine0.562；load4 small
  逐 run 3.623/3.722/3.905/3.772/3.999/4.028/**4.700**/
  4.092/4.081/3.516，sine max2.786，0 超限，
  detection 11/11，burner PIDs 7389-92。
- 即审计 load4 small 20/20 <5.0s，但 max4.700 裕量仅
  6.0%，薄于开发 11.7%；sine 呈 quota 双峰
  （2.786→1.308）。判据在开发 attempt2 + 审计两次
  复测均满足，P2 关闭；裕量方差大、更重外部负载下
  仍可超限——P3-1，不冒充裕量充足。

## 3. exact-preserving 差分攻击（vs a6ae928）

代码审：组合预筛 per-x 窗宽 max(2tol, |x|·2bp) 对
modal（窗宽 0）/affine（2tol）/ratio（固定 x 时 y 区间
长 |x|·2bp）确为必要条件；stage1 样本为 stride-2 前
140 行（overlap≥300 保证下标在界内），deficit>miss
（miss=overlap-ceil(0.9·overlap)）证明三判据均 <90%；
浮点边界安全（|x|/5000 距整数 ≥0.0002 ≫ 浮点误差，
整数分差判定不变）。stage1 分组缓存按 (A 日,start)、
只存位置不存 y 值，无跨 offset 污染；groups 懒建仅
通过路径、len2 排序后 Counter 键序与旧版一致；
conc 双指针/len2、sign 内联、ratio ceil(overlap/5)、
multiset 早退、死代码删除均同量。冻结常量
0.90/300/0.0002/2 与基线逐字一致（顶层常量 diff 空）。

审计自构造 71 对（exact、散布/偶位样本内/奇位样本外/
头/尾编辑 35/38/39/40/41/45、affine 1.01x+2 与 0.5x、
镜像、rescale 1bp/3bp、modal 移位、±2c/±3c 交替噪声、
ratio 边界 6c/7c、截断 300/320/350/389 前后缀、shift45、
独立 sine/small/随机游走、flat、少 distinct、周期、
高价 3000/低价 5、affine+偶位编辑 39/40）：
**决策+detail 与基线 0 mismatch**（39 拒/40 过各五种
编辑分布全对），diagnostics 模式 dict 逐项 identical；
screened 模式仅 1 处 sub-90% modal share 降低
（flat_vs_sine 0.0067→0.0，预注册允许的下界披露）。
随机 fuzz 40 对（随机 affine/移位/rescale/编辑 0-60/
截断）决策+detail 0 mismatch（拒 5/过 35）。

## 4. P3x5 逐项探针

- P3-1 性能证据：timed 中位数任意 runs 正确（定向
  1/2/4/5）；idle 定义明示；concurrent CPU delta 证明
  在（强度见 §2）；stride-5 注释已改。残余 P3-2。
- P3-2 chunked：exit0 含 Killed/MemoryError 文本判
  passed；普通失败含 Killed 判 ordinary_failure；
  -9/137 判 oom；parse error/errors 只取末值不双计
  （"1 error,2 errors"→2）；独立分母 discrepancy 可
  非零（构造 under=1、over=-2、无分母=None 不冒充 0），
  未执行节点逐个命名。攻击残余：exit1 且输出含
  "MemoryError" 子串（如 assert 消息）仍误判 oom
  （预注册要求 traceback marker，代码为子串）；parse
  末值启发式可被捕获输出中的计数文本干扰；
  collect_only_exit_code 仅记录不设门；未执行命名
  过宽（整 unit 节点全列）/全局分母无 per-row 时仅
  占位串。P3-3。
- P3-3 classify：env/timeout/uv/uvx/nohup/nice/stdbuf
  包裹真 pytest 判 pytest（审计加测 --chdir=/tmp、
  -sTERM、--python=、--with、-n5、-oL、嵌套 timeout+env
  全对）；mypython/python-config/ipython 非 pytest；
  包裹 shell 仍 shell；grep 提及 other。残余：
  `python -m py.test` 判 other、`python watchdog.py
  -m pytest` 判 pytest、`grep watchdog` 判 monitor。
  P3-4。
- P3-4 newdata：20270230/20270229 拒、20280229 过；
  garbage+tz 拒、无 tz 拒、Z 过、25 时/+24:00 拒；
  bool 计数拒；同 sha 两日期拒；窗口关闭后成员
  supersede 拒（window_member_frozen）、非成员 append/
  supersede 不改 window_dates；no-peeking 明示不可
  强制。残余：window 为 append 序非日期序（逆序
  append 时 window 首日 20270120——"first 20"口径
  未定死）；collected_at 接受空格分隔/basic 格式；
  superseded sha 可被新日期复用。P3-5。
- P3-5 transition/queue：缺键/未知不 KeyError，未知
  排除分母并计数（构造 known4/excl_base2/excl_future1、
  p_future 0.75 手算一致）；_excess 同；空 bin n=0
  全 None；r61 results diff 仅 +9 字段（3 split×
  known/excluded×2，估计/CI 零变更，diff 逐行核）；
  queue/status/daily 已追加。残余：_bin_risk 未知
  state 行静默排除不计数；非 dict 行 AttributeError。
  P3-6。

## 5. 定向测试与全量证据对账

- 审计复跑定向：continuation+formal+round62 **59
  passed**（含 manifest55、closure 节点）；回归
  round61+58formal+57formal+perf_regression **28
  passed**。
- 全量证据节点对账（未全量重跑，证据完整故对账）：
  chunked JSON 112 文件、batches 49+16+16+16+15=112、
  passed 667+496+163+254+162=1742；逐行 counts 和
  passed1742/failed0/skipped0/errors0，逐行 passed=
  len(collected_nodes)，tail 末行计数逐行一致，
  exit 全 0、failure_class 全 passed、n_attempts 全 1
  （batch0 cell 替换中断后分批续跑已披露，非单进程；
  最终证据无实际 retry 行）；row 节点并集 1742 唯一
  与 collect raw 集合逐项相等。审计独立 collect-only
  1742 节点，集合与保存 raw **逐项 identical**。
- closure9：9 节点逐个 exit0、tail "1 passed" 齐全，
  与 chunked 内同节点 passed 一致。

## 6. 定级

P0 无。P1 无。P2 无（formal load4 P2 已由 attempt2
四条件 0 超限 + 审计 load4 两次复测 20/20 关闭；
attempt1 FAIL 已披露不掩盖）。P3 见 §7。

## 7. 新 / sharpened P3x6（留下一轮，不阻断本轮）

- P3-1 load4 裕量薄且方差大：开发 max4.414（11.7%）、
  审计复测 max4.298/4.700（14%/6.0%），quota 双峰；
  更重外部负载下 every-run 判据仍可被击穿，无环境
  豁免口径下需持续披露，不得声称裕量充足。
- P3-2 性能证据残余：concurrent CPU delta 0.53s/13s
  证明强度弱（无逐 run CPU）；perf_formal
  median_s_disclosure 上中位数与 timed 真中位数口径
  不一致；attempt1 逐 run 无 PID（修复前，已披露）。
- P3-3 chunked 残余：MemoryError 子串误判 oom、parse
  末值启发式、collect exit code 不设门、未执行命名
  过宽/占位串。
- P3-4 classify 残余：`python -m py.test`→other、
  `python watchdog.py -m pytest`→pytest、
  `grep watchdog`→monitor。
- P3-5 newdata 残余：window append 序 vs 日期序口径
  未定死、collected_at 宽松格式、superseded sha 复用。
- P3-6 transition 残余：_bin_risk 未知行不计数、
  非 dict 行 AttributeError。
- 继承未清：动态导入残余四式、预注册墙钟 NOT
  VERIFIED、p_floor 舍入、L1/L4/L5/L6/L8/L11 PARTIAL、
  滑点 n=0、P8 0/100、holdout 2/13。

NOT DEPLOYABLE。Raw 待协调者（审计未上传 GitHub）。
