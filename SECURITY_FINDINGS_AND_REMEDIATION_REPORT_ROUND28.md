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
