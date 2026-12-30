# NVDA Adaptive KDJ 第28轮 P2 修复报告（开发方，待独立复审）

基线核对：真实 HEAD `4cf766fd8a17ac05933448430df6f9adf9a0ada8`
（round30 开发；其前独立审计 8824798 PARTIAL NOT PASS，开发
02ef155）。未回退、未覆盖 round30 并发改动（本轮文件与
round30 文件无重叠）。三脏文件原状未改未提交：
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt（modified）、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md（untracked）、
docs/label_replacement_record.md（untracked）。
FROZEN 一致性：修复前 manifest 48 条
6c7f08f699b9c3a55cef99d12c5241473e6c4b2cac80fb4d3bdc124ee40ba96f
与 evaluator 常量一致（holdout_evaluator.py 原始字节与条目
不同为既有 constant-normalized 设计，非 drift）。
五状态区分：开发完成≠独立审计通过（本轮待复审，不自称
PASS）≠真实环境验证（五项 NOT VERIFIED）≠可部署
（NOT DEPLOYABLE）≠可交易（禁止，安全门未解除）。
未连券商、未下单、未部署、未改正式系统、未代标 P8
（0/100 BLOCKED_HUMAN）；holdout 1/13 未看表现未调参，
fetch 本轮未跑；滑点双池 n=0 INSUFFICIENT_DATA。

## P2（先修）：P8 质量门 fail-open + 两门不一致 — 已修复待复审

修复前复现（开发方实测）：100 条 REJECTED → quality
READY_FOR_REVIEW 且 validate LABELED；pack_anchor 全空 →
READY/LABELED；垃圾 timestamp → READY/LABELED；
confidence=99/ambiguous=maybe → quality READY（validate
BLOCKED）；无 ts/annotator/review_status → validate LABELED
（quality BLOCKED）。

修复：两门统一到单一核心 `p8_label_pack.audit_label_rows`，
`validate_labels` 与 `p8_label_quality_audit.audit_labels`
均委托它，结论与 errors 逐字一致。有效 labeled 行须同时：
规范 human_label；annotation_timestamp 可解析且含时间
（ISO/Z/naive 均可，垃圾与纯日期拒绝）；annotator_id 非空；
review_status 为 PENDING_REVIEW 或 REVIEWED（REJECTED
单独计数 rejected、永不计有效）；confidence 空或有限
0..1（nan/inf 拒绝）；ambiguous 空或 yes/no；每行
pack_anchor 必填且等于本包 anchor（整列缺失/全空/错值
均 BLOCKED）。结构缺陷（缺必填列、重复列名、重复/未知/
缺失 sample_id、行序与包序不同、未标注行带标注字段）
一律 BLOCKED。100/100 全合法才 READY_FOR_REVIEW/LABELED，
仍须人工复核、非真值。既有测试夹具
tests/test_p8_label_pack.py 已按严格口径补
timestamp/annotator/review_status（行为变更披露：旧夹具
仅标签+confidence 的 100 条现判 BLOCKED，符合审计要求）。

## P3-1：prev 目录 + corrupt 三名全植入 / tmp 目录植入崩溃

fetch_holdout.main 发布阶段统一结构化拒绝：tmp 写入或
tmp.replace(prev) 的 OSError 不再未捕获崩溃，返回 manifest
带 manifest_publish_status=BLOCKED_PUBLISH_REFUSED +
manifest_publish_error 并打印 stdout；prev 本身为目录时
不再 rename 移走植入树（原地不动），corrupt 植入物不动，
自写单链接 tmp 残留清理；已积累日文件不受影响，下轮
人工清植入后重试发布。同类：逐日发布 tmp 目录植入改
skipped 披露不崩溃；_migrate_legacy tmp/目标植入改
结构化跳过。正常发布 manifest 带
manifest_publish_status=PUBLISHED。

## P3-2：CSV 模板 SHA 文档不一致

根因不变（生成 CRLF、.gitattributes 入库 LF，内容等价）。
操作指南改双 SHA 明示：生成 CRLF
449abf563bdb90a31165010a972acc91b060f82dd7fd1efb17be5fe10ee57a86；
入库 LF
73bed88d6458b49944a9558642436b9c2acd5e7c607c97edd10c5b71c76d59f6，
并注明按介质选对应 SHA。回归测试实算双 SHA 与指南一致。

## P3-3：localStorage 畸形形状崩 render / 非法标签计进度

HTML 恢复时形状校验 sanitizeState：顶层非对象、labels
非对象、非法标签、垃圾时间戳、空 annotator、
REJECTED/垃圾 review_status 的条目一律丢弃不计数，
丢弃数在进度行披露（提示先导出备份核对）；非法
confidence/ambiguous 清空。labeledCount 只数规范标签。
页面重生成 SHA256
05c1da6a35bd92cd9fb28795c3491c7f54ae447eb16b3ae86bd6c63021ee695c
（原包 p8_label_pack.json 未改，SHA256
789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9，
100 样本标签全 null，盲性不变）。

## P3-4：导入丢字段 / 重复 last-wins / 垃圾行计进度

导入保真 confidence/reason/ambiguous（再导出不丢失，
改标保留三字段）；同 sample_id 重复行首行保留、重复
计数并在完成提示披露（不再静默 last-wins、applied
不虚高）；与已有记录任一字段不同即需 confirm 覆盖
（原仅标签不同）；pack_anchor 缺失/错误、空/垃圾
timestamp、空 annotator、垃圾/REJECTED review_status、
confidence 超 0..1、ambiguous 非 yes/no 的行跳过计数、
不计进度（review_status 空仍默认 PENDING_REVIEW，
与质量门一致地由下游复核）。

## 测试与冻结

+13 回归测试 validation/test_round28_p2_fix.py（两门一致
矩阵、fetch 植入真实 main()、指南双 SHA、Node vm 畸形
存储/导入探针）。全量 tests+validation 767 passed (665.41s, exit 0, baseline 754+13)。
重冻结 48 文件 manifest SHA256
ff1eed81564d4c3726254513371c03f407a2eadb849fc79ea2457d446b3b8f4d
drift={}（build_manifest 重建与落盘逐字一致，复跑 SHA
不变；取代 6c7f08f6，freeze_round
round28_p2_quality_gate_fix；evaluator
EXPECTED_MANIFEST_SHA256 / REGISTRY / L1_L12 矩阵同步）。

残余：同 UID ABA、父目录 symlink、真实环境五项
NOT VERIFIED；P8 待 frank 人工标注 0/100；holdout 待
积累至 >=13；NOT DEPLOYABLE，待独立复审。
