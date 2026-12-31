# 第39轮独立审计报告（2026-12-31，北京时间）

审计对象：开发提交 ecb526f（order-insensitive multiset
content hash + structured entry-level refusal），基线
60cf4b0（第38轮独立审计 PASS）。审计员独立执行，未采信
开发方自报数字；探针全部自写（/tmp，未污染仓库），未只跑
开发方测试。本轮范围：P3-a 顺序无关多重集内容哈希 +
P3-b 条目级畸形结构化 fail-closed。最高隔离不变：不接入/
修改 V2、四版本、formal executor、supervisor、systemd、
正式 DB；不连券商、不下单、不付费。

## 结论：PASS（第39轮范围）

无 P0/P1/P2。第38轮审计新增 P3x2 均已关闭。新增 P3 两项
（见下，均为 fail-closed 残余/收紧，非放行缺陷）。NOT
DEPLOYABLE 不变；本结论不超出第39轮改动范围，不证明策略
盈利，不解除任何闸门。

## 开发报告声称逐项核对

git diff 60cf4b0..ecb526f 共 13 文件（501+/40-），与报告
一致：holdout_guard.py 新增 _multiset_digest（定宽 40 字节
打包记录排序后 SHA256）与 _materialise_entries，守卫侧
_bars_content_hash 与日文件侧 _holdout_content_hashes 共用
同一函数；_check_bars 无条件计算 OHLCV 哈希；guard_bars
去掉 list() 预转换；fetch_holdout.is_complete_day 与
holdout_integrity._as_label_list 异常捕获放宽为 Exception；
freeze_round 改 round39_order_insensitive_hash_guard，
evaluator EXPECTED_MANIFEST_SHA256 同步；新增测试文件
14 个 test 函数。SIGPURIFY 协议哈希
63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22
未动。报告声称与实际代码逐项吻合，未发现夸大。

## 修复前复现（隔离 worktree @60cf4b0，自写探针 152 项）

- P3-a 真实存在：4 根 pre-cutoff bars 的 24 种排列中，
  仅正序被内容哈希拒绝，其余 23 种排列（含逆序）哈希
  不同且全部放行；重复多重集 [A,A,B] 逆序 [B,A,A] 哈希
  不同；5000 重复逆序哈希不同。改标+重打 ts+重排可绕过，
  复现确认。
- P3-b 非结构化崩溃/静默放行真实存在：guard_bars(123/
  1.5) TypeError；guard_days([123]/[None]/["day"]) 及
  外层 None/str/dict/int 崩溃；guard_day_bars([123])、
  外层 None 崩溃，["ab"]/["ab" bytes]/dict 条目按字符/
  键解包后误拒；guard_rows([123]) 静默放行、外层 None
  崩溃、str 外层逐字放行；guard_records([123]) 静默
  放行、外层 None 放行；bars=[123]/[None]/["bar"]/[{ }]
  在 holdout_hashes 为空时静默放行；中途抛错 iterable 在
  _check_bars/guard_bars/guard_days（外层与内层 bars）/
  guard_day_bars/guard_rows/guard_records 均 RuntimeError
  传播；is_complete_day 中途抛错崩溃；day_row 中途抛错
  崩溃；敌意 open 属性在无哈希时静默放行；bytearray bars
  静默放行。全部 fail-closed 或静默放行与报告声称一致。

## 修复后探针（隔离 worktree @ecb526f，自写探针 155 项 + 补充 11 项）

- P3-a 关闭：24 种全排列哈希全等且全部被内容哈希
  ValueError 拒绝；重复多重集 [A,A,B]==[B,A,A]，
  [A,A,B]!=[A,B,B]!=[A,B]!=[A,A,B,B]!=[A,A,A,B]；
  XOR 抵消构造 [A,A]/[A,A,B,B] 均不等于空集哈希；
  加法和碰撞构造（open 100+102 vs 101+101、其余字段
  相同）哈希不同；5000 重复逆序哈希相等、4999 重复
  不同，超大重复计数无抵消。排序定宽记录拼接为多重集
  单射编码，无 XOR/加法抵消面。单 bar/空摘要与旧顺序
  哈希逐字节相同（独立重算验证）。
- 文件侧同步：临时目录写入行序打乱的 holdout CSV，
  _holdout_content_hashes 与正序 bars 哈希相等，guard_bars
  正序/逆序均拒绝、非 holdout 内容放行。
- 不误拒：非 holdout 内容（正序/逆序）、子集、超集、
  空、None bars、guard_days bars=None/缺失、guard_bars
  None/[] 均正常放行。
