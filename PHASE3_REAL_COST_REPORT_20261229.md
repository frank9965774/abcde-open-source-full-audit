# NVDA KDJ V2 PHASE3 真实成本校准报告 2026-12-29
STAGING ONLY — STRICT NO ORDER。本阶段未下任何订单（含Demo），未改正式engine/配置/DB/资金，未重启六进程（前后均6个运行）。
正式 engine.py SHA256 8ea5184f6d4492f9e9347cae63865e0b5a88a046028cc1cc21be19aef3eaf2c6（与审计一致未改）
entry_engine_v2.py SHA256 f6ef0a904751baa43ac059730b03b6d95fc5e31f16f5c0f42d538ce2faf8be89（冻结未改）

## 真实行情采集（只读）
接口：POST /v1/quote/quotes（last/over_night_quote带timestamp）、POST /v1/quote/depth（bid/ask各仅1档，LV1，depth无timestamp=unavailable，order_num=0）。
窗口 2026-12-29T04:14:03Z–04:17:34Z（美东夜盘），60样本，quote_capture.csv。
- spread中位0.03美元，P75 0.03，P90 0.04，P95 0.0405，最大0.05
- spread/mid中位0.0211%，P90 0.0281%，最大0.0352%
- bid/ask量中位各35股 —— 远小于四版单版约140股订单，顶档深度不足，market impact无法由本数据测得
- quote_age中位0.007s，P90 3.53s，最大6.98s；接口RTT中位1.53s，P90 1.85s
- 开盘/正常/午间/收盘/高低波动段：本轮夜盘未采集，全部unavailable，未估计冒充。

## 成本重评估（C入场，45日16976根，扣4.20/轮）
成本分列：手续费4.20/轮；spread成本=半spread/边（中位0.0105%/边，P90 0.0141%/边）；模拟滑点另列0.025%/0.05%/边；延迟影响未量化（RTT1.5s+age P90 3.5s）。
零滑点：TP4/SL25 +781.66，TP5/SL25 +1179.83，TP6/SL25 +1418.40，TP4/ATR +1341.84，TP5/ATR +1395.72，TP6/ATR +1289.36
实测夜盘中位半spread：+311.60 / +793.91 / +373.13 / +825.47 / +843.89 / +561.19（全正，但仅spread、无impact无延迟）
实测P90半spread：+24.65 / +570.85 / +158.28 / +545.00 / +727.08 / +346.07
0.025%/边滑点：-922.07 / -183.98 / -564.31 / -235.26 / +71.94 / -436.14（近全负）
退出（TP6）：fixed+1418.40 struct+1460.04 hold60+1528.13 trailing40/20+861.57；0.025%滑点后全负。
每笔期望/PF/回撤/连亏/胜率/分行情收益见results_phase3.json。

## 回测审计
- 入场信号收盘bar i、i+1开盘成交；3M/5M只用end<=i已收盘；ATR用入场前已收盘bar。无未来泄漏发现。
- 同根TP/SL：SL先判（保守）。
- Phase2滚动回撤0.0 bug确认：roll stats传equity=[]导致mdd恒0；本阶段用逐笔权益重算，滚动15日mdd为-260至-837美元，滚动净利0.025%滑点下前5窗全负、后2窗转正，不稳定。
- 训练/验证/测试=27/9/9日时序切分；参数排名只用train+valid（0.025%滑点下六组train+valid全负，最优TP5/ATR -347.66），test未触碰段反而多为正（TP5/ATR +417.08/33笔）——样本段间严重不一致，过拟合/行情段依赖明显，不得用test挑参数。

## 验收结论：INSUFFICIENT DATA（不通过部署）
1. 只有夜盘3.5分钟60样本，无盘中各时段spread，不能代表RTH成本。
2. depth仅1档35股<订单140股，真实impact/成交滑点未测得（本阶段禁下单，无新成交记录）。
3. 仅扣spread后期望为正，但加0.025%/边即近全负，安全边际不存在；延迟成本未量化。
4. train+valid全负、test转正，滚动窗口失稳，45天样本不足。
下一步：盘中时段只读采集全天spread（开盘/午间/收盘分段）+ 用既有Demo成交记录校准impact后复测；在此之前禁止部署。

## 文件SHA256
backtest_phase3.py d04d4dd530479912d3557b770740564f5d10ba5fb4388e63dfef62df0e6f8e11
capture_quotes.py b6f90cf2098075b1813300de088ae4faba976fad9d77bf32182b776660c5705a
quote_capture.csv 6aef2bc53fbca42d2e08e969dc251866c03d41198752a9e637af4a5c1a4fdb75
results_phase3.json d24fcc0bada6fea68723b552d79f3adeccc732b1a92da6abece9edfc77c58868
spread_statistics.json 5f58271f312d1a2a2a981cea58272b3aa34d42402e5fe88c821a4fa767cd40ff
spread_stats.py 2fb508f3d4512cdd3859c904c7dadfdf9ce788e6ca71848836493d19d55c58ac
tests/test_phase3.py 365d914c9e632b8e4ace49206baf530e432bd24ed0d4db1e9d462a64b8984b20
测试：ALL TESTS PASS 60
