# Round68 独立审计报告（2027-01-01）

结论：**PASS**（本轮范围；无 P0/P1/P2，无新 P3）。
系统仍 **NOT DEPLOYABLE**：L1/L4/L5/L6/L8/L11 PARTIAL、
P8 0/100 BLOCKED_HUMAN、真实滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED、holdout 3/13 只计数。
基线 d6781c0、预注册 1e57f68、开发 14b68f0。严格隔离：
只在本项目 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/，未碰
V2/四版本/formal executor/supervisor/systemd/正式 DB，
不连券商、不下单、不真钱、不付费。审计方未上传
GitHub，Raw 待主协调上传并核实 HTTP200。

脏文件未碰未提交，sha256 审计前后一致：
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…2710d2；
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
922257c4…bc31ea；NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
f1e42cb0…9b10；docs/label_replacement_record.md
e0a81d13…0950（全值与预注册记录一致，提交前复核）。

## 1. 审计方法

读预注册 experiments/round68/PREREGISTRATION.md、开发
报告、Round67 审计报告 §7 P3-h、git diff
d6781c0..14b68f0 全部 10 文件（1 代码
experiments/round61/perf_check.py + 定向测试
tests/test_round68.py + 既有断言更严变更
test_round65/66/67 + 预注册 + 开发报告 +
queue/status/daily）。预注册先行核实：1e57f68 为单独
提交、仅含 PREREGISTRATION.md，开发 14b68f0 在其后；
预注册墙钟 NOT VERIFIED 继承（提交图序可证，时间戳
作者可设）。自写独立探针 105 项
（experiments/round68_audit/probe_round68_audit.py，
随审计提交）：在基线 d6781c0 隔离 worktree 复现旧
缺陷，修复版逐项验证，并猎新边缘。探针期望按真实
CPython 实测口径（见 §3）。探针对照：**基线 78/105 →
修复 105/105**，基线 27 项失败全部同根即 P3-h
（等号合法值后 -m pytest 判 pytest、后 monitor 脚本
判 monitor，含 wrapper/组合形式），修复版零剩余，
hunt 段 8/8（等号形式作脚本/module 参数不误杀、
-- 后等号形式 other、-X=dev 不误杀等）。

## 2. P3-h 逐项核实（真修复）

- experiments/round61/perf_check.py `_python_target`：
  `--check-hash-based-pycs=<任何值>` 等号形式一律
  fail-closed 返回无目标 -> other，无论值合法
  （always/never/default）/非法（空/foo/大小写变体）/
  dash 值。代码 diff 仅此分支：eq 时提前返回，
  空格形式合法值枚举校验（Round67 P3-g）原样保留，
  i 步进由 `1 if eq else 2` 改为恒 2 与 eq 提前返回
  自洽，无其他判据放宽。
- 空格合法值 always/never/default 后 -m pytest 仍
  pytest、后 supervisor/monitor/watchdog/collector
  脚本与 -m supervisor/watchdog 仍 monitor（探针
  space_legal 12/12）；空格非法/大小写变体/近似值/
  `=always` 作空格值/缺失/dash 值/`--` 作值均 other
  （space_invalid 11/11）。
- 组合不漏判不误杀：-W/-X 与等号形式混排、重复选项
  （空格合法+等号、等号+空格合法）均 other；空格合法
  重复、-W/-X 混排空格合法仍 pytest/monitor；env/
  timeout/uv run/nice/xargs 及嵌套 wrapper 包裹等号
  形式均 other、空格合法仍判真目标（combo 18/18）。
- -W/-X 开放值域不误杀：-W foo/-X foo/
  -W ignore::DeprecationWarning/-W=ignore/-X=dev 后
  -m pytest 仍 pytest；dash 值 -X/-W -m pytest 仍
  other；未知长/短选项、缩写 --check-hash-based-pyc=
  /--check=、大写选项名、--check-hash-based-pycs-always、
  --help 均 other（wx_unknown 15/15）。
- 真 pytest/monitor 不误杀：-m pytest/-mpytest/-Bu/
  pytest/py.test 入口、supervisor 脚本/-m supervisor/
  collector 脚本均正确；脚本参数提及 -m pytest 仍
  other、shell 仍 shell、grep 提及 supervisor 仍
  other（true_target 13/13）。