- 浮点边界：volume -0.0 与 0.0 哈希相等（or 0.0 归一）；
  open -0.0 与 0.0 哈希不同（价格为 -0.0 非真实行情，
  文件侧 CSV 解析同语义，不构成实际绕过）；NaN bar 哈希
  确定且匹配拒绝；inf 哈希确定；bool open True 与 1.0、
  字符串 "100" 与 100.0 哈希一致（数值化等价，不绕过）。
- P3-b 关闭：bars=[123] 等条目级畸形在有/无哈希集时均
  结构化 ValueError；guard_bars(123) 结构化拒绝；
  guard_days([123])、guard_day_bars(["ab"])（不再字符
  解包）、guard_rows/guard_records 非 dict 条目、外层
  None/str/bytes/dict/int/bytearray 均结构化拒绝；
  中途抛错 iterable 在 _check_bars/guard_bars/guard_days/
  guard_day_bars/guard_rows/guard_records 均结构化拒绝、
  绝不部分放行；is_complete_day 中途抛错（完整行后/
  部分行后）返回 False，敌意 dict 子类 __getitem__ 抛
  RuntimeError 亦 False；day_row on_disk 中途抛错
  complete_counted=False 且 actual_bars=0，fetched 中途
  抛错 actual_bars=0 不误计。
- 第38轮不回归：list/tuple/iterator/generator/map/filter/
  自定义 iterable 容器等价（正序与逆序 holdout 内容均
  拒绝，非匹配 generator 放行）；guard_days 外层
  generator/map、guard_day_bars list/gen 条目、set 外层
  均正常。

## 全量测试（隔离 worktree @ecb526f 独立重跑）

主仓库 .venv 的 python 在 worktree 目录运行
`pytest tests validation -q`（BODY 口径写 tests -q，沿用
历轮 tests+validation 口径并在此注明）：
**928 passed in 657.62s，exit 0**。与开发方自报 928 一致
（914+14 新增）。

## Manifest 与同步（独立重算）

build_manifest() 独立重算：55 文件，manifest SHA256
0dc82ab15c7daf1ffee1881a9acf8049bdc0b35e1b5bf18688ddcafab467d598，
与落盘 FROZEN_SHA256.json 逐字节一致，与 evaluator
EXPECTED_MANIFEST_SHA256 一致，_drift()={}，
freeze_round=round39_order_insensitive_hash_guard，
protocol_sha256 与 EXPECTED_PROTOCOL_SHA256 一致。
experiments/REGISTRY.md、docs/L1_L12_ACCEPTANCE_MATRIX.md
已同步新 manifest；旧 SHA ce78ff46 在 .py/.json 中零残留
（grep 无命中）。

## 扫描

- 占位/假实现：diff 扫描 TODO/FIXME/NotImplemented/
  placeholder 仅命中报告自述行，代码零命中。
- 未来函数：不涉及信号/窗口逻辑，守卫只加强拒绝方向；
  diff 无 shift(-/lookahead 类模式。
- 密钥：diff 凭证模式扫描（api_key/secret/password/token
  赋值、ghp_/sk-/AKIA/私钥头）零命中。
- 隔离：diff 中 V2/formal executor/supervisor/systemd/
  broker 仅出现在报告隔离声明行；新增 import 仅测试文件
  标准库与本项目 validation 模块；无券商/下单/付费接线。
- 三脏文件未碰未提交，sha256 审计前后一致：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

## 新增问题

- P3（新）敌意属性/方法非结构化崩溃残余：bar 的 ts_ms
  为抛 RuntimeError 的 property、guard_days/guard_rows/
  guard_records 条目为 dict 子类且 get() 抛错、day_label
  或 rows 的 day 值为 __str__ 抛错对象时，仍以
  RuntimeError 传播而非结构化 ValueError（修复前同
  行为，本轮未引入）。全部 fail-closed、无放行、无误计；
  仓库内真实调用方不产生此类对象。建议后续轮次将
  ts 扫描与条目 .get/str 转换纳入结构化捕获。
- P3（新）非 dict Mapping 条目误拒：guard_days 等条目
  为 MappingProxyType 时修复前可通过（.get 可用），
  修复后因 isinstance(dict) 校验被结构化拒绝。仓库内
  无调用方传 Mapping（均为 dict/list），fail-closed
  收紧而非放行；guard_records(None) 由放行改为拒绝同属
  此收紧（真实调用方 calibrate 传 None 原本也会在
  validate_records 崩溃，无真实回归）。如未来调用方
  需要 Mapping，可放宽为 Mapping 校验。

无 P0/P1/P2。上述 P3 不阻塞本轮 PASS。

## 状态口径核对（未看表现）

holdout 1/13 只计数、未 fetch、未看表现（本轮主 Agent
已 fetch written=[]，20261230 当前 ET 日不积累）；
滑点双池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；
真实环境五项 NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 /
FAIL 0 与历轮一致；NOT DEPLOYABLE。本审计不上传 GitHub
（主 Agent 做）。
