# NVDA Adaptive KDJ 第54轮独立审计报告（2026-12-31，北京时间）

审计对象：开发 commit `4814381`（基线 `d23787e` 第53轮审计
PASS conditional、新 P3×2），开发报告
`NVDA_ADAPTIVE_KDJ_ROUND54_DEVELOPMENT_REPORT_20261231.md`。
审计方与开发方独立，只审不改开发代码；本报告为唯一提交文件。
未改队列/状态/日报（主协调回填），未上传 GitHub（Raw 待
主协调）。

## 结论

**PASS conditional。无 P0/P1/P2。** 第53轮两项 P3 均真实
关闭（基线复现、修复版验证，见下）；新 P3×3（均为披露级
残余/保守方向，不影响实际闭包与真实供给判定）。本结论
**不**表示可部署、**不**表示可跑真实 H1-H4；holdout 2/13
只计数（未读 >20261228 表现），P8 人工标签 0/100，真实
滑点 n=0，**NOT DEPLOYABLE**。

隔离：只在本项目；未碰 NVDA V2/四版本/formal executor/
supervisor/systemd/正式 DB；未连券商、未下单、未付费。
真实 `experiments/round51_oos/CLAIM.json` 与 `results.json`
全程不存在（开始/结束均核）；合成评估只用 2099 SYNTHETIC
写 /tmp；探针与 worktree 均在 /tmp。四脏文件未碰未提交，
开始与结束 sha256 一致：ALL.txt `aa4d9b8d…`、ROUND41
报告 `922257c4…`、BOOTSTRAP 审计 `f1e42cb0…`、
label_replacement_record `e0a81d13…`（全值见回报）。

## 方法

隔离 worktree 分别检出基线 `d23787e` 与开发 `4814381`，
同一自写攻击探针（/tmp，不入库）两边运行：import 闭包
变体、近重复单元边界、evaluate() 合成供给攻击（compute
计数器核 compute=0/无 claim/result 文件）、既有门禁回归。
基线 68 项检查 24 通过、44 失败（失败即两 P3 复现）；
修复版 79 项 76 通过、3 失败（多出的 11 项为修复版才有
的近重复单元检查；3 失败即新 P3-a×2 拼写与 P3-b，见下）。

## P3-1 import 闭包：关闭确认

基线复现：try/if-else/class 内 try/嵌套 try>if>class>match/
with+for+while/try-finally/except handler/for-else/
while-else/__main__ 守卫/TYPE_CHECKING/死代码 if False/
from socket import/from execution import/class 内
import execution.paper/except* 共 16 变体闭包 banned 均
为 []（假阴性）；相对/绝对条件导入传递（from . import b、
from .b import x、import pkg.b，b 内条件 import
socket/subprocess）3 变体亦漏检；动态导入 9 变体无列明
（基线无 dynamic 键）。

修复版验证：上述 16 变体 + 3 传递变体全部检出 banned；
函数/async/方法/if 内定义函数/class-in-try 内方法/嵌套
函数共 6 变体仍 lazy 列明、banned=[]（无误报）；相对
导入跟随文件内函数级 import 仍 lazy。动态列明：
lambda 内 __import__、importlib.import_module 常量、
非常量标 `<non-constant>`、函数内、装饰器内均列明且
不跟随、不判 banned；eval/spec_from_file_location/
getattr(importlib,…) 不列明，与披露的 out-of-scope
一致。实际闭包（round53/52/calendar/evaluator 四入口）
独立复算：11 文件，`banned_anywhere=[]`，
`dynamic_import_calls_not_followed={}`，
`execution.paper` 仍 lazy 未跟随——与开发报告一致。
TYPE_CHECKING/死代码/__main__ 守卫内导入被保守跟随
（宁严勿松，__main__ 已披露；其余同方向）。

新 P3-a：`from importlib import import_module` 及别名
`import_module as im` 后调用**不被列明**（探针 2 变体
dynamic=[]）；`importlib.import_module(name='socket')`
关键字参数只列 `<non-constant>` 不具名。实际闭包 11
文件经 grep 无此拼写（仅 round52.py `import
importlib.util` 与工具自身字符串），故实际证据
dynamic={} 不受影响；但"动态 import_module 列明"的
枚举对该拼写不完整，属披露级残余，建议下轮补齐或
明示。

## P3-2 近重复复制：关闭确认

基线复现：尾截 385/头截 385/尾截 380/头截 380/单根
改动/10 根/39 根/拼接/倒序/旋转/shift90+90 新根/
真 1 分钱单根/全 bar +0.004/非相邻日14-26 截断复制
共 14 种供给均 **EVALUATED**（compute=1），未检出。

修复版验证（evaluate() 合成供给，拒绝均 claim 前、
compute=0、无 claim/result、理由列明两日
`near_duplicate_day_content:{dateA}:{dateB}:{detail}`）：
完全复制与仅 volume 不同仍 `duplicate_day_content`
拒绝；尾/头截 385、380，单根改动，真 1 分钱单根
（分币精确日构造），10 根，39 根（351/390=90% 边界），
拼接+补位，倒序，旋转（多重集 100%），shift90+90
新根（对齐重叠 300/300），非相邻日14 对日26 截断，
全部拒绝。独立合成日 EVALUATED（compute=1）。

