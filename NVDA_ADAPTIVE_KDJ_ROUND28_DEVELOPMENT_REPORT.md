# NVDA Adaptive KDJ 第28轮开发报告（续作补全，开发方，待独立审计，不自称 PASS）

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

## 任务A FIFO P3 验证/补全
- round28 70f2040 已修 holdout_guard 内容哈希安全单读
  （lstat 普通文件 + O_NOFOLLOW|O_NONBLOCK + fstat 普通/
  st_nlink==1/inode 身份前后校验，FIFO/目录/symlink/hardlink
  结构化拒绝不挂死不跟随，正常单链接哈希不变），独立审计
  dd82568 PASS（691 全量复跑、探针 57）。覆盖面含正常/FIFO/
  symlink/hardlink/目录/悬空/lstat-open 替换/读期间替换/
  删除/ABA/同尺寸同 mtime/多名同 inode/非法 UTF-8/BOM/NUL/
  超大 CSV 字段（round27-29 测试累计）。
- 新 P3（本续作修复，修复前 /tmp 复现）：tmp 名植入目录时
  _write_tmp_no_follow unlink 抛 IsADirectoryError 崩溃 →
  改结构化 OSError 拒绝，永不 rmtree 植入目录，目录内文件
  不动。DATA_MANIFEST.corrupt.json 为目录时 rename 抛
  IsADirectoryError 崩溃 → 改 corrupt.1/.2 兜底保存，仍失败
  则历史披露不可保存并继续，永不覆写植入物、不静默丢弃。
- +8 测试 validation/test_round28_continuation.py（tmp 目录、
  corrupt 兜底、P8 包完整性/HTML 盲性交互/CSV schema/质量
  审计三状态/Node 无头 JS）。全量结果见提交信息与 manifest 报告。

## 任务B P8 交付（详见操作指南/审计状态报告）
原包只读未重生成（SHA 不变）；交互 HTML 仅 30 根 OHLC；
CSV 超集 schema；质量审计工具；标签 0/100 BLOCKED_HUMAN。

## 任务C/D
holdout 1/13 不偷看不调参；滑点双池 n=0，2/5/10bps 仅压力假设。
