# P8 盲标状态（2026-12-30 第25轮）

状态：**BLOCKED_HUMAN，覆盖率 0/100（0%），争议率 N/A**
（无标签无从算争议）。未满 100 不算准确率、不外推、不用
模型/分类器输出代替人工标签。

## 本轮核实（实测）
- pack SHA256 =
  `789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9`
  与 p8_label_pack_manifest.json 的 pack_sha256 一致。
- pack anchor =
  `f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631`，
  模板 100 行 pack_anchor 全部一致。
- 样本 100 条，human_label 全 null；模板 100 行 human_label
  全空；样本字段无答案类字段（future/prediction/pnl/signal/
  answer/classifier/regime_label/model 扫描无命中，本轮新增
  回归测试锁定）。
- validate：ok=true, sample_count=100, shortfall=0。
- validate-labels：BLOCKED_HUMAN total=100 labeled=0
  unlabeled=100 invalid=[] duplicates=[] unknown_ids=[]
  anchor_mismatch=false（exit 2 为预期阻塞码）。
- 文件哈希：p8_label_template.csv
  `2dab4ff33c94c06fd8a8db5cfe4744ff80f0323445974ad183e36138b048a3c7`；
  P8_LABELING_100.html
  `31ac52bfb54ad048b3d7fcea32d4d9a29cae115e040dad1ecc6b2c27a625f82c`；
  p8_label_pack_manifest.json
  `b3d66d26bae460ce76d6ffc9fe67b1b68bab850807f2acbc44d8f5fe0b778b82`。
- 抽样：seed 20261229，30 根窗口，源 14 日 5280 根（详见
  validation/P8_BLIND_LABEL_PACK_INSTRUCTIONS_20261230.md）。

## frank 直接操作入口（完整说明）
1. 打开看图页：项目内 `validation/P8_LABELING_100.html`
   （离线网页，编号 1–100，每条 30 根已完成 1 分钟 K 线图；
   不显示日期、量能隐藏）。在电脑/手机浏览器打开该文件即可，
   不用联网、不用登录。
2. 填表文件：`validation/p8_label_template.csv`，逐行填：
   - `human_label` 六选一：UPTREND（单边上涨）/ DOWNTREND
     （单边下跌）/ RANGE（横盘震荡）/ RALLY_FADE（冲高回落）
     / DIP_REBOUND（急跌反弹）/ UNKNOWN（拿不准就填这个，
     不要硬猜）；
   - `confidence` 0–1（可空）；`reason` 一句话理由；
   - `ambiguous` yes/no（可空，拿不准填 yes）；
   - `reviewer` 填 frank；`review_date` 填标注日期；
   - `pack_anchor` 列不要改（改了校验报 anchor_mismatch）。
3. 只看窗口内 30 根 K 线判断；不要查窗口之后的行情、不要
   看任何算法/信号结果再标（盲标才有效）。
4. 提交回传：填完把 CSV 发回给 Jarvis（或告诉 Jarvis 已填
   好），由 Jarvis 跑校验
   `.venv/bin/python -m validation.p8_label_pack validate-labels`；
   只有 labeled=100 且 invalid/duplicates/unknown_ids 全空
   才算完成。中途部分标注只报进度，不算准确率。
5. 复核：ambiguous=yes 或 confidence<0.5 的样本隔日复看
   同一盲标图确认/改标，改标在 reason 注明「复核改标」及
   原标签；仍拿不准保留 UNKNOWN；争议样本单独计数披露，
   不删样本。