单元边界（_near_duplicate_pair 直测）：多重集 351/390
命中、350/390 不命中；对齐重叠 380 时 342/380=90%
命中、341/380 不命中；偏移 90 重叠 300 命中、偏移
91 重叠 299 不命中（91 根新行 >10%，在已披露残余内）；
对齐 270/300 命中（此时多重集共享恰 270，50% 筛选
阈值 195，筛选不漏检的构造性验证）、269/300 不命中；
旋转命中。筛选不漏检证明复核：任一判据命中必共享
≥270 行，多重集判据直接 ≥90%×短日，短日 ≤390 故
50% 筛选（≤195）不可能跳过可检出对——成立。
性能：13 天两两共享 60% 行（全过筛选、无命中）的
构造下整表比较 0.593s（且当时全量测试并行占用
CPU），远低于 5s 断言。

不误拒：真实旧 20 天（20261130–20261228，≤20261228）
两两多重集相同行占比最大 0.0000、对齐占比最大
0.0000，`_near_duplicate_pair=None`；日内重复行占比
最大 0.256%。距 90% 阈值极远，真实不同日误拒风险
可忽略。

新 P3-b：全 bar 均匀价格偏移复制绕过检测——探针
全 bar +0.004 供给 EVALUATED；旧真实日行 +1 分钱
均匀偏移后共享行 0/390、近重复不命中。经济上收益
序列与原日相同，属已披露"等比缩放/>10% 行改动"
残余家族，但均匀 tick 偏移未在 README/开发报告中
具名，建议下轮明示（协调/所有者信任边界，阈值已
冻结不得事后调参，本审计不要求改算法）。

新 P3-c：多重集判据对重复行构造可误拒——10 行周期
同多重集、不同顺序的两日被判近重复（探针构造）。
真实 NVDA 旧 20 天实测共享 0，此风险仅理论存在于
价格钉住/极低流动日；且拒绝发生在 claim 前、不消耗
一次性 claim，供给可核对后重试，属保守方向。

已披露残余复核：40/390 根改动（89.7%）EVALUATED、
shift91 EVALUATED、首 13 天内复制与第 27 天复制
EVALUATED（内容不窥看口径，与既有 duplicate 一致），
均与开发披露一致，不另计新 P3。

## 既有门禁回归（探针）

连续性漏供（27 完整日中 omit 入选 FULL 日）REFUSED
并列明缺失日期、compute=0；391 根 REFUSED；25 完整
+1 日 379 根 REFUSED（不完整不计完整）；重复 evaluate
第二次 REFUSED、compute 合计 1；8 线程并发同一
result_path 恰 1 个 EVALUATED、compute=1。近重复
检测位于内容校验后、原子 claim 前，未放宽既有
duplicate/连续性/日历/claim 门禁（diff 复核）。

## 测试与产物复核

- 定向 `tests/test_round54.py`：33 passed in 5.08s。
- 回归 round51/52/53：67 passed in 48.63s。
- 全量隔离 worktree 独立复跑
  `.venv/bin/python -m pytest tests validation -q`：
  **1245 passed in 795.81s exit 0**（开发报 1245/
  736.83s，计数吻合；时长差为探针并行占用 CPU）。
- manifest55 独立复算：`validation/FROZEN_SHA256.json`
  sha256 `f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c`
  与 EXPECTED 一致，55 文件，`_drift()={}`。
- results53 `c49c829d…`/results52 `7de206f6…` 独立
  重跑（写 /tmp）得 `f4a1f421…`/`f270d8d3…`，与开发
  报告一致；逐字段 diff（11/10 处）**全部**位于
  `import_closure` 子树（4/3 文件 top_level 新增
  `sys`、新增 dynamic 键、note、all_modules 增 sys），
  数值/研究结论零变化——开发说法属实，历史产物保留
  原样正确。
- 密钥扫描只报计数：round52.py 2、evaluator.py 11、
  test_round54.py 4、README 2（与开发报一致，均为
  既有词面引用，未见新增凭证，未贴任何值）。
- 占位/假实现：diff 新增行 TODO/FIXME/NotImplemented/
  placeholder 仅开发报告自述句 2 行，代码 0；两修复
  均行为级实现+测试，非 Mock。未来函数：近重复只读
  入选日行身份，不算信号/表现，不读首 13 天/holdout；
  闭包纯 AST。隔离：diff 仅本项目 5 文件（4 代码/文档
  +开发报告），无券商/网络/下单路径新增。

## 分级汇总

- P0：无。P1：无。P2：无。
- P3（新，披露级）：a) `from importlib import
  import_module`（含别名）动态调用未列明、关键字参数
  不具名（实际闭包无此拼写）；b) 全 bar 均匀 tick
  偏移复制绕过近重复（已披露缩放残余家族，未具名）；
  c) 重复行同多重集构造误拒（理论，真实旧 20 天
  共享 0，claim 前拒绝可重试）。
- 第53轮 P3×2：均关闭。

结论 **PASS conditional**（新 P3×3 披露级）。审计
PASS 不等于可部署/可跑真实 H1-H4：holdout 2/13
只计数，P8 0/100，真实滑点 n=0，策略未证盈利，
**NOT DEPLOYABLE**。Raw 待主协调上传；队列/状态/
日报由主协调回填。
