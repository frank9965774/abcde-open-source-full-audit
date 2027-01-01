# Round62 独立审计报告（2027-01-01）

结论：**PASS conditional**（本轮范围）。无 P0/P1/P2；新 P3 x3（见末节，
均为未具名残余/披露类，不改变本轮任何数值结论）。基线 f53a808，
预注册 4bcaaa0，开发 82ec793。审计与开发分离：以下均为审计方独立
复算/探针/重跑，非复述开发报告。NOT DEPLOYABLE；holdout 2/13
只计数未读表现；P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
INSUFFICIENT_DATA；RF_low RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE
未动；KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR，sep 未升级；
L1/L4/L5/L6/L8/L11 PARTIAL 不变。

## 1. 预注册、范围、脏文件

- 提交图：4bcaaa0 父 = f53a808，只含
  `experiments/round62/PREREGISTRATION.md`（138 行）；82ec793
  父 = 4bcaaa0。图序证明预注册在代码提交之前；提交时间戳可由
  作者设定，墙钟先后 NOT VERIFIED（继承项，见新 P3-c）。
- 开发 diff（f53a808..82ec793）14 文件，全部落在预注册范围：
  round61/round58 research+results、perf_check、corecap/round52、
  test_round61/62、perf_idle_results、队列/状态/日报、开发报告、
  预注册。无新假设、无候选选择、无参数按结果调优；冻结阈值
  90%/300 根/2bp/2c/5.0s 未动。
- 四个脏文件未被开发提交触碰（diff 名单核对），审计亦未触碰，
  sha256 与开发报告一致：ALL.txt aa4d9b8d…、ROUND41 报告
  922257c4…、BOOTSTRAP 审计 f1e42cb0…、label_replacement
  e0a81d13…（全值见开发报告，审计复算逐字相等）。

## 2. P3-b 真缺陷修复（独立合成反例复算）

- `_group_diff` 条件规则：开发反例（high -0.50x10 / low -0.10x12 /
  mid -0.40x12）审计复算 = -0.40，旧硬编码公式 = -0.25，属实。
  审计自有反例（high -0.9x7 / low -0.2x15 / mid -0.7x3）：
  comparison=rv_low，结果 -0.7（=high-low），旧公式 -0.6167。
  钉住语义复核：对 n_low=12 的样本显式传 comparison="rv_lowmid"
  得 -0.25，证明 bootstrap 估计量不随重采样构成切换；run() 在
  pooled（rv_low n=5）上决定一次并钉住，代码核对属实。
- sep 同子集增量 R2：审计按交叉核查构造（seed7、200 行、100 行
  sep 缺失）独立复算：旧子集混合公式 0.127297，正确同子集
  0.100826（base_full R2 0.001411 / base_sub 0.027882 /
  sep 模型 0.128708），与开发声称逐位一致。当前数据三切分
  sep_missing_n=0，sep_base_r2_same_subset 已存
  （pooled 0.016543 / train 0.024443 / validation 0.016138），
  sep_incr_r2 与 plus_sep.r2 - base_same 自洽。
- 零影响重跑证明（审计独立执行）：在隔离 worktree@82ec793 重跑
  round58 与 round61 两份 research.py，exit 0，重生成 results
  sha256 不变：round58 be18dbb8…、round61 4dc5793f…。与基线
  results 逐字段比对：P1-P6 估计/CI 全同（P1 0.2275
  CI[0.0812,0.3495]、P5 -0.1475、P6 0.0901 等），仅 p 分辨率、
  新增字段与元数据文本变化。零当前影响成立。

## 3. P3-d bootstrap p floor（独立重算 Holm）

- 公式 p = min(1, 2*(crossing+1)/(B+1)) 代码核对属实；审计探针：
  全正/全负 2000 个 boot 值 crossing=0，p = 2/2001 =
  0.0009995002…，永不精确 0.0；全零 crossing=2000，p 封顶 1.0。
  每项主检验存 p_crossing_count / p_bootstrap_B=2000 / p_floor。
  p_floor 以 6dp 存为 0.001（精确值可由 crossing/B/公式恢复，
  开发已披露）。
