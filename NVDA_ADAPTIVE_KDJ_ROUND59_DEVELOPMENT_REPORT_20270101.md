# NVDA Adaptive KDJ Round59 开发报告（2027-01-01 北京时间）

基线 HEAD 95f7207（Round58 审计 PASS conditional，开发
cf4b286）。本轮只处置 Round58 审计新 P3×1：动态导入未具名
残余 6 类拼写。待独立审计，**不自称 PASS**。严格隔离：
只改本项目 `corecap/round52.py` 与新增
`tests/test_round59.py`（另加本报告与队列/状态/日报回填）；
未接 V2/四版本/formal executor/supervisor/systemd/正式 DB；
未连券商、未下单、未付费；脏文件
`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 与未跟踪的
ROUND41_REAUDIT/BOOTSTRAP_EVIDENCE/
docs/label_replacement_record.md 未碰、未提交。

## 改动（corecap/round52.py `_dynamic_import_calls`）

6 类审计拼写全部优先覆盖列明（非 out-of-scope 披露）：

1. `operator.__getattribute__('call')(im, 'socket')`：
   `is_opcall_expr` 新增 `__getattribute__('call')` 识别
   （any-object 保守，与 `<obj>.call` 属性同口径），含绑定
   `c = operator.__getattribute__('call')`、容器存取、模块
   别名 `op.__getattribute__('call')`；同族
   `builtins.__getattribute__('getattr')` 取回 getattr 亦覆盖。
2. 容器存 type 实例 `box = [type('C', (), {'f': im})()];
   box[0].f('socket')`：新增 `object_attr_slots_multi`
   （直达构造、容器取值 `value_nodes`、绑定名/属性注册表
   `obj_slots_by_key`、walrus/IfExp/BoolOp 分支，带递归
   守卫）与 `register_obj_slots`（绑定、循环/解包目标、
   属性赋值、fixpoint 事件注册）。覆盖 dict/append/嵌套
   容器、绑定自容器 `c = box[0]; c.f`、循环目标、
   SimpleNamespace 容器、type 类本身入容器、
   `getattr(box[0], 'f')`、`box[0].__getattribute__('f')`，
   且键感知（`{'f': im, 'g': len}` 取 `g` 不误报）。
3. `operator.call(*[im, 'socket'])` 星号解包：新增
   `expanded_args` 展开已知形状星号参数（字面量、绑定
   容器 `*args`、元组、第二参数星号、首参星号后接目标），
   未知形状星号源（如 append 构建）以带最小位置的
   ambiguous 候选保守列明——已知非动态首参之后的
   ambiguous 动态元素不误报。`from operator import call`
   星号形式与动态 callable 本身 `im(*['socket'])` 目标
   命名一并覆盖。
4. `getattr(object(), 'x', im)('socket')` 默认值取回：
   常量名 getattr 默认值在 `is_dyn_expr`/`is_opcall_expr`/
   `is_getattr_expr` 三处覆盖，含绑定/容器形式与默认值为
   operator.call/getattr；已知 type()/namespace 属性持有
   非动态值时抑制默认值（键感知，
   `getattr(type('C', (), {'f': len})(), 'f', im)` 不误报）。
   计算名 getattr 仍具名 out-of-scope。
5. 嵌套 dict 推导 `d = {k: {k2: v2 for k2, v2 in
   [('f', im)]} for k in ['a']}; d['a']['f']`：推导值
   分支扩展到嵌套推导表达式，自由引用检查区分内层
   推导/lambda 绑定遮蔽外层目标；引用元组目标位置的
   推导值（如 `{k: v[0] for k, v in [('a', [im])]}`、
   `{k: v.f ...}`、内层迭代引用外层目标）以位置候选
   节点替换（缓存保证 fixpoint 槽位 identity 收敛，
   组合上限 16，候选作用域须与推导作用域一致）。
   含 list 推导嵌套、内层同名遮蔽、键感知守卫。
6. 装饰器 `@im`：收集函数/类装饰器表达式，动态
   callable 裸装饰（含 `@box[0]`、`@c.f`、类装饰器、
   调用式取回 `@getattr(object(), 'x', im)`）列明
   `<non-constant>`（被装饰对象为参数）；`@im('socket')`
   已是动态调用点，只列一次不重复。

代码 docstring 同步披露 Round59 覆盖清单；其余整类
out-of-scope 具名不变（eval/exec/compile、计算名
getattr/setattr、`__builtins__`/`globals()` 等、partial/
attrgetter/itemgetter、map/filter/itertools/reduce、
OrderedDict/defaultdict/Counter、weakref、类工厂、
子类实例化、函数返回值、match 类属性模式、描述符/
metaclass、monkeypatching 等），不声称覆盖每种拼写。

## 测试（原始结果）

- 定向 `tests/test_round59.py`：**58 passed in 6.26s**
  （37 例覆盖列明含 6 类审计拼写原文、17 例误报守卫、
  披露具名、实际闭包、manifest/冻结阈值）。
- 回归 `tests/test_round57.py tests/test_round58.py`：
  **130 passed in 38.37s**（遮蔽/同名非导入守卫不回归）。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  **1612 passed in 1005.65s (0:16:45) exit 0**
  （Round58 全量 1554 + 本轮定向 58）。
- 实际闭包复算（定向测试内）：14 文件
  `banned=[]`、`dynamic={}`。
- 自引用/循环容器形状探针终止正常（无 fixpoint 死循环）；
  diff 密钥/Token/V2/券商/systemd/TODO/placeholder
  扫描无命中。

## 残余与未验证项（如实保留）

- 动态导入：上述整类 out-of-scope 具名残余仍在，不声称
  全覆盖；锚点投毒已披露残余（偏斜计数 modal 成本
  ≤39、分币取整近锚点对、>10% 编辑/变换重排/非线性）
  本轮未动、未假装关闭。
- 冻结阈值不变：near-dup 90%/300 根/5s（定向测试断言
  0.90/300）；manifest 55 文件
  `FROZEN_SHA256.json` sha256 前缀 `f77b7b1c` 不变、
  drift={}（改动文件不在冻结清单，无需说明变化）。
- holdout 2/13 只计数、未读表现；真实 CLAIM/results
  不存在 NO_CLAIM；P8 人工 0/100 BLOCKED_HUMAN；
  滑点 n=0 INSUFFICIENT_DATA；官方 NYSE 日历核对
  NOT VERIFIED。
- RF_low 已 RETIRED+FROZEN_FAILED_BASELINE，本轮未优化、
  未复活、未改冻结参数。
- **NOT DEPLOYABLE**。Raw 上传由主协调审计后做，本轮
  未上传 GitHub。
