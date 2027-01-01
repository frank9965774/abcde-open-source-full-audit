# Round68 formal supplement 开发报告（2027-01-01）

命名：**Round68 formal supplement**，不覆盖主线已有
Round68（P3-h，开发 14b68f0、审计 47a1646 PASS）。
基线 f8e7a3e（Round68 Raw 回填），独立 worktree
`NVDA_ADAPTIVE_KDJ_R68FS`、分支
`round68-formal-supplement-20270101`，预注册 501cd08
先行单独提交，移植 c14de78，优化 fbaf306。frank
命令范围：Round64 integration 分支 8508fb0/471eed2
未入主线、扩展形状 perf FAIL、C-P3-1 OPEN，核补丁
入主线、解决扩展 FAIL、追踪 Round66 两 P3、独立
审计由另一主体做。**本报告不自称独立审计 PASS。**
隔离：仅十二层，不接 V2/券商、不下单；主区 dirty
ALL.txt+3 untracked 未碰（ALL.txt sha256 开始/结束
aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
复核一致，见 §7）；新 worktree 22 CSV CRLF 幻影
dirty 未提交；不 reset。冻结 90%/300 根/2bp/2c/5.0s
每 run 原始未舍入严格 <5.0、无环境豁免。holdout
3/13 只计数；P8 0/100 BLOCKED_HUMAN；滑点 n=0 NOT
VERIFIED；KDJ/RF_low/rv20 定位不变；**NOT
DEPLOYABLE**。历史 FAIL 保留不改写：integration
attempt1 中断日志、attempt2 240 runs overall FAIL
（modal/flat/unequal 超限，见预注册）。

## 1. 分支补丁逐文件核入（471eed2 → c14de78）

`git cherry-pick -n 471eed2` **无冲突**自动合并。
逐文件：

| 文件 | 补丁内容 | 与主线 f8e7a3e 兼容性 | 处置 |
|---|---|---|---|
| chunked_tests.py | MemoryError/Killed 行首标记、parse summary-duration 行、collect nonzero exit 门+missing returncode、unexecuted basis+占位 | 主线未修（探针复现） | 移植，测试保留 |
| perf_check.py | classify `python -m py.test`=pytest | 主线 67/68 同文件改 P3-f echo/P3-g/P3-h check-hash，不同 hunk 自动合并，共存已测 | 移植 |
| research.py+results.json | _bin_risk known/unknown/non_dict、_transition/_excess 非 dict 安全、results 仅新增 bin_risk_accounting known214/unknown0/non_dict0 | 主线未修 | 移植 |
| new_data_protocol.py | collected_at 严格扩展 ISO8601、window_order append 序+chronological 披露（选择不变） | 主线未修（superseded 复用已拒、lowercase z 已接受，锁定） | 移植 |
| test_round64.py | fake fixture 补 returncode=0 | collect 门要求 | 移植 |
| test_round64_integration.py | 19 项合成测试 | — | 保留，19 passed |
| round64_integration/perf+probe | 6 形状 harness、21 项探针 | harness 复制适配为本轮 perf_formal_supplement（kind/baseline/label 更新，形状构造不变） | 保留+适配 |

探针（基线 f8e7a3e 抽取树 vs 本分支）：
baseline 12/21 → fixed 21/21，与 integration 报告
对 2deea1b 的 12/21 一致（67/68 未触这些子项）。
冲突记录：无文本冲突；queue/status/daily 不取分支
旧版（分支基线 2deea1b 落后主线 67/68 文本），
本轮在主线文本上追加。continuation 组合预筛未
移植（§2 方案 B 理由）。

## 2. 瓶颈与两方案比较

