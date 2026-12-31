# NVDA Adaptive KDJ 第46轮开发报告（2026-12-31，北京时间）

状态：开发完成，待独立审计，不自称审计 PASS。NOT DEPLOYABLE。

基线：HEAD 03f62e9（第45轮开发 f593bc3、审计 ae25903 PASS、
交叉复核 03f62e9 关闭第44轮 P3-a、全量 1039 passed、
manifest55 f77b7b1c、holdout 1/13）。
严格隔离：只改本项目；未碰 NVDA V2/V3.6/四版本/formal
executor/supervisor/systemd/正式 DB，未复用其采集 Engine
DB；不连券商、不下单、不付费。

## 本轮唯一任务

第45轮审计新增 P3×2（均 fail-closed 披露级）：
`validation/holdout_integrity.py` 的 `_must_propagate` 本身
可抛未结构化异常或过度传播——
(a) 深嵌套 BaseExceptionGroup（3000 层）递归触发
RecursionError 向上传播；BaseExceptionGroup 子类
`.exceptions` 属性抛自定义 BaseException 时该异常向上传播；
(b) 自定义 BaseException 以 `__class__` 伪装
KeyboardInterrupt 时 isinstance 误判三件套、过度传播未
结构化（反向真 KI 伪装 dict 已验仍传播，无吞中断问题）。

## 探针（/tmp/probe_round46.py，不入仓）

矩阵 46 项：`_must_propagate` 直测——自定义/RuntimeError
False、三件套及子类 True、伪装三件套 False、真三件套伪装
dict True、敌意 `__class__` 属性抛（自定义/KI）不运行、
敌意 metaclass `__mro__`/`__bases__` 自定义 False / KI
True、3000 深嵌套自定义叶 False / KI 叶 True / 伪装 KI 叶
False、敌意 `.exceptions`（抛自定义存自定义 False / 抛
自定义存 KI True / 抛 KI 不运行存自定义 False / 谎报
(KI,) 存自定义 False）、伪装组 False、真组伪装 dict 存
KI True / 存自定义 False、ExceptionGroup False、嵌套混
SE True、共享子组 DAG 深度20 False、组内含伪装 KI
False；build_table 集成——入口/零行/逐行伪装 KI、3000
深自定义组、敌意组结构化标 malformed 且整表=fetched=None
（逐行含先前行披露清除），3000 深 KI 组、敌意组存 KI、
真 KI 伪装 dict、敌意 metaclass KI 原样传播（同一对象），
正常 fetched 不变。

- 修复前：22/46。失败 24 项均为预期内：伪装三件套过度
  传播（3）、敌意 `__class__` 抛传播（2）、3000 深嵌套
  RecursionError（3 直测+入口/逐行 3）、敌意 `.exceptions`
  抛/谎报（4 直测+入口/逐行 3）、伪装组/组内伪装 KI
  过度传播（2）、入口/零行/逐行伪装 KI 传播（3）、深
  KI 组/敌意组存 KI 被 RecursionError/敌意异常替换未原样
  传播（3）。
- 修复后：46/46。另加测敌意 metaclass `__eq__` 自定义
  False / KI True（身份比较，`__eq__` 不运行）。

## 改动

- `validation/holdout_integrity.py`（唯一生产代码）
  `_must_propagate` 重写：只按真实类型判定、不运行任何
  调用方代码。
  - 真实类型：`type(exc).__mro__` 经 `type.__mro__`
    描述符本身读取后身份扫描（`is`，不用 `in`/==），
    伪装或敌意抛错的 `__class__` 属性、敌意 metaclass
    `__mro__`/`__bases__`/`__eq__` 均不运行；伪装三件套
    结构化、真三件套（及子类）伪装 dict 仍传播。
  - 组内容：经 `BaseExceptionGroup.exceptions` 描述符
    本身读存储元组，子类 `.exceptions` 属性（抛错或谎报
    含三件套）不运行、不是权威，存储内容决定；
    `__class__` 伪装组不是真组、其声称内容忽略；真组
    伪装 dict 仍按存储内容判定。存储元组不可读
    （未初始化组，正常构造不可达）按无内容处理——其中
    不可能存有三件套成员。
  - 迭代遍历 + visited-id 集：嵌套深度不受递归上限
    约束（3000 层实测），共享子组 DAG（深度30、2^30
    路径）每 distinct 组只展开一次不指数爆炸，环
    （存储元组不可构造）亦被 visited 挡住。
  - `_must_propagate` 不再抛错（真实 type 的描述符读取
    不可达失败分支 fail-closed 返回传播，宁可过度传播
    不吞可能的中断）；三处调用点（入口 isinstance、
    入口预检、逐行 get）语义不变：真三件套原样传播，
    其余结构化 `fetched_malformed=True`、计数/counting
    与 fetched=None 完全一致、不推进门。
