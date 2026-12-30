# NVDA Adaptive KDJ 第28轮续作独立审计报告

审计对象：开发续作 HEAD `02ef155d36ea0f7d1cdb41d89685ece28aeb7cf9`
（基线 434db59 round29 审计 PASS / 开发 9aed8db；round28 开发
70f2040、审计 dd82568 PASS）。manifest47 SHA256
`637e8cb59af1299aff0769e2af5b7cc8369f2cf1b260b348775e81f6ece0b6d8`。
审计方与开发隔离：全部证据为审计方在隔离 worktree
（02ef155 与修复前 434db59 对照）自写探针独立重执行，
不引用开发自报 715 passed 作证据（全量见下，审计方重跑）。
未连券商、未下单、未部署、未改正式系统、未购买、未删历史、
未代标 P8。真实环境五项 NOT VERIFIED，NOT DEPLOYABLE。

## 结论：PARTIAL（NOT PASS）— 新 P2 先修，P3 披露

- CODE_SECURITY: PARTIAL（tmp/corrupt 目录 P3 本体已关闭；
  残余同类崩溃 P3，fail-closed）
- STRATEGY_VALIDATION: PARTIAL（holdout 1/13 未偷看未调参；
  滑点双池 n=0 INSUFFICIENT_DATA；策略有效性 NOT VERIFIED）
- REAL_ENVIRONMENT: NOT VERIFIED（五项均未执行）
- DEPLOYMENT: FAIL / NOT DEPLOYABLE（安全门未解除）
- P8_HUMAN_LABELING: PARTIAL / BLOCKED_HUMAN 0/100
  （原包与盲性完好；新 P2 质量门 fail-open 先修）

新问题：P2 x1（P8 质量门），P3 x4（见下）。无 P0/P1。

## 0. 真实状态核对

- 主树 HEAD=02ef155，与任务一致；审计开始时主树已有并发
  round30 未提交改动（14 modified + 5 untracked，含
  deployment/safe_io.py、test_security_round30.py 等），
  非本轮审计对象，审计未触碰、未提交它们。三脏文件
  （NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、autonomous_engine/
  coding_agent.py、autonomous_engine/engine.py）未被
  02ef155 提交包含，审计亦未改。
- manifest47 独立重算（build_manifest 重建比对）：
  47 entries，SHA=637e8cb5…，drift={}，freeze_round=
  round28_continuation_tmp_dir_p8_delivery，evaluator
  EXPECTED_MANIFEST_SHA256/REGISTRY/矩阵/ROUND28_MANIFEST
  四处一致。validation/holdout_evaluator.py 原始字节 SHA
  与 manifest 条目不同是既有 constant-normalized 设计，
  非 drift（重算证明）。
- diff 434db59..02ef155 共 20 文件，无密钥/token 命中。

## 1. FIFO/安全读/身份 + tmp/corrupt 目录 P3（探针 87 项）

修复前对照（434db59 worktree，审计方复现）：
- tmp 名植入目录：_write_tmp_no_follow 抛
  IsADirectoryError（unlink 目录）崩溃。
- DATA_MANIFEST.corrupt.json 植入目录：fetch main()
  rename 抛 IsADirectoryError 崩溃，manifest 不发布。

修复后（02ef155）：
- tmp 目录（空/非空）：结构化 OSError "tmp path is a
  directory, refused"，永不 rmtree，目录内文件完好。
- corrupt 目录：main() 实际路径（monkeypatch
  holdout_dir/fetch/parse 注入，空 days）完成发布，
  先前 manifest 保存为 corrupt.1.json，植入目录不动，
  run_history 如实记录 preserved as corrupt.1。
  corrupt+corrupt.1 双目录 -> corrupt.2；三名全植入
  （目录/FIFO/symlink/dangling 组合）-> 历史披露
  "could not be preserved"，植入物不动，manifest 照常
  发布；corrupt 名已有旧 regular 文件时不覆写、改存 .1；
  prev 为 FIFO/symlink->victim/目录时 rename 移动名本身，
  victim 字节不变。
- tmp 植入 FIFO/symlink/dangling/hardlink/socket/
  symlink->目录/陈旧 regular：全部不阻塞（<2s 实测毫秒级）、
  victim 不变、dangling 目标不创建、最终写入 NEW。
- ABA（lstat 后、open 前替换为 symlink/hardlink/FIFO/
  目录/dangling）：全部拒绝、victim 不变、不阻塞；
  替换为另一 single-link regular 仍被截断——既有同 UID
  ABA 残余，已披露，非新问题。