- Holm 独立手算：round61 由 crossing（3/4/0/267/7/0）重算
  p_raw = 0.003998/0.004998/0.001/0.267866/0.007996/0.001，
  Holm = 0.015992/0.015992/0.005997/0.267866/0.015992/0.005997，
  与存储逐项相等。P1 Holm 0.012 -> 0.015992，仍 <0.05，旧 20 日
  探索非 OOS、无候选，结论不变。
- round58 H-C crossing=2，p_raw 精确 0.0029985（存 0.002999），
  Holm 0.012 -> 0.017991 存储属实（注：用 6dp 存储 p_raw 手算
  Holm 得 0.017994，差 3e-6 系存储舍入，存储值由未舍入 p 计算，
  正确）。H-A boot p 同形平移、cluster-t p 不变，属实。两份
  results 中无 `"p_raw": 0.0` / `"p_holm": 0.0`。

## 4. P3-e bin 网格与跨轮多重性

- bin_risk slip0/2/5 网格真实存在，数值按 gross - 2.1 - 2*slip
  （fee 2.1bp、滑点 0/2/5bp/侧）复算：rv_low gross -10.54 ->
  -12.64/-16.64/-22.64；rv_mid 8.89 -> 6.79/2.79/-3.21；
  rv_high 3.06 -> 0.96/-3.04/-9.04 bp，全部吻合。假设性多空
  净值仅为探索数据算术，非策略、非期望声明。
- 多重性 metadata 两份 results 均在：within-family/within-round
  Holm、P1/P4 与 round58 H-C/H-A 同旧 20 日数据重复、累计跨轮
  多重性 uncontrolled、旧 20 日探索非 OOS、validation 复用、
  secondary 未校正、无候选。披露准确，未夸大。

## 5. P3-a/P3-c perf 判据（查代码与测试，未在高负载下硬判 timing）

- 绑定规则代码属实：LIMIT_S=5.0（冻结未放宽）、
  BINDING_STATISTIC="median_of_3"；evaluate_criterion 仅当
  burner=0 且 before/after 均无 concurrent pytest 时给 PASS/FAIL
  （median<=5.0），否则 NOT_APPLICABLE_OUTSIDE_CRITERION_ENV；
  max 恒披露（max_within_limit_disclosure）。审计探针：
  median=5.0/max=9.9 -> PASS 且 max 超限披露为 False；
  median=5.000001 -> FAIL；burner 或 concurrent 任一侧出现 ->
  NOT_APPLICABLE。单跑 <4.0s 断言在 test_round56/57 中确为回归
  守卫、非绑定，文档与代码标注一致。
- env before+after 双采样、own-launcher 排除属实：
  _ancestor_pids 沿 /proc ppid 链含自身 pid，concurrent_pytest
  排除该集合；审计环境下 concurrent_pytest()=[]。
  perf_idle_results.json：small13 runs 1.692/1.719/1.667
  median 1.692 max 1.719，sine13 median 0.608 max 0.647，
  before/after loadavg 与 concurrent=[] 齐全，verdict PASS。
  load3/load4/concurrent-full 本轮未重测（开发已披露），审计亦
  未在高负载下把 timing 当硬失败：该部分 NOT VERIFIED（仅
  idle 判据环境实测成立，历史 load 测量为历史记录）。

## 6. Round60 三族（审计自有变体探针，每族 >=3 新变体）

基线核对（隔离 worktree@f53a808）：星号 dict.values() 四式
（d.values()/字面量/list(values)/推导式）在基线已列 ['socket']，
开发"基线已列明、锁回归、不冒充新修"属实；setattr 基本式与
box[0].f['g'] 在基线均未列（[]），确为本轮新覆盖。

审计新变体结果（列 = ['socket'] 为覆盖，[] 为未覆盖）：
- setattr 族：d['o'] 字典目标列、别名链 b=a=setattr 列、
  函数内 setattr 列；未覆盖：setattr 存 operator.call 后经
  getattr(ns,'c')(im) 取回 []、getattr(builtins,'setattr')(...)
  []。（setattr 关键字参数式 Python 本身 TypeError，非有效
  拼写，不计。）
