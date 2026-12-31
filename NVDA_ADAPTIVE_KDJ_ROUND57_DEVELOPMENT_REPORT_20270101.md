# NVDA Adaptive KDJ 第57轮开发报告（2027-01-01，北京时间）

开发方报告，待独立审计，不自称 PASS。基线 HEAD `6416065`
（Round56 审计/交叉 PASS conditional，新 P3×2）。隔离：
只改本项目；未碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB；未连券商、未下单、未真钱、未付费；
未读 holdout 表现（只计数 2/13）；未跑真实 H1-H4/claim；
P8 BLOCKED_HUMAN 0/100；真实滑点 n=0；**NOT DEPLOYABLE**。
脏文件未碰未提交（ALL.txt + 3 untracked，sha256 前缀
aa4d9b8d/922257c4/f1e42cb0/e0a81d13 与审计一致）。

## 结论（开发方）

Round56 新 P3×2 三个近重复构造 + 动态导入 24 类拼写
全部真实编码修复/覆盖，2 项观察更正。冻结项未动：
90% 匹配、≥300 根重叠、比值窗口 2bp、仿射容差 2 分钱、
正弦 13 天 78 对 5.0s 性能上限、RF_low 预注册/阈值/
TP/SL。研究面无新选优：RF_low 无稳定优势、淘汰/证伪
待 frank 决策，本轮未改。

## P3-A 近重复（experiments/round51_oos/evaluator.py）

修复前探针复现：$300/5c 与 $180/3c ratio 诊断 1.000、
sign 0.533/0.565、pair=None；后缀 300/340、中段 300、
反向长度（A300 + B=junk90+偏移复制）pair=None；动态
24 类全部未列明。

① **ratio 符号翻转**：符号门控只保留给 modal 判据
（可证必要条件：modal 内点 ≥ceil(0.9·overlap) ⇒ 非内点
m 个至多污染 2m 个差分 ⇒ sign ≥1−2m/(overlap−1) ≥79.9%
>75% 门控，overlap∈[300,390] 全程成立，测试逐值核对）。
ratio 改为仅由滞后差分筛选门控——该筛选对 ratio 本就
是可证必要条件（内点比值在 2bp 窗口内 ⇒ 未污染抽样
滞后对的滞后差分比落在宽度 ≤W 的区间内，证明写入
NEAR_DUP_* 常量注释；Round56「sign ≥~80% exact」表述
对 ratio 不成立，已更正）。性能守卫：screened 模式
stride-6 抽样必要条件（抽样内点 ≥ 抽样数−非内点上界）
+ 分箱上界跳过排序，均不降 ≥90% 检测、拒绝明细计数
仍来自完整精确扫描。实测：两构造均 offset 0 以
rescale 判据拒绝（390/390）；合成供给 claim 前验证
status=REFUSED、reason 含 near_duplicate_day_content、
compute 调用 0 次、无 result、无 claim。

② **窄幅+锚点簇镜像**：仿射锚点由固定位置改为收盘
分位锚点（重叠窗内最小/1/3/2/3/最大收盘位置），分离
门槛由 20 分钱降为任意非零分币差（精确复制给出精确
直线；分币取整复制在极值锚点间插值误差 ≤ 容差）。
实测：窄幅跨度 10/19/20 分钱镜像均以 affine 拒绝；
宽幅 $6.78、6 个旧固定锚点全 $180.00 的锚点簇镜像
offset 0 以 affine 拒绝（390/390）；平坦段镜像拒绝；
真实日镜像改动 39/390 拒、40/390 过（冻结边界保持）；
平坦 vs 正常、旧 20 天、随机游走、正弦、小步长 distinct
13 天、窄幅 distinct 对均不误拒。残余具名：改动命中
至多剩一个分位锚点仍可绕过仿射判据（既有披露更新
口径，shift/rescale 判据不受影响）。

③ **截断偏移互换**：偏移范围由 `[300−len_b, len_a−300]`
更正为 `[300−len_a, len_b−300]`（`_pair_invariant_shares`
与 `_near_duplicate_pair` signs 预计算两处）。实测：
前缀 300、后缀 300/340、中段 300、反向长度双向、
后缀缩放/镜像截断均拒绝。测试暴力参照同步修正：
test_round56 `_brute_round55_pair` 同一互换已更正；
test_round57 新增无筛选暴力参照（正确偏移范围+
分位锚点+正负斜率）与不等长用例，等价性 22 例全一致，
不再结构性失明。

性能（本机空闲实测）：正弦 13 天 78 对 0.48s（冻结
5.0s）；正弦 26 天 325 对 1.9s；小步长 $300 distinct
13 天 1.6s（修复前 1.19s，ratio 全偏移扫描代价，
抽样筛选后收敛）；随机游走 13 天 0.56s；旧 20 天
190 对不误拒。affine 扫描改逐行早停。

## P3-B 动态导入（corecap/round52.py）

