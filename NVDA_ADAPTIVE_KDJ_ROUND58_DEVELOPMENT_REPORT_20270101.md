# NVDA Adaptive KDJ 第58轮开发报告（2027-01-01，北京时间）

开发方报告，待独立审计，不自称 PASS。起始基线 HEAD
`03cb4b7`（Round57 审计 PASS conditional，新 P3×1 +
已披露锚点投毒残余 P3）；本轮运行期间 HEAD 并发前进至
`8d6e89a`（Round57 formal supplement 开发 `8ae908e` +
审计 PASS conditional，未触碰本轮两文件），本轮提交叠加
其上，全量测试数含其新增 5 项。隔离：只改本项目；未碰 V2/四版本/formal
executor/supervisor/systemd/正式 DB；未连券商、未下单、
未真钱、未付费、未改账户权限、未买 API；未读 holdout
表现（只计数 2/13，未调参）；未跑真实 H1-H4/claim；
P8 人工标签 0/100 BLOCKED_HUMAN；真实滑点 n=0
INSUFFICIENT_DATA；**NOT DEPLOYABLE**。脏文件未碰未提交
（ALL.txt 已修改 + 3 untracked，与基线一致）。未上传
GitHub Raw、未更新队列/状态/日报（主协调做）。

## 结论（开发方）

Round57 新 P3 未具名残余拼写全部真实覆盖列明（不再留
未具名残余，实际闭包实测仍干净）；锚点投毒 3-of-4 残余
已收紧关闭其主要情形（精确仿射复制、≥41 不同收盘价
时投毒需 ≥40 行编辑，超出冻结 90% 预算；窄幅情形由
modal-value 锚点把每值投毒成本升至 floor(n/2)+1），
剩余残余精确具名（见下）。冻结项未动：90% 匹配、
≥300 根重叠、比值窗口 2bp、仿射容差 2 分钱、正弦
13 天 78 对 5.0s 性能上限、RF_low 预注册/阈值/TP/SL。
研究面无新选优：RF_low 无稳定优势，本轮未改（退役/
冻结状态以并发 formal supplement 记录为准）。

## P3-B 动态导入未具名残余（corecap/round52.py）

修复前探针复现审计 6 组拼写全部返回 `[]`。现全部覆盖
列明，另覆盖同族变体：

- `__call__` 取回：`im.__call__('socket')`、
  `getattr(im,'__call__')`、`im.__getattribute__
  ('__call__')`、绑定名 `f=im.__call__`、容器存取
  `box[0].__call__`。
- `operator.call`：`operator.call(im,'socket')`、模块
  别名 `<obj>.call(...)`（保守 any-object，与
  operator.getitem 同口径）、`from operator import
  call [as x]`/star import、别名/容器存取、
  `getattr(operator,'call')(im,'socket')`；调用点判定
  区分动态 callable 为第一参数、导入目标为第二参数。
- dict 推导式：`{k:v for k,v in [('f',im)]}` 下标/绑定
  名/`.get` 三形式（推导式目标位置绑定修复：v 绑第二
  元素而非整对；字面量对时键感知槽位，`d['g']` 不误报
  im）；同族 `d.items()`/`enumerate` 迭代、list 推导式
  元组元素 `[(k,v) for k,v in pairs][0][1]`、位置元素
  `[v for k,v in pairs][0]`。
- type 实例直用：`type('C',(),{'f':im})().f`、绑定实例
  `c=type(...)(); c.f`、getattr 形式（object_attr_slots
  解包实例化调用）。
- enumerate/zip 容器化：`list/tuple(enumerate([im]))
  [0][1]`、`list(zip([im]))[0][0]`、绑定名形式；合成
  元组节点缓存保证 fixpoint 收敛、保留元素 eval scope；
  由此 `dict(zip(...))`/`dict(enumerate(...))` 构造亦
  可列明（原 out-of-scope 具名项已移入覆盖清单）。
- popitem 下标：`d.popitem()[1]`、绑定后下标
  `p=d.popitem(); p[1]`、`operator.getitem(d.popitem(),1)`；
  同族 `list(d.items())[0][1]`、`list(d.values())[0]`。

整类具名 out-of-scope（写入代码披露，未声称全覆盖）：
eval/exec/compile、计算名 getattr/setattr、
`__builtins__`/globals/locals/vars/`__dict__` 下标、
functools.partial、operator.attrgetter/itemgetter、
覆盖清单外的容器构造/变换函数族（map/filter、
itertools 变换、functools.reduce、heapq、
random.choice/sample、collections.OrderedDict/
defaultdict/Counter 构造、weakref.ref wrapper、
type()/SimpleNamespace 外的类工厂如 make_dataclass/
namedtuple、type() 类的子类实例化）、函数返回值/生成器、
无动态默认值的形参传入、跨模块属性传递、match 类属性
模式、重排/删除变异下标效应、描述符/元类
`__getattr__`、monkeypatch、
spec_from_file_location/exec_module。审计原「已披露整类
out-of-scope」例（OrderedDict 等、weakref、切片赋值、
lambda/def 默认容器返回值）与披露一致，定向测试含
OrderedDict/weakref 不列明守卫。

真实闭包复跑：14 文件，`banned=[]`、`dynamic={}`
（实测，闭包分析约 3.5s，基线审计约 2.7s，覆盖扩展
代价如实记录）。遮蔽/误报守卫保持：形参遮蔽 im/call、
`operator.call(len,...)`、dict-comp 键感知不误报、
lambda 的 `__call__` 均不列明，定向测试覆盖。

## 锚点投毒残余（experiments/round51_oos/evaluator.py）

