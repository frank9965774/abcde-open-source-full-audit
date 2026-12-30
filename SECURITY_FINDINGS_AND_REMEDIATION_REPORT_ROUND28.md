# 安全发现与整改报告（第28轮续作）
版本关系：流水线已先行提交 round28 开发 70f2040（691 passed，
manifest 71e36ad4e333aacd0a17f8dc7776a1d97f8020b70934c3d35610dce38ba21dc2）、
独立审计 dd82568 PASS、round29 开发 9aed8db（707 passed，manifest
dd782cb96567d885f33012342ff7cc0b973fe63eb9fd11bd403e5edc02eea089）。
本文件为 frank 命名版（无日期后缀），内容为 round28 续作补全
（新 P3 tmp/corrupt 目录崩溃 + P8 交付），基线 HEAD 434db59（round29 审计 PASS，开发 9aed8db），
不覆盖流水线 dated 报告（*_ROUND28_20261230.md）历史。
五状态区分：开发完成≠独立审计通过（本续作待审计）≠真实环境
验证（五项 NOT VERIFIED）≠可部署（NOT DEPLOYABLE）≠可交易
（禁止，安全门未解除）。holdout 1/13 未偷看未调参；滑点双池
n=0 INSUFFICIENT_DATA；P8 0/100 BLOCKED_HUMAN，绝不代标。
三脏文件原状未改未提交。

- FIFO 挂死 P3（round27 续作审计新 P3）：round28 70f2040
  安全单读修复，审计 dd82568 PASS 关闭。
- 固定路径 by-name 写入披露 P3（round28 审计新 P3）：
  round29 9aed8db safe-write 修复，待其独立审计。
- tmp 目录植入崩溃 P3（本续作）：_write_tmp_no_follow
  IsADirectoryError → 结构化 OSError 拒绝，不 rmtree。
- corrupt.json 目录植入崩溃 P3（本续作）：rename 崩溃 →
  corrupt.1/.2 兜底保存或历史披露，植入物不动。
残余（同 UID 前提，未验证真实环境）：ABA 同尺寸同 mtime
原地替换、状态/配置 tmp+replace 写入、父目录 symlink、
备份 hardlink 拒绝需恢复流程。真实环境五项 NOT VERIFIED，
NOT DEPLOYABLE，安全门未解除。

## 第28轮 P2 修复（开发方，待独立复审，不自称 PASS）
基线 HEAD 4cf766f（round30；审计 8824798 PARTIAL 新 P2+P3x4）。
- P2 P8 质量门 fail-open：validate_labels 与质量审计统一
  单一核心 audit_label_rows；REJECTED 不计有效、pack_anchor
  必填且相等、timestamp 可解析、annotator 非空、
  review_status 仅 PENDING_REVIEW/REVIEWED、confidence
  有限 0..1、ambiguous yes/no、结构缺陷全 BLOCKED，
  两门结论/errors 一致。
- P3-1：prev 目录+corrupt 三名全植入、tmp 目录植入发布
  改结构化 BLOCKED_PUBLISH_REFUSED 不崩溃，植入物原地
  不动（prev 目录不再 rename 移走；此前安全报告
  "植入物不动"表述对 prev 目录情形不成立，本轮修正）；
  逐日发布/_migrate_legacy 植入同类结构化跳过。
- P3-2：CSV 模板指南双 SHA（CRLF 生成 449abf56…/LF 入库
  73bed88d…）。
- P3-3：localStorage 形状校验+非法/REJECTED 条目丢弃
  披露不计进度，render 不崩。
- P3-4：导入保真 confidence/reason/ambiguous、重复行
  首行保留披露、任一字段不同需 confirm、垃圾行跳过。
+13 回归测试，全量 767 passed (665.41s, exit 0, baseline 754+13)。重冻结 48 manifest
ff1eed81564d4c3726254513371c03f407a2eadb849fc79ea2457d446b3b8f4d
drift={}（取代 6c7f08f6，registry/matrix/evaluator 同步）。
holdout 1/13 未看表现；滑点 n=0 INSUFFICIENT_DATA；P8
0/100 BLOCKED_HUMAN 未代标；真实环境五项 NOT VERIFIED；
NOT DEPLOYABLE。报告
NVDA_ADAPTIVE_KDJ_ROUND28_P2_FIX_REPORT_20261230.md。
