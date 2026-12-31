# NVDA Adaptive KDJ 第45轮开发报告（2026-12-31，北京时间）

状态：开发完成，待独立审计，不自称审计 PASS。NOT DEPLOYABLE。

基线：HEAD f5954fa（第44轮开发 3a3dd17、审计 923ad71 PASS、
全量 980 passed、manifest55 f77b7b1c、holdout 1/13）。
严格隔离：只改本项目；未碰 NVDA V2/四版本/formal executor/
supervisor/systemd/正式 DB；不连券商、不下单、不付费。

## 本轮唯一任务

第44轮交叉审计 P3：`validation/holdout_integrity.py`
`build_table` 入口预检与逐行 `fetched.get` 只
`except Exception`，`fetched.get`/迭代/键 `__eq__` 抛自定义
`BaseException` 子类时向上传播、未结构化标
`fetched_malformed`（fail-closed 无放行，但披露不结构化）。
另：零行预检实际调用调用方 get/迭代的副作用面须如实披露。

## 探针（/tmp/probe_round45.py，不入仓）

矩阵 42 项：零行（today 20261220）/有行（20261231）×
get/迭代/键 eq（哈希与 CUTOFF 碰撞的真实 str 子类键）×
自定义 BaseException/KeyboardInterrupt/SystemExit/
GeneratorExit/普通 RuntimeError，另加有行逐行 get（仅
20261230 抛）/逐行 eq（哈希与 20261230 碰撞）× 同五类，
及正常 fetched 零行/有行。期望：自定义 BaseException 与
普通异常结构化标 malformed、计数与 fetched=None 一致、
无 fetched 披露；三件套（KI/SE/GE）原样传播；正常不标。

- 修复前：33/42。失败 9 项：自定义 BaseException 在
  零行/有行 get、迭代、eq 入口及逐行 get、eq 共 8 处
  向上传播；逐行 get 普通异常 1 处先前行（20261229）
  披露未清除（表与 fetched=None 不一致）。
- 修复后：42/42。

## 改动

- `validation/holdout_integrity.py`
  - 新增 `_PROPAGATE_EXCEPTIONS`（KeyboardInterrupt/
    SystemExit/GeneratorExit）与 `_must_propagate()`
    （含 BaseExceptionGroup 内含三件套亦传播）。
  - 入口预检与逐行 `fetched.get` 改 `except BaseException`：
    三件套原样传播，绝不吞；其余（含自定义 BaseException
    子类）与普通 Exception 同等结构化：`fetched_malformed=
    True`、fetched 按无披露处理、计数/counting 与
    fetched=None 完全一致、不推进门。入口 `isinstance(
    fetched, Mapping)` 本身运行调用方代码（敌意
    `__class__`/metaclass）时同等处理。
  - 逐行一旦 malformed 即丢弃 fetched（不再调用调用方
    get）并清除先前行已发出的 `fetched_not_accumulated`
    披露，整表恰为 fetched=None 表加 malformed 标记。
  - 注释如实披露副作用面：零行预检会实际调用调用方
    get/迭代（及键 `__eq__`/`__hash__`），有状态的
    get/迭代器会观察到探针调用、可能产生副作用，
    探针抛三件套会传播给调用方；这是为与行数无关的
    结构化披露付的代价，不声称无副作用。正常 fetched
    摘要不变。
- `tests/test_round45_baseexception_fetched.py`（新增 44 项）：
  上述矩阵参数化覆盖，另含异常组内含 KI 传播/纯自定义组
  标 malformed、逐行 malformed 后不再调用 get、完整日
  （20261229 390 标签落盘）计数 1 在敌意 fetched 下不变
  且整表与 fetched=None 一致、正常 fetched 不变。
- 本报告；`AUTONOMOUS_PIPELINE_QUEUE.md`（勾选第45轮候选
  并追加开发行，注明待独立审计）、
  `AUTONOMOUS_DEVELOPMENT_STATUS.md`（追加 Round45 开发段）、
  `DAILY_REPORT_20261231.md`（追加第45轮开发条目）。

## 测试原始结果

- 定向 round43+44+45：
  `.venv/bin/python -m pytest tests/test_round43_p3_fixes.py tests/test_round44_zero_row_fetched.py tests/test_round45_baseexception_fetched.py -q`
  → `64 passed in 0.48s`，exit 0。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  （BODY 写 `tests -q`，历轮口径 tests+validation，本轮
  按历轮口径并在此注明差异）→
  `1024 passed in 754.69s (0:12:34)`，exit 0
  （980 基线 + 新增 44 = 1024，一致）。

## manifest / holdout / 其余门

- manifest55 复算（`validation.freeze_manifest.build_manifest`
  只读复算，未重冻结）：55 文件，SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  与 EXPECTED 常量及落盘 FROZEN_SHA256.json 逐字节一致，
  drift={}；`holdout_integrity.py` 不在冻结 55 内。
  registry/matrix 短 SHA 无需同步（未变），历史条目未改。
- holdout 只读只计数（today_et=20261231，未 fetch、未看
  表现）：status 1/13，counted=['20261229']，
  performance_looked_at=False。
- 滑点 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；
  真实环境五项 NOT VERIFIED；NOT DEPLOYABLE。

## 残余披露

- 入口预检副作用面如上（明文接受，非无副作用）。
- 既有残余不变：get 仅对其他戳抛错且零行时不检出；
  int 键/>4096 键 fetched 披露过标（第44轮审计 P3，
  fail-closed）；`_as_label_list` 等其他路径的
  BaseException 不在本轮范围，未声称已处理。
- 本轮不自称审计 PASS，待独立审计。

## 四脏文件 sha256（开始/结束一致，未提交/未删除/未修改）

- NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950