修复前探针复现：随机游走日镜像改动 4 个分位锚点中的
3 个（仅 3 行）pair=None，改动 2 个拒绝 388/390。

收紧方案（不改冻结阈值）：仿射候选线在原 4 分位锚点
之外增加扩展锚点集，两种形态按投毒成本选择：

1. **41 不同收盘价锚点**：重叠窗内 ≥41 个不同 A 收盘
   价时，取 41 个两两不同 A 收盘价位置（不同值分位
   展开、首次出现位置）。≥90% 仿射复制非内点至多
   39 行（overlap≤390），41 锚点必留 ≥2 个干净锚点，
   其配对给出精确候选线；投毒全部候选对需 ≥40 行
   编辑，超出冻结 90% 预算。实测：3-of-4 投毒镜像
   拒绝 387/390 affine；投毒 41 锚点中的 39 个仍拒绝
   351/390（39/40 冻结边界保持）；投毒 40 个放行
   （>10% 编辑既有披露残余）。
2. **modal-value 锚点**：每不同 A 收盘价取其对齐行 B
   收盘众数（并列众数至多 4 个、众数计数至少半组时）。
   投毒/排除一值的锚点需编辑 floor(n/2)+1 行；选子集
   使最小 k-1 个投毒成本之和超过 miss 预算时保证
   ≥2 个干净 modal 锚点（点数 ≤41 时优先，窄幅/小步长
   重复收盘情形）。实测：窄幅跨度 20 分钱镜像（<41
   不同收盘）3-of-4 投毒拒绝 affine；斜率 2 缩放复制
   3-of-4 投毒拒绝。

性能守卫（精确必要条件，非启发式）：仿射内点在同一
A 收盘处 B 值落在 4 分窗口内，故每 A 收盘最大 4 分
窗口 B 计数之和须达内点数；stride-3 采样上须达
sample_n−miss_budget。低于此扩展锚点不可能拒绝、跳过
（小步长 distinct 日 lag 筛选平凡通过时保持便宜）。
扩展线始终用冻结 90% miss 预算早停，诊断模式 sub-90%
仿射份额仍为下界（已披露）。实测无误拒：正弦 13 天
78 对约 0.54s（冻结 5.0s 内）、随机游走 13 天、$300
小步长 distinct 13 天约 2.9s、平坦 vs 正弦均 pair=None；
平坦 vs 平坦异价位仍拒绝。

残余精确具名（代码披露同步更新，不假装已关闭）：
(a) 不同收盘价 <41 且 modal 投毒成本（所有值中最小
V-1 个 floor(n/2)+1 之和）≤39 的偏斜计数情形（如大量
单例收盘；主导值情形 modal-delta 可能仍拒绝）；
(b) 分币取整（非精确）仿射复制，编辑命中除两个 A 值
接近的锚点外全部锚点，幸存配对线外推取整误差超
2 分容差；(c) 既有残余不变：改动 >10% 行、变换+重排
组合、时变/非线性变换、低唯一行乱序复制、斜率恰 0。
协调信任边界内，残余等级 P3。

## 改动文件

- `corecap/round52.py`（动态导入覆盖 + 披露更新）
- `experiments/round51_oos/evaluator.py`（扩展锚点 +
  集中度筛选 + 披露更新；新增常量
  NEAR_DUP_AFFINE_ANCHOR_COUNT=41）
- `tests/test_round58.py`（新增定向测试 53 项）
- 本报告

## 测试 / manifest / 隔离

- 定向 `tests/test_round58.py`：53 passed in 8.13s。
- 相关回归 test_round51/52/53/54/54_supplement/55/56/57
  + validation/test_holdout_evaluator：357 passed in
  161.09s exit 0。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  **1554 passed in 810.05s exit 0**（tests 944 +
  validation 610；含本轮新增定向 53 项与并发 formal
  supplement 新增 5 项，基线 `03cb4b7` 为 1496）。
- manifest55：FROZEN_SHA256.json sha256 f77b7b1c…，
  55 文件归一化复算 drift={}（本轮改动文件均不在冻结
  清单内，无需重冻结，REGISTRY/矩阵 SHA 未动；定向
  测试核对）。
- 历史 artifact sha 不变：round55 results 620b8919…、
  round54 supplement 34d5da44…、round56 results
  0be8ae4f…（定向测试核对）。
- 真实 CLAIM/results 不存在，claim_status=NO_CLAIM。
- 密钥/隔离扫描：本轮 diff 无密钥/Token/密码命中、
  无 TODO/FIXME/placeholder 新增、无 V2/四版本/券商/
  订单/systemd 代码；改动文件均在十二层范围内。
- holdout 2/13 只计数（未读表现、未调参），P8 人工
  标签 0/100 BLOCKED_HUMAN，真实滑点 n=0
  INSUFFICIENT_DATA，官方 NYSE 日历核对、26 完整日、
  显式授权均未完成。**NOT DEPLOYABLE** 不变。

## 未完成 / 残余具名

- RF_low 研究面本轮未动（预注册/阈值/TP/SL 未改；
  不宣称盈利，单日/旧 20 天回测不证明盈利，滑点/
  手续费真实口径 NOT VERIFIED）；其退役/冻结状态以
  并发 formal supplement 记录为准，本轮未改。
- 近重复残余见上 (a)(b)(c)，均已具名，协调信任边界内。
- 动态导入 out-of-scope 家族见上，未声称全覆盖。
- P8 人工盲标 0/100 BLOCKED_HUMAN、真实滑点 n=0、
  holdout 2/13、官方日历/26 完整日/显式授权未完成。
- Raw 上传待主协调；本报告待独立审计，不自称 PASS。
