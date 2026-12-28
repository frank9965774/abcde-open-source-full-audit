# 人工盲标说明（第一批10样本）
只看每张图30根已完成K线独立判断，不看算法结果。允许UNKNOWN，不强迫分类。
- SINGLE_UPTREND 单边上涨：整体持续抬高，高低点上移
- SINGLE_DOWNTREND 单边下跌：整体持续走低，高低点下移
- SIDEWAYS 横盘震荡：区间内来回，无明显方向
- RALLY_REVERSAL 冲高回落：先明显冲高，后明显回落
- DROP_BOUNCE 急跌反弹：先明显急跌，后明显反弹
- UNKNOWN 无法可靠判断
confidence人工填0-1，reason写判断理由，ambiguous填yes/no。

替换记录：样本74与77重叠25根，已替换为127（不同交易日，与其余9张无重叠，seed20261228）。旧sample_74保留审计。
