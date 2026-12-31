# NVDA V2 Paper Trading 恢复 Phase2 报告（2026-12-31）

## ⚠️ 口径冲突（待 frank 确认）
本指令称 V2 未启动、保持 blocked、不下单；但活系统实际已按 frank 2026-12-30 23:05 最终 Paper 授权运行：blocked=false、空仓、processed=12、权益约 $76,737.38（本地口径），11:11 夜盘买 560 @ $137.29、11:14 止损卖 @ $137.0496。本轮未擅自停活系统、未改参数/账本，全部工作在 staging 推进。请 frank 确认：是否停机回到 blocked，还是维持 Paper 运行。staging 口径 blocked / N6·N7 OPEN 不是审计 PASS、不等于正式门解除或实盘授权。

## 一、P2 修复（reaudit12 三组）
提交 `9f216cc`（父 a15cea7），新增 188 回归测试；修复前探针 116 failed/72 passed；隔离全量 1405 passed EXIT=0。
1. 动态访问绕过指纹：defaults/kwdefaults/closure 实际值播种 marker，getattr/setattr/globals/eval/str.format/受限类等 alias 均 unfingerprintable。
2. 模块注册表完整枚举：stdlib 默认拒绝、仅显式纯名单放行、已分类子模块可穿越、held 注册表对象 identity 拒绝；完整性测试遍历 sys.stdlib_module_names 无 fall-through。
3. redact 变体泄漏：不可见/填充/未赋值/非 ASCII 标点符号分隔符类别式折叠；裸凭证形状（JWT、ghp_/sk-/AKIA 等前缀、PEM）无键名上下文脱敏；leet 键名修复。良性样本保持。
4. cancel poison 竞态 + issued CancelNotSentError：send 串行化、DELETE 前复查 poison/latch、issued 异常一律 UNKNOWN 冻结。

## 二、N7 验证（STILL OPEN）
只读复测 12 次 GET（lb_papertrading 先验、空仓）：365 天 317 单，partial 0、has_more=false、Paper 手续费 $0.00/笔已证实。新增 42 缺口 Mock + 29 撤单竞态测试。
逐项：partial / pending / Expired / 非零费用 / has_more 分页 / client_order_id 去重 = UNVERIFIED（真实零样本，关闭路径已写明，需 frank 批准实验或自然样本）；共享账户快照 = 不可用（设计拒绝，待 frank 三选一）。撤单错误码/ack 语义 UNVERIFIED。未伪造、未下单、未撤真实单。详见 docs/N7_VERIFICATION_C_20261231.md，提交 f715bb2。

## 三、N6 决策（等 frank 拍板，未公开未启动）
详见 docs/N6_ANCHOR_DECISION_BRIEF_20261231.md。
- 只 GitHub：中安全、非 WORM owner 可改史、公开 $0/私有+Pro 约 $4/月、关闭 N6 不确定。
- GitHub+Rekor 双锚：强见证、Rekor 永久公开不可撤回须知情同意、总计可 $0、唯一有把握走关闭流程（选了≠关闭）。
- 暂不选择：零成本零公开、N6 继续 OPEN、正式门 BLOCKED、组合回滚不可检出。

## 四、独立审计
隔离 worktree 复跑全量 1476 passed EXIT=0（1405+71）；修复前对照 119 failed/69 passed；自写探针 45 项 33/45→42/45。结论 PASS（本轮范围），无新 P0/P1/P2，新 P3×4 组（redact 兼容分解符号/引号分隔符长尾、mfa. 裸形与 p@ssword、良性误伤、N7 文档基线过期）下轮修。本 PASS 不构成解门/实盘依据。

## 剩余人工决策
1. 活系统冲突：停机 blocked 还是维持 Paper 运行。
2. N6 三选一及仓形态、Rekor 永久公开是否接受。
3. N7 真实样本实验是否批准（挂单过期/撤单/coid）、共享账户三选一。
正式安全门 BLOCKED，整套独立审计未通过口径不变。
