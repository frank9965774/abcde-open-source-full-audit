# Round66 开发报告（2027-01-01，开发方，待独立审计，不自称 PASS）

基线 HEAD f3e0095（Round65 Raw 回填；开发 e7edb54、
预注册 ecb3208、审计 PASS conditional d7f11f4）。
预注册 9699847 单独先行提交（experiments/round66/
PREREGISTRATION.md，父=f3e0095），其后才改代码。
范围：Round65 审计报告
NVDA_ADAPTIVE_KDJ_ROUND65_AUDIT_REPORT_20270101.md §7
新 P3x5。严格隔离：只改本项目
~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/；不接入/修改/依赖
NVDA V2、四版本、formal executor、supervisor、systemd、
正式 DB（classify 中 supervisor 仅分类字符串）；不连
券商、不下单、不真钱、不付费、不买 API。未上传
GitHub（主协调审计后统一上传 Raw 核实 HTTP200）。

冻结不变：near-dup 90%/300 根/2bp/2c、perf 5.0s、
min_runs 冻结下限 10、每集 >=10 runs 每一 run 严格
<5.0s；KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR
RESEARCH_FEATURE_ONLY、RF_low RETIRED_CANDIDATE/
FROZEN_FAILED_BASELINE、rv20 仅 amplitude/risk。
无新假设、无候选、无调参、无回测。历史 attempt/
results JSON 未改写（本轮无 .json 改动）。

脏文件未碰未提交，sha256 开始/结束一致：
ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
BOOTSTRAP_EVIDENCE f1e42cb0…、
label_replacement_record e0a81d13…（全值见预注册）。

## 五项处置

- P3-a 超大 int OverflowError：
  experiments/round61/perf_check.py `_valid_seconds`
  与 `_invalid_reason` 捕获 isfinite 的 OverflowError，
  超大 int（如 10**400、10**5000）具名
  invalid_runs reason=overflow_huge_int + FAIL，stored
  median/max 超大 int 具名 stored_*_invalid +
  consistent=False；round63 `_set_summary._valid` 同样
  具名 invalid_runs FAIL；`_cpu_share` 超大 int 的
  delta/wall/clk 返回 None（unproven）。bool 排除、
  负数、NaN/inf 既有口径未放宽；可转换有限大值
  （1e308/10**308）仍按 exceedance 判定不算畸形。
  附带同类守卫：median 重算/披露溢出为 inf 时 withheld
  为 None（该类 run 本就超限 FAIL）、_consistent 算术
  OverflowError 返回 False、cpu share 溢出 inf 返回
  None 不冒充 proven。
- P3-b round62 `_set_summary` 对齐 round63：
  experiments/round62/perf_formal.py 同名函数补全与
  round63 相同的校验——seconds_raw 缺失回退舍入
  seconds 并以 median_basis（unrounded_seconds_raw /
  rounded_seconds_fallback / mixed_raw_and_rounded_
  fallback / invalid_records_present）+
  seconds_raw_missing_runs + median_definition 机读
  披露；raw 在场但畸形（None/NaN/inf/负数/bool/str/
  超大 int/容器）、fallback seconds 畸形、两字段皆缺、
  非 dict 记录均具名 invalid_runs FAIL 且 median/max
  withheld 为 None。缺键不再 KeyError、负 raw 不再假
  PASS、NaN raw 不再披露 NaN median。合法路径既有
  字段（runs/n_runs/max_s/median_s_disclosure/
  median_definition/exceedances_s/verdict）数值不变，
  新增三披露字段与 round63 同名；定向测试逐字段核对
  r62/r63 同口径。历史 JSON 不改写。
- P3-c classify 假阳性：`_python_target` 跳值逻辑
  修复——带值选项（-W/-X 分离或粘连、
  --check-hash-based-pycs 分离或 =值）的值若以 "-"
  开头（合法值从不以 "-" 开头，如 -m 被吞作选项值），
  属畸形解释器调用，fail-closed 返回无目标判 other。
  `python -X -m pytest` / `-W -m pytest` /
  `--check-hash-based-pycs -m pytest`（含粘连 -W-m、
  -X-m、= -m、组合 -BuW-m）均不再判 pytest。真实
  `python -m pytest`、`-W ignore -m pytest`、
  `-X dev -m pytest`、粘连 -Wignore/-Xdev 后 -m、
  check-hash 合法值后 -m 仍判 pytest；monitor 真路径
  不变；未知选项 fail-closed 保持。漏判方向披露：
  畸形调用后的 monitor 脚本同样判 other（保守漏判，
  不产生假 pytest）。