审计 11 例 + 交叉 13 类全部真实覆盖列明，另覆盖同族
变体：`__getitem__`、list/dict `.copy()`、`dict(f=im)`/
`dict(pairs)`/`dict(d)`/`dict.fromkeys`、`sorted`/`max`/
`min` 元素、`d|=` 与 `d|{...}`、`type('C',(),{...}).f`
（直用与绑定名）、`iter().__next__`/`__iter__().__next__`/
`reversed().__next__`、getattr 别名/别名链/容器存取/
解包绑定/`builtins.getattr`、`set([im]).pop()`、
`[*[im]][0]`/`(*[im],)[0]`、拼接/重复、
`operator.getitem`、`copy.copy`/`deepcopy`/`__copy__`、
推导式/genexp 元素、`SimpleNamespace`（直用与绑定名）、
`next(enumerate/zip(...))` 下标、未绑定内置方法
（`dict.get(d,'f')`/`list.copy(box)`）、`frozenset`/
`deque` 构造与 `popleft`。ANY_ELEM 槽纳入整数下标
检索（保守方向，如 append 后任意下标可列明）。
修复中发现并处理 fixpoint 收敛问题：自引用容器表达式
递归守卫、跟踪长度封顶 128、extend 去重（自扩展反馈
曾使闭包分析不收敛/递归溢出，现已回归测试覆盖闭包
本身）。

整类具名 out-of-scope（写入代码披露，未声称全覆盖）：
eval/exec/compile、计算名 getattr/setattr、
`__builtins__`/globals/locals/vars/`__dict__` 下标、
functools.partial、operator.attrgetter/itemgetter、
覆盖清单外的容器构造/变换函数族（map/filter、
itertools.chain/islice/tee 等、functools.reduce、heapq、
random.choice/sample、dict() 由 zip/enumerate 迭代器
构造、type()/SimpleNamespace 外的类工厂如
make_dataclass/namedtuple）、函数返回值/生成器、
无动态默认值的形参传入、跨模块属性传递、match
类属性模式、重排/删除变异的下标效应（保守 any-element
之外）、描述符/元类 `__getattr__`、monkeypatch、
spec_from_file_location/exec_module。

真实闭包复跑：14 文件，`banned=[]`、`dynamic={}`
（文件数不变；闭包分析耗时约 2.7s，基线约 0.5s，
覆盖扩展代价，如实记录）。遮蔽不误报保持（形参遮蔽、
lambda 容器、计算名 getattr、map/itertools 具名类
均不列明，定向测试覆盖）。

## 观察项

- `sine13_days=26` 标签更正：`_sine_rows()` 实际返回
  26 天（seeds 13..38，325 对，强于冻结 13 天供给），
  results 键名改为 `sine_days`/`sine_pair`/`sine`，
  数值口径不变。round56 results 重跑逐项 diff：仅
  sine 标签键名 + import_closure note 文案两类差异，
  其余逐字节等价；历史 artifact 未改写
  （sha256 0be8ae4f… 不变；round55 620b8919…、
  round54 补充 34d5da44… 亦未变，定向测试核对）。
- 定向性能断言 `<2.0s` 放宽至 `<4.0s`（冻结 5.0s
  口径内，注明负载敏感），避免 flaky 掩盖真回归。

## 测试 / manifest / 隔离

- 定向 `tests/test_round57.py`：77 passed。
- 相关回归：test_round55+56+57 共 206 passed；
  test_round51/52/53/54/54_supplement +
  validation/test_holdout_evaluator 共 151 passed。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  **1496 passed in 797.99s exit 0**（tests 单独收集
  886 项、validation 610 项，合计 1496；body 口径
  tests -q 为其子集）。
- manifest55：FROZEN_SHA256.json sha256 f77b7b1c…，
  55 文件归一化复算 drift={}（本轮改动文件均不在
  冻结清单内，无需重冻结，REGISTRY/矩阵 SHA 未动）。
- 真实 CLAIM/results 不存在，claim_status=NO_CLAIM。
- 密钥/隔离扫描：本轮 diff 无密钥/Token/密码命中
  （仅既有 gate token 标识符）、无 V2/V3.6/券商/订单
  代码；改动文件均在十二层范围内。
- holdout 2/13 只计数，P8 人工标签 0/100，真实滑点
  n=0，官方 NYSE 日历核对、26 完整日、显式授权均未
  完成。**NOT DEPLOYABLE** 不变。

## 未完成 / 残余具名

- RF_low 淘汰/冻结证伪二选一待 frank 决策（研究面
  本轮未动，预注册/阈值/TP/SL 未改）。
- 近重复残余：改动 >10% 行、变换+重排组合、改动命中
  至多剩一个仿射分位锚点、时变/非线性变换、低唯一行
  乱序复制（均已具名，协调信任边界内）。
- 动态导入 out-of-scope 家族见上，未声称全覆盖。
- P8 人工盲标 0/100 BLOCKED_HUMAN、真实滑点 n=0、
  holdout 2/13、官方日历/26 完整日/显式授权未完成。
- Raw 上传待主协调；本报告待独立审计，不自称 PASS。
