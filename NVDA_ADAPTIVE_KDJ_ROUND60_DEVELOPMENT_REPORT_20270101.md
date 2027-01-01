# NVDA Adaptive KDJ Round60 开发报告（2027-01-01 北京时间）

基线：`de76c39`（Round59 审计 PASS conditional，审计 commit
`79d0921`；其间 Round58 formal supplement 开发 `891a2ce`
与审计 `9e4e202` 已提交，本轮在其上续作，未覆盖其文件）。本轮处置 Round59 独立审计
新 P3×1 未具名残余四族。开发方不自称审计 PASS，待独立审计。
系统仍 **NOT DEPLOYABLE**。

## 四族处置（全部覆盖列明，动态导入拼写列入 dynamic 清单）

改动仅 `corecap/round52.py` 的 `_dynamic_import_calls`
静态扫描器（无新增 import、无交易逻辑），新增
`tests/test_round60.py`（51 例：35 列明 + 13 误报守卫 +
披露/闭包/manifest 3 例）。

1. walrus 绑定 opcall 表达式直接调用：
   `(c := operator.call)(im, 'socket')`、
   `(c := operator.__getattribute__('call'))(...)`、
   `(c := getattr(operator, 'call'))(...)`、walrus opcall
   入容器取用、IfExp/BoolOp 包裹、walrus opcall 结果作
   装饰器（列 `<non-constant>`；裸 `@operator.call` 仍不
   列明，与历轮守卫一致）均列明。实现：分支值节点
   （NamedExpr/IfExp/BoolOp/Starred）展开后判定
   opcall/getattr/__getattribute__ 表达式。
2. 对象属性内嵌对象 `box[0].f.g`：namespace 嵌
   namespace、type 嵌 type、三层嵌套、绑定中间属性
   `x = box[0].f; x.g`、`getattr(box[0].f, 'g')` /
   `getattr(box[0], 'f').g`、dict 容器内嵌、嵌套槽位
   存 opcall、嵌套属性作装饰器均列明。键感知成立：
   缺失嵌套属性不列明、已知嵌套属性抑制 getattr
   默认值、参数遮蔽外层容器不误报。
3. 双层 `__getattribute__` 常量名链：
   `operator.__getattribute__('__getattribute__')
   ('call')(im, 'socket')`、builtins 同族、容器实例
   `box[0].__getattribute__('__getattribute__')('f')`
   （对基对象槽位键感知）、绑定/容器存/属性绑定的
   `__getattribute__` 方法、`getattr(operator,
   '__getattribute__')('call')`、三层链、链取
   `'getattr'` 均列明。
4. 星号嵌套推导 + args 重绑定首绑形状：
   `operator.call(*[y for x in [[im, 'socket']]
   for y in x])` 及绑定变量/genexp/元组目标/三重嵌套
   形式列明（后层生成器迭代前层目标时以其候选节点
   替换，替换克隆 identity 保持，见下）；
   `args = [len, 'x']; args = [im, 'socket'];
   operator.call(*args)` 不再只取首绑形状：多节点槽位
   使位置歧义，两绑字符串常量混合时列
   `<non-constant>`，反向重绑同样列明，与 docstring
   “同作用域重绑定保守列明、顺序无关”披露一致；
   单绑且 dyn 不在可调用位仍不误报。

## 续作中发现并修复的收敛缺陷（上一轮超时中断根因）

接续审查时定向测试在闭包用例 OOM 被杀（48 点后无汇总，
与协调方观察一致）：新代码扫描实际闭包文件
`experiments/round51_oos/evaluator.py` 时 fixpoint 不
收敛——合成 pair（items/zip/enumerate）被反馈进 dict
槽位后又被 `items()` 再次包裹，铸造深度无限增长的
`Tuple(None, Tuple(None, ...))`，槽位列表无界增长。
修复（均在 round52.py 内，语义保守方向不变）：

- `items()` 条目排除 ANY_ELEM 槽位与合成 pair 节点
  （合成 pair 作为 dict 值只源于扫描器自身近似反馈；
  原始元组值不受影响）；
- 推导替换克隆 identity 保持（无替换子树返回原节点，
  两处克隆点均改），不再铸造互异的 Constant 等叶子；
- `add_slot` 对同值 Constant 去重。

修复后 evaluator.py 单文件扫描 0.38s、round52.py
6.56s，结果均 `[]`；新增收敛回归用例 1 例（计入
13 误报守卫）。此缺陷为扫描器性能/收敛问题，不涉及
交易逻辑；但若不修复，闭包证据无法产出，故属本轮
必需修复，已如实披露，待独立审计复核。

## 验证数字

- 定向 `tests/test_round60.py`：**51 passed in
  11.65s**。
- 回归 `tests/test_round57.py tests/test_round58.py
  tests/test_round59.py tests/test_round60.py`：
  **238 passed in 47.08s**（round60 为 50 例时；
  误报守卫遮蔽/键感知/已知属性不回归）。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  **1670 passed in 1234.39s exit 0**（首次全量在约
  65% 时因运行时重启中断、无失败显示，完整重跑得
  此数；含 Round58 formal supplement 新增测试）。
- 实际闭包重算（7 入口）：14 文件，`banned=[]`、
  `dynamic={}`（定向闭包用例通过）。
- manifest：55 文件，`FROZEN_SHA256.json` sha256 前缀
  `f77b7b1c`，逐文件 normalized sha256 复算 drift={}；
  改动文件不在冻结清单；冻结阈值 0.90/300 不变。
- 隔离/密钥扫描：diff 对 api_key/secret/password/
  longbridge/broker/systemd 无命中，无新增 import，
  无占位假实现；静态扫描器改动不涉未来函数。
  脏文件 `NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 与 3 个
  未跟踪文件未触碰、未提交。

## 残余具名披露（不宣称全覆盖）

docstring 已更新 Round60 覆盖清单，并保留整类
out-of-scope 具名披露：eval/exec/compile、计算名
getattr（如 `'__get'+'attribute__'` 拼写本轮探针
确认未列明，属已具名计算名类）、`__builtins__`/
globals/locals/vars/`__dict__` 下标、partial/
attrgetter/itemgetter、map/filter/itertools 变换、
OrderedDict/defaultdict/Counter/weakref、类工厂
（make_dataclass/namedtuple）与子类实例化、函数
返回值、match 类属性模式、原地重排/删除突变效应、
描述符/metaclass、monkeypatching、
spec_from_file_location/exec_module。原文：
“this listing does NOT claim to cover every
spelling”。额外探针 8 例（walrus opcall kwargs、
推导内嵌套对象、getattr 默认值取双层链、星号
dictcomp 值、元组 args 重绑、setattr 嵌套对象、
walrus 嵌套对象）均列明，计算名 1 例未列明且已
具名。

## 状态不变项

holdout 2/13 只计数、未读表现（本轮未再读）；
P8 BLOCKED_HUMAN 0/100；滑点 REAL/PAPER_DEMO n=0
INSUFFICIENT_DATA；RF_low RETIRED +
FROZEN_FAILED_BASELINE 未动；真实 CLAIM/results
不存在，NO_CLAIM；官方 NYSE 日历核对仍
NOT VERIFIED（沿历轮）；**NOT DEPLOYABLE**。
队列/状态/日报回填与 GitHub Raw 上传由协调方做，
本轮未改、未上传（Raw pending coordinator）。

待独立审计，不自称 PASS。
