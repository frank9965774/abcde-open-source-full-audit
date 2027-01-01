# Round68 开发报告（2027-01-01，开发方，待独立审计，不自称 PASS）

基线 d6781c0、预注册 1e57f68（单独先行提交，仅
experiments/round68/PREREGISTRATION.md）。处置 Round67
独立审计 PASS conditional（24b00d4）新 P3-h。严格隔离：
只在本项目 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/，未碰
V2/四版本/formal executor/supervisor/systemd/正式 DB，
不连券商、不下单、不真钱、不付费。未上传 GitHub，
Raw 待主协调。holdout 3/13 count-only（本轮先跑
validation.fetch_holdout：written_new_days=[]，
holdout_days_accumulated=3，未读内容/表现/OHLC 统计、
未调参）；P8 0/100 BLOCKED_HUMAN；滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/L11
PARTIAL（其余层状态沿历轮，本轮未改十二层核心）；
**NOT DEPLOYABLE**。冻结不变：90pct/300/2bp/2c/5.0s、
min_runs floor 10。历史 JSON 未改写。

## 1. P3-h classify --check-hash-based-pycs= 等号形式

真实 CPython 实测（开发前）：本机 python3 3.12.3 与
项目 .venv 3.13.18（版本差异披露：.venv 非 3.12.3）
行为一致——`--check-hash-based-pycs=always|never|default`
均报 unknown option、exit 2、不运行目标；空格形式
合法值 always/never/default 均 exit 0 正常运行；
`=foo`/`=` 同为 unknown option exit 2，空格 foo 为
must be one of ... exit 2。

experiments/round61/perf_check.py `_python_target`：
等号形式一律 fail-closed 返回无目标 -> other，无论
值合法/非法/空/dash；空格形式合法值
always/never/default 后 -m pytest 仍判 pytest、后
monitor 脚本仍判 monitor；空格非法值/缺失/dash 值
仍 other；-W/-X 开放值域不设枚举校验、不误杀；
未知长/短选项等既有 fail-closed 行为不变。此前
等号合法值判 pytest/monitor 为保守多计（只能高估
concurrent share、使 perf 判据更易 FAIL，永不假
PASS），本轮消除，不放宽任何其他判据。

## 2. 既有断言更严变更清单（预注册预先披露，只更严）

1. tests/test_round65.py：`=always /x/supervisor.py`
   期望 monitor -> other（加注 Round68 P3-h）。
2. tests/test_round66.py：`=always -m pytest`
   期望 pytest -> other（加注）。
3. tests/test_round67.py：`=always/-m pytest`、
   `=never/-m pytest`、`=default/-m pytest`
   期望 pytest -> other；同处注释「legal values,
   space and = forms」改准为仅空格形式合法。

除以上外无既有断言变更，未放宽任何断言。
experiments/round65_audit/probe_round65_audit.py:114
同形历史审计探针期望（monitor）属历史审计证据、
不在 pytest 收集范围（tests+validation），未改写，
预注册已披露。

## 3. 测试

- 定向 tests/test_round68.py：43 项；修复前（基线
  代码，仅预注册已提交时跑）14 failed / 29 passed，
  修复后 43 passed in 0.31s。覆盖等号合法/非法/空值
  后 -m pytest 与 monitor 脚本均 other、空格合法仍
  pytest/monitor、空格非法 other、组合多选项
  （-W/-X 混排、重复选项、env wrapper）不误杀/
  不漏判、dash 值不变。
- 相关回归 round61-68（含 test_round62_formal）：
  416 passed in 51.51s；与历轮同口径（不含 formal）
  收集 402 项。
- 全量 .venv/bin/python -m pytest tests validation -q
  （单进程，未并发第二全量）：**2086 passed in
  1267.24s，exit 0**（历轮 2043 + 本轮新增 43）。

## 4. manifest / 脏文件 / 隔离自查

manifest55
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
drift={}（validation.holdout_evaluator 只读复算：
frozen_manifest_sha256 与 EXPECTED 一致、55 文件、
_drift()={}，只核清单哈希不读 holdout 内容）；
本轮改动 experiments/round61/perf_check.py 不在
冻结清单内，未静默改冻结。

脏文件未碰未提交，sha256 结束复核与开始/任务给定
一致：NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea；
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
docs/label_replacement_record.md
e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

密钥/隔离/占位/未来函数自查：本轮 diff（不含既有
脏文件 ALL.txt）无 token 凭证/secret/password/
api_key/.env/私钥（扫描命中仅代码变量名 tokens 与
预注册隔离声明文字），无 V2/broker/systemd/正式 DB
新增引用（supervisor 仅 classify 既有分类字符串），
无 TODO/FIXME/占位/假实现，无未来函数（纯 argv
分类，无数据读取）；不提交
.venv/autonomous_state/密钥/ALL.txt。

## 5. NOT VERIFIED / 残余风险

真实 collect/perf 四条件本轮未实跑，concurrent share
真实值与跨环境性能 NOT VERIFIED；classify 畸形/未知
选项 fail-closed 漏判方向沿既有披露；真实环境
（券商/实盘/滑点）NOT VERIFIED，滑点 n=0；预注册
墙钟 NOT VERIFIED；研究负结论不变（KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_low
RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE），单日回测
不证明盈利（本轮无回测）。无新发现 P3（开发方自查
范围，待独立审计裁量）。**NOT DEPLOYABLE**，
待独立审计，Raw 待主协调上传核实 HTTP200。
