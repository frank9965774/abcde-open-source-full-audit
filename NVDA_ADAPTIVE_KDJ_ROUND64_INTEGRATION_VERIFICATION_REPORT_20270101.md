# Round64 整合核验报告（2027-01-01）

基线 2deea1b（Round66 Raw 回填，审计 0df04ee PASS
conditional，新 P3x2 留下轮）。独立 worktree
`NVDA_ADAPTIVE_KDJ_R64I`、分支
`round64-integration-verification-20270101`，预注册
e7b9b88 先行，代码 471eed2。主区并发：任务下达时
HEAD 41dbf0b（Round67 待审计，dirty ALL.txt+3
untracked 未碰）；本轮进行中主区 Round67 审计已由
协调者提交，本分支未碰主区、未合并、未覆盖
Round64 bee8e6c/审计 7277f53 及 Round65/66。隔离：
仅十二层，不连 V2/V3.6/券商，不下单，不读 holdout
内容（协调者计数现 3/13 只计数；基线报告 2/13），
不造 OOS。冻结 90%/300 根/2bp/2 分钱/5.0s。KDJ
金叉 RETIRED_AS_DIRECTION_PREDICTOR、RF_low
RETIRED/FROZEN、rv20 RESEARCH_FEATURE_ONLY 不变。
**NOT DEPLOYABLE**；conditional 不写 PASS；滑点
n=0 NOT VERIFIED；P8 0/100 BLOCKED_HUMAN。

## 1. 追踪方法与冲突分析

Round62 continuation（开发 c5e887c、审计 f6536b6）
与 Round63（开发 2011a6a、审计 eb82f8c）同基线
a6ae928 并行，continuation 未直接合并主线；主线经
63→64（bee8e6c/7277f53）→65（e7edb54/d7f11f4）→66
（6f8cc19/0df04ee）等效修复一部分。逐项以 2deea1b
探针为准：`experiments/round64_integration/
probe_integration.py` 对 baseline 抽取树 vs 本分支
同题 21 项，baseline 12/21、本分支 21/21。未关闭
子项在 471eed2 移植+合成测试
（`tests/test_round64_integration.py` 19 项）。

冲突：continuation evaluator 组合预筛未移植——主线
R63 modal-close bitset 门已替代同一 P2，两套叠加须
重证 exact-preserving，且 continuation 版对本轮
modal/flat 近阈值形状不更快（租户负载下 modal
7.501s/flat 10.578s vs 主线 6.351s/5.893s 单跑对照）。
强行合并会覆盖 R63 审计证据。故 C-P3-1 只做扩展
形状实测+披露，不宣称裕量关闭。chunked/classify/
newdata/research 移植为增量收紧，无断言放宽（仅
test_round64 一处 fake fixture 补 returncode=0）。

## 2. Round62 continuation 六 P3 追踪表

| 项 | 原始定义（f6536b6 §7） | 主线修复 SHA | 测试/探针 | 状态 |
|---|---|---|---|---|
| C-P3-1 load4 裕量 | 开发 max4.414（11.7%）、审计 4.298/4.700（14%/6%），quota 双峰，更重负载可击穿 | R63 2011a6a bitset 门 attempt2 load4 small/sine max3.581/3.692；本轮 6 形状实测 §4 | perf attempt1/2 逐 run 原始值 | OPEN（见 §4） |
| C-P3-2 concurrent 弱+upper-median | concurrent delta 0.53s/13s 弱、无逐 run CPU；median 上中位数不一致；attempt1 无逐 run PID | upper-median bee8e6c 真中位数（r62/r63）；share/proof bee8e6c+e7edb54+6f8cc19；逐 run PID/CPU 本轮 harness 新增 | test_median_true_and_share_proof_level_locked；探针 median0.25/proof active_not_full_core baseline 同值 | CLOSED（历史 attempt1 无 PID 披露保留；强度以 share/proof 明示不冒充满核） |
| C-P3-3 chunked | MemoryError 子串误判；parse 末值可被捕获输出干扰；collect exit 不设门；未执行命名过宽/占位 | 主线未修（探针 4 子项复现）；本轮 471eed2 | test_chunked_* 4 项；探针 baseline oom_killed/999passed/ok/None→fixed nonzero_exit/2passed/collect_nonzero_exit:2/placeholder | CLOSED（本分支；伪造 duration-summary 行残余披露） |
| C-P3-4 classify | py.test→other；watchdog.py -m pytest→pytest；grep watchdog→monitor | 后二者 bee8e6c+e7edb54 已闭；py.test 本轮 471eed2 | test_classify_continuation_residuals 7 例；探针 other/monitor/other→pytest/monitor/other | CLOSED |
| C-P3-5 newdata | window append vs 日期序未定死；collected_at 宽松；superseded sha 复用 | 复用 2011a6a same-sha 已拒；window/collected_at 本轮 471eed2 | test_newdata_* 3 项 | CLOSED（选择口径不变=预注册 append 序，新增 window_order+chronological 披露；ts 收紧严格扩展 ISO8601） |
| C-P3-6 transition | _bin_risk 未知不计数；非 dict AttributeError | 主线未修（探针 AttributeError）；本轮 471eed2 | test_bin_risk_unknown_and_non_dict_counted；results 仅新增 accounting known214/unknown0/non_dict0 | CLOSED（本分支） |

