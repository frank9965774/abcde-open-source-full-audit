# NVDA Adaptive KDJ 第54轮开发报告（2026-12-31，北京时间）

基线 HEAD `d23787e`（第53轮独立审计 PASS conditional，开发
`7984392`，交叉复核 `2a8b15b`）。本轮唯一任务：修复第53轮
审计/交叉复核新 P3×2，加回归测试。**不自称 PASS，待独立
审计。NOT DEPLOYABLE。** Raw 待主协调上传（本轮未上传
GitHub，未改队列/状态/日报文件，由主协调回填）。

隔离：只改本项目 4 个文件（`corecap/round52.py`、
`experiments/round51_oos/evaluator.py`、
`experiments/round51_oos/README.md`、`tests/test_round54.py`
新增）加本报告；未碰 NVDA V2/四版本/formal executor/
supervisor/systemd/正式 DB；未连券商、未下单、未付费。
holdout 2/13 只计数，未读 >20261228 表现；真实
`experiments/round51_oos/CLAIM.json` 与 `results.json`
全程不存在、未创建；合成评估只用 2099 SYNTHETIC 写 /tmp。
P8 人工标签 0/100；真实滑点 n=0。四脏文件未碰，开始与
结束 sha256 与任务给定值逐一一致（ALL.txt `aa4d9b8d…`、
ROUND41 报告 `922257c4…`、BOOTSTRAP 审计 `f1e42cb0…`、
label_replacement_record `e0a81d13…`），未提交。

## 修复前复现（/tmp 探针，基线代码）

- P3-1：`try: import socket`、`if True: import subprocess`、
  类体内 `import socket` 三变体闭包均 `banned=[]`、
  top_level 为空、lazy 为空（假阴性）；函数内 import 正确
  列 lazy。
- P3-2：尾截 385 根、头截 385 根、单根 close 改 0.01
  三种复制供给均 **EVALUATED**，未检出。

## P3-1 修复：import 闭包模块级条件导入盲区

根因：`corecap/round52.py:import_closure` 只读 `tree.body`
直接 Import 节点（round51 旧工具 `_imports_of` 本就递归
模块级嵌套，round52 工具退化）。

修复口径（与 round51 一致、最小改动）：新增
`_module_level_import_nodes` 递归遍历模块级复合语句
（If/Try/TryStar/With/For/While/Match）与类体内的
Import/ImportFrom——这些在 import 时执行，属模块级；
函数/async 函数/lambda 体内仍为 lazy（列明不跟随）。
`if __name__ == "__main__":` 守卫内导入保守跟随并明示
（实际闭包因此新增 `sys`，见下产物差异）。相对导入解析
不变。动态导入改进：`importlib.import_module` /
`__import__` 调用点逐文件列入新键
`dynamic_import_calls_not_followed`（常量目标具名、非常量
标 `<non-constant>`），仍不跟随、不做 banned 判定；
eval/exec 与 `spec_from_file_location`/`exec_module`
仍不在跟踪范围，docstring/note 明示（评估器为显式入口
正因于此），不夸大。

实际闭包（round53/52/calendar/evaluator 四入口）修复后：
11 文件，`banned_anywhere=[]` 不变，dynamic 列明为空
`{}`；`execution.paper` 仍 lazy 未跟随。

## P3-2 修复：近重复复制检测

位置：`experiments/round51_oos/evaluator.py`，入选 13 天
内容校验后、原子 claim 前；拒绝时 compute=0、不写
claim/result，理由列明两日：
`near_duplicate_day_content:{dateA}:{dateB}:{detail}`。
既有精确哈希 duplicate、连续性、日历、claim 门禁未放宽；
前 13 天内容仍不窥看，近重复只查入选 13 天（与既有
duplicate 口径一致，明示）。

算法与阈值（写死在代码常量中、真实供给出现前冻结，
不得事后调参）：

- 行 = 分币取整 OHLC 四元组（忽略 volume 与分钟偏移，
  与序列哈希一致）。
- `NEAR_DUP_MATCH_FRACTION = 0.90`、
  `NEAR_DUP_MIN_OVERLAP_BARS = 300`：两日满足任一即近
  重复——(a) 某序列偏移对齐、重叠 ≥300 根且相同行
  ≥90%（头/尾截断）；(b) 行多重集相同占比 ≥90%（中段
  拼接/打乱）。
