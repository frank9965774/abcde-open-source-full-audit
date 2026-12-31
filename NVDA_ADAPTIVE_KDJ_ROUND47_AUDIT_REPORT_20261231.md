# NVDA Adaptive KDJ 第47轮独立审计报告（2026-12-31，北京时间）

结论：**PASS（仅第47轮范围）**。无 P0/P1/P2；第46轮审计
新增 P3×1 **已关闭**；无新增 P3。NOT DEPLOYABLE。

审计对象：开发 commit fb4e5ba，基线 a061d00。审计方与开发方
独立：自写探针、隔离 worktree（/tmp/wt47x_dev=fb4e5ba、
/tmp/wt47x_base=a061d00，TMPDIR=/tmp/audit47x，与并发审计
.audit_tmp47//tmp/wt47_* 隔离）复跑，不改生产代码；严格
隔离，未连接 NVDA V2/V3.6/四版本/formal executor/
supervisor/systemd/正式 DB，不连券商、不下单、不付费。
Raw 上传留主协调，本审计未上传。审计期间流水线 HEAD 已进
第48轮开发 e70c70e，本审计对象仍为 fb4e5ba，报告提交叠加
其上，不审第48轮。

## 1. diff 逐行审（a061d00..fb4e5ba）

只改声称的 6 文件：AUTONOMOUS_DEVELOPMENT_STATUS.md、
AUTONOMOUS_PIPELINE_QUEUE.md、DAILY_REPORT_20261231.md、
NVDA_ADAPTIVE_KDJ_ROUND47_DEVELOPMENT_REPORT_20261231.md
（新增）、tests/test_round47_propagate_constant.py（新增，
collect 18 项核实）、validation/holdout_integrity.py
（唯一生产代码，+30/-5 含注释/docstring）。

生产改动逐行核实：

- `_PROPAGATE_EXCEPTIONS` 成唯一权威：`_must_propagate`
  入口快照读常量，身份扫描改为
  `any(cls is target for cls in mro for target in propagate)`，
  硬编码三件套删除（全仓 grep：常量仅定义处+扫描处+
  测试引用，三处调用点未改）。只用 `is`，不用 `in`/==，
  敌意 metaclass/元素 `__eq__` 不运行。
- 非真实 tuple 篡改 fail-closed：`type(propagate) is not
  tuple`（list/set/frozenset/str/bytes/dict/None/int/bool/
  生成器/敌意 iterable/tuple 子类敌意 `__iter__`）直接
  返回 True 全传播，不迭代、不运行其代码——宁过度传播
  不吞中断，语义在常量注释与 docstring 明文。
- 真实 tuple 内敌意元素只做 identity 比较不运行；
  空 tuple/重复/非类元素按字面权威判定（探针实测：
  () 时 KI 判 False、(KI,KI,42,"x",None,object()) 时
  KI True/SE False）——这是唯一权威的明文语义：改常量
  内容即改判定，能 monkeypatch 模块全局者亦可 patch
  函数本身，非调用方 fetched 可达面，不构成新洞；
  100000 元素真实 tuple 单次判定 0.019s，常量长度亦
  非调用方控制。
- 正常常量行为不变：第46轮已关 P3×2 未破坏（见探针
  回归项：伪装三件套 False、真三件套/子类伪装 dict
  True、敌意 `__class__`/metaclass 不运行、组子类
  `.exceptions` 抛错/谎报不运行存储决定、伪装组
  False、3000 深嵌套/DAG30 迭代不爆栈不指数）。
- 三处调用点语义不变：真三件套原样传播同一对象，
  其余结构化 fetched_malformed、计数不变、不推进门。

占位/假实现/未来函数：无。密钥/隔离扫描：生产+测试
diff grep token/secret/password/api-key/broker/
longbridge/place_order/private 无命中。

## 2. 独立探针（/tmp/audit47x/probe47x.py，不入仓）