## 3. Round63 四 P3 追踪表

| 项 | 原始定义（eb82f8c §7） | 主线修复 SHA | 测试/探针 | 状态 |
|---|---|---|---|---|
| R63-P3-1 median 命名 | median_s_disclosure 上中位数 | bee8e6c 真中位数+definition，历史 JSON 不改写 | test_round64 median 项；探针 0.25 | CLOSED |
| R63-P3-2 collect timeout | collect-only timeout 未捕获崩 main | bee8e6c 捕获具名；e7edb54 全 Exception+collect_error | test_round64/65 collect 项 | CLOSED |
| R63-P3-3 evaluate 判据 | stored None consistent=True；n<10 不自动 FAIL；rounded 5.0 边界；concurrent 份额低 | bee8e6c 全修+e7edb54 畸形/min_runs 下限+6f8cc19 超大 int | test_round64 evaluate_*；探针 5.0 FAIL/None | CLOSED |
| R63-P3-4 classify/newdata | xargs 未剥离、pythonw、grep monitor FP；supersedes 未知 SHA、小写 z | bee8e6c 全修，e7edb54/6f8cc19 再收紧 | test_round64 classify/supersedes/z；探针全对 | CLOSED |

## 4. 性能（扩展形状）

形状（13 日集，构造见 harness docstring）：small/sine
为 R58/R63 原集；modal 70% 日级 modal 收盘+30% 散布；
flat 85% 平+15% 散布；unequal sine/small 交替截
300..390 根；truncated sine 截 300+7i 根。每条件每
形状 10 次原始未舍入秒，逐 run loadavg/mem/PID/CPU
ticks，条件前后 env 快照（PID+cmdline+class）、burner
CPU tick delta、concurrent share/proof_level。任一
>=5.0s 该形状/条件 FAIL，不删 attempt，无环境豁免。

attempt1（11:20 UTC 起）被 cell 重启中断于 load3
flat 首 run，无 JSON；部分日志保留
`perf_attempt1_interrupted.log`：idle modal max4.640
0 超限、flat 1/10 超限 max5.089、unequal max1.851、
load3 modal 10/10 超限 max14.020。attempt2
（11:26-11:47 UTC，harness 逐条件 checkpoint）
完整 240 runs，overall **FAIL**：

| 条件 | small | sine | modal | flat | unequal | truncated |
|---|---|---|---|---|---|---|
| idle | PASS 0.602 | PASS 0.584 | FAIL 6.222（1/10） | PASS 4.829 | PASS 1.800 | PASS 0.272 |
| load3 | PASS 2.115 | PASS 1.871 | FAIL 14.601（10/10） | FAIL 15.470（10/10） | FAIL 6.000（5/10） | PASS 1.198 |
| load4 | PASS 4.166 | PASS 3.515 | FAIL 23.329（10/10） | FAIL 30.000（10/10） | FAIL 11.515（10/10） | PASS 1.792 |
| concurrent | PASS 1.202 | PASS 0.670 | FAIL 9.875（8/10） | FAIL 11.110（10/10） | PASS 4.606 | PASS 0.668 |

（表内为 max 秒；逐 run 原始值见
`perf_integration_attempt2.json`。burner tick delta
load3 [13446,13469,13170]、load4
[14921,15464,15961,17687]，clk_tck=100；concurrent
自启 full pytest pid4081，CPU-active delta130 ticks/
2s，条件期 share0.4955 proof_level=
active_not_full_core——活跃证明非满核证明，如实
标注。detection 11/11、scattered 8/8 全 True，
near_dup_found 全 False。）