瓶颈（预注册 profile）：modal idle4.363/flat4.511/
unequal1.727s；78 pair x181 offset 每 offset 约 4
次 overlap 级 Counter（lag/modal/ratio sample/
ratio full），R63 affine bitset 门在 modal
14118/14118、flat 14034/14118 offset 证明
affine<90% 但排在 lag/modal/ratio 之后；unequal
慢 pair 为 A=sine/B=small（max pair0.249s），A
distinct 使 concentration 恒满、lag 比率近 0 通过、
expanded 41 anchor 820 线扫描成瓶颈。load4 历史
放大 ~6x（quota~1.5 CPU），idle 须 <~0.8s。

方案 A（实施）：统一子集浓度门前置 + affine 斜率
分区门（§3 证明）。方案 B（不实施）：原样移植
continuation 组合预筛（首 140 stride-2 行 per-x
concentration 分组扫描）——证明 exact 但子集
needed 比 ~72% vs modal 浓度 ~75% 临界挡不住，
per-offset O(overlap) 分组扫描，integration 实测
modal/flat 不快于主线。A 用大子集（modal 273/
flat 331 行，needed 比 86%/88%）+ bitset
AND/popcount（~0.1us/op vs Counter390 ~40us）。

## 3. exact 优化与证明（fbaf306）

(A1) 统一门：S=最频 <=10 个 A 收盘值行子集
（cum>=120 启用），bin 宽 bw>max(4c, max|S 收盘|
x2bp)（bw=int(W)+1，按 B 值域封顶 ~32 bins 只增
不减）。任一判据 >=90% 时 S 内 inlier >=
|S∩overlap|-miss_budget（miss=overlap-
ceil(0.9*overlap)），且 per-x inlier B 收盘落入
长度 <=W 区间（modal 0、affine 4c、ratio
|x|x2bp，x>0 守卫），区间长度 <bw 至多跨一 bin
界，故 per-x 相邻 bin 对计数和 ub>=S inlier；
ub<needed 证明三判据全 <90%，整 offset 跳过
lag/modal/ratio/affine，sign best 先算精确不变。
门通过/inert 走旧扫描；diagnostics 路径不变。
detail 披露：screened sub-90% shares 是下界，门
拒绝 offset 不再更新，下界可能降低（差分计数
§4）；>=90% 决策与 refusal detail 精确（>=90%
offset 必过门，max/首 max 比较序列不变）。

(A2) 斜率分区门（子集门禁用时，anchor 扫描前，
a0=0.02 预先固定不按结果调）：|a|<=a0 时 B
inlier 落入长度 a0*range_A+4 区间，exact B 值
窗口计数 ub（bin-pair 版有效窗口翻倍太弱，实测
ub 超 needed，改 exact 后 272<316）；|a|>a0 时
per-B-值 inlier A 落入长度 <200c 区间，per-B-值
A bin-pair（bw>200）计数和 ub。两 ub 均
<ceil(0.9*overlap) 证明 affine<90% 跳过 anchor
扫描；任一达到或成本护栏（distinct B>120 或
值xbin>1500）不建门则旧扫描。modal/ratio 不受
影响。懒构建，lag 拒绝 pair 零成本。

idle 实测（fbaf306）：small0.48 sine0.54 modal0.18
flat0.23 unequal0.32 truncated0.26s（基线
0.588/0.530/4.363/4.511/1.727/0.240）。

## 4. 逐样本 exact 对照

`differential_probe.py --base <f8e7a3e 抽取树>`：
cases=684（6 形状 13 日集+全 pair、detection
构造、39/40 edits、overlap300 的 29/30/31 edits、
300/299、前/中/后截断、mirror/rescale/shift、
affine 斜率 ±0.005..2.0 含 a0 边界 0.019/0.02/
0.021 各 0/39/40 edits、modal/flat 浓度
0.5..1.0 及 copy/shift、重复行、多候选、随机
120 pair 固定种子含近阈值构造），**decision
mismatch=0**（_near_duplicate_pair 全返回值含
detail 字符串全等、screened 三判据 >=90% 决策
全等、sign best 全等），screened lower-bound
diffs=300（披露的下界变化计数），diagnostics
diffs=0（子集：2 日 case 全查+每 17 个形状
pair，基线 diagnostics 慢故子集，代码路径未改）。
detection 11/11、scattered 8/8（perf JSON 内）。

