# Round68 formal supplement 独立审计报告（2027-01-01）

审计主体与开发分离，不采信自报，全部独立复算/复跑。
对象：worktree `NVDA_ADAPTIVE_KDJ_R68FS`、分支
`round68-formal-supplement-20270101`，基线 f8e7a3e，
预注册 501cd08、移植 c14de78、优化 fbaf306、报告
b9d6ed3。命名不覆盖主线已有 Round68（P3-h，审计
47a1646 PASS）。冻结 90%/300 根/2bp/2c/5.0s 每 run
原始未舍入严格 <5.0、无环境豁免。holdout 3/13 只
计数未读内容；P8 0/100 BLOCKED_HUMAN；滑点 n=0 NOT
VERIFIED；无 CLAIM；**NOT DEPLOYABLE**。

## 结论

**PASS。无 P0/P1/P2，无新 P3。** C-P3-1 扩展形状
perf 经独立重算关闭；Round62 continuation 六 P3、
Round63 四 P3、Round66 两 P3 追踪表逐项核实全部
CLOSED。遗留项状态不变（§7），不混口径。

## 1. git 图与 471eed2 移植完整性

图序 f8e7a3e→501cd08（预注册单独先行）→c14de78→
fbaf306→b9d6ed3，线性无改写。`git range-diff
471eed2^..471eed2 501cd08..c14de78`：除提交信息外
patch 逐行一致；逐文件 `git diff 471eed2 c14de78`
9 文件中 8 文件 0 行差异（chunked_tests/research/
results.json/new_data_protocol/perf_integration/
probe_integration/test_round64/test_round64_
integration），仅 perf_check.py 65 行差异，逐 hunk
核对恰为主线 Round67 P3-g/P3-h check-hash 收紧与
P3-f echo NaN/inf 具名字符串化，即 py.test 移植与
67/68 共存、无回退。results.json 仅新增
bin_risk_accounting known214/unknown0/non_dict0，
估计值未动。integration 分支其余提交（预注册
e7b9b88、perf dc996b1、报告 8508fb0）未移植属预期：
历史 FAIL 保留在 `round64-integration-
verification-20270101` 分支，未改写、未删除。
22 个 CSV CRLF 幻影 dirty 审计开始即存在、未提交。

## 2. exact 证明审查（fbaf306 evaluator）

(A1) 统一子集浓度门：S=最频 <=10 个 A 收盘值行
（cum>=120 启用），W=max(4c, max|S 收盘|x2bp)，
bw=int(W)+1 并按 B 值域封顶 ~32 bins 只增不减。
任一判据 >=90% 时 S 内 inlier >=|S∩overlap|-
miss_budget，且 per-x inlier B 收盘区间长度
modal 0/affine 4c/ratio |x|x2bp 均 <=W<bw（整数分
下 bw=W 整数边界亦至多跨相邻两 bin，审计核过浮点
边界），相邻 bin 对计数和 ub 为上界；ub<needed
证明三判据全 <90%，整 offset 跳过。ratio 证明需
x>0：`_gate_unified=min(closes_a)>0` 守卫，非正
收盘时门只挡 affine（旧 R63 语义，bw 更宽只弱化
ub 不破证明）。sign best 在门前计算、精确不变；
>=90% offset 必过门，max/首 max 比较序列不变，
refusal detail 精确；screened sub-90% shares 为
下界、门拒绝 offset 不再更新，下界可能降低，已
披露。diagnostics（screened_only=False）不建门、
路径不变。早退（ub>=needed 通过、ub+remaining<
needed 拒绝）remaining 记账逐 close 核对无误；
inert（needed<=0）时 affine 段重算一次门、结论
不变，仅微小浪费，不构成 P3。

(A2) affine 斜率分区门 a0=0.02（预注册预先固定，
非按结果调）：|a|<=a0 时 inlier B 落入长度
a0*range_A+4 区间，exact B 值窗口计数为上界；
|a|>a0 时 per-B-值 inlier A 落入长度 <200c 区间，
bw_a>200 相邻 bin 对计数和为上界；两区覆盖全部
a（a=0 保守含入小斜率区）。两 ub 均 <ceil(0.9x
overlap) 才跳过 anchor 扫描；任一达到或成本护栏
（distinct B>120 或值xbin>1500）不建门均走旧
扫描。modal/ratio 不受影响。证明成立。

## 3. 差分对照（审计复跑 + 自构造对抗探针）

开发差分探针审计复跑（基线 f8e7a3e 全树抽取）：
cases=684 decision_mismatch=0 screened_lower_
bound_diffs=300 diagnostics_diffs=0，与自报逐数
一致。

审计自构造对抗探针 246 cases（modal/flat 浓度
0.5/0.7/0.85/0.95/1.0 独立与 copy/shift 编辑
38/39/40/41、90% 边界 351/350 of 390、overlap
300 编辑 29/30/31 与 270/269 边界、299/300/301
overlap、前/中/后截断、unequal 四种长度组合、
小斜率边界 a=0/±0.005/±0.019/±0.02/±0.021/
±0.03/0.5/-1/2 在 sine A（斜率门）与 modal A
（子集门）各 0/39/40 编辑、ratio 高价边界
25/250/500/1000 rescale 0.9998..1.0003、负收盘、
近零收盘、重复行/块重复/缺失行、多候选两对
near-dup 首对 detail、随机 fuzz 60 例近阈值）：
**decision_mismatch=0**（_near_duplicate_pair 全
返回值含 detail 字符串全等、screened 三判据
>=90% 决策全等、sign best 全等），screened
lower-bound diffs=30（披露口径），diagnostics
抽查 36 对全等。零收盘输入基线与新代码同为
ZeroDivisionError（ratio bin 除零），属既有行为
且输入契约要求 finite positive OHLC，非本轮引入、
不记新 P3。

