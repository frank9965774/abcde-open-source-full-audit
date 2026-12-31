# NVDA Adaptive KDJ 第46轮独立审计报告（2026-12-31，北京时间）

结论：**PASS（仅第46轮范围）**。无 P0/P1/P2；第45轮审计
新增 P3×2 **均已关闭**；新增 P3×1（维护性，零行为影响，
见 §5）。NOT DEPLOYABLE。

审计对象：开发 commit 3fe0610，基线 03f62e9。审计方与开发方
独立：自写探针、隔离 worktree 复跑，不改生产代码；严格
隔离，未连接 NVDA V2/V3.6/四版本/formal executor/
supervisor/systemd/正式 DB，不连券商、不下单、不付费。
Raw 上传留主协调，本审计未上传。

## 1. diff 逐行审（03f62e9..3fe0610）

只改声称的 6 文件：AUTONOMOUS_DEVELOPMENT_STATUS.md、
AUTONOMOUS_PIPELINE_QUEUE.md、DAILY_REPORT_20261231.md、
NVDA_ADAPTIVE_KDJ_ROUND46_DEVELOPMENT_REPORT_20261231.md
（新增）、tests/test_round46_must_propagate.py（新增，13 个
测试函数参数化 collect 26 项核实）、
validation/holdout_integrity.py（唯一生产代码）。

生产改动逐行核实：`_must_propagate` 由 isinstance+递归改为
真实类型判定、零调用方代码运行——

- `type.__mro__` 描述符本身读取 `type(cur)` 的 MRO 后身份
  扫描（`is`，不用 `in`/==）：伪装或敌意抛错的 `__class__`
  属性、敌意 metaclass `__mro__`/`__bases__`/`__eq__` 均不
  运行；伪装三件套判 False（结构化），真三件套/子类伪装
  dict 判 True（不吞中断）。
- `BaseExceptionGroup.exceptions` 描述符本身读存储元组：
  子类 `.exceptions` 属性（抛错或谎报含/不含三件套）不
  运行、不是权威，存储内容决定；`__class__` 伪装组不是
  真组、声称内容忽略；真组伪装 dict 仍按存储判定。
- 迭代遍历 + visited-id 集：深度不受递归上限约束，共享
  子组 DAG 每 distinct 组只展开一次。id 复用不成立：所有
  子组自根异常（调用方持有）经存储元组可达，遍历期间
  全部存活。栈内存与存储条目数线性，无指数面。
- 描述符读取失败分支：MRO 读失败 fail-closed 返回 True
  （宁过度传播不吞中断，真实 type 不可达）；存储元组读
  失败按无内容（未初始化组——审计实测正常构造被
  TypeError 拒绝、不可达，其中不可能存有三件套成员）。
- 三处调用点（入口 isinstance、入口预检、逐行 get）未改，
  语义不变：真三件套原样传播（同一对象），其余结构化
  fetched_malformed、计数与 fetched=None 完全一致、不
  推进门。fetched 仍为披露专用。

占位/假实现/未来函数：无。密钥/隔离扫描：diff 无密钥/
token/密码、无券商/executor/systemd 代码引用（仅报告
文字隔离声明命中 1 行）。

## 2. 独立探针（/tmp/probe46_audit.py，不入仓）

隔离 worktree 分别对 03f62e9（修复前）与 3fe0610（修复后）
运行同一自写探针（主树 .venv Python 3.13.18，模块路径
打印核实为各 worktree）。期望=开发声称修复后行为；结构化
判定要求 fetched_malformed=True、rows 与 fetched=None
逐行相等、完整日计数不变；传播判定要求同一对象 identity。

矩阵 62 项：直测——自定义/RuntimeError False、三件套及
子类/多继承 KI True、伪装 KI/SE/GE False、真 KI/SE 伪装
dict/str True、敌意 `__class__` 抛自定义/KI 不运行、真 KI
敌意 `__class__` True、敌意 metaclass
`__mro__`/`__bases__`/`__eq__`（武装后触发）自定义 False/
KI True 且不运行、敌意实例/组 `__getattribute__`（武装后
抛自定义/KI）按存储判定且不运行、ExceptionGroup/BEG
自定义 False、含 KI/嵌套 SE True、伪装组 False、真组伪装
dict 存 KI True/存自定义 False、组子类 `.exceptions` 抛
自定义/抛 KI/谎报含 KI/谎报空 均按存储判定且属性不运行、
5000 深嵌套自定义 False/KI True/伪装 KI 叶 False/SE True、
宽组 10000 自定义 False/KI 在末 True、共享子组 DAG 深度
40 自定义 False/KI True（<0.001s）、未初始化组构造拒绝、
ExceptionGroup 绕过构造存 KI 被 TypeError 拒绝、非异常
存储被 ValueError 拒绝、KI 类对象（非实例）叶 False、
非异常输入（None/int/str/dict/list/KI 类）False、组+KI
多继承 True；build_table 集成——入口伪装 KI/3000 深自
定义组/敌意组结构化且完整日（20261229 390 标签落盘）
计数=1 不变、3000 深 KI 组/敌意组存 KI/真 KI 伪装 dict
原样传播同一对象、零行伪装 SE 结构化、逐行伪装 GE/深
自定义组结构化且先前行披露清除、逐行深 SE 组传播同一
对象、入口 isinstance `__class__` 抛伪装 KI/深自定义组
结构化/抛真 KI 传播、正常 fetched/None 不变。

