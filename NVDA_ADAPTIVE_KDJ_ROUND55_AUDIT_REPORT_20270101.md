# NVDA Adaptive KDJ 第55轮独立审计报告（2027-01-01，北京时间）

审计对象：开发提交 `af6db68`（base `d0824d9`），开发报告
`NVDA_ADAPTIVE_KDJ_ROUND55_DEVELOPMENT_REPORT_20270101.md`。
审计员只审计、未改开发代码；探针脚本在 `/tmp/r55_probe.py`
（未提交）。已知脏文件（ALL.txt 已修改、3 个 untracked）
未碰、未提交。**NOT DEPLOYABLE 不变。**

## 结论：PASS conditional（新 P2×1、P3×2；无 P0/P1）

P3-1 动态导入列明、P3-2 crosses 语义、近重复不变量、
entry-delay 矩阵四项声明经独立探针/复算/重跑基本属实；
但全量测试在本机未复现开发报告的 733 passed——
`tests/test_round54.py::test_near_dup_pairwise_performance`
单独重跑仍失败（近重复扫描性能，P2-1）。正确性未受
影响（真实旧 20 天扫描 0.29 秒、无误拒），故 conditional
通过，P2 须下轮修复或如实修正性能声明/测试口径。

## P 级发现

- **P2-1（新）近重复扫描性能与声明不符**：
  `_near_duplicate_pair` 对 round54 合成供给 13 天
  （正弦波日，78 对全部 sign 匹配 ≥75% 触发不变量
  扫描）实测 5.6–6.0 秒，超过既有测试 5.0 秒上限；
  全量 `pytest tests -q` 本机 732 passed + 1 failed
  （263.13 秒），该测试单独重跑仍 FAIL（5.87 秒）。
  开发报告「13 天合成不同日扫描 <0.1 秒量级」与
  「全量 733 passed」在本机均未复现（其 <0.1 秒
  显然指 round55 随机游走合成日；真实旧 20 天
  190 对扫描 0.29 秒、无误拒）。属性能/声明口径
  问题，非正确性缺陷；但全量绿灯声明不可靠，
  下轮应优化扫描（如 cents 缓存/早退）或修正
  声明与测试供给口径，不得只调高上限了事而不
  说明。
- **P3-1（新）动态导入仍有未具名拼写**：以下拼写
  既不在 covered 清单、也不在 out-of-scope 清单，
  探针实测均未列明：从变量解包
  `pair=(im,1); f,x=pair`、星号解包
  `f,*rest=[im,1]`、for/推导式元组目标
  `for f,x in [(im,1)]`、`match [im]: case [f]:`
  绑定、容器负索引等价 `box[-1]=im; box[0]`（及
  反向）、嵌套容器 `box=[[im]]; box[0][0]`、
  `{'f':im}.get('f')`、`{im}.pop()`、切片取值
  `[im][0:1][0]`、for 遍历容器变量
  `box=[im]; for f in box`。列明仅为证据清单、
  真实闭包干净，故 P3 披露级；下轮具名或覆盖。
  声明已覆盖的拼写探针未发现绕过（见下）。
- **P3-2（新）负斜率仿射未具名**：仿射判据跳过
  slope<=0，`B=-A+260` 复制探针未拒绝；报告只说
  「仿射变换 a*A+c」未明示 a>0。负斜率使收益
  反转、经济含义已非复制，风险低，但披露应
  明示仅正斜率仿射。

## 1. diff 与声明核对

`git diff d0824d9 af6db68`：9 文件，与报告改动
清单一致（round52 动态导入、round53/supplement
crosses 别名+分母+semantics 注、evaluator+README
近重复、round55+results、test_round55、开发报告）。
crosses diff 仅加 `rf_low_crosses` 别名/`all_crosses`/
说明，数值逻辑未动；补充 results sha256 实测
`34d5da44…` 未变。冻结阈值实测
`NEAR_DUP_MATCH_FRACTION=0.90`、
`NEAR_DUP_MIN_OVERLAP_BARS=300` 未动。

## 2. 探针（/tmp/r55_probe.py，真实执行）

