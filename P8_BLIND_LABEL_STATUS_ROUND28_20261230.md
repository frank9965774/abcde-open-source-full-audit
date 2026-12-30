# P8 盲标状态（2026-12-30 第28轮，开发方初稿）

状态：**BLOCKED_HUMAN，覆盖率 0/100（0%）**。未满 100
不算准确率、不外推、不用模型输出代替人工标签、
不伪造标签。等 frank 盲标。

## 入口核实（本轮实测存在）

- HTML 入口：`validation/P8_LABELING_100.html` 存在，
  SHA256 `31ac52bfb54ad048b3d7fcea32d4d9a29cae115e040dad1ecc6b2c27a625f82c`
  （与第27轮一致，未改）。
- CSV 入口：`validation/p8_label_template.csv` 存在，
  SHA256 `2dab4ff33c94c06fd8a8db5cfe4744ff80f0323445974ad183e36138b048a3c7`，
  100 行样本 human_label 全空（本轮实测 labeled=0）。
- manifest `validation/p8_label_pack_manifest.json`
  status=BLOCKED_HUMAN，sample_count=100。
- 本轮 p8 读取面改安全单次读取（源 CSV/pack/labels
  FIFO/symlink 结构化拒绝不挂死），样本包内容未改。

操作：打开 HTML 离线盲标，填 CSV human_label 六选一，
填完发回跑
`.venv/bin/python -m validation.p8_label_pack validate-labels`。
真实环境五项 NOT VERIFIED，**NOT DEPLOYABLE**。
