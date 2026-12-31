# 第41轮独立复审计报告（2026-12-31，北京时间）

第二独立审计（reaudit），审计对象开发提交 f652d03，
基线 b342ee3（第40轮审计 PASS，940 passed，manifest55
5e273d9e…）。核实真实 HEAD 时流水线已并发推进至
ae6c043，含另一 worker 第41轮审计 PASS dfa0668 与
Raw 回填；本报告不照抄其结论，全部自写探针、隔离
worktree 独立复跑、独立复算后得出。因同名审计报告
已存在于远端，本报告用 REAUDIT 文件名，不覆盖前审计。
最高隔离：不连券商、不下单、不部署、不改 V2/V3.6。
NOT DEPLOYABLE 不变。

## 结论：PASS（第41轮范围，局部）

无 P0/P1/P2。第40轮新 P3-a 已关闭；P3-b 中已定义
ts_ms AttributeError 部分已关闭，TOCTOU/__getattr__
残余披露属实、不冒充解决。新增 P3x3 逐项核实属实
（见下），均为 fail-closed/披露/文档残余，不阻断
本轮局部 PASS；不宣称系统 PASS、盈利或可部署。

## HEAD/提交链/manifest/三脏文件

- 真实 HEAD ae6c043（队列回填），链：b342ee3 →
  f652d03（开发，16 文件 1299+/33-）→ d1c94b2
  （日报）→ dfa0668（前审计 PASS）→ ae6c043。
  f652d03..ae6c043 仅 4 文档文件，代码与开发提交一致。
- manifest 独立重算（隔离 worktree @f652d03
  build_manifest）：55 文件，freeze_round=
  round41_hostile_bool_iter_guard，重算 SHA256
  01684121a13e2e54b7ad8bdea3683c733df0d6000fa589b78345fb74127151e1
  与 validation/FROZEN_SHA256.json 落盘逐字节一致，
  drift={}，evaluator EXPECTED_MANIFEST_SHA256 同步，
  旧 SHA 5e273d9e 全长在 .py/.json 零残留；
  SIGPURIFY 协议哈希 63c2c25d…未动。
- 三脏文件原状未碰未提交，sha256：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…、
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb0…、docs/label_replacement_record.md
  e0a81d13…，审计前后一致。

## 独立探针（自写 34 项，/tmp，未污染仓库）

同一探针：修复前 worktree @b342ee3 14/34 符合预期，
修复后 @f652d03 30/34；剩余 4 项正是新增 P3 残余
（下），非放行缺陷。

- P3-a 关闭：guard_rows 敌意 __bool__ day 结构化
  ValueError 且拒绝信息不插值敌意值（SECRET 标记
  未泄漏）；parse_canonical_stamp 对 __iter__/__len__/
  __eq__/__hash__/__getitem__ 抛错 str 子类合法 stamp
  正常解析、非法返回 None；plain_str 返回 exact str
  不运行子类 dunder；is_complete_day/expected_times
  (390)/day_row 敌意子类 stamp 与标签按字符判定；
  guard_records 敌意 fill_ts 按字符判定（cutoff 前
  放行、后拒绝）；_label_prefix 的 __str__ 返回敌意
  子类时结构化判定；正常 pre/post/skip
  （None/""/0/False）语义不回归。修复前同项为
  RuntimeError 非结构化崩溃（fail-closed）。
- P3-b 部分关闭：已定义 ts_ms 抛 AttributeError
  全部结构化拒绝——property、类描述符 __get__、
  __slots__ 元组与字符串声明未赋值；真无 ts_ms
  定义仍放行不变；__getattr__-only 定义仍读 None
  （披露残余，探针确认与披露一致）。修复前上述
  已定义情形被静默读作无 ts_ms 放行（内容哈希
  仍守 holdout 本体，合成哈希置换顺序 bars 修复
  前后均拒绝、异内容放行）。
- volume 敌意 __bool__ 结构化拒绝，None/False
  放行（记 0.0，摘要不变）。

## 新增 P3x3 逐项核实（不虚报清零）

