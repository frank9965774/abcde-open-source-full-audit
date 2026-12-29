# P8 Regime 人工盲标说明

状态：`BLOCKED_HUMAN`——样本包已生成，人工标注未完成。未标注前不得
计算分类准确率，不得用分类器输出冒充人工真值。

## 数据与样本（诚实披露）

- 数据源：本项目内真实 1m 快照 `validation/data/nvda_20261210_1m.csv`
  （390 根，09:31–16:00 ET）与 `validation/data/nvda_20261224_1m.csv`
  （210 根，09:31–13:00 ET，提前收盘），共 2 天 600 根，缺根 0。
  源文件 SHA256 见 `p8_label_pack_manifest.json`。
- 独立样本定义：同一交易日内互不重叠、连续 60 秒间隔的 30 根已完成
  1m K 线窗口（30 = `regime.RegimeConfig.lookback`）。
- 实际样本 20 个（13 + 7），目标 100，**SHORTFALL 80**。未插值、
  未复制/重叠窗口、未用合成数据凑数。补足到 100 还差 80 个窗口，
  需新增至少 7 个完整交易日的真实 1m 快照（每完整日最多 13 个
  独立窗口，6 天仅 78 个仍不足）。
- `docs/label_samples_blind.json`（394 个派生窗口）未用作数据源：
  其源文件不在本项目内、窗口互相重叠且含跨交易日窗口。
- 旧试标说明中的标签名（SINGLE_UPTREND / SIDEWAYS / RALLY_REVERSAL /
  DROP_BOUNCE）**作废**，一律使用下表与 `regime.Regime` 枚举一致的名称。

## 标注方法

只看样本窗口内 30 根已完成 K 线（及由窗口内数据计算的特征），判断
窗口结束时点的行情状态；不看窗口之后的价格、不看算法结果。
样本呈现顺序已用固定 seed 打乱。允许标 `UNKNOWN`，不强迫分类。

## 允许标签（与 regime.Regime 枚举一致）

| human_label | 含义 | 判断要点 |
|---|---|---|
| `UPTREND` | 单边上涨 | 整体持续抬高，高低点上移 |
| `DOWNTREND` | 单边下跌 | 整体持续走低，高低点下移 |
| `RANGE` | 横盘震荡 | 区间内来回，无明显方向 |
| `RALLY_FADE` | 冲高回落 | 先明显冲高，后明显回落 |
| `DIP_REBOUND` | 急跌反弹 | 先明显急跌，后明显反弹 |
| `UNKNOWN` | 未知 | 无法可靠判断/过渡状态 |

## 字段定义（p8_label_pack.json）

- `sample_id`：稳定 ID，由源文件 SHA256 与窗口起止时间戳哈希生成，
  复跑不变。
- `source_file` / `source_sha256`：源快照及完整性哈希。
- `window_start_et` / `window_end_et` / `label_point_et`：窗口起止与
  标注时点（美东时间，标注时点 = 窗口最后一根 K 线）。
- `bars`：窗口内 30 根 K 线（ts_ms、time_et、open/high/low/close、
  volume），全部 ≤ 标注时点，无未来数据。
- `features`：仅由窗口内 K 线计算：`change_pct` 窗口涨跌幅%、
  `sma10`/`sma30` 均线、`sma10_slope_5bar_pct` 短均线 5 根斜率%、
  `atr14`/`atr14_pct_of_close` 波动、`window_high`/`window_low`、
  `close_vs_sma10_pct`、`realized_vol_1m_pct` 1 分钟已实现波动%、
  `up_close_ratio` 上涨收盘占比、`volume_sum` 窗口成交量。
- `human_label`：盲标包内恒为 `null`；标签只填模板 CSV。

包内不含：未来收益、分类器预测、策略盈亏、信号等任何会污染盲标的
字段（校验器按字段名扫描拦截）。

## 填标与回读校验

在 `p8_label_template.csv` 逐行填：`human_label`（上表之一）、
`confidence`（0–1，可空）、`reason`（判断理由）、`ambiguous`
（yes/no，可空）、`reviewer`、`review_date`。未填行保持空白，
校验器如实报未标注数，不默认填值。

```bash
.venv/bin/python -m validation.p8_label_pack generate
.venv/bin/python -m validation.p8_label_pack validate
.venv/bin/python -m validation.p8_label_pack validate-labels
```

`validate-labels` 全部合法填满才报 `LABELED`，否则报
`BLOCKED_HUMAN` 并列出未标注/非法/重复/未知 ID 计数。
