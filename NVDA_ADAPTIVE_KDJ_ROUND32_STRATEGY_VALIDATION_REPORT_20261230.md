# Round32 策略验证报告：六类 Regime 自适应应对研究（2026-12-30）

口径（独立回测，开发数据非 holdout）：validation/data +
data_extra 共 20 天 1m；KDJ(9,3,3) 已收盘金叉、下一根 open 入场；
regime=信号 bar 结尾 30 根窗口 classify_window；TP/SL 网格
(0.15/0.25, 0.30/0.25, 0.15/0.15, 0.40/0.30, 0.60/0.40)%；
同 bar 双触发 SL 优先（保守）；最长持有 30 根超时 close 出；
假金叉=10 根内先触 -0.15% 或未触 +0.15%。成本：手续费往返
0.0054%（$4.20/$78,000 记账口径）+ 假设滑点 0.02%/边
（REAL/PAPER_DEMO 双池 n=0 INSUFFICIENT_DATA，假设非实测），
往返成本合计 0.0454%。信号未做持仓去重/冷却（重叠信号全计，
频率与总收益不可直接当组合结果）。结果/信号/数据与代码 SHA：
experiments/round32_regime/regime_research_results.json
(4f779ecf…)、signals.json (a0a5b8e0…)。

共 603 信号（30.2/天）。流式 regime 分布（bar）：RANGE 1755、
UNKNOWN 1494、RALLY_FADE 1331、DIP_REBOUND 1142、UPTREND 803、
DOWNTREND 515。主要转换：RANGE->UNKNOWN 47、UNKNOWN->RANGE 45、
UNKNOWN->DIP_REBOUND 43、UNKNOWN->RALLY_FADE 42、
RALLY_FADE->UNKNOWN 41、RALLY_FADE->DIP_REBOUND 37；
RANGE->UPTREND 12、UPTREND->RALLY_FADE 15、
DOWNTREND->DIP_REBOUND 10、DIP_REBOUND->DOWNTREND 2。
UNKNOWN 占比高=引擎保守，未验证前不可当交易过滤器。

六类（信号数/天、假金叉率、候选格净期望%/笔；全网格见 JSON）：
- UPTREND 72、3.6/天、假 48.6%：TP0.6/SL0.4 净 +0.069
  （毛 +0.114，胜率 52.8%，均持 22.8 根，MAE -0.219%）；
  TP0.15/SL0.25 净 -0.031。宽 TP 才正=趋势延续吃尾部，
  但超时出 40/72，样本内选择。
- DOWNTREND 39、2.0/天、假 46.2%：最好 TP0.4/SL0.3 净 -0.000
  （毛 +0.045），其余全负。下跌中金叉无净优势证据。
- RANGE 136、6.8/天、假 50.7%：全格净负（最好 TP0.6/SL0.4
  -0.004），频率高、手续费+滑点侵蚀（136 笔成本合计 6.17%
  名义）吃掉毛边际。候选应对：RANGE 降频/不做，未验证。
- RALLY_FADE 72、3.6/天、假 48.6%：TP0.4/SL0.3 净 +0.043、
  TP0.3/SL0.25 +0.025；窄 TP 全负。冲高回落里金叉更像
  二次上冲尾部，样本内。
- DIP_REBOUND 91、4.6/天、假 51.6%（最高）：全格净负
  （最好 TP0.15/SL0.15 -0.050），毛期望亦多为负。
  急跌反弹金叉追高嫌疑最强，候选应对：禁用/等确认，未验证。
- UNKNOWN 193、9.7/天、假 44.0%：TP0.6/SL0.4 净 +0.018，
  其余负。UNKNOWN 不是可交易类别，此正格只说明宽 TP/SL
  在开发集吃尾部。

结论（负结果如实）：30 格中 24 格净期望为负；6 个正格集中在
宽 TP（0.4-0.6%）且为样本内网格最优选择偏差，20 天开发数据、
信号重叠、滑点假设、regime 阈值未样本外验证。不得宣称
自适应应对有效，禁投入交易。样本外/PAPER_DEMO 未验证；
holdout 未触碰；NOT DEPLOYABLE。下一步：预注册参数+新开发日
样本外、持仓去重/冷却、真实滑点积累后再评估。
