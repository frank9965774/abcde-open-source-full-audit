# Round67 开发报告（2027-01-01，开发方，待独立审计，不自称 PASS）

基线 2deea1b、预注册 9e17418（单独先行提交，仅
experiments/round67/PREREGISTRATION.md）。处置 Round66
独立审计 PASS conditional（0df04ee）新 P3x2。严格隔离：
只在本项目 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/，未碰
V2/四版本/formal executor/supervisor/systemd/正式 DB，
不连券商、不下单、不真钱、不付费。未上传 GitHub，
Raw 待主协调。holdout 3/13 count-only（未读内容/表现、
未调参）；P8 0/100 BLOCKED_HUMAN；滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/L11
PARTIAL；**NOT DEPLOYABLE**。冻结不变：90pct/300/2bp/2c/
5.0s、min_runs floor 10。无既有断言变更（tests diff
仅新增 tests/test_round67.py），历史 JSON 未改写。

## 1. P3-f evaluate 回显 NaN/inf 严格 JSON

experiments/round61/perf_check.py `_json_safe_echo`：
非有限 float（NaN/+inf/-inf，含嵌套 list/dict 内）具名
字符串化为 float:nan / float:inf / float:-inf（既有
「类型名:repr」口径）；有限 float、合法 int、bool/str/
None 原样回显不变。evaluate_criterion 整个输出
json.dumps(..., allow_nan=False) 不崩、不产出非标准
NaN/Infinity 字面量；verdict/判据口径不变，含 NaN/inf
证据仍具名 invalid + FAIL，无校验放宽。

顺查同根残余：round62/63 `_set_summary` 的 runs 回显
共用 _json_safe_echo，同根一并修复（记录额外字段嵌套
NaN/inf 亦严格 JSON 安全，定向测试覆盖）；其
max_s/median_s_disclosure/exceedances_s 只源于已校验
有限 usable（畸形时 withheld 为 None），定向测试证明
严格 JSON 安全，无需改 round62/63 代码。evaluate 其余
回显字段（stored median/max、recomputed、exceedances、
min_runs_requested）均经同一 echo 路径，定向测试覆盖
stored NaN/inf 与 min_runs=NaN/inf。未发现异根残余。

## 2. P3-g classify --check-hash-based-pycs 非法值

`_python_target`：--check-hash-based-pycs 值须恰为
always/never/default（大小写敏感）；非法值（=空、=foo、
空格后 foo、空格后无值、大小写变体 ALWAYS/Always、
近似值 alwaysx/never1/defaultx）fail-closed 返回无目标
-> other，后跟 -m pytest 不判 pytest、后跟 monitor
脚本不判 monitor。合法值 always/never/default 空格与
= 两种形式后真 -m pytest 仍判 pytest；既有 dash 值
（-m 作值，分离/=）行为不回退，仍 other。

披露差异：本机 CPython 3.12.3 实测
--check-hash-based-pycs=always 报 unknown option 退出
（= 形式真实 CPython 不接受），但既有测试（Round65/66）
与本轮任务口径保留「=合法值判 pytest」，本轮不收紧，
仅处置非法值；此为保守多计方向的既有口径，留审计裁量。

-W/-X 顺查结论（只记录，不改）：值域开放。本机实测
python -W foo -c ... 打印 Invalid -W option ignored
后照常运行（exit 0）；python -X foo 照常运行（exit 0）；
而 --check-hash-based-pycs foo / =foo exit 2 不运行。
故 -W/-X 不设枚举校验，-W foo/-X foo（分离与粘连）后
-m pytest 仍判 pytest，定向测试锁定，避免误杀。

## 3. 测试

- 定向 tests/test_round67.py：53 项；修复前
  29 failed / 24 passed，修复后 53 passed。
- 相关回归 tests/test_round61.py..test_round66.py +
  test_round67.py：359 passed in 22.10s（含本轮 53，
  既有 round61-66 为 306）。
- 全量 .venv/bin/python -m pytest tests validation -q
  （单进程）：**2043 passed in 898.47s，exit 0**。

## 4. manifest / 脏文件 / 隔离自查

manifest55 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
drift={}（validation.holdout_evaluator 冻结校验，只核
清单哈希不读 holdout 内容）；本轮改动文件
experiments/round61/perf_check.py 不在冻结清单内，
未静默改冻结。

脏文件未碰未提交，sha256 结束复核与任务给定一致：
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea；
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
docs/label_replacement_record.md
e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

密钥/隔离自查：本轮 diff 无 token 凭证/secret/password/
api_key/.env/私钥，无 V2/broker/systemd/正式 DB 新增
引用（supervisor 仅 classify 既有分类字符串）；
不提交 .venv/autonomous_state/密钥/ALL.txt。

## 5. NOT VERIFIED / 残余风险

真实 collect/perf 四条件本轮未实跑，concurrent share
真实值与跨环境性能 NOT VERIFIED；classify 畸形/未知
选项 fail-closed 漏判方向沿既有披露；=合法值形式与
真实 CPython 差异见 §2（保守多计，待审计裁量）；
预注册墙钟 NOT VERIFIED；研究负结论不变（KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_low
RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE），单日回测
不证明盈利（本轮无回测）。**NOT DEPLOYABLE**，
待独立审计，Raw 待主协调上传核实 HTTP200。
