# 架构

engine: NautilusTrader适配层（未启动）
market_data: NVDA行情接口
indicators: 三组KDJ 9,3,3 / 14,3,3 / 21,3,3
regime: 五种行情识别
strategies: 六类策略接口
signal_engine: 融合/评分/冲突/频率限制接口
risk: 仅接口，无未批准阈值
execution/portfolio/database: 独立模拟执行/资金/数据库
monitoring/reporting/backtesting: 监控/日报/回测（未运行）
隔离：独立目录/venv/数据库/日志，不读旧四版数据库，不改旧进程。