结果：**修复前 33/62，修复后 62/62**。修复前 29 项失败
均为预期内：第45轮 P3-a（深嵌套 RecursionError 直测 4+
集成 4、敌意 `.exceptions` 抛/谎报 4+集成 2）、P3-b
（伪装三件套过度传播 3+集成 3、伪装组 AttributeError 1）、
及审计新增角度同类面（敌意 `__class__` 抛传播 2、敌意
`__getattribute__` 实例/组传播 3、DAG 深度 40 指数爆炸
>10s 超时 1、深 KI/SE 组被 RecursionError 替换未原样
传播 2、入口 isinstance 深组 1 等）。修复后全部关闭，
真三件套（含子类、多继承、组内、深嵌套、敌意属性掩护）
无一被吞、传播同一对象；其余全部结构化且计数不变。

攻击补充（修复后）：`__class__` 真赋值与 `__bases__` 改写
在自定义↔KI 间均被布局差异 TypeError 拒绝，不存在把真
KI 改型为自定义后被结构化的路径；存储元组不可构造环/
自引用（构造校验实测拒绝非异常与 EG 存 KI）。

## 3. 全量独立复跑

隔离 worktree /tmp/wt46_post（3fe0610，无 .venv，用主树
.venv 解释器，PYTHONPATH=/tmp/wt46_post，cwd=worktree）：

```
定向 round43+44+45+P3-a+46：105 passed in 0.67s，exit 0
全量 tests validation -q：1065 passed in 969.90s，exit 0
（real 16m10.6s；与开发声称 1065 一致，1039 基线+新增 26）
```

## 4. manifest / L1-L12 / holdout / 其余门（独立复算，只读）

- manifest55：隔离 worktree `build_manifest()` 只读复算
  55 文件，序列化 SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  与 EXPECTED_MANIFEST_SHA256 及落盘 FROZEN_SHA256.json
  逐字节一致，drift={}；holdout_integrity.py 不在冻结
  55 内（复核属实）。
- L1-L12：本轮 diff 未触各层代码，PASS 6（L2/L3/L7/L9/
  L10/L12）/PARTIAL 6（L1/L4/L5/L6/L8/L11）/FAIL 0 不变，
  与开发报告一致；工程 PASS 不等于策略可部署。
- holdout 只计数（权威目录、today_et=20261231、未 fetch、
  未看表现）：status 1/13，counted=['20261229']，
  performance_looked_at=False，NOT_EVALUATED_ACCUMULATION_ONLY。
- 滑点双池 REAL/PAPER_DEMO 均 n=0、INSUFFICIENT_DATA
  （slippage_calibration_results.json 复核）；P8
  BLOCKED_HUMAN，human_label 100 行全空（0/100 复核）；
  真实环境五项 NOT VERIFIED（文档口径核对，未执行）。
- NOT DEPLOYABLE 维持；全量通过只证明工程回归无破坏，
  不证明策略盈利、不证明真实环境可用。

## 5. P0-P3

- P0/P1/P2：无。
- 第45轮审计 P3×2：**关闭**（探针 33/62→62/62 含原
  P3-a 深嵌套/敌意 `.exceptions`、P3-b `__class__` 伪装
  KI 全部对应项；反向伪装不吞中断、identity 传播、计数
  不变均实证）。
- 新增 P3×1（维护性，零行为影响）：`_PROPAGATE_EXCEPTIONS`
  常量现仅被 docstring 引用，身份扫描硬编码三件套——改
  常量不改变判定，存在未来编辑漂移陷阱。建议下轮或让
  扫描遍历该常量、或删除常量并在注释中明文三件套为
  唯一权威。不阻塞本轮 PASS。
- 既有残余（非本轮新增，披露属实，审计抽验 1 项）：
  `_as_label_list`/标签 repr/fetched_times isinstance 等
  其他路径 BaseException 仍传播（fetched_times 迭代抛
  自定义 BaseException 实测传播，与开发披露一致）；get
  仅对其他戳抛错且零行不检出；入口预检调用调用方
  get/迭代副作用面明文接受；int 键/>4096 键整份
  malformed（第45轮定版规则，fail-closed）。本轮新语义
  明文属实：子类 `.exceptions` 属性与伪装 `__class__`
  不是权威，存储元组与真实类型决定，敌意属性不运行
  故其抛出的三件套从未发生、不被传播。

## 6. 四脏文件 sha256（开始/结束一致，未提交/未删除/未修改）

- NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950
