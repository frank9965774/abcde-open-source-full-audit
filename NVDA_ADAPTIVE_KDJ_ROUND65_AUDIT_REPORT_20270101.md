# Round65 独立审计报告（2027-01-01）

结论：**PASS conditional**（无 P0/P1/P2；新 P3x5 具名，
见 §7）。开发 e7edb54，预注册 ecb3208，基线 946793c。
审计只读开发代码，仅新增本报告、探针证据
experiments/round65_audit/ 并追加 queue/status/daily
审计条目；不碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB，不连券商、不下单、不付费、不买 API、
不读密钥/.env/token；不读 holdout 内容（2/13
count-only，未看表现）；脏文件 ALL.txt + 3 未跟踪未碰
未提交；未上传 GitHub（Raw 待主协调）。P8 0/100
BLOCKED_HUMAN；真实滑点 n=0 NOT VERIFIED；
L1/L4/L5/L6/L8/L11 PARTIAL；**NOT DEPLOYABLE**。
PASS conditional 不等于可部署/实盘，不等于策略盈利
（本轮无回测、无新假设/候选/调参；研究负结论不变：
KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR、RF_low
RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE、rv20 仅
amplitude/risk RESEARCH_FEATURE_ONLY）。

## 1. 提交图与范围

- 预注册 ecb3208 父=946793c，单文件
  experiments/round65/PREREGISTRATION.md（+163），先行
  属实；开发 e7edb54 父=ecb3208。预注册墙钟
  NOT VERIFIED 继承（提交图序可证，时间戳作者可设）。
- diff 946793c..e7edb54 共 12 文件：round61/perf_check、
  round61/chunked_tests、round62/perf_formal、
  round63/perf_formal、tests/test_round65 新增、
  test_round62/test_round64 断言更新（§5 审查）、
  预注册、开发报告、queue/status/daily。无范围外文件；
  无任何 .json 改动，历史 attempt/results JSON 未改写
  属实；无 ALL.txt/.venv/autonomous_state 混入。
- 脏文件 sha256 审计时与开发报告记录一致，未提交：
  ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP_EVIDENCE f1e42cb0…、
  label_replacement_record e0a81d13…。
- 密钥/隔离/占位/未来函数扫描 diff：无密钥/token 凭证/
  .env/私钥/券商/下单/网络代码新增（token 命中均为
  argv token 一词与报告字面量；supervisor 命中均为
  classify 分类字符串与报告隔离声明，不触碰真实
  supervisor）；无 TODO/NotImplemented 占位；无未来
  函数（本轮为证据 harness/分类器，无信号逻辑）。
  冻结不变：90pct/300 根/2bp/2c/5.0s、min_runs 冻结
  下限 10、每集 >=10 runs 每一 run 严格 <5.0s。

## 2. 独立探针：基线 vs 修复对照

审计员自写探针（非开发方测试）
experiments/round65_audit/probe_round65_audit.py，
138 项检查分主探针 123（预注册期望）+ HUNT 15
（超预注册理想期望，失败=候选新缺陷 §7）。同一探针
在基线 worktree 946793c（/tmp 只读对照）与 e7edb54
各跑一遍，原始输出存 probe_baseline_946793c.txt /
probe_fixed_e7edb54.txt：

- 主探针：基线 35/123 -> 修复 123/123。
  P3-1 5/45->45/45；P3-2 21/35->35/35；
  P3-3 5/12->12/12；P3-4 0/17->17/17；
  P3-5 4/14->14/14。基线失败逐项复现旧缺陷
  （NaN/-inf/负数/bool 假 PASS、str/None 崩 TypeError、
  min_runs=2 两 run PASS、-W/-X monitor 假阴性、
  _collect UnicodeDecodeError/ValueError 崩、round62
  无 seconds_raw、round63 缺 raw 称 unrounded、
  负 delta 判 active 等），修复后全过。
- HUNT：基线 1/15 -> 修复 3/15，余 12 项失败归并为
  §7 新 P3x5（同类多处计一项）。探针初版一处期望
  写错（r62 exceedances 应为 [5.0]x10 非 [5.0]），
  已修正探针并双边重跑，非代码问题。

## 3. P3-1 evaluate_criterion：真修复