- P3-a（fail-closed 一致性）：guard_rows 的 day 为
  __len__/__bool__ 抛错 str 子类时，bool(day) 先于
  纯化触发，现结构化 ValueError 拒绝（cutoff 前
  合法日期也拒，探针复现），未像其他入口按字符
  判定；build_table 返回的 today_et 仍回显调用方
  传入的敌意子类对象未纯化（探针复现 type=
  IterStr）。真实调用方传 plain str，无放行风险。
- P3-b（披露级）：volume 已定义 property 抛
  AttributeError 时仍静默读作 0.0 入内容哈希
  （探针复现），与 ts_ms 本轮修复不对称且开发
  报告未披露。volume 仅为精确内容哈希输入，
  ts 扫描不受影响，不构成新 holdout 绕过；
  建议下轮同等结构化拒绝或明文披露。
- P3-c（文档完整性）：experiments/REGISTRY.md 与
  docs/L1_L12_ACCEPTANCE_MATRIX.md 中第40轮条目
  历史 manifest SHA 被改写为第41轮新 SHA
  01684121…（diff 实证原文 5e273d9e…，条目内
  仍写 freeze_round round40、取代 0dc82ab1），
  历史记录失真；第41轮条目本身正确。建议恢复
  第40轮条目原 SHA，一致性检查只要求当前 SHA
  存在、不抹除历史全长 SHA。

## 全量回归（独立重跑）

隔离 worktree @f652d03，主仓 .venv python，
`pytest tests validation -q`（沿用历轮
tests+validation 口径）：**950 passed in 663.08s，
exit 0**（首次运行被 runtime SIGTERM 中断、无结果，
完整重跑；与开发声称 950 一致）。
新增测试文件确为 10 个 test 函数（940+10=950 口径）。

## 策略数字独立复算（负结果属实）

自写接受逻辑复算（非跑开发脚本）：输入
experiments/round32_regime/signals.json SHA256
987985f41755…与 results.json 记录一致；603 信号/
20 开发日，Regime 计数 UNKNOWN 193、RANGE 136、
DIP_REBOUND 91、RALLY_FADE 72、UPTREND 72、
DOWNTREND 39。五格×三口径 15 组 n/均值/合计
精确复算 15/15 一致：四格三种口径全负；最宽
TP0.6/SL0.4 重叠 +0.0035%/笔、单仓 277 笔
+0.0072%/笔、冷却30 195 笔 -0.0187%/笔转负。
round32 六 Regime×五格净期望 24/30 格为负
（逐格复数）；假金叉总体 289/603=47.9%，逐
Regime 44.0%-51.6%。净值扣 0.0454% 往返假设
成本（手续费 0.0054%+假设滑点 0.02%/边，
非实测）。样本内开发数据、非样本外，不证明
盈利，去重不产生正期望。

## 状态源头核实

holdout 权威目录只计数：1 个完整日文件 = 1/13，
未读内容、未看表现、未 fetch、未调参；仓内
DATA_MANIFEST 为 round37 stale stub 不作现行状态。
滑点双池 REAL/PAPER_DEMO n=0 INSUFFICIENT_DATA；
P8 BLOCKED_HUMAN 0/100，AI 标签非人工真值，
ChatGPT 五批 PENDING 未伪造；真实环境五项
NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 / FAIL 0。

## diff 扫描

16 文件全在本项目 validation/tests/experiments/
docs 与报告内，无 V2/formal executor/supervisor/
systemd/正式 DB 相关文件；新增代码无 TODO/FIXME/
NotImplemented 占位（唯一命中为安全报告自述句）、
无凭证模式、无网络/子进程/eval/exec 新增；
本轮无信号/指标逻辑变更，无未来函数。

## 五状态结论

- CODE_SECURITY: PASS（第41轮范围；P3-a 关闭、
  P3-b 部分关闭残余披露、新增 P3x3 未清零）
- STRATEGY_VALIDATION: 负结果（样本内无正期望，
  非样本外验证，不证明盈利）
- REAL_ENVIRONMENT: NOT VERIFIED（五项未执行）
- DEPLOYMENT: NOT DEPLOYABLE（不解除任何闸门）
- P8: BLOCKED_HUMAN 0/100（ChatGPT PENDING）

局部 PASS 不等于系统 PASS。holdout 1/13、
滑点 n=0、十二层 PASS6/PARTIAL6 不变。
