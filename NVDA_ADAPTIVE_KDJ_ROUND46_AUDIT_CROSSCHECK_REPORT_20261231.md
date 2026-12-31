# NVDA Adaptive KDJ 第46轮审计交叉复核报告（2026-12-31，北京时间）

结论：**交叉复核 PASS（仅第46轮范围），与并发独立审计
3cffe46 一致**。无 P0/P1/P2；第45轮审计新增 P3×2 关闭；
并发审计新增 P3×1（`_PROPAGATE_EXCEPTIONS` 仅 docstring
引用、身份扫描硬编码三件套的维护性漂移陷阱，零行为
影响）经复核属实，本复核无再新增 P3。NOT DEPLOYABLE。

并发说明：本审计开始时 HEAD=3fe0610（开发），审计期间
另一独立审计已提交 3cffe46（PASS，探针 62 项
33/62→62/62、隔离全量 1065 passed 969.90s）。按防覆盖
规则不覆盖其报告、不重复提交审计结论，改为交叉复核：
本方全部证据独立取得（自写探针、隔离 worktree
pre/post、独立全量复跑、manifest 独立复算），与
3cffe46 逐项对照一致后落盘本报告。

审计对象：开发 3fe0610，基线 03f62e9。严格隔离：只读
审计+写本报告/追加条目，不改生产代码；未碰 NVDA
V2/V3.6/四版本/formal executor/supervisor/systemd/
正式 DB，不连券商、不下单、不付费；holdout 只计数
不看内容不 fetch；未上传 GitHub（主 Agent 负责），
未打 tag。

## 1. diff 审查（03f62e9..3fe0610）

只改声称 6 文件（543 insertions / 7 deletions）：
队列/状态/日报各追加一条开发条目（历史条目未改写，
与开发报告一致）、开发报告新增、tests 新增 26 项、
validation/holdout_integrity.py 唯一生产改动
（`_must_propagate` 重写）。无占位/假实现/未来函数；
密钥扫描 diff 无密钥/token/密码（仅报告隔离声明文字
命中 V3.6/formal executor/systemd 字样）；无隔离违规。

生产逻辑复核：真实类型判定——`type.__mro__` 描述符读
`type(cur)` 的 MRO 后身份（`is`）扫描三件套与
BaseExceptionGroup，伪装/敌意 `__class__`、敌意
metaclass `__mro__`/`__bases__`/`__eq__` 不运行；组
内容经 `BaseExceptionGroup.exceptions` 描述符读存储
元组，子类 `.exceptions` 抛错/谎报不运行不是权威；
迭代遍历+visited-id，深度不受递归上限、共享子组 DAG
不指数。MRO 描述符失败分支返回 True（fail-closed，
真实 type 不可达）；存储元组不可读按无内容（未初始化
组正常构造被 TypeError 拒绝，审计实测不可达）。三处
调用点未改，语义不变。

## 2. 自写探针（/tmp/probe_round46_audit.py，不入仓）

同一探针在隔离 worktree 对 03f62e9（pre）与 3fe0610
（post）运行，55 项：直测自定义/RuntimeError/None/
dict False、三件套及子类 True、伪装三件套 False、真
三件套伪装 dict True、敌意 `__class__`（抛自定义/抛
KI/真 KI 上抛）不运行、敌意 metaclass
`__mro__`/`__bases__`/`__eq__` 自定义 False/KI True、
3000 深嵌套自定义 False/KI True/伪装 KI 叶 False、
5000 深 SE True、敌意 `.exceptions` 抛/谎报四型按
存储判定、伪装组 False、真组伪装 dict 存 KI True/存
自定义 False、组内伪装 KI False、ExceptionGroup
False、嵌套混 SE True、共享子组 DAG 深度20 False
（pre 设界防指数挂起）、宽组 20000 False、KI+自定义
多继承 True；build_table 集成——入口/零行/逐行伪装
KI、3000 深自定义组、敌意组结构化
fetched_malformed 且整表=fetched=None（逐行先前行
披露清除）、完整日（20261229 390 标签）计数 1 不变、
3000 深 KI 组/敌意组存 KI/真 KI 伪装 dict/敌意
metaclass KI 原样传播同一对象 identity、正常
fetched 不变。

