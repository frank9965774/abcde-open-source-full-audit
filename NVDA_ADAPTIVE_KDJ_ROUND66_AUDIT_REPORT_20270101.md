# Round66 独立审计报告（2027-01-01，审计方，只读审计代码）

结论：**PASS conditional**。无 P0/P1/P2；新 P3x2 具名（§7），
留待下轮处置，不阻断本轮。基线 f3e0095、预注册 9699847、
开发 6f8cc19。严格隔离：只在本项目
~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/，未碰 V2/四版本/
formal executor/supervisor/systemd/正式 DB，不连券商、
不下单、不真钱、不付费。审计方未上传 GitHub，Raw 待
主协调上传并核实 HTTP200。

脏文件未碰未提交，sha256 审计前后一致：
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…2710d2；
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
922257c4…bc31ea；NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
f1e42cb0…9b10；docs/label_replacement_record.md
e0a81d13…0950（全值与预注册记录一致）。

## 1. 审计方法

读预注册 experiments/round66/PREREGISTRATION.md、开发报告、
git diff 9699847..6f8cc19（8 文件：3 代码 + 定向测试 +
开发报告 + queue/status/daily）及预注册 diff（仅新增
PREREGISTRATION.md）。自写独立探针 82 项（放 /tmp，
不提交）：在基线 f3e0095 隔离 worktree 复现旧缺陷，
修复版逐项验证，并猎新边缘。探针对照：
**基线 30/82 → 修复 79/82**，剩余 3 项即 §7 新 P3x2
（NaN 严格 JSON 2 项同根、check-hash 非法值 1 项）。
基线失败含真实旧缺陷复现：超大 int OverflowError 崩
（evaluate/r63 summary/cpu_share）、round62 缺 raw
KeyError、负 raw 假 PASS（verdict=PASS 实测）、NaN raw
披露 NaN median、classify -X/-W/--check-hash-based-pycs
-m pytest 判 pytest、clk_tck 0/False/"" 静默回退默认
（share=1.0 实测）、min_runs Decimal/Fraction/bytes/set
回显 json.dumps 崩、10**5000 回显超 4300 位崩。

## 2. 五项逐项核实（真修复）

- P3-a 超大 int：`_valid_seconds`/`_invalid_reason`
  （round61）、round63 `_set_summary._valid`、`_cpu_share`
  均捕获 isfinite OverflowError。探针：evaluate 超大 run
  具名 overflow_huge_int + FAIL、stored median/max 超大
  int（含负超大）具名 stored_*_invalid + consistent=False
  + FAIL、r63 summary 超大 raw 具名 invalid_runs + FAIL
  median withheld、cpu_share 超大 delta/wall/clk 均 None。
  可转换有限大值 10**308 仍按 exceedance 判定不算畸形
  （探针 a6 过）；1e308 量级 median 溢出 inf withheld
  不崩、verdict FAIL。bool/负/NaN/inf 口径未放宽。
- P3-b round62 `_set_summary` 对齐 round63：缺 raw 回退
  rounded seconds + median_basis=
  rounded_seconds_fallback/mixed_raw_and_rounded_fallback
  + seconds_raw_missing_runs 披露；负/NaN/None/bool/str/
  inf/超大 int/list/Decimal raw 均具名 invalid_runs FAIL
  且 median withheld（无 KeyError、无假 PASS、无 NaN
  median）；非 dict 记录、两字段皆缺、fallback seconds
  畸形、records 非 list/tuple（含 generator）均具名 FAIL；
  合法路径 max_s/median/n_runs/verdict 数值不变（探针
  b7 核对）；空 records FAIL。历史 JSON 未改写
  （diff 无 .json 文件）。
- P3-c classify dash 值 fail-closed：`python -X -m pytest`、
  `-W -m pytest`、`--check-hash-based-pycs -m pytest`
  （分离/=值/粘连 -W-m、-X-m、组合 -BuW-m）均判 other；
  真 `python -m pytest`、`-W ignore`/`-X dev`/
  `-Wignore`/`-Xdev`/`--check-hash-based-pycs always`
  （分离与 =always）后 -m pytest 仍判 pytest；monitor
  真路径不变；未知选项 fail-closed 保持。畸形调用后
  monitor 同样 other（保守漏判，开发已披露）。