探针 45/45。畸形 runs（NaN/±inf/负数/bool/str/None/
list/dict 元素）逐项具名 invalid_runs（index+reason）
FAIL，median/max 重算 withheld 为 None，
every_run_within_limit=False，不假 PASS 不崩；runs_s
类型错误（str/None/dict/数值/缺键）具名
invalid_runs_s_type，res 非 dict 具名
invalid_result_type；stored median/max 畸形（str/bool/
NaN/inf/负数）consistent=False + stored_*_invalid
FAIL 不崩，stored None 仍 consistent=None（Round64
口径保留）；min_runs 冻结下限 10：非法（0/负/bool/
float/str/None/NaN）具名 invalid_min_runs FAIL，
合法 <10 钳制 effective_min_runs=10 并双字段明示
（min_runs_requested/effective_min_runs），3 runs +
min_runs=3 FAIL、10 runs + min_runs=3 PASS 且明示
effective=10、min_runs=12 更严原样生效；边界
4.9997 PASS / 恰 5.0 FAIL + exceedances，tuple/int/0
合法。残余见 §7 P3-a/P3-e（超大 int 溢出、回显类型）。

## 4. P3-2 classify / P3-3 chunked：真修复

classify 探针 35/35：-W/-X 分离与粘连、-Bu 组合、
--check-hash-based-pycs 分离/= 均跳值判 monitor/pytest；
xargs --process-slot-var 分离/= 剥离、-- 分隔符、
-0n1 短组合判 pytest；python3w.11 与 pythonw.11
判据一致（monitor/pytest 均判），pythonww/python.11/
mypython/pythonw3w 不是解释器；未知解释器选项
（--unknown-opt/-z）与未知 xargs 长选项 fail-closed
判 other；假阳性回归无：grep supervisor、grep pytest、
python worker.py -m pytest、python -c 代码串均 other。
残余见 §7 P3-c（-W/-X 值恰为 -m 时假阳性）。

chunked 探针 12/12：_collect 捕获 Exception 全类具名
collect_error:<ExcType>（UnicodeDecodeError/ValueError/
OSError/RuntimeError、stdout 拼接 TypeError、proc None
AttributeError 均不崩），TimeoutExpired 具名
collect_timeout；KeyboardInterrupt/SystemExit 原样
传播不吞；_collect_failure_row 使 subchunk
failure_class 与 collect_status 一致（collect_error
不再误标 timeout）；_summary failure_classes/unexecuted
纳入 collect_error。OOM 口径核查：collect 阶段
MemoryError 具名 collect_error:MemoryError（探针
HUNT 通过），不误标 timeout、也不冒充 oom_killed
（测试单元未运行，分类诚实）；但 Exception 全捕获
意味着资源耗尽后流水线继续而非停机，属预注册明示
取舍，真实 collect 失败路径 NOT VERIFIED（仅 fake
runner 证异常路径）。

## 5. P3-4/P3-5 与断言变更审查：真修复

round62：measure_set 记录 seconds_raw，新增
_set_summary 以未舍入 raw 判定 verdict/exceedances/
max/median（4.9997 PASS、恰 5.0 FAIL、空集 FAIL），
median_definition 明示 unrounded；condition 每条件
输出 concurrent share 字段，concurrent 明示
share=None/proof_level=unproven + 缺失说明（探针以
monkeypatch measure_set/env_snapshot 实跑 condition
验证，非只读源码），非 concurrent not_applicable。
round63 _set_summary：缺 seconds_raw 回退舍入
seconds 时 basis=rounded_seconds_fallback（全缺）/
mixed_raw_and_rounded_fallback（混合）+ 缺失计数
机读披露，不再称 unrounded；畸形 raw（None/NaN/inf/
负数/bool/str）、两字段皆缺、fallback seconds 畸形、
非 dict 记录均 FAIL 具名 invalid_runs 不崩不静默
回退。残余见 §7 P3-b（round62 新函数无同等校验）。

cpu_share 探针 14/14：负 delta -> None -> unproven；
零 delta 0.0 active_not_full_core；share=2.5（多线程
>1）full_core_proven，0.9/0.89 边界判据不变；
delta/wall 畸形（bool/str/NaN/inf/None/非正 wall）
None 不崩；share>1 与负 delta 口径在 docstring +
concurrent_proof_note 明示。残余见 §7 P3-d。

断言变更审查（旧断言 2 处，均为更严非放宽）：
test_round64 min_runs=3 期望 3 runs PASS 改为 FAIL +
effective=10 明示、10 runs PASS；test_round62
min_runs=2 期望 2 runs PASS 改为 FAIL +
effective_min_runs=10，并新增 10 runs 同环境 PASS
验证环境无豁免。两处均在预注册 §1 明示，方向为
收紧（旧 PASS 路径被删除），无断言放宽、无范围外
改动。开发方自报定向 104（修复前 75 failed）与
审计复跑一致（§6）。

