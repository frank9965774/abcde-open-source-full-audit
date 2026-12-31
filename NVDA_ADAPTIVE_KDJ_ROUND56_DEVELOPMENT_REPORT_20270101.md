# NVDA Adaptive KDJ 第56轮开发报告（2027-01-01，北京时间）

基线 HEAD `b070648`（第55轮交叉复核 PASS conditional，
新 P2×1、P3×2）。本轮按 frank 2027-01-01 命令，严格
隔离只用十二层独立代码/数据/环境；未碰 V2/V3.6 系列、
券商、任何订单，未复用其他系统 collector/Engine/DB/
缓存/运行时/配置。未上传 Raw（协调者做）。本报告不
自称 PASS，待独立审计。**NOT DEPLOYABLE**。

详细证据见
`NVDA_ADAPTIVE_KDJ_ROUND56_P2_P3_RF_MECHANISM_REPORT_20270101.md`。

## 结论摘要

- **P2 近重复性能修复**：正弦合成 13 天 78 对扫描
  空闲 3.3–3.5 秒→0.467 秒（中位），3 核负载下中位
  1.511 秒/最大 1.815 秒；相对冻结 5.0 秒测试上限
  空闲余量约 10.7 倍、负载约 2.8 倍（审计时负载下
  5.87 秒 FAIL）。滞后差分可证必要条件筛选（步长
  按对自适应）+整数分币缓存+锚点线去重/早退；90%
  阈值、≥300 根重叠、5 秒上限不变，≥90% 检测精确
  （与第55轮判据暴力实现等价性对照通过，负斜率
  除外为 P3-2 修复）。
  第55轮「<0.1 秒」口径错误更正。
- **P3-1 动态导入扩展**：变量/星号解包、for/match
  目标、容器别名/嵌套/负索引/切片、dict.get/pop/
  setdefault/popitem、set/list pop、容器变量遍历、
  常量名 getattr、容器变异均列明；攻击探针 68 例全过，
  定向参数化列明 56 例+不误报 11 例。无法识别拼写
  具名 out-of-scope，不声称全覆盖。真实闭包 14 文件
  `banned=[]`、`dynamic={}`。
- **P3-2 负斜率仿射修复**：镜像复制 B=-A+c、缩放
  变体及平坦段镜像（符号匹配约 90.2% 击败符号筛选）
  claim 前 REFUSED（compute=0）；
  改动 39/390 仍拒、40/390 过；平坦/真实旧 20 天/
  随机游走无误拒。交叉复核披露项同步处理：多重集
  较短日分母口径更正（代码保守不变）、变换+重排
  组合残余具名（排序不变量评估后因误拒边际太薄
  不新增：不同日最坏 58.1% 旧20/78.7% 正弦）。
- **RF_low 机制研究（旧 20 天探索非 OOS，完整矩阵
  不选优）**：方向优势样本内存在（fwd15 +0.1073% vs
  全部 +0.0150%，TP 竞赛 61.2% vs 48.9%）但不稳定：
  延迟 pooled 0/1/2/3/5 净 +568.03/-129.86/-511.09/
  -333.19/-494.05 保留；恶化源于 TP→STOP/DEATH 出场
  翻转而非逐笔价格；raw 标签确认无增益（期望
  +6.72 vs +7.00）；特征桶非单调不可提前锁定；TP
  占毛利 99.97% 但按笔/日不集中；盈亏平衡滑点
  延迟0 3.716bp/边、延迟1 1.593bp。**无稳定优势，
  建议协调者/frank 决策淘汰或仅作冻结证伪检验，
  不擅自改冻结/预注册。**
- Holdout 2/13 只计数：未读未开放日、未运行 H1-H4、
  未创建/消耗 claim、未生成真实 results、未换窗口
  未调标准。P8 人工标签 0/100，真实滑点 n=0。

## 改动文件

- `experiments/round51_oos/evaluator.py`：滞后差分筛选+负斜率仿射、分币/掩码/符号缓存、众数
  上界早退、锚点线去重/失配早退、多重集分母与
  变换+重排残余披露（新增标准库 `collections` 导入，
  闭包模块清单相应 +collections）。
- `experiments/round51_oos/README.md`：近重复口径同步
  （较短日分母、负斜率、性能实测、残余明示）。
- `corecap/round52.py`：动态导入绑定+容器分析扩展；
  import_closure 说明同步 Round55/56 口径。
- `corecap/round56.py` + `experiments/round56/results.json`
  （sha256 `0be8ae4f…`，重跑逐字节一致）：机制研究+
  P2/P3 证据+L1/4/5/6/8/11 状态。
- `tests/test_round56.py`：76 项定向测试。
- 本报告 + P2/P3/RF 机制报告；队列/状态/日报回填。
- 历史冻结 results 未篡改：第55轮 results sha256 仍
  `620b8919…`、补充 results 仍 `34d5da44…`；第55轮
  重跑 diff 仅 import_closure 的 collections 模块与
  说明文字，数值不变。

## 测试（原始计数）

- 定向 round56：76 passed（4.47 秒）。
- 回归 round51+52+53+54+补充+55+56：274 passed
  （74.88 秒）。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  **1419 passed in 773.89s exit 0**
  （tests 809 + validation 610；第55轮开发 733 为
  tests 口径、审计 732+1 failed 为性能测试负载红灯，
  本轮该性能测试在全量中通过）。
- results56 重跑字节一致；results55 重跑 diff 仅
  import_closure collections/说明，数值不变。
- 密钥扫描：本轮 diff/新文件无密钥/Token/密码命中
  （仅 order/broker 说明文字）；四脏文件未碰，sha256
  与第55轮报告一致（ALL.txt `aa4d9b8d…`、ROUND41
  报告 `922257c4…`、BOOTSTRAP 审计 `f1e42cb0…`、
  label_replacement_record `e0a81d13…`）。
- manifest55 `f77b7b1c…` 归一化 SHA 复算 drift={}；
  真实 CLAIM/results 不存在，claim_status=NO_CLAIM。

## 未完成项 / 残余

- 独立审计未做（本报告不自称 PASS）；Raw 上传待
  主协调。
- 动态导入 out-of-scope 拼写（eval/计算名 getattr/
  __builtins__ 字典/partial/返回值/match 类属性等）
  仍不可靠识别，已具名披露，不声称覆盖全部。
- 近重复 >10% 改动、时变偏移、非线性变换、低唯一行
  乱序、变换+重排组合、仿射锚点全命中仍可绕过；
  90% 阈值冻结不为此调整，属协调信任边界。
- 官方 NYSE 日历全区间核对、P8 人工标签 100 个、
  真实滑点积累、holdout 凑满 26 完整日与协调授权
  均未完成；RF_low 未证盈利且无稳定优势（淘汰建议
  待决策），**NOT DEPLOYABLE**。
