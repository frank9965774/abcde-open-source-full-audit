# NVDA Adaptive KDJ ENG-CLOSEOUT 第五轮报告（2026-12-29）

结论：**NOT DEPLOYABLE**。holdout 0/13 未查看表现，滑点两池 n=0
INSUFFICIENT_DATA，P8 BLOCKED_HUMAN 0/100，Windows 原生/WSL2/真实
VM 替换恢复 NOT VERIFIED。隔离完整：不接 V2/券商，不下单。

## 核验第四轮
HEAD 0e5f82f 第四轮评估器冻结属实，317 tests 基线；本轮在其上续跑。

## 本轮实际代码
- 外部锚加固 `validation/holdout_evaluator.py`：独立审计首版
  NOT PASS P0x3（路径键复制/env 重定向绕过、判据 SHA 只覆盖文本、
  E1-E15 未实际评估）。同轮修复：锚改协议族键（protocol sha）+
  固定 `~/.adaptive_kdj_holdout_anchor`，无 env 重定向
  （anchor_dir 参数仅测试注入）；复制/改名 holdout 目录、删 in-dir
  claim/result 均仍拒绝；8 线程并发恰一胜者。残余披露：删 home
  锚文件仍可 defeating 任何本地锚，git+报告 result SHA 为最终锚。
- E1-E15 判据 `validation/e1_e15_criteria.py`：纯 verdict 函数，
  canonical SHA 287dfc86…d2da8，全文件 SHA 入 evaluator drift gate
  （claim 前校验）；单位契约写明（百分点/分数）；E4 加 n 与
  None/NaN 守卫。缺统计或主组 n<30 一律 INCONCLUSIVE。
  **未完成如实披露**：E1-E15 统计适配器与 n-gate 尚未冻结，
  evaluator 当前只产 E16-E22 verdict；须在 holdout 达门前冻结，
  为下一轮 P0，不宣称 E1-E15 已可评估。
- Linux 干净部署实测：临时数据家 init/check/fingerprint
  （pinned_match=true）/backup verified 全过，install/start 脚本
  语法校验过（未实跑 pip 网络安装，不冒充）。
- 偶发失败：全量 320 连跑 4 次全过，未复现，风险保留未定位。

## 测试与审计
全量 tests+validation **320 passed**（+3 第五轮）。
独立只读审计 NOT PASS P0x3/P1x8，P0 已同轮修复（见上），
P1 残留：per-tf 聚合规则、子组 n、failure 定义新增操作化披露、
锚目录 fsync、E11 future-conditioned 标记下传——下一轮处理。

## 分项状态
- L1-L12：PASS 6 / PARTIAL 6 / FAIL 0（矩阵未变）。
- E21-E25：探索结论不变，全负不选参；holdout 0/13 NOT_READY。
- 真实滑点 REAL/PAPER_DEMO n=0；P8 0/100 BLOCKED_HUMAN。

## 下一轮
冻结 E1-E15 统计适配器+n-gate 并让 evaluator 产出 verdict
（holdout 首日/达门前）；每小时积累 holdout；P8 等 frank 标注。
