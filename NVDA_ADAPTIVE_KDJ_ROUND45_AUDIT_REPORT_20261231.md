# NVDA Adaptive KDJ 第45轮独立审计报告（2026-12-31，北京时间）

结论：**PASS（仅第45轮范围）**。无 P0/P1/P2；新增 P3×2
（均为 fail-closed 披露级，见下）。NOT DEPLOYABLE。

审计对象：开发 commit f593bc3，基线 f5954fa。审计方与开发方
独立：只读审计 + 本报告，不改生产代码；严格隔离，未碰
NVDA V2/四版本/formal executor/supervisor/systemd/正式 DB，
不连券商、不下单、不付费。审计期间主树出现并发的未提交
改动（validation/holdout_integrity.py 修改 +
tests/test_round45_p3a_fetched_disclosure.py 新增，非本审计
所为）；本审计全部验证基于 commit f593bc3 的隔离 worktree，
提交只含审计报告+队列/状态/日报，不带入上述并发改动。

## 1. diff 逐行审（f5954fa..f593bc3）

只改声称的 6 文件：AUTONOMOUS_DEVELOPMENT_STATUS.md、
AUTONOMOUS_PIPELINE_QUEUE.md、DAILY_REPORT_20261231.md、
NVDA_ADAPTIVE_KDJ_ROUND45_DEVELOPMENT_REPORT_20261231.md（新增）、
tests/test_round45_baseexception_fetched.py（新增，44 项
collect 核实）、validation/holdout_integrity.py（唯一生产代码）。

生产改动逐行核实：

- 新增 `_PROPAGATE_EXCEPTIONS=(KeyboardInterrupt, SystemExit,
  GeneratorExit)` 与 `_must_propagate()`：三件套（含子类，
  isinstance）或含三件套的 BaseExceptionGroup（递归）为 True。
- 入口 `isinstance(fetched, Mapping)` 包入 try/except
  BaseException：三件套传播，其余（含自定义 BaseException、
  普通 Exception）标 malformed。注：修复前此处连普通
  RuntimeError（敌意 `__class__` 属性抛）也未结构化，本轮
  一并修复，探针证实。
- 入口预检 `fetched.get(CUTOFF)` + 键迭代扫描改
  except BaseException，同上分流；副作用披露注释属实
  （探针实测零行确调用 get('20261228')+迭代，见 §2）。
- 逐行 `fetched.get(stamp)` 改 except BaseException，同上
  分流；malformed 后 `fetched={}` 丢弃（不再调用调用方
  get）、清除先前行 `fetched_not_accumulated` 披露，
  整表 = fetched=None 表 + fetched_malformed 标记。
- fetched=None 先归一为 {}（round41 既有），故 else 分支
  预检对 None 是空 dict 预检，正常 None 不误标（探针证实）。

占位/假实现/未来函数：无。隔离/密钥扫描：diff 中无密钥/
token/密码、无券商/executor/systemd 引用（仅报告文字提及
隔离声明）；测试文件 `pass` 仅为异常类定义。fetched 仍为
披露专用，计数路径不依赖 fetched，无门推进路径。

## 2. 独立探针（/tmp/probe45_audit.py，不入仓）

隔离 worktree 分别对 f5954fa（修复前）与 f593bc3（修复后）
运行同一探针（主树 .venv 解释器，cwd=worktree，
模块路径打印核实为各 worktree 的
validation/holdout_integrity.py）。期望=开发声称的修复后
行为；结构化判定要求 fetched_malformed=True、计数/
counted_days 与 fetched=None 一致、整表 rows 与
fetched=None 逐行相等。

主矩阵 69 项：零行（today 20261220）/有行（20261231）×
get/迭代/键 eq（哈希与 CUTOFF 碰撞）× 自定义
BaseException/RuntimeError/KeyboardInterrupt/SystemExit/
GeneratorExit（30）；逐行 get（仅 20261230 抛）/逐行 eq
（哈希与 20261230 碰撞）× 同五类（10）；异常组：纯自定义
组结构化、含 KI 组传播、嵌套组含 SE 传播、嵌套纯自定义
结构化、ExceptionGroup(RuntimeError) 结构化、嵌套
GeneratorExit 子类传播、逐行纯自定义组结构化+清除（7）；
三件套子类入口+逐行传播（6）；isinstance(Mapping) 敌意
`__class__` 属性抛五类 + `__class__` 伪装 dict 无 get +
Mapping 子类 get 属性抛 Custom/KI（8）；逐行 malformed 后
不再调用调用方 get（调用序列实测
['20261228','20261228','20261229','20261230']，无
20261231）、完整日（20261229 落盘 390 标签）计数=1 在
敌意 fetched 下不变且整表=fetched=None、正常 fetched/
None 不变（3）；生成器迭代中途抛 Custom/GeneratorExit/
KeyboardInterrupt（3）；零行预检副作用实测调用
get(CUTOFF)+迭代（1）；`_must_propagate` 直测嵌套/子类（1）。