- 属性后下标族：box[0][0].f['g'] 列、绑定中间 x=box[0].f 后
  x.h['g'] 列、getattr 缺失属性时 default {'g':im} 列、
  list(d.values())[0].f[0] 列；键感知守卫正确（f={'g':len} 时
  getattr default {'g':im} 不列 []）；未覆盖：tuple 键
  box[0].f[('g',)] []。
- 星号 values 族：*tuple(d.values()) 列、键序颠倒列、
  *d['x'].values() 嵌套列、绑定 v=d.values(); *v 列；未覆盖：
  *getattr(d,'values')() []。
- 守卫无假阳性：setattr 存 len、错键 f={'h':im} 取 ['g']、
  values 存 len 均 []。
- 实际闭包 14 文件独立复算：banned=[]、dynamic={}。

未覆盖四式均为开发未声称的组合/检索变体，归新 P3-a 列明，
不构成对本轮声称的推翻（docstring 覆盖声明与行为一致，
"NOT claim to cover every spelling" 在）。

## 7. 占位/假实现/未来函数/隔离/密钥/manifest

- diff 扫描：无 TODO/FIXME/placeholder/NotImplemented/假实现；
  "secret/broker" 仅出现在预注册与报告的隔离声明文本中，无密钥、
  token、.env、券商/下单/网络代码。特征/目标定义未动，无未来
  函数变更。未接入 V2/四版/formal executor/supervisor/systemd/
  正式 DB。
- manifest55 独立重算：55 文件，
  frozen_manifest_sha256 = f77b7b1c71c0741a…（与 EXPECTED
  相等），drift={}。
- CLAIM/results（顶层）不存在，NO_CLAIM 状态不变；holdout
  2/13 只计数，审计未读任何 holdout 表现；P8 0/100；滑点 n=0。

## 8. 测试（审计独立复跑）

- 定向：tests/test_round62.py + test_round61.py + test_round60.py
  = 99 passed in 24.24s（开发声称 directed99 属实）。
- 全量：审计单进程独立复跑 `.venv/bin/python -m pytest tests
  validation -q`，收集 1718，**1718 passed in 957.82s exit0**，
  无 failed/skipped/error、无 OOM（开发 1718/1075.02s 单独计）。
  注 BODY 文本为 `tests -q`，历史口径 tests+validation，开发
  与审计均已注明。

## 新 P3（逐项，留待下轮处置或明示接受）

- P3-a 动态导入未具名残余四式：setattr 存 operator.call 后
  getattr 取回调用、getattr(builtins,'setattr')、tuple 键
  属性后下标 box[0].f[('g',)]、星号 *getattr(d,'values')()。
  闭包当前干净，不影响本轮结论；下轮覆盖或在 docstring 明示
  列为 out-of-scope。
- P3-b perf 判据环境判定不完整：loadavg 只采样不设门，非 pytest
  的重租户不被检出（"no heavy tenant" 无机读判定）；
  evaluate_criterion 不校验 runs 恰为 3 次、median 确由 runs
  导出；concurrent_pytest 以 cmdline 子串 "pytest" 判定，
  存在假阳性面（如编辑/检索含该串的进程）。idle 实测本身
  成立，属判据机读完备性问题。
- P3-c 预注册墙钟先后 NOT VERIFIED（提交时间戳作者可设，仅
  提交图序可证）；p_floor 6dp 存储 0.001 与精确 0.0009995
  差 5e-7，靠 crossing/B 恢复，机读消费者须知此约定（开发
  已披露，审计确认无数值结论受影响）。

## 未验证 / 边界

- load3/load4/concurrent-full perf 本轮未重测 NOT VERIFIED；
  真实环境、真实滑点（n=0）、P8 人工盲标（0/100）、holdout
  表现（2/13 只计数）均未验证/未读。rv20 振幅信号仍为旧 20 日
  探索、非 OOS、无候选，不得转交易候选。NOT DEPLOYABLE。
  Raw 上传由主协调下一轮做，审计未上传 GitHub、未改开发代码。