## 6. 独立重跑与 manifest

单进程（Round60 OOM 教训，未并行）：

- 定向 tests/test_round65.py：104 passed in 0.41s。
- 相关回归 test_round61+62+62_formal+63+64+65：
  234 passed in 21.79s（开发方 221 为不含
  test_round61 的口径，审计超集 +13，计数差异已
  说明非矛盾）。
- 全量 .venv/bin/python -m pytest tests validation -q
  （BODY 写 tests -q，历轮 tests+validation 口径）：
  1904 passed in 871.55s exit 0，与开发方 1904
  一致（Round64 全量 1800 + 本轮定向 104）。
- manifest 55 文件按项目既有方法复算
  （validation.holdout_evaluator._drift /
  frozen_manifest_sha256，只核冻结清单哈希不读
  holdout 内容）：files=55，drift={}，sha256
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369
  d323c1c3e6fc8c 与 EXPECTED 一致。本轮改动文件均
  不在冻结 55 内。

## 7. 新 P3（具名，留待下轮处置或明示接受）

无 P0/P1/P2。以下均为证据 harness/分类器边缘畸形
输入问题，方向为崩溃或保守误判，不产生假 PASS
放行真实交易（系统 NOT DEPLOYABLE、无下单路径），
故定 P3：

- P3-a 超大 int 溢出崩溃：_valid_seconds
  （experiments/round61/perf_check.py:333-338）
  math.isfinite(10**400) 抛 OverflowError，畸形 runs/
  stored median 含超大 int 时 evaluate_criterion 崩
  而非具名 FAIL；同类 round63 _set_summary._valid
  （experiments/round63/perf_formal.py:126-129）与
  _cpu_share isfinite（同文件:85）超大 int delta
  同崩。JSON 证据可携带 400 位整数，P3-1 硬化未
  覆盖此型。探针 HUNT 4 项复现。
- P3-b round62 _set_summary 无畸形校验（本轮新增
  函数，experiments/round62/perf_formal.py:53-62）：
  缺 seconds_raw 键 KeyError 崩、负 raw [-1.0]x10
  假 PASS、NaN raw median_s_disclosure=NaN（verdict
  FAIL 但披露统计量不可信）。与 round63 同名函数
  校验口径不对称；内部调用方 measure_set 恒产合法
  raw，故仅外部/历史记录直调时触发。探针 HUNT
  3 项复现。
- P3-c classify -W/-X 值恰为 -m 假阳性：
  `python -X -m pytest` / `python -W -m pytest`
  判 pytest，但真实 CPython 把 -m 作选项值、pytest
  作脚本路径（审计实测 python3 -X -m pytest 报
  can't open file '/tmp/pytest'，不运行 pytest）。
  _python_target（perf_check.py:168 起）跳值后把
  pytest 当脚本 basename 判 pytest。方向为并发
  pytest 过检（保守 FAIL），不产生假 PASS。
  --check-hash-based-pycs -m pytest 同类未探针，
  下轮一并处置。
- P3-d _cpu_share clk_tck falsy 静默回退：
  clk = clk_tck or CLK_TCK（round63/perf_formal.py:81）
  使 clk_tck=0/False/"" 回退默认时钟而非 None，
  与开发报告「clk 畸形同样 None」不符（仅 truthy
  畸形才 None）。内部调用方不传 clk_tck，影响限
  直调口径诚实性。探针 HUNT 2 项复现。
- P3-e evaluate_criterion 回显不可 JSON 序列化类型：
  min_runs_requested 原样回显（perf_check.py:409），
  min_runs=Decimal(10) 时 verdict 正确 FAIL 但输出
  dict json.dumps 崩 TypeError。证据落盘路径若直
  接序列化将崩。探针 HUNT 1 项复现。

## 8. 未验证（NOT VERIFIED）

真实 collect 失败/超时路径（仅 fake runner）；
perf 四条件本轮未实跑，concurrent share/proof_level
真实值与跨环境性能 NOT VERIFIED；classify 未知
解释器/xargs 选项 fail-closed 漏判方向已披露；
预注册墙钟 NOT VERIFIED；真实环境/真实滑点 n=0/
P8 0/100 BLOCKED_HUMAN/holdout 2/13 表现未读未
验证；Mock 不冒充真实验证；单日回测不证明盈利
（本轮无回测）。**NOT DEPLOYABLE**，Raw 待主协调
上传，本审计未上传 GitHub。