- P3-d clk_tck：仅 None 用默认；0/False/""/负/True/str/
  NaN/inf/超大 int/list/Decimal 均 None，不再静默回退；
  默认与显式 clk=100 数值不变；share 溢出 inf 返回
  None 不冒充 proven。
- P3-e 回显 JSON 安全：min_runs Decimal/Fraction/str/
  float/None/bool/list/bytes/set 以「类型名:repr」
  字符串化，10**5000/负超大（>14200 bits）具名占位
  字符串化，合法 int 原样回显；runs/stored 含 Decimal/
  set/bytes/自引用 list/坏 repr 自定义对象时输出整体
  json.dumps 不崩，verdict 逻辑不变。注：10**400 回显
  为 int 原样（401 位 < 4300 位 JSON 安全范围），
  非缺陷，探针初版期望写错已修正。

## 3. HUNT 新边缘（未发现假 PASS）

超大 int 其他入口（stored 负超大、cpu wall/clk、
10**308 偶数 median、min_runs 10**308）均不崩不假
PASS；round62 summary 其他畸形（bool/str/None/空/
非 dict/超大/Decimal/generator）均保守 FAIL；classify
其他带值形式（=值、粘连、组合、dash 值后 monitor）
均 fail-closed；clk_tck 其他畸形（Decimal/list）None；
回显其他不可序列化类型（Fraction/自定义坏 repr/
自引用）字符串化。猎得新 P3x2 见 §7，方向均为保守
（假阳性多计 pytest / 严格 JSON 消费者崩），无假
PASS、无放宽。

## 4. 静态检查

无占位/假实现（改动文件无 TODO/NotImplemented/FIXME）；
未来函数不适用（证据 harness/分类器，无信号逻辑）；
隔离：diff 无 V2/broker/systemd/正式 DB 新增引用
（supervisor 仅 classify 分类字符串，既有）；密钥扫描
diff 无 token 凭证/secret/password/api_key/.env/私钥
（token 命中仅 argv token 变量名）；历史 JSON 未改写；
既有断言无放宽——开发称无断言变更属实（tests diff
仅新增 test_round66.py，无删除行）；冻结参数未动：
LIMIT_S=5.0、MIN_RUNS floor 10 实测未变，near-dup
90%/300/2bp/2c 不在改动范围；manifest55 复算
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
drift={}（只核冻结清单哈希，不读 holdout 内容）。

## 5. 独立复跑（单进程，未并行）

- 定向 tests/test_round66.py：86 passed in 0.42s。
- 全量 .venv/bin/python -m pytest tests validation -q：
  **1990 passed in 870.73s，exit 0**（与开发自报
  1990/877.50s 一致量级）。

## 6. NOT VERIFIED / 状态

真实 collect/perf 四条件本轮未实跑，concurrent share
真实值与跨环境性能 NOT VERIFIED；classify 畸形/未知
选项 fail-closed 漏判方向已披露；预注册墙钟 NOT
VERIFIED；holdout 2/13 count-only 未读未看表现未调参；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 NOT VERIFIED；
L1/L4/L5/L6/L8/L11 PARTIAL；Mock/fake 不冒充真实
验证；单日回测不证明盈利（本轮无回测，研究负结论
不变：KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR、
RF_low RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE）。
**NOT DEPLOYABLE**。Raw 待主协调上传。

## 7. 新 P3 清单（留待下轮，不阻断 PASS conditional）

- P3-f evaluate 回显 NaN/inf 非严格 JSON：runs_s 或
  stored median 含 NaN 时回显原样 float NaN，默认
  json.dumps 不崩（产出非标准 NaN 字面量），但
  json.dumps(..., allow_nan=False) 严格模式崩
  ValueError。预注册 §5 口径为默认 dumps 不崩且
  NaN/inf 既有回显不借此放宽，故不算本轮未修复；
  verdict 正确 FAIL，方向为严格消费者崩、非假 PASS。
  建议下轮 _json_safe_echo 对非有限 float 字符串化。
- P3-g classify --check-hash-based-pycs 非法值假阳性：
  值为空（--check-hash-based-pycs=）或非
  default/always/never（如 foo）时真实 CPython 报错
  不运行，后随 -m pytest 仍判 pytest。方向保守
  （多计 concurrent pytest、只会挡 perf 证明，
  不产生假 PASS/假证明）。建议下轮校验值域，
  非法值 fail-closed other。注 -W/-X 非法值 CPython
  忽略后照常运行，判 pytest 正确，不在此列。