- safe_read_regular_file / read_day_file_no_symlink 抽查：
  FIFO/symlink/dangling/hardlink/目录结构化拒绝不阻塞；
  多名同 inode 两名均拒绝；读期间替换拒绝；
  BOM/NUL 日文件 day-read 拒绝；非法 UTF-8 字节层返回、
  解码层拒绝（计数面结构化）；完整日形状抽查 normal/
  CRLF 计 1，BOM/NUL 拒，非法 UTF-8/超大字段（200000）
  在 parse 层抛 UnicodeDecodeError/csv.Error 由计数面
  结构化处理（既有 round27 续作行为，未回归）。
- 开发测试弱点（披露）：test_corrupt_manifest_dir_plant_
  fallback 是复制逻辑的隔离复刻 + 源码字符串断言，
  未调用真实 main()；审计方已用真实 main() 补验（上）。

新 P3-1（同类残余，fail-closed）：DATA_MANIFEST.json 本身
为目录且 corrupt 三名全植入目录时，main() 在
tmp.replace(prev) 抛未捕获 IsADirectoryError 崩溃，
manifest 不发布、tmp 残留、植入物不动。另 tmp 名目录
植入时 main() 发布阶段抛未捕获 OSError 崩溃积累
（结构化信息、fail-closed、无数据丢失，但积累停摆
需人工清植入）。建议下轮统一结构化拒绝/披露后继续或
明确停摆状态，勿未捕获崩溃。

## 2. P8 原包/HTML/CSV/质量审计（探针 98 + Node 38 项）

原包完好：
- p8_label_pack.json SHA256 789ef2f5… 与交付声明一致，
  未重生成；100 样本、唯一 ID 100、每样本 30 根、
  human_label 全 null 无预填、allowed_labels 六规范名。
- bars 逐样本连续 60s、起止与 window 一致、OHLC 自洽、
  无未来根（末根=label point）；pack_anchor
  f7ffa96d… 重算一致且顺序敏感。
- HTML SHA256 b4b954e9… 与声明一致，且
  build_html(pack)==落盘文件（确定性）；100 section/
  100 SVG/每图恰 30 蜡烛（rect+line 各 30）/600 标签
  按钮（六标签各 100）；ID 顺序与 pack 一致；泄漏扫描
  无日期/source_file/window_start/features/change_pct/
  sma10/atr14/ts_ms/time_et/volume/classifier/prediction/
  future_return，无特征数值、无预填（stamp 全未标注）。
- 别名映射无歧义：UP=UPTREND、DOWN=DOWNTREND、
  SIDEWAYS=RANGE、DROP_BOUNCE=DIP_REBOUND，
  RALLY_FADE/UNKNOWN 同名；别名唯一、非规范名不与
  其他规范名碰撞；按钮 data-label 与导出 CSV 恒规范名。
  注意：导入/质量审计只认规范名，手填别名 UP 会被
  跳过/判 invalid（指南已声明填规范名，属可用性提示）。
- CSV 模板：100 行、表头九字段超集
  sample_id/human_label/annotation_timestamp/annotator_id/
  review_status/confidence/reason/ambiguous/pack_anchor，
  未标注字段全空、anchor 全行正确、ID 顺序一致。
- Node 无头自写探针（vm 沙箱真实页面脚本）：
  pick->localStorage 自动保存->重开恢复->进度文本、
  无 annotator 拦截、改标/再点取消、导出 101 行
  表头/规范名/anchor/未标注空、导入 valid/错 anchor
  跳过/别名跳过/未知+非法+空行跳过计数、覆盖不同
  标签 confirm 拒绝保旧、引号 annotator 导入导出
  requote、BOM+CRLF 导入、parseCSV 引号换行/无末尾
  换行——均如预期。

新 P2（先修）：P8 质量门 fail-open 且两门不一致。
- 100 条 review_status=REJECTED：quality audit 返回
  READY_FOR_REVIEW（labeled=100, errors=[]），
  validate_labels 返回 LABELED。与 quality audit 自身
  docstring「review_status must be PENDING_REVIEW or
  REVIEWED」直接矛盾；被复核拒绝的标签不应计为有效
  100/100。当前 0/100 且 READY 仍需人工复核、无交易
  影响，故非 P0/P1；但若下游信任 READY/LABELED，
  rejected 标签可冒充真值推进，故 P2 先修。
- 同门其他 fail-open：pack_anchor 全空或整列缺失仍
  READY（anchor 绑定被绕过）；annotation_timestamp
  垃圾字符串仍 READY（只查非空）；confidence=99/
  ambiguous=maybe 仍 READY，而 validate_labels 对此
  BLOCKED；反之 validate_labels 不查 timestamp/
  annotator/review_status 非空（仅标签 100 条即
  LABELED），quality audit 查。两门结论可互相矛盾。
  修复要求：REJECTED 不计有效且 BLOCKED；anchor
  必填且相等；timestamp 可解析；confidence/ambiguous
  与 validate_labels 同口径；两门统一并加回归测试
  （含 REJECTED/空 anchor/垃圾 ts/conf99）。

