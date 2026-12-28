# 接口修复方案（第三轮，仅设计，未改代码）
## 1 字段统一
Bar: symbol,ts_utc_ms,tz_original,open,high,low,close,volume,completed,source
Order: id,symbol,side,qty,limit_price,status,mode,ts_utc_ms（补代码缺失字段）
Fill: id,order_id,price,qty,fee,slippage,ts_utc_ms（补代码缺失字段）
文档与代码对照表：Order.ts_utc 文档有代码无->补；Fill.ts_utc 同；ExecutionProvider.fills 文档有代码无->补。
## 2 时间戳
统一UTC毫秒整数 ts_utc_ms；tz_original仅记录来源时区字符串，不参与计算；拒绝未来时间戳>now+60s。
## 3 枚举
Side(BUY/SELL), OrderStatus(NEW/FILLED/CANCELLED/REJECTED), Mode(PAPER)——当前版本Mode只有PAPER一个值，LIVE不存在于枚举。
## 4 OHLC校验
high>=max(open,close)>=min(open,close)>=low>0，volume>=0，NaN/None拒绝，构造时校验抛ValueError。
## 5 fills()
ExecutionProvider.fills(order_id=None)->list[Fill]，只读返回副本。
## 6 手续费强制
FEE_BUY=2.10 FEE_SELL=2.10 常量冻结；Fill创建时由执行层计算fee，调用方传fee不一致直接拒绝；slippage独立字段不进fee；往返校验4.20。
## 7 唯一性去重
Order.id=uuid4 hex，提交时幂等键client_order_id查重，重复提交返回原订单不新建；Fill.id唯一，重复fill_id丢弃并记日志。
## 8 SafetyGate失效关闭
不用类属性开关。设计：真实交易代码路径在当前版本物理不存在（无LIVE枚举、无券商Adapter实现、无凭证读取）；SafetyGate只校验mode==PAPER，任何其他值拒绝；未来启用需新版本+独立授权+代码审查，非配置开关。
## 9 PAPER/LIVE分离
当前版本无真实交易能力、不连长桥、不存不读真实凭证；模拟库与未来真实库分离目录。
## 10 测试计划
每项正向+失败测试：OHLC非法拒绝、未来时间戳拒绝、枚举非法拒绝、fee篡改拒绝、重复订单返回原单、重复fill去重、非PAPER拒绝、LongbridgeAdapter抛错。预计新增tests/test_interfaces.py约16项。
## 预计修改文件
market_data/interfaces.py（字段/枚举/校验）、docs/INTERFACE_ARCHITECTURE.md（同步）、tests/test_interfaces.py（新增）。不改其他模块。
## 风险兼容
字段改名ts_utc->ts_utc_ms破坏现有引用（当前无生产引用，仅测试）；枚举替换字符串需同步策略层接口（未实现，影响小）。

## 补充（实施前最后准备）
### PARTIALLY_FILLED 状态转换
NEW -> PARTIALLY_FILLED（部分成交）-> FILLED（全部成交）；NEW/PARTIALLY_FILLED -> CANCELLED；NEW -> REJECTED。终态 FILLED/CANCELLED/REJECTED 不可再转换。
### 手续费订单级固定
每笔买入订单2.10、卖出订单2.10，多次Fill不重复收。Fill级盈亏按成交数量比例分摊，最后一笔承担舍入差额，合计严格2.10/边、往返4.20。无成交订单费用0。
### OHLC与STALE
拒绝NaN/Infinity等非有限价格；验证Low<=Open<=High、Low<=Close<=High。STALE：接收时间戳-数据源时间戳>5秒标记stale，不确认信号。
### 测试清单补充
PARTIALLY_FILLED转换合法/非法、部分成交手续费分摊合计2.10、最后一笔舍入、无成交费用0、Infinity拒绝、Open/Close越界拒绝、STALE标记。
