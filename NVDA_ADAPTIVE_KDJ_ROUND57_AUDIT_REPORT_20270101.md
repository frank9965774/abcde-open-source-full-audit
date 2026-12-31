# NVDA Adaptive KDJ 第57轮独立审计报告（2027-01-01，北京时间）

独立审计员报告，非开发者。审计对象 dev 提交 `03eba00`
（基线 `6416065`，Round56 PASS conditional 新 P3×2）。
隔离：只在本项目内工作；未接入/修改/依赖 NVDA V2、四版本、
formal executor、supervisor、systemd、正式 DB；未连券商、
未下单、未真钱、未付费、未改账户权限、未买 API；未上传
GitHub/Raw（待主协调）；未更新队列/状态/日报。未读 holdout
表现（只计数 2/13，未调参）；P8 人工标签 0/100
BLOCKED_HUMAN；真实滑点 n=0；真实 CLAIM/results 不存在，
claim_status=NO_CLAIM；**NOT DEPLOYABLE**。

## 结论：PASS conditional（Round57 范围）

Round56 新 P3×2 声称修复经独立探针复现成立：近重复
ratio 符号翻转、窄幅/锚点簇镜像、截断偏移互换均已拒绝；
动态导入审计 11 + 交叉 13 类拼写全部列明，真实闭包
14 文件 `banned=[]`、`dynamic={}` 自行复算一致。
无 P0/P1/P2。新 P3×1（动态导入未具名残余拼写，实际闭包
干净、不影响 claim）；另有已具名披露残余 P3（仿射锚点
投毒等，见下）。本 PASS 仅限 Round57 修复范围，不等于
部署/实盘/真实 H1-H4 授权，不证明策略盈利：单日/旧 20 天
回测不证明盈利，滑点/手续费口径未变（真实滑点 n=0，
NOT VERIFIED），缺数据如实披露不插值。

## P 等级清单

- P0：无。P1：无。P2：无。
- 新 P3（动态导入未具名残余）：以下拼写实测未列明
  （`_dynamic_import_calls` 返回 `[]`），且不在代码披露的
  out-of-scope 家族中逐项具名：`im.__call__('socket')` 与
  `getattr(im,'__call__')('socket')`（`__call__` 取回）、
  `operator.call(im,'socket')`、dict 推导式
  `{k:v for k,v in [('f',im)]}['f']('socket')`（绑定名与
  `.get` 形式同样未列明）、`type('C',(),{'f':im})().f`
  直用实例形式（绑定名 `C=type(...); C().f` 已列明）、
  `list/tuple(enumerate([im]))[0][1]` 与 `list(zip([im]))[0][0]`
  （披露只具名 `dict()` 由 zip/enumerate 构造）、
  `d.popitem()[1]('socket')` 下标形式（声称覆盖 popitem，
  解包 `k,m=d.popitem()` 已列明，下标/绑定后下标未列明）。
  实际闭包 14 文件 grep 无 `__call__`/`operator.call`/
  popitem 调用（仅 round52 自身分析代码与披露文案），
  `dynamic={}` 不受影响，不影响真实闭包/claim，故 P3
  不升 P2。建议下轮覆盖或逐项具名。
  以下未列明拼写属已披露的整类 out-of-scope 家族，不算
  新发现：`collections.OrderedDict/defaultdict/Counter`
  构造、`weakref.ref(im)()`（其他容器构造/变换函数与
  wrapper 家族）、`box[0:1]=[im]` 切片赋值（披露具名）、
  lambda/def 默认容器经返回值取回（函数返回值具名；
  函数体内 `box[0]('socket')` 实测已列明）。
- 已具名披露残余 P3（非本轮新发现，探针确认仍存在）：
  仿射分位锚点投毒——镜像复制改动 4 个分位锚点中的
  3 个（仅 3 行）即可绕过仿射判据（探针 pair=None）；
  改动 2 个锚点仍拒绝（388/390 affine）。代码与开发报告
  已具名「改动命中至多剩一个分位锚点仍可绕过」。其余
  具名残余不变：改动 >10% 行、变换+重排组合、时变/非线性
  变换、低唯一行乱序复制。协调信任边界内，P3。
