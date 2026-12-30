# P8 盲标审计状态（第28轮续作）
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

## B1 原包核验（只读，未重生成）
count=100，唯一 ID=100，顺序与 pack_anchor 绑定
f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631，
每样本 30 根 1m，human_label 全 null 无预填泄漏，
原包 SHA256 789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
（交付前后一致）。异常：无；未阻止交付。
## B2-B5
HTML 100 条仅 30 根 OHLC、六标签、无未来/模型/信号/收益/
答案/预填；localStorage 自动保存+退出恢复+进度+防覆盖确认+
导出/导入续标（本机保存不假装同步）；CSV 100 行 schema
sample_id/human_label/annotation_timestamp/annotator_id/
review_status（+confidence/reason/ambiguous/pack_anchor），
未标注全空；质量审计工具 validation/p8_label_quality_audit.py
SHA256 9b008dde5d09a4cebf0023788825cfbe887da719920822c6ee5c6ae231206fc2
（0-99 BLOCKED_HUMAN，100 READY_FOR_REVIEW）。
## B6 证据
Node 无头 JS 测试（pick/自动保存/时间戳/取消/parseCSV）+
pytest 覆盖包完整性/HTML 盲性/CSV/三状态，见
validation/test_round28_continuation.py。状态：0/100
BLOCKED_HUMAN，待 frank 人工标注，绝不代标。