同一自写探针分别对 a061d00（修复前）与 fb4e5ba
（修复后）隔离 worktree 运行，期望=开发声称修复后行为。
矩阵 97 项：常量身份/顺序/真实 tuple（5）；正常三件套/
子类/伪装/组内/组内伪装（15）；自定义/ValueError/
ExceptionGroup、真 KI 伪装 dict、敌意 `__class__`、
敌意 metaclass、3000 深嵌套自定义/KI、DAG30、敌意组
`.exceptions` 谎报/抛错、伪装组（14，第46轮 P3 回归）；
monkeypatch (ValueError,) 权威翻转含子类/组/伪装（8）；
空 tuple 与重复/非类元素字面权威（5）；非真实 tuple
12 种×自定义/VE/KI 全 True 且敌意迭代不运行（37）；
真实 tuple 敌意元素不运行（4）；恢复不污染（2）；
build_table 集成伪装结构化/真 KI 同一对象/翻转 VE
同一对象传播+KI 结构化/篡改自定义同一对象传播/
恢复结构化（7）。

结果：**修复前 61/97（exit 1），修复后 97/97
（exit 0）**。修复前 36 项失败均为预期内：权威翻转
6+空/重复字面 2+非真实 tuple 无 fail-closed 24+
仅敌意元素 KI 仍 True 1+集成翻转/篡改 3；正常行为与
第46轮回归项修复前即全过，修复后无一破坏。

## 3. 全量独立复跑

隔离 worktree /tmp/wt47x_dev（fb4e5ba，主树 .venv
解释器，PYTHONPATH=/tmp/wt47x_dev，TMPDIR=/tmp/audit47x）：

```
定向 round43+44+45+P3-a+46+47：123 passed in 2.28s，exit 0
全量 tests validation -q：1083 passed in 1385.29s exit 0（与开发声称 1083 一致，1065 基线+新增 18；时长含与并发审计争 CPU）
```

## 4. manifest / L1-L12 / holdout / 其余门（独立复算，只读）

- manifest55：隔离 worktree `build_manifest()` 只读复算
  55 文件，与落盘 FROZEN_SHA256.json 逐项相等
  （manifest==frozen），序列化 SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，drift={}；
  holdout_integrity.py 不在冻结 55 内（复核属实）。
- L1-L12：本轮 diff 未触各层代码，PASS 6（L2/L3/L7/L9/
  L10/L12）/PARTIAL 6（L1/L4/L5/L6/L8/L11）/FAIL 0 不变，
  与开发报告一致；工程 PASS 不等于策略可部署。
- holdout 只计数不看（权威目录、today_et=20261231、
  未 fetch、未看表现）：status 1/13，
  counted=['20261229']，performance_looked_at=False，
  NOT_EVALUATED_ACCUMULATION_ONLY。
- 滑点双池 REAL/PAPER_DEMO 均 n=0、INSUFFICIENT_DATA
  （slippage_calibration_results.json 复核）；P8
  BLOCKED_HUMAN，human_label 100 行全空（0/100 复核）；
  真实环境五项 NOT VERIFIED（文档口径核对，未执行）。
- NOT DEPLOYABLE 维持；全量通过只证明工程回归无破坏，
  不证明策略盈利、不证明真实环境可用。

## 5. P0-P3

- P0/P1/P2：无。
- 第46轮审计新增 P3×1（`_PROPAGATE_EXCEPTIONS` 仅
  docstring 引用、扫描硬编码三件套漂移陷阱）：**关闭**
  （探针 61/97→97/97，翻转/篡改 fail-closed/敌意元素
  不运行/集成跟随常量均实证）。
- 新增 P3：无。空 tuple/改内容即改判定、超长真实
  tuple 扫描成本均为唯一权威明文语义且非调用方
  fetched 可达（见 §1），不另立 P3。
- 既有残余（非本轮新增，披露属实）：`_as_label_list`/
  标签 repr/fetched_times isinstance 等其他路径
  BaseException 仍传播；get 仅对其他戳抛错且零行不
  检出；入口预检调用调用方 get/迭代副作用面明文接受；
  int 键/>4096 键整份 malformed（第45轮定版规则，
  fail-closed）。

## 6. 四脏文件 sha256（开始/结束一致，未提交/未删除/未修改）

- NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950