## 3. 真实 CPython 抽测（核开发方披露）

审计独立实测本机 python3 3.12.3 与项目 .venv
3.13.18（版本差异属实），两版本行为一致：
`--check-hash-based-pycs=always|never|default|foo|`
（空）`|Always` 均报 unknown option、exit 2、不运行
目标；空格合法值 always/never/default 均 exit 0
正常运行；空格 foo/ALWAYS/`=always`（空格后）/dash
值均 exit 2（must be one of ...）；缩写与大写选项名
同为 unknown option exit 2。开发方披露属实，
classify 收紧方向与真实行为对齐，消除的仅是保守
多计（此前只能高估 concurrent pytest/monitor、使
perf 判据更易 FAIL，永不假 PASS）。

## 4. 既有断言更严变更逐项核对（只更严）

git diff 逐项核对，与预注册 §2 预先披露清单完全
一致，共 5 项、全部更严、无一放宽：

1. tests/test_round65.py：`=always /x/supervisor.py`
   monitor -> other。
2. tests/test_round66.py：`=always -m pytest`
   pytest -> other。
3. tests/test_round67.py 三项：`=always/-m pytest`、
   `=never/-m pytest`、`=default/-m pytest`
   pytest -> other；同处注释改准为仅空格形式合法。

除以上外无既有断言变更。历史证据未改写：
experiments/round65_audit/probe_round65_audit.py:114
同形历史探针期望未动（diff 中无此文件），历史
JSON 无一改动（diff --stat *.json 为空）。

## 5. 测试独立复跑

- 定向 tests/test_round68.py：43 passed in 0.20s；
  基线 worktree 上同一定向测试 14 failed / 29 passed，
  开发方「修复前 14 failed」属实。
- 相关回归 round61-68（含 test_round62_formal）：
  416 passed in 24.29s，与开发方 416 一致。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程独立复跑（未并发第二全量）：
  **2086 passed in 895.65s，exit 0**（开发方
  2086 passed in 1267.24s，项数一致，耗时差异为
  环境负载，不构成判据放宽）。

## 6. manifest / holdout / P8 / 滑点（只读核对）

manifest55 独立复算：validation.holdout_evaluator
frozen_manifest_sha256() =
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
与 EXPECTED 一致，冻结清单 files=55，_drift()={}
（只核清单哈希，未读 holdout 内容；本轮改动的
perf_check.py 不在冻结清单内）。
holdout 3/13 只计数：权威目录下 nvda_*_1m.csv
日文件 3 个（只数文件名，未读内容/表现/OHLC、
未 fetch、未调参）。
P8 0/100：validation/p8_label_template.csv 100 行
human_label 全空，BLOCKED_HUMAN。
真实滑点 n=0：slippage_calibration_results.json
REAL 与 PAPER_DEMO 两池 n 均 0，
INSUFFICIENT_DATA NOT VERIFIED。

## 7. 密钥/隔离/占位/未来函数扫描

本轮 diff 扫描：无 token 凭证/secret/password/
api_key/.env/私钥（命中仅开发报告扫描声明文字与
代码变量名 tokens），无 V2/broker/systemd/正式 DB
新增引用（supervisor/systemd 仅预注册隔离声明与
classify 既有分类字符串），无 TODO/FIXME/占位/
假实现，无未来函数（纯 argv 分类，无数据读取）。
不提交 .venv/autonomous_state/密钥/ALL.txt。

## 8. 结论与残余

**PASS**（本轮范围）：P3-h 真修复，探针基线
78/105 -> 修复 105/105 零剩余，hunt 段无新缺陷，
无新 P3 具名。冻结不变：90pct/300/2bp/2c/5.0s、
min_runs floor 10；KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_low
RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE，研究负
结论不变，单日回测不证明盈利（本轮无回测）。
NOT VERIFIED 残余沿历轮：真实 collect/perf 四条件
未实跑、concurrent share 真实值与跨环境性能、
真实环境（券商/实盘/滑点）、预注册墙钟。
系统仍 **NOT DEPLOYABLE**，Raw 待主协调上传核实
HTTP200。