结果：**修复前 50/69，修复后 69/69**。修复前 19 项失败
均为预期内：自定义 BaseException 在入口/逐行/异常组/
isinstance/get 属性/生成器迭代处向上传播未结构化（15），
逐行普通异常先前行披露未清除（1，rows≠fetched=None），
isinstance 处普通 RuntimeError 未结构化（1），及由此连带
的 no-further-get/完整日两项与 `_must_propagate` 不存在。
修复后三件套及子类、含三件套异常组（含嵌套）全部原样
传播，无一被吞；自定义 BaseException 与普通异常全部
结构化且计数不变。

残余核实组 5 项（期望=开发披露的残余行为）：修复前/后
均 5/5——`_as_label_list` 等其他路径仍传播 BaseException
属实：fetched_times 迭代抛 Custom/KeyboardInterrupt 传播、
抛 RuntimeError 结构化为 []；标签 `__repr__` 抛 Custom
传播；fetched_times 的 isinstance `__class__` 抛 Custom
传播。开发「不在本轮范围、未声称已处理」披露真实。

攻击组 4 项：1/4。KeyboardInterrupt 子类 `__class__`
伪装 dict 仍传播（isinstance 先查真实类型，未被吞）；
其余 3 项为新增 P3（见 §5）。

## 3. 全量独立复跑

隔离 worktree /tmp/wt45_post（f593bc3，无 .venv，用主树
.venv 解释器，PYTHONPATH=/tmp/wt45_post，cwd=worktree，
导入代码为 worktree 代码，探针模块路径已核实）：

```
PYTHONPATH=/tmp/wt45_post <主树>/.venv/bin/python -m pytest tests validation -q
1024 passed in 805.78s (0:13:25)，exit 0（real 13m26.5s）
```

与开发声称 1024 passed 一致（980 基线 + 新增 44）。

## 4. manifest / holdout / 其余门（独立复算，只读）

- manifest55：隔离 worktree `build_manifest()` 只读复算
  55 文件，SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  与 EXPECTED 常量及落盘 FROZEN_SHA256.json 逐字节一致，
  drift={}；holdout_integrity.py 不在冻结 55 内。
- holdout 只计数（权威目录、today_et=20261231、未 fetch、
  未看表现）：status 1/13，counted=['20261229']，
  performance_looked_at=False。
- 滑点双池 REAL/PAPER_DEMO 均 n=0、INSUFFICIENT_DATA；
  P8 BLOCKED_HUMAN，human_label 0/100（模板 100 行全空）；
  真实环境五项 NOT VERIFIED（文档口径核对，未执行）。
- NOT DEPLOYABLE 维持；单日/回测不证明盈利，滑点 n=0
  不得引用为已校准。

## 5. 新增 P3（无 P0/P1/P2）

- P3-a：`_must_propagate` 本身可抛未结构化异常。深嵌套
  BaseExceptionGroup（3000 层）触发 RecursionError 向上传播；
  BaseExceptionGroup 子类 `.exceptions` 属性抛自定义
  BaseException 时该异常向上传播。均 fail-closed（不标
  malformed、不推进门、计数不被污染），但披露不结构化，
  与本轮目标同类，建议下轮迭代式遍历+守卫 .exceptions 访问。
- P3-b：自定义 BaseException 以 `__class__` 伪装
  KeyboardInterrupt 时 isinstance 误判为三件套、过度传播
  未结构化。fail-closed；反向伪装（真 KI 伪装 dict）已验
  仍传播，不存在吞中断问题。

既有残余（非本轮新增，披露属实）：`_as_label_list`/标签
repr/fetched_times isinstance 等其他路径 BaseException
传播（§2 残余组）；get 仅对其他戳抛错且零行不检出；
int 键/>4096 键 fetched 披露过标（第44轮 P3，fail-closed）；
入口预检副作用面（实际调用调用方 get/迭代）已明文接受。

## 6. 四脏文件 sha256（开始/结束一致，未提交/未删除/未修改）

- NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950