## 5. 性能 240 次（attempt1，fbaf306）

6 形状 x idle/load3/load4/concurrent-full-pytest
x10=240 runs，原始未舍入，逐 run PID/CPU ticks/
loadavg/内存，burner PID/cmdline/tick delta、
concurrent PID/cmdline/share/proof、env 前后快照
全在 `perf_attempt1.json`。overall **PASS**，0
超限。表内 max 秒（逐 run 原始值见 JSON）：

| 条件 | small | sine | modal | flat | unequal | truncated |
|---|---|---|---|---|---|---|
| idle | 0.545 | 0.534 | 0.189 | 0.256 | 0.358 | 0.280 |
| load3 | 1.589 | 1.909 | 0.808 | 1.093 | 1.405 | 0.894 |
| load4 | 2.402 | 2.110 | 0.606 | 0.894 | 1.417 | 0.998 |
| concurrent | 0.856 | 1.021 | 0.284 | 0.288 | 0.432 | 0.566 |

最差 load4 small max2.402（裕量 52%）、sine2.110
（58%）；扩展形状 load4 modal0.606/flat0.894/
unequal1.417，历史 attempt2 同条件
23.329/30.000/11.515 FAIL 对照。burner tick
delta load3 [2138,2148,2150]、load4
[2191,2318,1356,1230]（clk_tck=100，quota 下
不均如实记录）；concurrent 自启 full pytest
pid7653，CPU-active delta83 ticks/1s，条件期
delta345 share0.1433 proof_level=
active_not_full_core（活跃证明非满核证明，不
冒充）。harness pid7415。无失败 attempt 需保留
（本轮 attempt1 即全 PASS；历史 FAIL 见上）。
C-P3-1 扩展形状 perf：本轮证据下 **CLOSED**
（待独立审计复核，开发不自称审计 PASS）。

## 6. 追踪表

### Round62 continuation 六 P3（f6536b6）

| 项 | 修复 SHA | 测试/探针 | 状态 |
|---|---|---|---|
| C-P3-1 load4 裕量/扩展形状 | R63 bitset 门 + 本轮 fbaf306 统一门+斜率门，240 PASS §5 | perf_attempt1.json、差分 684 mismatch0 | CLOSED（待审计） |
| C-P3-2 concurrent 弱+upper-median | bee8e6c 真中位数、share/proof、逐 run PID/CPU harness | 探针 median0.25/proof 锁定 | CLOSED |
| C-P3-3 chunked | 本轮 c14de78 移植 471eed2 | integration 19 项、探针 5 子项 | CLOSED（parse 伪造残余 §7） |
| C-P3-4 classify | bee8e6c/e7edb54 + 本轮 py.test | 探针 other→pytest 等 | CLOSED |
| C-P3-5 newdata | 2011a6a 复用拒 + 本轮严格 ts/window 披露 | 探针 space/basic/window | CLOSED（append 序口径 §7） |
| C-P3-6 transition/bin_risk | 本轮 c14de78 | 探针 AttributeError→计数 | CLOSED |

### Round63 四 P3（eb82f8c）

| 项 | 修复 SHA | 状态 |
|---|---|---|
| R63-P3-1 median 命名 | bee8e6c 真中位数，历史 JSON 不改写 | CLOSED |
| R63-P3-2 collect timeout | bee8e6c+e7edb54 全 Exception 具名 | CLOSED |
| R63-P3-3 evaluate 判据 | bee8e6c+e7edb54+6f8cc19 | CLOSED |
| R63-P3-4 classify/newdata | bee8e6c+e7edb54/6f8cc19+本轮移植 | CLOSED |

### Round66 两 P3（0df04ee 新 P3x2）