结果：**pre 28/55 → post 55/55**。pre 27 项失败均为
预期内两 P3 面：伪装三件套/伪装组/组内伪装 KI 过度
传播、敌意 `__class__` 抛传播、深嵌套 RecursionError
（含深 KI 组被 RecursionError 替换未原样传播）、敌意
`.exceptions` 抛/谎报、入口/零行/逐行集成同类。
post 全部关闭，真三件套无一被吞。

攻击补充（post）：DAG 深度30 False 即时返回；组子类
`__init__` 不调 super 仍按存储元组判定（存 KI True）；
敌意 `__class__`+敌意 `.exceptions` 组合按存储判定；
存储元组赋值改写被 AttributeError 拒绝；`__class__`
真赋值改型被 TypeError 拒绝；2000 深×50 宽组 False
0.243s。未初始化组构造被 TypeError 拒绝（探针原项
无效已替换，非代码失败）。

## 3. 独立复跑（隔离 worktree /tmp/r46_post，主树 .venv）

```
定向 round43+44+45+P3-a+46：105 passed in 1.50s，exit 0
全量 tests validation -q：1065 passed in 969.82s，exit 0
（real 16m10.483s；1039 基线+新增 26=1065，与开发及
并发审计 3cffe46 的 1065 passed 969.90s 一致）
```

全量通过只证明工程回归无破坏，不证明策略盈利、不
证明真实环境可用。

## 4. manifest / holdout / 滑点 / P8（独立复算，只读）

- manifest55：隔离 worktree `build_manifest()` 只读
  复算 55 文件，序列化 SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  与 EXPECTED_MANIFEST_SHA256 及落盘
  FROZEN_SHA256.json 逐字节一致，drift={}；
  holdout_integrity.py 不在冻结 55 内。
- holdout 只计数（权威目录、today_et=20261231、未
  fetch、未看表现）：status 1/13，
  counted=['20261229']，performance_looked_at=False，
  NOT_EVALUATED_ACCUMULATION_ONLY。OOS 未评估。
- 滑点双池 REAL/PAPER_DEMO 均 n=0、
  INSUFFICIENT_DATA；P8 BLOCKED_HUMAN，human_label
  100 行全空 0/100；真实环境五项 NOT VERIFIED；
  L1-L12 PASS6/PARTIAL6/FAIL0 不变（diff 未触各层）；
  NOT DEPLOYABLE 维持。

## 5. P0-P3

- P0/P1/P2：无。
- 第45轮审计 P3×2：**关闭**（探针 pre 28/55 →
  post 55/55 对应项全过，反向伪装不吞中断、identity
  传播、计数不变实证）。
- 并发审计 3cffe46 新增 P3×1 复核属实：
  `_PROPAGATE_EXCEPTIONS`（holdout_integrity.py:53）
  现仅被 docstring（:90）引用，身份扫描硬编码
  KI/SE/GE——改常量不改变判定，未来编辑漂移陷阱，
  零行为影响、fail-closed 方向不变、不阻塞 PASS、
  不推进任何门。建议下轮扫描遍历该常量或删常量
  明文唯一权威。
- 本复核无再新增 P3。既有残余不变（非本轮新增，
  披露属实）：`_as_label_list`/标签 repr/
  fetched_times isinstance 等其他路径 BaseException
  传播；get 仅对其他戳抛错且零行不检出；入口预检
  调用调用方 get/迭代副作用面明文接受；int 键/
  >4096 键整份 malformed（fail-closed）。

## 6. 四脏文件 sha256（开始/结束一致，未碰未提交）

- NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950
