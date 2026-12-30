# P8 盲标操作指南（第28轮续作交付）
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

## 打开方式（真实文件位置，不编造链接）
文件：~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/validation/P8_LABELING_100.html
用浏览器直接打开该本地文件即可（file://），无需服务器/联网。
CSV 模板：validation/p8_label_template.csv（100 行，未标注全空）。
原包（只读，勿改）：validation/p8_label_pack.json
SHA256 789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
包 manifest SHA256 b3d66d26bae460ce76d6ffc9fe67b1b68bab850807f2acbc44d8f5fe0b778b82
页面模板 SHA256 05c1da6a35bd92cd9fb28795c3491c7f54ae447eb16b3ae86bd6c63021ee695c
（第28轮 P2 修复后重生成：localStorage 形状校验+非法标签过滤、
导入保真 confidence/reason/ambiguous+重复行首行保留披露+导入校验）
CSV 模板 SHA256（双口径，内容等价仅换行不同）：
生成字节 CRLF 449abf563bdb90a31165010a972acc91b060f82dd7fd1efb17be5fe10ee57a86
入库落盘 LF 73bed88d6458b49944a9558642436b9c2acd5e7c607c97edd10c5b71c76d59f6
（.gitattributes `*.csv text eol=lf` 入库转 LF；核对时按所在
介质选对应 SHA，勿混用）
pack_anchor f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631

## 使用
1. 页首填 annotator_id（必填，如 frank）。
2. 每样本仅 30 根 1m OHLC 蜡烛图，无日期/特征/模型/未来/预填。
   点标签：UP 单边上涨 / DOWN 单边下跌 / SIDEWAYS 横盘震荡 /
   RALLY_FADE 冲高回落 / DROP_BOUNCE 急跌反弹 / UNKNOWN 未知。
   导出 CSV 中 human_label 为规范名 UPTREND/DOWNTREND/RANGE/
   RALLY_FADE/DIP_REBOUND/UNKNOWN（与 pack/regime 枚举一致，
   别名仅显示，避免错版校验失败）。
3. 点选即自动保存到本机浏览器 localStorage 并更新进度
   （已标注 x/100）；再点同一标签取消。保存仅在本机浏览器，
   不同步任何服务器；换设备/清缓存会丢失。
4. 导出 CSV：下载 p8_labels_export.csv（100 行，含
   sample_id/human_label/annotation_timestamp/annotator_id/
   review_status=PENDING_REVIEW/pack_anchor），备份并交回。
5. 导入 CSV 续标：选之前导出的 CSV；覆盖已有不同记录前确认；
   pack_anchor 缺失/错误、未知 ID、非法标签、空/垃圾时间戳、
   空 annotator、垃圾/REJECTED review_status、confidence 超
   0..1、ambiguous 非 yes/no 的行跳过并报数，不计进度；同
   sample_id 重复行保留首行并报数；confidence/reason/
   ambiguous 导入保真，再导出不丢失。
6. 交回后运行质量审计：
   .venv/bin/python -m validation.p8_label_quality_audit <csv>
   0-99 条 BLOCKED_HUMAN；100 条合法 READY_FOR_REVIEW 待复核。
   合法=规范标签+可解析时间戳+annotator 非空+review_status
   为 PENDING_REVIEW/REVIEWED（REJECTED 不计）+confidence
   空或 0..1+ambiguous 空或 yes/no+每行 pack_anchor 正确。
   质量审计与 validate-labels 同一核心门，结论一致。
绝不代标；当前 0/100 BLOCKED_HUMAN。