- P3-d clk_tck falsy：`_cpu_share` 改为仅
  clk_tck=None 用默认 CLK_TCK；0/False/""/负数/bool/
  str/NaN/inf/超大 int/容器等畸形 clk 一律 None
  （unproven），不再 `or` 静默回退默认。合法默认与
  显式 clk 数值不变，share>1 多线程披露与 >=0.9
  判据不变。
- P3-e 回显 JSON 安全：选定口径为字符串化并披露——
  新增 `_json_safe_echo` / `_echo_min_runs_requested`：
  合法 int 的 min_runs_requested 原样回显，非 int
  （Decimal/str/float/None/bool/list/dict/bytes）以
  "类型名:repr" 字符串化，超大 int（>14200 bits，超出
  JSON 4300 位整数转换范围）以具名占位字符串化；
  verdict 逻辑不变。同类排查：runs_s、median_s、
  max_s、exceedances_s、median/max 重算、
  min_runs/effective_min_runs 回显均经 _json_safe_echo，
  JSON 安全值原样保留、不可序列化值（Decimal/set/
  bytes/自引用容器深度上限）字符串化，输出 dict 整体
  json.dumps 不崩。附带：r62/r63 `_set_summary` 的
  runs 回显同样 JSON 安全化（合法值不变），records
  本身非 list/tuple 时具名 FAIL（records_not_list）。

## 测试（单进程，未并行；原始结果）

- 定向 tests/test_round66.py 新增 86 项：修复前
  61 failed / 25 passed in 1.28s（复现五项；其中 1 项
  初版期望写错——超大 int min_runs 是合法 int 但不可
  满足而非 invalid_min_runs，已修正测试期望并单独
  成项，非代码问题）；修复后 86 passed in 0.46s。
- 相关回归 test_round61+62+62_formal+63+64+65+66：
  320 passed in 22.07s。
- 全量 .venv/bin/python -m pytest tests validation -q
  （BODY 口径 tests -q；validation 目录存在，历轮
  tests+validation 口径）：1990 passed in 877.50s，
  exit 0（Round65 全量 1904 + 本轮定向 86）。
- 断言变更：无既有断言修改（预注册预期属实），
  无放宽；新增披露字段见 P3-b/P3-e。
- manifest55 复算（定向测试内
  validation.holdout_evaluator._drift /
  frozen_manifest_sha256，只核冻结清单哈希不读
  holdout 内容）：drift={}，sha256 f77b7b1c… 与
  EXPECTED 一致；本轮改动文件不在冻结 55 内。
- 密钥/隔离自查：改动 diff 无密钥/token 凭证/.env/
  私钥/券商/下单/网络代码新增（token 命中仅 argv
  token 一词）；无 TODO/NotImplemented 占位；无未来
  函数（证据 harness/分类器，无信号逻辑）。

改动文件：experiments/round61/perf_check.py、
experiments/round62/perf_formal.py、
experiments/round63/perf_formal.py、
tests/test_round66.py（新增）、预注册、本报告、
queue/status/daily。

## NOT VERIFIED / 状态

真实 collect/perf 四条件本轮未实跑，concurrent share
真实值与跨环境性能 NOT VERIFIED；classify 畸形/未知
选项 fail-closed 漏判方向已披露；预注册墙钟 NOT
VERIFIED；holdout 2/13 count-only 未读未看表现；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 NOT VERIFIED；
L1/L4/L5/L6/L8/L11 PARTIAL；Mock/fake 不冒充真实
验证；单日回测不证明盈利（本轮无回测，研究负结论
不变）。**NOT DEPLOYABLE**，不自称 PASS，待独立审计；
Raw 待主协调上传。