| 项 | 主线修复 | 本轮追踪 | 状态 |
|---|---|---|---|
| P3-f evaluate echo NaN/inf 非严格 JSON | 41dbf0b（67）具名字符串化 allow_nan=False，round62/63 同根 | 定向 62-68 含 test_round67 全过，探针 evaluate 项锁定 | CLOSED |
| P3-g classify check-hash 非法值 FP | 41dbf0b（67）非法 fail-closed；14b68f0（68 P3-h）等号形式一律 other | 本轮 test_ported_classify_coexists_with_p3g_p3h：py.test=pytest 与等号 other/空格合法 pytest/空格非法 other 共存 | CLOSED |

## 7. 遗留项（不混口径）

- parse 伪造 duration-summary 行残余：测试打印
  伪造 summary 行仍可骗 parser，具名残余，parser
  非证明。OPEN/ACCEPTED 披露。
- window append 序：选择口径=预注册 append 序
  首 20 complete，window_order+chronological
  披露已入主线；口径本身不变。
- 预注册墙钟 NOT VERIFIED（图序可证、时间戳可
  设）：OPEN 继承。
- 动态导入四式 ACCEPTED 风险边界（具名
  out-of-scope，闭包 banned=[]/dynamic={}）。
- p_floor 6dp 存 0.001，精确值可恢复：ACCEPTED。
- screened sub-90% shares 下界可能降低（§3/§4
  计数 300），决策/detail 精确。
- concurrent share0.1433 active_not_full_core，
  非满核证明。
- 主区 dirty ALL.txt sha256 结束复核：
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2 一致未动。

## 8. 测试与 manifest

- 定向 62/62formal/63/64/64integration/65/66/67/
  68/68formal_supplement：429 passed in 22.79s。
  （新测试 7 项首跑 3 failed 为测试期望错误：
  modal0.95 独立实为 ratio 拒绝、小斜率 prefix
  edits 被移位 offset 排除仍拒绝、299 multiset
  拒绝，均与基线一致、差分 mismatch0 证明，非
  代码缺陷；期望修正后全过。）
- 全量 tests+validation 单进程：2112 passed in 874.17s exit0（主线2086+integration19+supplement7=2112 对账一致）。
- manifest55：55 文件 f77b7b1c drift={}（定向含
  test_manifest55_no_drift_round68fs）。
- 差分探针 684 cases mismatch0（§4）；integration
  探针 21/21（§1）。

## 9. 七项状态与未关闭项

- CODE_SECURITY: CONDITIONAL（动态四式 ACCEPTED
  边界；无密钥/券商/下单）
- ENGINEERING_TESTS: CONDITIONAL（定向429/全量
  见 §8；perf 240 PASS）
- PERFORMANCE: PASS（扩展形状 240 全 <5.0，
  最差 load4 small2.402；concurrent 非满核证明
  披露；待独立审计）
- DATA_INTEGRITY: CONDITIONAL（newdata 收紧入
  主线；holdout3/13 只计数；results 仅新增计数）
- STRATEGY_VALIDATION: NOT VALIDATED（旧 20 日非
  OOS，KDJ/RF 退役，rv20 仅研究特征，无候选）
- REAL_ENVIRONMENT: NOT VERIFIED（滑点 n=0，
  P8 0/100）
- DEPLOYMENT: NOT DEPLOYABLE

未关闭：独立审计待另一主体（本报告不自称 PASS）、
parse 伪造残余、墙钟 NOT VERIFIED、动态四式
ACCEPTED、p_floor ACCEPTED、window append 口径。
Raw: https://raw.githubusercontent.com/frank9965774/abcde-open-source-full-audit/main/NVDA_ADAPTIVE_KDJ_ROUND68_FORMAL_SUPPLEMENT_DEVELOPMENT_REPORT_20270101.md （上传后 HTTP200 逐字节 sha256 核验见交付记录；upload.py 为 ABCDE zip 专用脚本，本轮按同一 custom.github surrogate 机制 PUT contents 上传，token 不入文件）