- 观察（非缺陷）：闭包分析耗时约 2.7s（基线约 0.5s，
  覆盖扩展代价，开发报告已如实记录）；sine 26 天 325 对
  近重复扫描约 1.98s（冻结口径为 13 天 78 对 5.0s）。

## P3-A 近重复独立探针（自写探针，非开发探针）

- ratio 符号翻转：$300/5c（ratio 1.000、sign 0.533）、
  $180/3c（1.000、0.565）、另加 $250/4c（1.000、0.523）、
  $120/2c（1.000、0.761）均 offset 0 以 rescale 拒绝
  390/390。$300/6c 探针 ratio 份额仅 0.523（6c/30000c
  恰在 2bp 窗口边缘、价格下探即超窗），本就不是 ≥90%
  复制，未拒绝属正确，非缺陷。
- modal 符号界证明：逐值复算 overlap∈[300,390]，
  `1-2m/(overlap-1)` 最小 0.799331（overlap=300）≥79.9%
  >75% 门控；措辞已更正为 modal 专用、ratio 不适用。
  紧性构造：uniform-shift 复制 39 个间隔编辑使每个编辑
  行两侧差分符号全冲突，modal=0.9000、sign=0.7995，
  仍拒绝（351/390 uniform-shift）——界接近紧且门控
  不漏检。零差分不计冲突，界只会更松，证明成立。
- stride-6 采样 + bin-UB 守卫对抗：非内点 39 个全集中在
  stride-6 采样位置（采样内点恰为下界 65-39=26）仍拒绝
  351/390；全集中在非采样位置仍拒绝；40 个采样位置编辑
  （350/390<90%）正确放行。守卫逻辑复核：采样内点
  ≥采样数-非内点上界为必要条件；宽度 W 区间至多跨两个
  相邻宽度 W 分箱，bin-UB 为真上界；诊断模式
  `int(best*overlap)+1` 与严格大于份额一致。lag 筛选
  候选 (L,stride) 均 L%stride≠0，非内点至多污染一个采样
  lag 对，证明成立；lag 端点集中编辑镜像 39 个仍拒绝
  351/390 affine。
- 窄幅镜像：跨度 1/5/10/19/20/21c 镜像全部拒绝
  （1c 以 rescale 300/300 拒绝、affine 诊断份额亦 1.0；
  5-21c 以 affine 拒绝）。宽幅锚点簇：自构中心 $200、
  6 个旧固定锚点全 $200.00、跨度 $6.78 镜像 offset 0
  以 affine 拒绝 390/390。分位锚点在随机游走日上取到
  min/1/3/2/3/max 四个不同收盘价。
- 截断偏移范围 `[300-len_a, len_b-300]`：前缀 300、
  后缀 300/340、中段 300、反向长度双向（A300+B=junk90+
  偏移复制及其互换）、后缀缩放/镜像、中段镜像全部拒绝，
  offset 符号与构造一致（后缀 -90/-50、中段 -45、反向
  +90/-90）。overlap=300 边界：镜像改动 30/300 拒绝
  （270/300）、31/300 放行。真实日镜像 39/390 拒绝、
  40/390 放行，冻结边界保持。test_round56 暴力参照偏移
  互换已更正，test_round57 不等长等价性用例在定向测试内
  通过。
- 无误拒：旧 20 天、随机游走 13 天、正弦 13 天、小步长
  $300 distinct 13 天、平坦 vs 真实日、窄幅 distinct 对
  均 pair=None；平坦 vs 平坦异价位正确拒绝。
- pre-claim：自构合成供给（2099 日期，选中日 14/15 为
  $250 小步长日与其 4c 交替偏移 rescale 复制），
  `evaluate` 返回 status=REFUSED、reason 含
  near_duplicate_day_content、compute 调用 0 次、无
  result 文件、无 claim 文件。

## P3-B 动态导入独立探针

- 审计 11 + 交叉 13 类拼写：定向测试 parametrize 全覆盖
  并通过（77 passed 内）；自写探针另验同族变体列明：
  tuple/list 构造、dict/set 解包字面量、条件表达式、
  bool or/and、dict 键迭代取回、嵌套元组、dict 字面量
  pop、`__getitem__`、starred 解包、aug-assign、dict
  update/setdefault、类实例属性、genexp list、set 推导式
  pop、reversed list、sorted 解包、max 容器存取等均返回
  `['socket']`；遮蔽/误报守卫在定向测试内通过。
