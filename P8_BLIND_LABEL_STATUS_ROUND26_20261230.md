# P8 盲标状态（2026-12-30 第26轮）

状态：**BLOCKED_HUMAN，覆盖率 0/100（0%），争议率 N/A**
（无标签无从算争议）。未满 100 不算准确率、不外推、不用
模型/分类器输出代替人工标签。第26轮开发与独立审计均确认
BLOCKED_HUMAN 0/100，标签全空，等 frank 盲标。

## 原 pack anchor 与入口核实（本轮实测存在）

- pack SHA256 =
  `789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9`
  与 validation/p8_label_pack_manifest.json 的 pack_sha256 一致。
- 原 pack anchor =
  `f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631`，
  模板 100 行 pack_anchor 全部一致（本轮抽查首行一致，
  模板共 101 行含表头）。
- HTML 入口存在：`validation/P8_LABELING_100.html`，
  SHA256 `31ac52bfb54ad048b3d7fcea32d4d9a29cae115e040dad1ecc6b2c27a625f82c`。
- CSV 入口存在：`validation/p8_label_template.csv`，
  SHA256 `2dab4ff33c94c06fd8a8db5cfe4744ff80f0323445974ad183e36138b048a3c7`。
- manifest 文件：`validation/p8_label_pack_manifest.json`，
  SHA256 `b3d66d26bae460ce76d6ffc9fe67b1b68bab850807f2acbc44d8f5fe0b778b82`，
  status=BLOCKED_HUMAN，sample_count=100，seed 20261229，
  30 根窗口。
- 样本 100 条 human_label 全 null；模板 human_label 全空；
  无答案类字段。validate-labels 预期 BLOCKED_HUMAN
  labeled=0 unlabeled=100。

## frank 直接操作入口

1. 打开 `validation/P8_LABELING_100.html`（离线网页，
   编号 1–100，每条 30 根已完成 1 分钟 K 线；不显示日期、
   量能隐藏），浏览器打开即可，不用联网、不用登录。
2. 填 `validation/p8_label_template.csv`：human_label 六选一
   UPTREND/DOWNTREND/RANGE/RALLY_FADE/DIP_REBOUND/UNKNOWN
   （拿不准填 UNKNOWN，不要硬猜）；confidence 0–1 可空；
   reason 一句话；ambiguous yes/no 可空；reviewer 填 frank；
   review_date 填标注日期；pack_anchor 列不要改。
3. 只看窗口内 30 根判断；不要查窗口之后行情、不要看算法/
   信号结果再标（盲标才有效）。
4. 填完把 CSV 发回 Jarvis 跑
   `.venv/bin/python -m validation.p8_label_pack validate-labels`；
   labeled=100 且 invalid/duplicates/unknown_ids 全空才算完成。
   中途部分标注只报进度，不算准确率。

真实环境五项 NOT VERIFIED，**NOT DEPLOYABLE**。
