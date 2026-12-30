# P8 人工盲标包说明（给 frank，2026-12-30 第24轮）

状态：`BLOCKED_HUMAN`，进度 **0/100**。100 条全部由 frank 本人
标注后才允许计算 Regime 分类准确率；未满 100 不计算、不外推、
不用模型/分类器输出代替人工标签。本说明不含答案、模型倾向或
窗口之后的价格信息。

## 你要做的事（一次集中标注）

1. 打开离线标注页 `validation/P8_LABELING_100.html`
   （编号 1–100，每条是 30 根已完成 1 分钟 K 线的走势图与
   窗口内特征；不显示日期，量能已隐藏——Yahoo 量能不可靠）。
2. 只看该窗口内的 30 根 K 线，判断窗口结束时点的行情状态，
   在 `validation/p8_label_template.csv` 对应行填：
   - `human_label`：下表六选一；
   - `confidence`：0–1（可空）；
   - `reason`：一句话判断理由；
   - `ambiguous`：yes/no（可空，拿不准就标 yes）；
   - `reviewer`：frank；`review_date`：标注日期。
   - `pack_anchor` 列不要改（绑定样本包版本，改了校验会报
     anchor_mismatch）。
3. 拿不准的标 `UNKNOWN`，不要强迫分类；不要查窗口之后的
   行情、不要看任何算法/信号结果再标。
4. 填完告诉 Jarvis 跑校验：
   `.venv/bin/python -m validation.p8_label_pack validate-labels`
   只有 `labeled=100` 且 invalid/duplicates/unknown_ids 全空
   才算完成；中途部分标注只报进度，不算准确率。

## 允许标签

| human_label | 含义 |
|---|---|
| `UPTREND` | 单边上涨：整体持续抬高，高低点上移 |
| `DOWNTREND` | 单边下跌：整体持续走低，高低点下移 |
| `RANGE` | 横盘震荡：区间内来回，无明显方向 |
| `RALLY_FADE` | 冲高回落：先明显冲高，后明显回落 |
| `DIP_REBOUND` | 急跌反弹：先明显急跌，后明显反弹 |
| `UNKNOWN` | 未知：无法可靠判断/过渡状态 |

## 样本怎么来的（抽样方法与种子，可复现）

- 数据源：项目内真实 1m 快照 14 个交易日（2026-12-08 至
  2026-12-28，含 12-24 提前收盘 210 根，其余 13 日各 390 根，
  共 5280 根，缺根 0）。源文件 SHA256 见
  `validation/p8_label_pack_manifest.json`。
- 独立样本：同一交易日内互不重叠、连续 60 秒间隔的 30 根
  已完成 1m K 线窗口；候选独立窗口 176 个。
- 抽样：按源文件比例分层、固定 seed **20261229** 抽 100 个，
  呈现顺序同一 seed 打乱；SHORTFALL 0。未插值、未复制/
  重叠窗口、未用合成数据凑数。
- 每样本 `anchor_sha256` 绑定源 SHA + 窗口全部 bar 值；
  包 anchor =
  `f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631`，
  pack SHA256 =
  `789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9`。
- 盲标呈现：样本只含窗口内 bars（全部 ≤ 标注时点）与窗口内
  特征；不含未来收益、分类器预测、策略盈亏、信号字段
  （校验器按字段名扫描拦截，第24轮测试复核）。

## 复核与争议处理

- 第一遍标注完成后，`ambiguous=yes` 或 `confidence<0.5` 的
  样本列入复核清单，由 frank 本人隔日复看同一盲标呈现
  （仍不看未来/模型结果）后确认或改标；改标须在 `reason`
  注明「复核改标」及原标签，保留痕迹，不静默覆盖。
- 复核后仍拿不准的保留 `UNKNOWN`；不引入第二标注者冒充
  frank 真值，如将来引入须另行登记标注者与一致性统计，
  不与本包 100 条混算。
- 争议样本（复核前后不一致）单独计数披露；准确率计算时
  如实报告 UNKNOWN/争议占比，不删样本美化结果。

## 人工证据记录格式

每条标签的证据 = 模板 CSV 一行（sample_id / human_label /
confidence / reason / ambiguous / reviewer / review_date /
pack_anchor）。进度以 validate-labels 输出为准
（total/labeled/unlabeled/invalid/duplicates/unknown_ids/
anchor_mismatch），每次校验输出原文记入当轮报告。
2026-12-30 第24轮实测：validate ok（sample_count=100,
shortfall=0）；validate-labels `BLOCKED_HUMAN total=100
labeled=0 unlabeled=100 invalid=[] duplicates=[]
unknown_ids=[] anchor_mismatch=false`（exit 2 为预期阻塞码）；
pack 内 human_label 全 null、模板 human_label 全空。
