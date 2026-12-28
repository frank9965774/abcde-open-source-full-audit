# 接口架构设计（方案C：先独立模拟验证，成熟后考虑长桥真实交易）
状态：接口基础已实施（字段/枚举/校验/幂等内存版/手续费），数据库级跨进程幂等未实现，重启后幂等记录丢失。设计预留不等于已实现。安全门 BLOCKED，默认 PAPER。

## 架构图
```
数据源(Futu/Longbridge/其他)
  -> MarketDataProvider Adapter（各数据源独立）
  -> DataNormalizer（统一1分钟K线、UTC、已完成标记、去重/缺失/异常检查）
  -> 核心策略（KDJ/行情识别/六策略/信号引擎，只读标准化数据，不绑定券商）
  -> SafetyGate（PAPER默认，真实交易禁止）
  -> ExecutionProvider
       |- SimExecution（当前唯一实现方向：模拟订单/成交/手续费2.10+2.10/滑点单列）
       |- LongbridgeAdapter（仅设计预留：不连接、不读资产、不下单、不申请权限）
  -> 独立数据库/日志/日报（模拟与未来真实彻底隔离）
```

## 统一行情结构 Bar
symbol=NVDA, ts_utc, tz_original, open/high/low/close/volume, completed(bool), source(str)
规则：completed=False的形成中K线不得确认信号；未来时间戳数据拒绝进入策略。

## 统一订单/成交结构
Order: id, symbol, side(BUY/SELL), qty, limit_price, status(NEW/FILLED/CANCELLED/REJECTED), ts_utc, mode(PAPER)
Fill: id, order_id, price, qty, fee(买2.10/卖2.10), slippage(单独记录), ts_utc

## 接口定义
MarketDataProvider: get_history(symbol,start,end)->list[Bar]; subscribe(symbol,callback); reconnect(); check_missing(bars)->list[gap]; source_name
DataNormalizer: normalize(raw,source)->Bar; validate(bars)->errors
ExecutionProvider: submit(order)->Order; cancel(order_id); fills()->list[Fill]
LongbridgeAdapter: 仅规范，无实现方法体，调用即抛NotImplementedError
SafetyGate: mode=PAPER; allow_real=False; 真实交易需独立授权流程（未设计细节，待审查）

## 隔离设计
模拟账户/数据库/日志与未来真实完全分离目录与凭证；核心策略无券商import；数据源切换只换Adapter，策略零改动。
迁移独立服务器：纯Python+uv锁定依赖，路径全相对，数据库SQLite文件可搬。

## 单元测试设计
Bar校验、未来数据拒绝、重复/缺失检测、SafetyGate拒绝真实订单、手续费4.20、滑点单列、Adapter未实现抛错。

## 风险与未解决
实时行情延迟与断线恢复未验证；Longbridge字段/状态映射未核；真实交易授权流程未设计；滑点模型未定。

## 第三轮实施状态
接口基础已实施：统一字段/UTC毫秒/枚举/PARTIALLY_FILLED/OHLC校验/fills()/订单级手续费/幂等去重/PAPER唯一/STALE不确认。真实交易能力物理不存在。

## 幂等限制
当前仅进程内内存锁+字典有效，重启后记录丢失。数据库级/跨进程幂等未实现，未来数据库层须用持久化唯一约束和事务解决。