- 性能：先廉价筛选 `NEAR_DUP_SCREEN_FRACTION = 0.50`
  多重集重叠（可证不漏检：任一判据命中必共享 ≥270 行
  ≥50%×390），再对候选做偏移精比。入选 13 天共 78 对，
  实测整表比较 <5 秒断言内（实际毫秒级）。

不误伤依据：真实旧 20 天（≤20261228）两两相同 OHLC 行
占比实测最大 0（对齐口径），多重集口径测试断言 <5%，
距 90% 阈值极远；合成独立日正常 EVALUATED。

残余（明示）：改动 >10% 行（如 40/390 根）或全价等比
缩放的复制仍可绕过本检测，属协调/所有者信任边界，
靠供给核对兜底；本轮不声称防一切伪造。

## 测试（原始计数）

- 定向 `tests/test_round54.py`：**33 passed in 5.20s**
  （P3-1 条件导入 10 变体 banned、条件相对导入传递、
  函数级 4 变体仍 lazy、动态列明、实际闭包干净；
  P3-2 完全/移位复制仍拒、截断头尾 385/380、单根
  1 分钱、10 根、39 根=90% 边界、拼接、打乱共 9 变体
  近重复拒绝且 compute=0/无 claim、独立合成日
  EVALUATED、90% 阈值边界单元、真实旧20天不误拒、
  78 对性能）。
- 修复后探针：三条件导入 banned 正确检出
  （socket/subprocess/socket），函数内仍 lazy；尾截/
  头截/1 分钱三复制均 REFUSED
  `near_duplicate_day_content:20990122:20990123:…`。
- 回归 `tests/test_round51.py tests/test_round52.py
  tests/test_round53.py`：**67 passed in 49.78s**。
- 全量（仓库既有口径含 validation）：
  `.venv/bin/python -m pytest tests validation -q`：
  **1245 passed in 736.83s exit 0**（第53轮 1212 + 本轮
  新增 33，计数吻合）。

## 独立自审

- 占位/假实现：新增代码无 TODO/FIXME/NotImplemented/
  placeholder（diff 扫描计数 0）；两修复均有行为级测试
  非 Mock 冒充。
- 未来函数：近重复检测只读入选日行身份，不算信号/表现，
  不读前 13 天、不读 holdout；闭包工具纯 AST。
- 隔离：改动仅本项目 4 文件；无券商/网络/下单路径新增；
  实际闭包 banned 仍 []。
- 密钥扫描：对改动文件 grep token/password/secret/
  api-key 仅报计数（round52.py 2、evaluator.py 11、
  test_round54.py 4、README 2，均为既有词面如
  CONFIRM_TOKEN 引用），未贴任何值，未新增凭证。
- manifest55：`f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c`
  不变，`_drift()={}`。
- 既有产物重跑（写 /tmp，未覆盖历史产物）：results53
  重跑 `f4a1f421…` vs 原 `c49c829d…`，results52 重跑
  `f270d8d3…` vs 原 `7de206f6…`——差异经逐字段比对
  **仅** import_closure 证据字段：4 文件 top_level 新增
  `sys`（`__main__` 守卫导入现被跟随）、新增
  `dynamic_import_calls_not_followed={}` 键、note 文案；
  全部数值/研究结论零变化。此为 P3-1 修复的预期证据
  变化，历史产物保留原样供审计对照。

## 残余与状态

- 新残余 P3（披露）：近重复检测防 ≤10% 行改动复制，
  >10% 改动/等比缩放绕过（协调信任边界）；动态导入
  列明不跟随，eval/exec/spec_from_file_location 不跟踪；
  `__main__` 守卫导入保守跟随（可能把仅脚本入口的
  banned 导入报入闭包，宁严勿松、已明示）。
- holdout 2/13 只计数；P8 0/100 BLOCKED_HUMAN；真实
  滑点 n=0；策略未证盈利；**NOT DEPLOYABLE**。
- 待独立审计复核本轮两 P3 修复；Raw 待主协调上传；
  队列/状态/日报由主协调回填。