判定：原判据形状 small/sine 四条件全 PASS（load4
裕量 small 16.7%、sine 29.7%），truncated 全 PASS；
但扩展形状 modal/flat 近阈值浓度下 idle 已贴近/超
5.0s，load3/load4/concurrent 大面积超限，unequal
load3/load4 超限。**C-P3-1 OPEN，PERFORMANCE FAIL**
（扩展形状口径）；不得以原形状 PASS 冒充扩展 PASS，
不得环境豁免。后续优化须 exact-preserving 新预注册
（modal/flat 浓度门通过后的全样本扫描为瓶颈），
不在本轮强行合并 continuation 预筛（§1 冲突分析）。


## 5. 继承项（不混口径）

- 动态导入四式（setattr 存 operator.call 后 getattr
  取回、getattr(builtins,'setattr')、tuple 键
  box[0].f[('g',)]、*getattr(d,'values')()）：具名
  out-of-scope，闭包 banned=[]/dynamic={}（test_round63
  锁定，回归含）。状态 ACCEPTED 风险边界，非覆盖关闭。
- 预注册墙钟 NOT VERIFIED（图序可证、时间戳可设）：
  OPEN/NOT VERIFIED 继承。
- p_floor 6dp 存 0.001，精确 2/2001 可由 crossing/B
  恢复：ACCEPTED 披露约定。
- Round66 新 P3x2（evaluate 回显 NaN/inf 非严格 JSON；
  classify --check-hash-based-pycs 非法值 FP）不在本轮
  范围；主线 Round67 并发处置未在本分支核验。

## 6. 测试与 manifest

- 定向 test_round64_integration 19 passed。
- 回归 57/60/61/62/formal/63/64/65/66+integration
  467 passed in 72.65s exit0。首跑 1 failed
  （_bin_risk 新字段致 results 重算 sha 不符，字段级
  diff 仅新增计数后重跑 results）；中间 1 failed
  （bin 表迭代消费者，改兄弟字段后通过）。均如实记录。
- 全量 tests+validation 单进程：`pytest tests validation -q -p no:cacheprovider` 2009 passed in 1229.75s exit0（11:47-12:08 UTC；期间另有租户 pytest 并发，时长含竞争；failed/skipped/errors 均 0，pytest 汇总行仅 passed）。基线 66 审计 1990 + 本轮定向 19 = 2009 对账一致。
- manifest55：55 文件 f77b7b1c drift={}（定向含）。
- 探针 baseline 12/21 → fixed 21/21。

## 7. 七项状态与未关闭项

- CODE_SECURITY: CONDITIONAL（动态四式 ACCEPTED
  边界；无密钥/券商/下单；隔离见审计报告）
- ENGINEERING_TESTS: CONDITIONAL（定向19/回归467/全量2009 passed；perf 扩展形状 FAIL 见 PERFORMANCE）
- PERFORMANCE: FAIL（扩展形状 modal/flat/unequal 超限；small/sine/truncated 全 PASS）
- DATA_INTEGRITY: CONDITIONAL（newdata 收紧；
  holdout 3/13 只计数；results 仅新增计数）
- STRATEGY_VALIDATION: NOT VALIDATED（旧 20 日非
  OOS，KDJ/RF 退役，rv20 仅研究特征，无候选）
- REAL_ENVIRONMENT: NOT VERIFIED（滑点 n=0，P8 0/100）
- DEPLOYMENT: NOT DEPLOYABLE

未关闭：C-P3-1（§4）、预注册墙钟 NOT VERIFIED、
动态四式 ACCEPTED、parse 伪造 summary 残余、
Round66 P3x2 主线处置未核验。
Raw: https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/NVDA_ADAPTIVE_KDJ_ROUND64_INTEGRATION_VERIFICATION_REPORT_20270101.md https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/NVDA_ADAPTIVE_KDJ_ROUND64_INTEGRATION_AUDIT_REPORT_20270101.md （HTTP200 逐字节 SHA 核验见交付记录；DAILY 上传曾以本分支旧基线版覆盖 GitHub 日报、已立即以主区最新版+本轮行恢复并复核 HTTP200；upload.py 为 ABCDE zip 专用脚本，本轮按同一 custom.github surrogate 机制 PUT contents 上传）
