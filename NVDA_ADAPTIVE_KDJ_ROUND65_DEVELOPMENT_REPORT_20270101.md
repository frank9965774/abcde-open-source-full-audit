# Round65 开发报告（2027-01-01，待独立审计，不自称 PASS）

基线 HEAD 946793c（Round64 Raw 回填，审计 PASS conditional
7277f53，新 P3x5）；预注册 experiments/round65/
PREREGISTRATION.md 单独先行提交 ecb3208，之后才编码。
范围只限本项目；未接入/修改 V2、四版本、formal executor、
supervisor、systemd、正式 DB（classify 中 supervisor 仅
分类字符串）；不连券商、不下单、不付费。holdout 2/13
只计数未读内容/未看表现；P8 0/100 BLOCKED_HUMAN；真实
滑点 n=0 NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。冻结判据不变：90pct/300 根/2bp/2c、
perf 5.0s、min_runs 冻结下限 10 不降低。历史 attempt/
results JSON 未改写。未上传 GitHub（主协调 Raw）。

## 五项处置（Round64 审计 §7 新 P3x5）

### P3-1 evaluate_criterion 畸形 runs / min_runs 下限

experiments/round61/perf_check.py：runs_s 元素须为有限
非负 int/float（bool 除外）；NaN/inf/负数/bool/str/None
逐项具名 invalid_runs（index+reason）并 FAIL，不假 PASS、
不抛 TypeError；runs_s 类型错误（str/None/dict/数值）与
res 非 dict 同样 FAIL 具名；任一畸形时 median/max 重算
为 None，不产出看似可信统计量；stored median/max 畸形
（str/bool/NaN/inf）consistent=False + stored_*_invalid
FAIL 不崩。min_runs 口径按预注册定清：冻结下限 10 不
降低——非 int/bool/<1 具名 invalid_min_runs FAIL；合法
int <10 钳制到 effective_min_runs=10 并双字段明示
（min_runs_requested/effective_min_runs），少于 10 runs
绝不 PASS；>=10 更严值原样生效。既有断言两处按此更严
口径更新（test_round64 min_runs=3、test_round62
min_runs=2 环境无豁免改 10 runs 验证 + 钳制锁定），
预注册内更正非放宽。

### P3-2 classify monitor 假阴性 / 命名规整

同文件 classify_process：新增 _python_target 解析解释器
argv——跳过已知无值短选项（可组合）与带值选项 -W/-X
（分离/粘连）及 --check-hash-based-pycs，-m 模块/首个
位置参数脚本/-c 代码串分清；python -W ignore
/x/supervisor.py、python -X dev /x/supervisor.py 现判
monitor，-W ignore -m pytest 判 pytest；脚本参数里的
-m pytest 不再误判；未知解释器选项 fail-closed 判
other。xargs 已知带值长选项补 --process-slot-var（及
-- 分隔符、短选项组合逐字符解析），xargs
--process-slot-var X python -m pytest 判 pytest；未知
xargs 长选项仍 fail-closed other（漏判方向明示）。
python 命名规整：w 至多一个、位置可变、版本
major[.minor]，python3w.11 与 pythonw.11 判据一致均为
解释器；pythonww/python.11/pythonw3w/mypython 等不是，
不产生假 pytest/monitor。

### P3-3 chunked _collect 异常与 failure_class

experiments/round61/chunked_tests.py：_collect 捕获
Exception 全类（TimeoutExpired 具名 collect_timeout，
其余含 UnicodeDecodeError/ValueError/OSError 具名
collect_error:<ExcType>，含 runner 返回对象拼接异常），
不崩 main/subchunk；KeyboardInterrupt/SystemExit 原样
传播。subchunk 失败行抽 _collect_failure_row，
failure_class 与 collect_status 一致：collect_error:*
-> collect_error（不再误标 timeout），collect_timeout
-> timeout；_summary failure_classes/unexecuted 纳入
collect_error。fake runner 只证异常路径，真实 collect
失败路径 NOT VERIFIED。

### P3-4 round62 未舍入判定 / round63 缺失披露

experiments/round62/perf_formal.py：measure_set 记录
seconds_raw；新增 _set_summary，verdict/exceedances_s/
max_s/median 全部以未舍入 seconds_raw 判定（4.9997 不
再假 FAIL，恰 >=5.0 FAIL），median_definition 明示
unrounded。每 condition 输出 concurrent_cpu_share_of_
one_core 与 concurrent_proof_level：round62 harness 不
追踪并发 tick，concurrent 条件 share=None/proof_level=
unproven + 缺失说明（不伪造），非 concurrent 为
not_applicable。历史 JSON 未改写。

experiments/round63/perf_formal.py _set_summary：缺
seconds_raw 键回退舍入 seconds 时 median_definition
改称 rounded 回退并机读披露 seconds_raw_missing_runs/
median_basis（全缺 rounded_seconds_fallback、混合
mixed_raw_and_rounded_fallback），不再称 unrounded；
seconds_raw 畸形（None/NaN/inf/负数/bool/str）或两字段
皆缺 FAIL 具名 invalid_runs，不抛 TypeError/KeyError、
不静默回退；全合法时口径不变。

### P3-5 _cpu_share 负 delta / share>1 口径

同文件：负 tick delta（PID 复用/计数重置）-> share
None -> proof_level unproven（不再判
active_not_full_core）；delta/wall/clk 畸形（bool/str/
NaN/inf/非正 wall）同样 None 不崩；零 delta 仍 share
0.0 active_not_full_core。share>1 口径明示：多线程
进程可 >1（单位为一核），>=0.9 full_core_proven 判据
不放宽不收紧；_cpu_share/_proof_level docstring 与
condition 输出 concurrent_proof_note 均已披露。

## 测试证据

- 定向 tests/test_round65.py 新增 104 项：修复前
  75 failed / 29 passed（五项缺陷复现），修复后与
  test_round64 合跑 144 passed。
- 相关回归 test_round62 + test_round62_formal +
  test_round63 + test_round64 + test_round65：
  221 passed（18.48s）。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程（BODY 写 tests -q，历轮 tests+validation
  口径）：1904 passed in 881.13s exit 0（Round64 全量
  1800 + 本轮定向 104，单进程实跑）。
- manifest 55 文件复算：drift={}，manifest sha256
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  与 EXPECTED 一致；本轮改动文件均不在冻结 55 内。
- 密钥扫描：改动 diff + 新测试 + 预注册 grep
  token/password/secret/api-key/.env/私钥/券商关键词，
  命中仅 argv "token" 一词，无凭证、无 .env、无密钥。
- 脏文件未碰未提交，sha256 前后一致：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

## 未验证 / 残余（NOT VERIFIED）

真实 collect 失败/超时路径（仅 fake runner 证异常
路径）；perf 四条件本轮未实跑，concurrent share/
proof_level 真实值与跨环境性能 NOT VERIFIED；classify
未知解释器/xargs 选项仍 fail-closed 漏判（方向披露，
不产生假 pytest/monitor）；预注册墙钟 NOT VERIFIED；
真实环境/真实滑点 n=0/P8 0/100/holdout 表现未读未
验证；单日回测不证明盈利（本轮无回测）；Mock 不冒充
真实验证。NOT DEPLOYABLE，待独立审计，Raw 待主协调。