新 P3-2：CSV 模板 SHA 文档不一致。操作指南声明
449abf56…，落盘文件实测 73bed88d…。根因：
label_template_csv() 生成 CRLF 字节（SHA=449abf56…），
.gitattributes `*.csv text eol=lf` 入库转 LF
（SHA=73bed88d…）。内容等价，但 frank 按指南核 SHA
必然对不上。修复：指南改落盘 SHA 或注明 CRLF 生成/
LF 落盘双 SHA。页面 HTML SHA b4b954e9… 核对一致。

新 P3-3：localStorage 畸形形状崩页。存储为 `{}`/
labels=null/顶层 array/string 时 render/labeledCount
抛 TypeError（bad JSON 反而被 catch 恢复）；存储中
非法标签值计入进度。KEY 已 anchor 绑定，正常使用
不易触发，但格式演进/篡改即砖页且导出亦崩。
修复：恢复时形状校验+非法标签过滤，异常回退空状态
并提示导出备份。

新 P3-4：导入数据丢失/静默覆盖。导入 CSV 的
confidence/reason/ambiguous 再导出全空（丢失）；
同 ID 重复行 last-wins 且 applied 计数虚高、无
confirm；同标签不同 ts/annotator 静默覆盖；
garbage review_status/空 ts/空 annotator 导入计入
进度（下游质量审计 fail-closed 拦截，故 P3）。
修复：保真导入三字段、重复行报错/确认、导入校验
review_status/ts/annotator。

质量审计正常路径：0/1/99 BLOCKED_HUMAN，100
PENDING_REVIEW/REVIEWED READY_FOR_REVIEW；别名/
小写/缺 ts/缺 annotator/垃圾或空 review_status/
错 anchor/乱序/重复 ID/未知 ID/BOM/空文本均
BLOCKED_HUMAN。P8 现状 0/100 BLOCKED_HUMAN，未代标。

## 3. Holdout/滑点/文档矩阵

- Holdout 权威目录只读核对（未看 OHLC 表现）：
  nvda_20261229_1m.csv 单链接 regular，DATA_MANIFEST
  holdout_days_accumulated=1、NOT_EVALUATED_
  ACCUMULATION_ONLY、written_new_days=[]；1/13，
  >=13 门未推进，无未来泄漏、无调参。
- 滑点双池 REAL/PAPER_DEMO n=0、INSUFFICIENT_DATA
  （slippage_calibration_results.json 实读）；
  2/5/10bps 仅压力假设，未宣称校准。
- 文档矩阵：L1_L12 矩阵与 REGISTRY 的 round28 续作
  条目与 manifest SHA/47/holdout 1/13/滑点 n=0/P8
  0/100/真实环境五项 NOT VERIFIED/NOT DEPLOYABLE
  一致；但矩阵/指南未披露上述新 P2/P3（本报告披露，
  修复轮同步）。安全报告称 corrupt 植入物不动——
  prev 本身为目录时会被 rename 移走（见 P3-1 语境），
  表述需限定。

## 4. 全量重跑（审计方，隔离 worktree 02ef155）

命令（隔离 worktree /tmp/audit28c @02ef155，主树 venv）：
`.venv/bin/python -m pytest tests validation -q -p no:cacheprovider`
结果：**715 passed in 969.74s，exit 0**（审计机并发负载，
时长长于开发自报 667.77s；通过数与开发自报一致，但
证据为审计方独立重跑）。探针合计：安全/tmp/corrupt
87 项 + P8 Python 98 项 + Node JS 38 项 + 完整日形状
抽查 6 变体 + 修复前对照 2 项。

开发自报 715 passed（667.77s）与审计重跑分别报告，
不互引为证据。

## 残余与下一步

1. 先修 P2 P8 质量门统一（REJECTED/anchor/ts/
   confidence/ambiguous/两门一致）+ 回归测试，
   再独立复审；修复前 P8 仍 0/100 BLOCKED_HUMAN，
   不得用 READY/LABELED 推进真值。
2. P3-1..P3-4 下轮修复或书面披露接受。
3. holdout 继续只读积累至 >=13；滑点待真实样本；
   P8 待 frank 人工标注（规范名，勿填别名）。
4. 真实环境五项 NOT VERIFIED；NOT DEPLOYABLE；
   安全门未解除，禁止实盘/部署。
