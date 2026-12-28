"""独立数据库设计（未创建正式库）：account/positions/orders/fills/trades/second_records/minute_records/signal_events。手续费买2.10卖2.10往返4.20，滑点单列。"""
FEE_BUY=2.10; FEE_SELL=2.10; FEE_ROUND_TRIP=4.20
SCHEMA="""
CREATE TABLE IF NOT EXISTS account(id INTEGER PRIMARY KEY, cash REAL, initial REAL);
CREATE TABLE IF NOT EXISTS positions(symbol TEXT, qty REAL, avg_price REAL);
CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY, symbol TEXT, side TEXT, qty REAL, price REAL, status TEXT, ts TEXT);
CREATE TABLE IF NOT EXISTS fills(id TEXT PRIMARY KEY, order_id TEXT, price REAL, qty REAL, fee REAL, slippage REAL, ts TEXT);
CREATE TABLE IF NOT EXISTS trades(id INTEGER PRIMARY KEY, buy_price REAL, sell_price REAL, qty REAL, gross REAL, fees REAL, slippage REAL, net REAL, ts TEXT);
CREATE TABLE IF NOT EXISTS second_records(ts TEXT, price REAL, fresh INTEGER);
CREATE TABLE IF NOT EXISTS minute_records(ts TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);
CREATE TABLE IF NOT EXISTS signal_events(ts TEXT, strategy TEXT, direction TEXT, score REAL, reason TEXT);
"""
