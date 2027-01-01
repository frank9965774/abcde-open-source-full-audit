# Round67 独立审计报告（2027-01-01，审计方，只读审计代码）

结论：**PASS conditional**。无 P0/P1/P2；新 P3x1 具名
（§7 P3-h），留待下轮处置，不阻断本轮。基线 2deea1b、
预注册 9e17418、开发 41dbf0b。严格隔离：只在本项目
~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/，未碰 V2/四版本/
formal executor/supervisor/systemd/正式 DB，不连券商、
不下单、不真钱、不付费。审计方未上传 GitHub，Raw 待
主协调上传并核实 HTTP200。

脏文件未碰未提交，sha256 审计前后一致：
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…2710d2；
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
922257c4…bc31ea；NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
f1e42cb0…9b10；docs/label_replacement_record.md
e0a81d13…0950（全值与任务给定一致，提交前复核）。

## 1. 审计方法

读预注册 experiments/round67/PREREGISTRATION.md、开发
报告、git diff 2deea1b..41dbf0b（7 文件：1 代码
experiments/round61/perf_check.py + 定向测试
tests/test_round67.py + 预注册 + 开发报告 +
queue/status/daily）。自写独立探针 106 项（放 /tmp，
不提交）：在基线 2deea1b 隔离 worktree 复现旧缺陷，
修复版逐项验证，并猎新边缘。探针期望按真实 CPython
3.12.3 本机实测口径（含 =合法值应判 other，见 §7）。
探针对照：**基线 56/106 → 修复 102/106**，剩余 4 项
全部同根，即 §7 新 P3-h（=合法值形式）。基线失败含
真实旧缺陷复现：evaluate runs/stored NaN/inf/-inf 回显
allow_nan=False 抛 ValueError、嵌套 list/dict/tuple 内
NaN 同崩、round62/63 _set_summary raw 与 extra 嵌套
NaN/inf 同崩、classify check-hash 非法值（=空/=foo/
空格 foo/大小写变体/近似值/重复选项后非法）后 -m
pytest 与 monitor 脚本假阳性。

## 2. 两项逐项核实（真修复）

- P3-f evaluate 回显 NaN/inf 严格 JSON：真修复。
  `_json_safe_echo` 新增非有限 float 分支，具名
  float:nan / float:inf / float:-inf 字符串化；有限
  float、合法 int、bool/str/None 原样。探针：runs/
  stored median/max/min_runs 三处 NaN/inf/-inf 全
  strict（allow_nan=False 不崩）+ verdict FAIL 不变 +
  stored_*_invalid 具名；合法路径 PASS 数值不变、
  int 回显仍 int、-0.0 符号保留、恰 5.0 FAIL 且
  exceedances 回显 [5.0] 不变、1e308 回显有限原样。
  同根覆盖成立：round62/63 `_set_summary` runs 回显
  共用同一函数，raw NaN/inf/-inf 时 FAIL + max/median
  withheld None + strict，extra 字段嵌套非有限时
  PASS 数值不变 + strict；其 max_s/median_s_disclosure/
  exceedances_s 只源已校验有限 usable，代码核读与
  探针（1e308 summary strict FAIL）一致，无异根残余。
- P3-g classify check-hash 非法值：真修复（=合法值
  形式除外，见 §7）。值域校验改为恰
  always/never/default（大小写敏感），非法/空/缺失/
  dash 值一律 fail-closed other。探针：非法值后
  -m pytest、supervisor/monitor 脚本均 other；合法值
  空格形式后真 -m pytest 仍 pytest、monitor 脚本仍
  monitor；dash 值（-m 作值分离/=）不回退；-W/-X
  开放值域不误杀（foo 分离/粘连/=foo、-BWfoo/-BXfoo
  后 -m pytest 仍 pytest），与本机 CPython 实测一致
  （-W foo/-W=foo 打印 Invalid -W option ignored 后
  运行 exit 0，-X foo/-X=foo 运行 exit 0，check-hash
  非法值 exit 2 不运行）。

## 3. HUNT 新边缘（未发现假 PASS）

