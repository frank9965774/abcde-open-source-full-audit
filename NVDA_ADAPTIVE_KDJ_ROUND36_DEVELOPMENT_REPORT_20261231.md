# 第36轮开发报告（2026-12-31，北京时间）

基线：HEAD ba5699b（第35轮独立审计 PASS，开发 c462210，
850 tests，manifest55 SHA
86aa6b551ba452d6caf714b0c776252f65b974950f3807f089ec2a839c9cb659）。
本轮唯一任务：修复第35轮审计新 P3x3 披露类。开发方自报，
待独立审计，不自称 PASS。NOT DEPLOYABLE 不变。

## holdout 积累（先跑，只计数不看表现）

`.venv/bin/python -m validation.fetch_holdout` 实跑 exit0：
today_et=20261230，written_new_days=[]，
holdout_days_accumulated=1（1/13）。20261228
cutoff/incomplete、20261229 already accumulated、
20261230（252 bars）cutoff/incomplete/current-day。
未看策略表现、未调参、未看 OHLC 统计。

## 修复前复现（探针 26 项，12/26 符合预期）

自写探针跑修复前代码，复现 14 项缺陷：

- P3-1：closed="false"/"true"、is_closed="false"、
  closed=[1]、forming=[]（空列表假值放行）、closed=2、
  closed=NaN 均不故障、按真值放行（conf=1.0）；
  forming="false"/"0" 反而故障（fail-closed 方向）。
- P3-2：closed=1+is_closed=0、closed=True+is_closed=False
  冲突取先键不故障。
- P3-3：负数 ts 窗口（-1700000000 起、跨零小负数）、
  负数 now 均不故障。
- 同类顺查新发现：ts 与 timestamp 别名冲突取先键不故障；
  is_forming 键此前根本未读（is_forming=True 会放行）。

## 修复（regime/recognition.py 流式数据质量，最小改动）

1. 标志严格类型：forming/is_forming、closed/is_closed
   仅接受 bool 或数值 0/1（含 0.0/1.0）；字符串
   （"false"/"true"/"0"）、容器、NaN/Inf、其他数值
   （2/-1/0.5）一律 UNKNOWN 置信0 故障，reason 标明
   位置与"仅接受bool或数值0/1"，不再按真值判断。
2. 别名冲突故障：closed/is_closed、forming/is_forming
   同时出现须一致（1 与 True 视为一致），冲突 UNKNOWN
   不取先键；is_forming 新纳入读取。同类 ts/timestamp/
   time/epoch 别名冲突亦故障（此前取先键），一致放行。
3. 负数下界：ts<0 或 now<0 拒绝 UNKNOWN（与毫秒上界
   守卫同一秒级 epoch 契约）；ts=0 相对时间仍允许
   （round34 既有测试口径不回归）。

既有正常路径不回归：bool、1/0、1.0/0.0、closed=None+
is_closed、别名一致、干净窗口均照常。classify_window
未改；模块仍无执行接线。

修复后同一探针 25/26 符合预期（剩余 1 项为探针自身
构造缺陷：该用例 now 被算成 None，显式负 now 用例
单独验证已故障）。

## 研究重跑（引擎 SHA 钉同步）

recognition.py 变更使 ai_labels 引擎 SHA 钉失效，按历轮
做法重跑 validation.round32_regime_research：603 信号、
AI 分布不变（U9/D8/R21/RF21/DR14/UNK27），git diff 仅
ai_labels_100.json 与 regime_research_results.json 各
1 行引擎 SHA 钉变化，24/30 格净负等研究结论逐字不变。
负结论未改口，单日/样本内正格不证明盈利。

## 测试

- 新增 validation/test_round36_p3_fixes.py，+45 测试
  （非法类型参数化、支持值不回归、别名冲突/一致、
  ts 别名冲突/一致、负 ts/now、ts=0、对象型 bar、
  _flag_value 单元契约）。
- 定向 round36+34+33：106 passed，exit0（首跑 1 失败
  为引擎 SHA 钉，研究重跑同步后全过）。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  895 passed in 672.56s，exit0（850+45，一次跑完，
  无中断、无失败）。

## 重冻结与同步

freeze_round=round36_p3_flag_typing_alias_conflict_negative_ts；
manifest 55 文件，SHA256
66dcc22d72b224b0d45a846d0ae7a1133df0943494dd47105ea6a6f8d91ddbc8
（取代 86aa6b55…）。EXPECTED_MANIFEST_SHA256 更新后
复跑 freeze SHA 不变，_drift()={}，frozen==expected；
experiments/REGISTRY.md、docs/L1_L12_ACCEPTANCE_MATRIX.md
已同步新 SHA 与本轮条目。

## 自查

- 密钥扫描本轮 diff+新测试：无 token/密钥/密码。
- 占位扫描：无 TODO/FIXME/NotImplemented。
- 隔离：仅本项目文件；无券商/下单/V2/formal/supervisor/
  systemd 接线新增；无未来函数（仍只用给定窗口）。
- 三脏文件原样未动未提交：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt（M）、
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md（??）、
  docs/label_replacement_record.md（??）。

## 诚实状态

- 完成：第35轮 P3x3 修复+同类别名（is_forming 读取、
  ts 别名冲突）+45 测试+重冻结+文档同步。
- 执行中/待办：待独立审计（不自称 PASS）。
- 阻塞：P8 BLOCKED_HUMAN 0/100（AI/Claude 标签非人工
  真值，ChatGPT 盲标待 frank 转发未编造）；holdout
  1/13 积累中未评估；滑点 REAL/PAPER_DEMO n=0
  INSUFFICIENT_DATA；真实环境五项 NOT VERIFIED；
  十二层 PASS 6 / PARTIAL 6 / FAIL 0；NOT DEPLOYABLE。
- 残余披露：标志严格类型会拒绝契约外数值（如
  closed=2、forming=0.5），属 fail-closed 预期行为；
  classify_window 本身仍不查 forming/closed 标志
  （流式 update 层强制，历轮口径）；过程级盲性
  NOT VERIFIED。

## 上传

报告上传 GitHub frank9965774/abcde-open-source-full-audit，
Raw URL 与 HTTP 码见队列 round36 条目（上传后回填）。
注：custom.github/bin/upload.py 为硬编码 ABCDE zip 脚本，
故用同一 surrogate 凭证机制的通用 Contents PUT 上传，
未把 token 写进任何文件/日志。