- `tests/test_round46_must_propagate.py`（新增 26 项）：
  上述矩阵参数化锁定，另含完整日（20261229 390 标签
  落盘）计数 1 在伪装/深嵌套/敌意组 fetched 下不变且
  整表与 fetched=None 一致、传播同一对象 identity、
  DAG 深度30、敌意 metaclass `__eq__`。
- 本报告；`AUTONOMOUS_PIPELINE_QUEUE.md`、
  `AUTONOMOUS_DEVELOPMENT_STATUS.md`、
  `DAILY_REPORT_20261231.md` 追加第46轮开发条目
  （注明待独立审计）。

## 测试原始结果

- 定向 round43+44+45+P3-a+46：
  `.venv/bin/python -m pytest tests/test_round43_p3_fixes.py tests/test_round44_zero_row_fetched.py tests/test_round45_baseexception_fetched.py tests/test_round45_p3a_fetched_disclosure.py tests/test_round46_must_propagate.py -q`
  → `105 passed in 0.79s`，exit 0（79 基线 + 新增 26）。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  → `1065 passed in 666.04s (0:11:06)`，exit 0
  （1039 基线 + 新增 26 = 1065，一致；首跑约 76% 处被
  runtime 重启中断无结论，完整重跑如上，不引用首跑）。

测试有效性：探针修复前 22/46 实证两 P3 可复现、修复后
46/46；新增测试逐项对应探针矩阵且含反向伪装（真三件套
伪装 dict 必须传播）防吞中断回归、identity 传播防异常
被替换、完整日计数不变防门推进。全量通过只证明工程
回归无破坏，不证明策略盈利、不证明真实环境可用。

## L1-L12 状态（不变，本轮未改各层代码）

PASS 6：L2 标准化、L3 指标、L7 风控、L9 账户、
L10 数据库、L12 回测。PARTIAL 6：L1 市场数据（真实
实时源未接入本项目）、L4 Regime（阈值未验证、P8 人工
0/100）、L5 策略（样本外无正期望）、L6 评分（已知逆
选择）、L8 纸面执行（无券商接线，隔离要求）、L11 监控
（真实常驻/VM 恢复 NOT VERIFIED）。FAIL 0。工程 PASS
不等于策略可部署。

## P0-P3

- P0/P1/P2：本轮开发未发现（待独立审计确认，不自称）。
- P3：第45轮审计新增 P3×2 本轮修复（探针 22/46→46/46，
  待独立审计关闭确认）。
- 既有残余不变（非本轮新增）：`_as_label_list`/标签
  repr/fetched_times isinstance 等其他路径 BaseException
  传播；get 仅对其他戳抛错且零行不检出；入口预检实际
  调用调用方 get/迭代的副作用面（明文接受）；int 键/
  >4096 键 fetched 整份 malformed（第45轮定版规则，
  fail-closed）。本轮新语义明文：子类 `.exceptions`
  属性与伪装 `__class__` 不是权威，存储元组与真实
  类型决定——敌意属性不运行，故其抛出的三件套也不会
  被传播（从未发生），真三件套本体/存储内容仍必传播。

## manifest / holdout / OOS / 其余门

- manifest55 复算（`validation.freeze_manifest.build_manifest`
  只读复算，未重冻结）：55 文件，SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  与 EXPECTED 常量及落盘 FROZEN_SHA256.json 逐字节一致，
  drift={}；`holdout_integrity.py` 不在冻结 55 内。
- holdout 只读只计数（权威目录、today_et=20261231、未
  fetch、未看表现）：status 1/13，counted=['20261229']，
  performance_looked_at=False。OOS/holdout 仍 1/13，未达
  >=13 完整日门，不评估、不调参。
- 滑点双池 REAL/PAPER_DEMO 均 n=0、INSUFFICIENT_DATA
  （`validation/slippage_calibration_results.json` 复核）；
  P8 BLOCKED_HUMAN，human_label 0/100（模板 100 行全空
  复核）；真实环境五项 NOT VERIFIED；NOT DEPLOYABLE。

## 下一轮

独立审计第46轮（探针复现 P3×2 关闭、反向伪装不吞
中断、全量复跑、manifest 复算）；审计新增残余按
P0-P3 分级排下一轮。holdout 继续只计数积累至 13 日、
P8 等 frank 人工标注、滑点等真实/Paper Demo 成交样本
积累（本项目隔离内不产生），三门未齐前不评估 OOS、
不部署。

## 四脏文件 sha256（开始/结束一致，未提交/未删除/未修改）

- NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950