动态导入 38 例：声明覆盖形式变体（属性链、global/
nonlocal、推导式海象、条件/布尔表达式别名、链式
赋值、属性元组目标、async/posonly 默认参数、类体
裸名、注解后赋值、from builtins 别名、name= 关键字、
非恒定目标列明为 `<non-constant>`）全部列明；
参数/内层 def/推导式变量/lambda 参数遮蔽与类属性
方法内裸名不再误报，与声明一致。同作用域重绑定
（元组交换、import 遮蔽、except/with/for 变量重绑定）
仍列明——与报告明示的保守误报口径一致，不算缺陷。
未列明者即 P3-1 清单（10 类）；eval/getattr/partial
等声明 out-of-scope 者未计缺陷。

近重复 18 例（+1 披露例）：相同、tick 偏移
+0.01/+1.37、缩放 ×1.001/×0.95/×0.01、仿射
1.02x+3 / 0.5x+60、偏移+39 行改动、乱序复制
（高唯一行）、截断 320 根偏移、偏移 60 根对齐
330 根复制全部拒绝；偏移+40/+50 行改动通过
（>10% 披露属实，39 拒/40 过边界精确复现）；
分段偏移、斜坡偏移（时变，披露）、低唯一行
乱序（披露）通过；合成不同日不误拒。唯一
不符预期为负斜率仿射（P3-2）。旧 20 天真实日
`_near_duplicate_pair` 返回 None（0.29 秒），
无误拒；results 误报边际（相同行 0、众数差分
0.67%、比值窗口 8.1%、符号 64.9%）与重跑一致。

## 3. entry-delay 矩阵复算

重跑 `corecap.round55` 至 /tmp，产物 sha256
`620b8919…` 与提交的 results.json **逐字节一致**
（cmp 通过）。pooled 延迟 0/1/2/3/5 净收益
+568.03/-129.86/-511.09/-333.19/-494.05、笔数
83/80/82/78/77、TP 44→34→30→29→30、STOP
13→19→20→17→21 与报告一致；train+validation
各延迟净收益与 pooled 相加逐项一致。代码核查：
信号特征在金叉处冻结、仅入场索引后移、去重/占用
由冻结模拟器重算，无未来函数、无选延迟/选桶；
旧 20 天 exploratory 非 OOS 标注属实，data_days
最大 20261228，未读 holdout 表现。

## 4. 隔离/密钥/manifest

本轮 diff 密钥扫描无命中（仅 "broker slippage"
说明文字）；无券商/V2/systemd 接入。真实闭包
13 文件 `banned=[]`、`dynamic={}`（results 与
定向测试一致）。manifest55 文件 sha 前缀
`f77b7b1c`，55 文件归一化 SHA 复算 drift={}
（审计员独立复算）。真实 CLAIM/results 不存在、
claim_status=NO_CLAIM、holdout 2/13 只计数、
P8 0/100、真实滑点 n=0。日历非权威、官方 NYSE
全区间核对前置条件保留。官方日历核对本身
NOT VERIFIED（本轮未做，属既有前置条件）。

## 5. 测试（原始结果）

- 定向 `tests/test_round55.py`：53 passed（10.40 秒）。
- 全量 `.venv/bin/python -m pytest tests -q`：
  **732 passed, 1 failed in 263.13s**，失败为
  P2-1 性能测试；单独重跑该测试仍 FAIL
  （5.87 秒 > 5.0 秒上限），排除并发干扰。
  开发报告 733 passed/169.19 秒为 tests 口径
  （validation 另计、1290 为 tests+validation
  口径，口径说明属实），但本机未复现全绿。
- results 重跑字节一致（见 §3）；补充 results
  sha 未变。

## 未验证项

- 官方 NYSE 日历全区间核对：NOT VERIFIED（前置）。
- P8 人工标签 0/100、真实滑点 n=0、holdout
  2/13：均未完成，RF_low 未证盈利。
- Raw 上传：待协调者（本报告未上传）。

**NOT DEPLOYABLE。** 下轮须处理 P2-1，并具名
或覆盖 P3-1/P3-2 披露项。