嵌套结构回显：dict 键 NaN/inf、tuple 键含 NaN、深
12 层嵌套、自引用 list、set/frozenset 含 NaN、
bytes/bytearray、complex NaN、Decimal NaN/Infinity
（runs/stored/min_runs/round62/63 raw）、float 子类
NaN、超大 int 与 NaN 混合、res 非 dict、runs_s 非
list——全部 strict 不崩、verdict FAIL 口径不变。
classify：重复选项（合法后非法、非法后合法均 other；
合法后合法 pytest，与 CPython 实测一致）、
=always=extra other、缩写 --check-hash other（CPython
实测 unknown option exit 2）、check-hash 与 -W/-X
组合（合法+开放值 pytest、开放值+非法 other）、
python3.11 合法值 pytest。以上除 §7 外无新缺陷，
无假 PASS、无合法路径误杀（=合法值方向相反，见 §7）。

## 4. 静态检查

- 无既有断言变更：diff 仅新增 tests/test_round67.py，
  未改任何既有测试文件；代码 diff 仅 perf_check.py
  两处（_python_target 值域、_json_safe_echo 非有限
  分支 + 注释）。
- 历史 JSON 未改写：diff 无 .json 文件。
- manifest55 独立重算：FROZEN_SHA256.json 55 文件，
  sha256 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf
  483369d323c1c3e6fc8c 与 EXPECTED_MANIFEST_SHA256
  一致，_drift()={}（只核清单哈希，未读 holdout 内容）。
- 密钥/隔离扫描：diff 无 token/secret/password/api_key
  凭证值、无 .env、无私钥（仅开发报告文字提及扫描项
  名称）；无 V2/broker/systemd/正式 DB 新增引用
  （supervisor 仅 classify 既有分类字符串）。不提交
  .venv/autonomous_state/密钥/ALL.txt。

## 5. 独立复跑（单进程，未并行）

- 定向 tests/test_round67.py：53 passed in 0.18s。
- 全量 .venv/bin/python -m pytest tests validation -q：
  **2043 passed in 957.98s，exit 0**（审计独立复跑；
  开发方自报 2043 passed in 898.47s，项数一致）。

## 6. NOT VERIFIED / 状态

holdout 3/13 只计数（未读内容/表现/OHLC、未调参）；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/L11
PARTIAL；真实 collect/perf 四条件本轮未实跑，
concurrent share 真实值与跨环境性能 NOT VERIFIED；
预注册墙钟 NOT VERIFIED（提交图序可证）；研究负结论
不变（KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR、
RF_low RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE），
单日回测不证明盈利（本轮无回测）。冻结不变：
90pct/300/2bp/2c/5.0s、min_runs floor 10。
**NOT DEPLOYABLE**，Raw 待主协调上传核实 HTTP200。

## 7. 新 P3 清单（留待下轮，不阻断 PASS conditional）

- P3-h classify --check-hash-based-pycs=合法值形式
  保守多计：开发方披露属实，审计独立实测确认本机
  CPython 3.12.3 对 --check-hash-based-pycs=always/
  never/default 报 unknown option、exit 2、不运行
  目标（空格形式合法值正常运行 exit 0；=foo 同为
  unknown option）。现 classify 对 =always/=never/
  =default 后 -m pytest 判 pytest、后 supervisor
  脚本判 monitor，即把真实不可能存在的进程计入
  concurrent pytest/monitor。裁量：构成新 P3 具名，
  不可作为可接受披露长期保留——与 P3-g 同根同类
  （真实 CPython 报错退出的调用被判 pytest），只是
  本轮预注册明文保留、开发方如实披露，且方向为
  保守多计（只能使 concurrent share 高估、perf 判据
  更易 FAIL，永不假 PASS），故不阻断本轮 PASS
  conditional，留下一轮收紧。注意：既有 Round65/66/67
  定向测试已把「=合法值判 pytest」锁为断言，下一轮
  修复须按更严断言变更纪律逐条披露改动，不得静默
  改断言。探针剩余 4/106 即此项。