- 余下 out-of-scope 家族已在代码披露逐类具名
  （eval/exec/compile、计算名 getattr/setattr、
  `__builtins__`/globals/locals/vars/`__dict__` 下标、
  functools.partial、operator.attrgetter/itemgetter、
  map/filter、itertools 变换、functools.reduce、heapq、
  random.choice/sample、dict() 由 zip/enumerate 构造、
  make_dataclass/namedtuple 等类工厂、函数返回值/生成器、
  无动态默认值的形参、跨模块属性、match 类属性模式、
  重排/删除变异下标效应、描述符/元类 `__getattr__`、
  monkeypatch、spec_from_file_location/exec_module），
  未声称全覆盖。新 P3 未具名拼写见上。
- 真实闭包自行复算：14 文件，`banned=[]`、`dynamic={}`，
  耗时约 2.70s。

## 观察项 / 历史 / manifest / claim

- sine 标签更正成立：`_sine_rows()` 返回 26 天，
  evidence 键为 `sine_days=26`/`sine_pair=None`，无
  `sine13_*` 键；数值供给未变。results56 重跑逐项 diff
  本审计未独立重跑生成，标 NOT VERIFIED（历史 artifact
  sha 未变已核，见下）。
- perf 断言 `<4.0s` 在冻结 5.0s 内：本机实测正弦 13 天
  78 对 0.464s、正弦 26 天 325 对 1.975s，均 pair=None。
- 历史 sha 不变：round55 results `620b8919…`、round54
  supplement `34d5da44…`、round56 results `0be8ae4f…`
  逐一复算一致。
- manifest55：FROZEN_SHA256.json sha256 `f77b7b1c…`，
  55 文件归一化复算 drift={}。
- 真实 CLAIM/results 不存在，claim_status=NO_CLAIM。
- holdout 2/13 只计数（未读表现、未调参）、P8 0/100、
  滑点 n=0、官方 NYSE 日历/26 完整日/显式授权未完成：
  与状态文件一致，NOT DEPLOYABLE。

## 占位/假实现/未来函数/隔离/密钥扫描

- `git diff 03eba00^..03eba00` 10 文件，均在十二层项目
  范围内；无 TODO/FIXME/placeholder/NotImplemented 新增；
  无未来函数（无负 shift/lookahead 引用）；近重复判据只读
  行内容，不读信号/表现。
- 密钥扫描：diff 中 token/secret/password/api-key 类命中
  仅既有 gate token 标识符与报告文案，无密钥/Token/密码
  值（报告不含任何密钥）。无 V2/四版本/券商/订单/systemd
  代码新增（命中仅报告隔离声明文案）。
- 脏文件未碰：ALL.txt modified + 3 untracked 与审计前
  一致，本报告提交只含本文件。

## 测试（审计实跑）

- 定向 `tests/test_round57.py`：77 passed in 16.65s。
- 相关回归 test_round55+56+51+52+53+54+54_supplement+
  validation/test_holdout_evaluator：280 passed in
  139.13s exit 0。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  **1496 passed in 784.62s exit 0**（开发报告口径
  tests 886 + validation 610 = 1496；body 口径
  `tests -q` 为其子集，本审计实际跑 tests+validation
  全集）。注：首次全量运行在约 81% 处因运行时重启中断
  无确认结果，已整轮重跑并完整通过，非测试失败。
- 自写探针：48 项检查，2 项探针预期修正（$300/6c 非
  ≥90% 复制、1c 窄幅以 rescale 而非 affine 拒绝），
  其余全过；动态拼写探针 36+21 例，结果见 P3-B。

## 未验证 / 残余

- results56 重跑 diff、真实环境/官方日历/26 完整日、
  真实滑点与手续费、P8 人工标签：NOT VERIFIED /
  未完成，如上。
- RF_low 无稳定优势、淘汰/冻结证伪待 frank 决策，本轮
  未动，预注册/阈值/TP/SL 未改；不宣称盈利。
- Raw 上传待主协调；本报告 PASS conditional 不构成
  部署、实盘或真实 H1-H4 授权。**NOT DEPLOYABLE**。