## 4. 240 次原始记录逐 run 重算

perf_attempt1.json 独立重算：6 形状 x idle/load3/
load4/concurrent x10=240 runs，0 超限，overall
PASS 与存储一致。逐 run 核：exceeds_limit 标志与
seconds_raw>=5.0 一致、seconds=round(raw,3)、
cpu_tick_delta=after-before、pid 恒为 harness
7415、near_dup_found 全 False、CPU 秒不超墙钟
合理界；harness CPU ticks 跨条件单调。max 秒
重算与报告表逐格一致：idle small0.545/sine0.534/
modal0.189/flat0.256/unequal0.358/truncated0.280；
load3 1.589/1.909/0.808/1.093/1.405/0.894；load4
2.402/2.110/0.606/0.894/1.417/0.998；concurrent
0.856/1.021/0.284/0.288/0.432/0.566。burner
PID/cmdline/tick delta 重算一致：load3 delta
[2138,2148,2150]、load4 [2191,2318,1356,1230]
（clk_tck=100，quota 下不均如实）；concurrent
自启 full pytest pid7653，delta345、wall24.083、
share=345/100/24.083=0.1433 重算一致，
proof_level=active_not_full_core 如实标注非满核
证明；condition_wall 与 env epoch 差、runs 秒
总和三方一致；detection 11/11、scattered 8/8。
perf harness 与 integration 版 diff 仅 docstring/
默认 out/kind/baseline/harness_cmdline，6 形状
构造逐字未改，无改形状凑 PASS。审计抽测（当时
loadavg~2.45）：small/modal/flat/unequal 各 3 run
max 1.019/0.317/0.331/0.474s，与 JSON 量级一致。

历史 FAIL 保留核实：dc996b1 attempt2 JSON 独立
重算 overall FAIL，超限格与预注册/报告引用逐格
一致（modal idle1/load3 10/load4 10/concurrent8
max6.222/14.601/23.329/9.875；flat load3/4/
concurrent 10/10 max15.470/30.000/11.110；
unequal load3 5/10 load4 10/10 max6.000/11.515），
未改写、未豁免。C-P3-1 关闭成立。

## 5. 追踪表核实（62 六 / 63 四 / 66 二）

integration 探针审计复跑（基线 f8e7a3e 抽取树）：
fixed 21/21、baseline 12/21，与自报一致，逐项
覆盖 C-P3-2 median/proof、C-P3-3 chunked 四子项、
C-P3-4 py.test/watchdog/grep、C-P3-5 space/basic
ts/window-order/superseded-reuse、C-P3-6 bin
unknown/non_dict、R63-P3-1/3/4 子项。C-P3-1 见
§4。Round63 四 P3 修复 SHA（bee8e6c/e7edb54/
6f8cc19+本轮移植）与探针/定向测试对应。Round66
两 P3：P3-f（41dbf0b 具名字符串化 allow_nan=
False）与 P3-g（41dbf0b 非法值 fail-closed、
14b68f0 等号形式 other）经定向 test_round67/68
与本轮 test_ported_classify_coexists_with_p3g_
p3h（py.test=pytest 与等号 other/空格合法 pytest/
空格非法 other 共存）复核。全部 CLOSED 成立。

## 6. 测试与 manifest（审计复跑）

定向 62/62formal/63/64/64integration/65/66/67/
68/68formal_supplement：429 passed（审计复跑
33.25s，当时全量并行）。全量 tests+validation
单进程审计复跑：**2112 passed in 1224.37s exit0**
（与定向/差分探针并行争用 CPU 故慢于开发
874.17s；2112=2086+integration19+supplement7
对账一致）。manifest55 f77b7b1c drift={}（定向
test_manifest55_no_drift_round68fs 通过）。
隔离：diff 无券商/下单/密钥/token 内容（仅
"token 不入文件"文字说明）；无 CLAIM 文件；
holdout 内容未读。

## 7. 遗留项状态（不变，不混口径）

- parse 伪造 duration-summary 行残余：OPEN/
  ACCEPTED 披露，parser 非证明。
- window append 序口径：选择不变，window_order+
  chronological 披露已入主线。
- 预注册墙钟 NOT VERIFIED（图序可证、时间戳可设）。
- 动态导入四式 ACCEPTED 风险边界。
- p_floor 6dp 存 0.001 ACCEPTED。
- screened sub-90% shares 下界可能降低（差分
  计数 300/审计探针 30），决策/detail 精确。
- concurrent share0.1433 active_not_full_core，
  非满核证明。

## 8. 七项状态

- CODE_SECURITY: CONDITIONAL（动态四式 ACCEPTED
  边界；无密钥/券商/下单）
- ENGINEERING_TESTS: CONDITIONAL（定向429/全量
  2112 审计复跑；perf 240 重算 PASS）
- PERFORMANCE: PASS（扩展形状 240 全 <5.0，最差
  load4 small2.402；concurrent 非满核披露）
- DATA_INTEGRITY: CONDITIONAL（newdata 收紧；
  holdout3/13 只计数；results 仅新增计数）
- STRATEGY_VALIDATION: NOT VALIDATED（旧 20 日非
  OOS，KDJ/RF 退役，rv20 仅研究特征，无候选）
- REAL_ENVIRONMENT: NOT VERIFIED（滑点 n=0，
  P8 0/100）
- DEPLOYMENT: NOT DEPLOYABLE

开发报告 Raw 审计核验：HTTP200 逐字节一致
sha256 c36279c96c22048887811f194f42f69ad40da45d41
fefd86a3045e0612a8eaee。本审计报告 Raw 见交付记录。
