# Round80 Preflight 与 Preservation Manifest（2027-01-02 北京时间，开发侧）

## 起始状态（开工重新记录）

- 主工作区 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM，
  分支 autonomous-12layer-20261229，HEAD
  cf9cb128d402e37932f0cf0e3a4a8d4eeff1f88a（Round79
  双线整合 Raw 回填；与任务所述已核实 HEAD 一致）。
- 开发分支 round80-p3-hardening-20270102，worktree
  ~/workspace/NVDA_ADAPTIVE_KDJ_R80，自上述 HEAD 新建；
  未 reset/rebase/force，未回退 Round72-79，未 merge
  主线（整合由协调者审计后做）。
- worktree 新鲜检出因 .gitattributes（*.csv eol=lf）与
  仓库内 CRLF blob 不一致出现 20 个 CSV 显示 modified
  （validation/data/nvda_2026*.csv x14、
  validation/data_extra/nvda_2026*.csv x6）；非本轮
  修改，绝不 stage/commit/清理，只显式 add 本轮文件。
- 预注册 experiments/round80/PREREGISTRATION.md 先于
  生产代码修改并先提交（含任务 A/B/C 范围、基线、
  判据、timeout 上限 86400s 及依据）。

## 主工作区 dirty/untracked（原样保留，SHA256 开工记录）

- M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- ?? NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- ?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- ?? docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950

收尾须复算一致。ALL.txt/.venv/密钥永不提交。

## manifest55（开工复算）

frozen_manifest_sha256()=
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
= EXPECTED_MANIFEST_SHA256，_drift()={}。
normalization.py 在冻结清单内，本轮未触碰、不重冻结。
（经 holdout_evaluator manifest 函数复算，未读
holdout 数据/claim。）

## Round72-79 提交与审计记录核查

每轮 prereg/ENG/REPORT/AUDIT/Raw 回填五提交（72
bdd0225/f58f9dd/bb58355/6e32465/bc920d8；73
a806f64/a7e44e0/fb940a8/42be44d/8f52ddf；74
8eb66f9/31a04eb/9bf1e5a/04019db/18d3a13；75
e4bb786/a7faf84/c8b375a/1e471c0/89230c4；76
2cba1d6/0bf2ced/c438419/30d3ff2/e8ec28b；77
0d581c6/2459f7a/601eecc/c49d89b/18cd068；78
50a03a0/771c628/177f150/44fe02e/d1c5d68）。
Round79 双线：test-runner 线 cace733 预注册 ->
235ca34 ENG -> 9000992 报告 -> cf93d79 Raw 回填 ->
da41160 独立审计 PASS conditional（新 P3x1
AUD79-P3-1）-> 6164db6 审计 Raw 回填；AUD78 线
6e51dbb 预注册 -> 3a72de1 ENG -> 8b41a9b 报告
（待独立审计）；双线 merge 07e3d5a（冲突 5 处，
test-runner 线改名 tests/test_round79_test_runner.py
+ NVDA_ADAPTIVE_KDJ_ROUND79_TEST_RUNNER_DEVELOPMENT_
REPORT_20270102.md，旧 Raw 保留）-> cf9cb12 整合
Raw 回填，Round80 候选登记。审计报告
NVDA_ADAPTIVE_KDJ_ROUND{72..79}_AUDIT_REPORT_
20270102.md 均在主线（Round79 审计报告为
test-runner 线；AUD78 线审计报告尚未产生，见附录）。

## 当前 HEAD 相关文件 SHA256（开工）

- experiments/round61/chunked_tests.py
  fee5b7950fa0a3e8047be9e337d10b3a779d2d3bb86a373889536139406f4e94
- market_data/bars.py
  a492da4cbe4e5fe9042b78b0527ff06c7df04a15041509129596c342e5393071
- market_data/interfaces.py
  56233a7ecfd9d528b4fe288b02fea1ecaa22089f57e371f5fe55349606f98266
- tests/test_round79.py（AUD78 线，122 项）
  a11e9658dee708e8c49b59dc39c9cd7d3fd2cfcf126d794399ad1e3906bbda1f
- tests/test_round79_test_runner.py（77 项）
  c547cd935d6740ac475112c7467f43fbae00bb3d4f14c8ba05830287b88ef6a2

## 附录：任务 B AUD78 线证据索引（开发侧备料，不宣称审计闭环）

AUD78-P3-1 处置线（Round79 AUD78 线，待独立审计；
审计闭环由独立审计方执行，本索引只备料）：

- 基线 d1c5d68（Round78 Raw 回填，审计 PASS
  conditional 44fe02e，新 P3x1 AUD78-P3-1）。
- 预注册 6e51dbb：仅 tests/test_round79.py 新增
  （990 行，定向 122 基线 99F/23P），先于生产代码。
- ENG 3a72de1：market_data/bars.py +
  market_data/interfaces.py（__dict__ 快照/写回、
  property data-descriptor 敌意 getter/setter 绕过、
  fills() 复验等）；历史断言更新 tests/test_round75/
  77/78/79.py 共 4 处 fills-count（语义收紧披露）；
  定向 122、回归 1249、全量 tests 2478 passed
  506.15s exit0 单进程（tests-only，validation 未跑
  NOT VERIFIED，报告明示）。
- REPORT 8b41a9b：NVDA_ADAPTIVE_KDJ_ROUND79_
  DEVELOPMENT_REPORT_20270102.md（原名，SHA256
  dd1c880cf2d7d3cb2a446f365d0afc247423ed67465d134ecb5fac39ed650ce6）
  + status/queue/daily 开发行。
- 主线代码来源核实（本轮开工实测）：git diff
  8b41a9b..cf9cb12 对 market_data/bars.py、
  market_data/interfaces.py、tests/test_round79.py
  为空（merge 07e3d5a 未改 AUD78 线代码）；
  bars.py/interfaces.py SHA256 与 Round79
  test-runner 审计报告 §6 记录（a492da4c…/
  56233a7e…）一致。chunked_tests.py git diff
  6164db6..cf9cb12 为空（test-runner 线代码来源）。
- 日志位置：AUD78 线无独立 experiments 目录日志
  （数字在开发报告与提交信息内）；test-runner 线
  日志 experiments/round79/、审计探针
  experiments/round79_audit/、整合全量
  experiments/round79_integration/（3165 passed
  1081.53s EXIT=0 attempt2，attempt1 中断披露）。
- 同名冲突：AUD78 审计报告将用区分名
  NVDA_ADAPTIVE_KDJ_ROUND79_AUD78P31_AUDIT_REPORT_
  20270102.md；本轮不占用该名、不覆盖 test-runner
  线原名报告 Raw（改名版 SHA256 fd2c60f8…，旧 Raw
  保留）。AUD78 线审计结论若出新 P3，处置排期由
  协调者决定，本轮不预判。

## 隔离与状态不变

只改本项目；不连 V2/V3.6/券商/API，不下单，不读
holdout 实际数据，不真实 H1-H4，不消耗 claim。
NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。
